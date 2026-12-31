"""Certificate scanner module for fetching and parsing SSL/TLS certificates."""

import socket
import ssl
from datetime import datetime
from typing import Dict, Optional, Tuple


class CertificateInfo:
    """Container for certificate information."""

    def __init__(
        self,
        hostname: str,
        port: int,
        subject: str,
        issuer: str,
        not_before: datetime,
        not_after: datetime,
        days_remaining: int,
    ):
        self.hostname = hostname
        self.port = port
        self.subject = subject
        self.issuer = issuer
        self.not_before = not_before
        self.not_after = not_after
        self.days_remaining = days_remaining

    @property
    def is_expired(self) -> bool:
        """Check if the certificate is expired."""
        return self.days_remaining < 0

    @property
    def is_expiring_soon(self) -> bool:
        """Check if certificate is expiring within 30 days."""
        return 0 <= self.days_remaining <= 30

    @property
    def is_critical(self) -> bool:
        """Check if certificate is expiring within 7 days or expired."""
        return self.days_remaining < 7


class ScanError:
    """Container for scan errors."""

    def __init__(self, hostname: str, port: int, error_type: str, message: str):
        self.hostname = hostname
        self.port = port
        self.error_type = error_type
        self.message = message


class CertificateScanner:
    """Scanner for fetching and analyzing SSL/TLS certificates."""

    def __init__(self, timeout: int = 10):
        """Initialize scanner with timeout setting.

        Args:
            timeout: Connection timeout in seconds (default: 10)
        """
        self.timeout = timeout

    def scan(self, hostname: str, port: int = 443) -> Tuple[Optional[CertificateInfo], Optional[ScanError]]:
        """Fetch and analyze certificate for a given hostname.

        Args:
            hostname: Domain name or IP address to check
            port: Port number (default: 443)

        Returns:
            Tuple of (CertificateInfo or None, ScanError or None)
            Returns (cert_info, None) on success
            Returns (None, error) on failure
        """
        try:
            # Create SSL context that doesn't verify certificate chain
            # This allows checking self-signed and expired certificates
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            # Connect to the server and fetch certificate
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as secure_sock:
                    # Get certificate in binary DER format
                    der_cert = secure_sock.getpeercert(binary_form=True)
                    # Also get the parsed certificate (requires verification mode change)
                    
            # Now reconnect with certificate verification to get parsed data
            # (we need this to get the structured certificate information)
            context2 = ssl.create_default_context()
            # Set to CERT_OPTIONAL so we get cert data but don't fail on verification
            context2.check_hostname = False
            context2.verify_mode = ssl.CERT_OPTIONAL
            
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                with context2.wrap_socket(sock, server_hostname=hostname) as secure_sock:
                    cert = secure_sock.getpeercert()

            # Parse certificate data
            return self._parse_certificate(hostname, port, cert)

        except socket.gaierror as e:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="DNS_ERROR",
                message=f"DNS resolution failed: {str(e)}",
            )
        except socket.timeout:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="TIMEOUT",
                message=f"Connection timed out after {self.timeout} seconds",
            )
        except ConnectionRefusedError:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="CONNECTION_REFUSED",
                message="Connection refused - port may be closed",
            )
        except ssl.SSLError as e:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="SSL_ERROR",
                message=f"SSL handshake failed: {str(e)}",
            )
        except Exception as e:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="UNKNOWN_ERROR",
                message=f"Unexpected error: {str(e)}",
            )

    def _parse_certificate(
        self, hostname: str, port: int, cert: Dict
    ) -> Tuple[Optional[CertificateInfo], Optional[ScanError]]:
        """Parse certificate dictionary into CertificateInfo object.

        Args:
            hostname: Hostname being checked
            port: Port number
            cert: Certificate dictionary from ssl module

        Returns:
            Tuple of (CertificateInfo or None, ScanError or None)
        """
        try:
            # Extract subject and issuer
            subject = self._format_x509_name(cert.get("subject", ()))
            issuer = self._format_x509_name(cert.get("issuer", ()))

            # Parse date strings
            not_before_str = cert.get("notBefore")
            not_after_str = cert.get("notAfter")

            if not not_before_str or not not_after_str:
                return None, ScanError(
                    hostname=hostname,
                    port=port,
                    error_type="PARSE_ERROR",
                    message="Certificate missing date fields",
                )

            # Parse dates (format: 'Jan  1 00:00:00 2024 GMT')
            not_before = datetime.strptime(not_before_str, "%b %d %H:%M:%S %Y %Z")
            not_after = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z")

            # Calculate days remaining
            now = datetime.utcnow()
            days_remaining = (not_after - now).days

            cert_info = CertificateInfo(
                hostname=hostname,
                port=port,
                subject=subject,
                issuer=issuer,
                not_before=not_before,
                not_after=not_after,
                days_remaining=days_remaining,
            )

            return cert_info, None

        except (ValueError, KeyError) as e:
            return None, ScanError(
                hostname=hostname,
                port=port,
                error_type="PARSE_ERROR",
                message=f"Failed to parse certificate: {str(e)}",
            )

    def _format_x509_name(self, name_tuple: Tuple) -> str:
        """Format X.509 name tuple into readable string.

        Args:
            name_tuple: Tuple of tuples containing name components

        Returns:
            Formatted name string (e.g., "CN=example.com, O=Example Inc")
        """
        if not name_tuple:
            return "Unknown"

        parts = []
        for rdn in name_tuple:
            for name, value in rdn:
                parts.append(f"{name}={value}")

        return ", ".join(parts)
