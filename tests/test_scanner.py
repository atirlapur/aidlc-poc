"""Unit tests for certificate scanner module."""

import pytest
from datetime import datetime
from tls_monitor.scanner import CertificateScanner, CertificateInfo, ScanError


class TestCertificateScanner:
    """Test suite for CertificateScanner class."""

    def test_successful_scan_google(self):
        """Test successful certificate retrieval from a public domain."""
        scanner = CertificateScanner(timeout=10)
        cert_info, error = scanner.scan("google.com", 443)

        assert error is None
        assert cert_info is not None
        assert cert_info.hostname == "google.com"
        assert cert_info.port == 443
        assert cert_info.issuer is not None
        assert cert_info.subject is not None
        assert isinstance(cert_info.not_before, datetime)
        assert isinstance(cert_info.not_after, datetime)
        assert isinstance(cert_info.days_remaining, int)

    def test_connection_timeout(self):
        """Test timeout handling for unresponsive hosts."""
        scanner = CertificateScanner(timeout=1)
        # Use a non-routable IP that will timeout
        cert_info, error = scanner.scan("10.255.255.1", 443)

        assert cert_info is None
        assert error is not None
        assert error.error_type == "TIMEOUT"
        assert "timed out" in error.message.lower()

    def test_dns_resolution_failure(self):
        """Test DNS resolution error handling."""
        scanner = CertificateScanner(timeout=5)
        cert_info, error = scanner.scan("this-domain-definitely-does-not-exist-12345.com", 443)

        assert cert_info is None
        assert error is not None
        assert error.error_type == "DNS_ERROR"
        assert "dns" in error.message.lower() or "resolution" in error.message.lower()

    def test_connection_refused(self):
        """Test connection refused error handling."""
        scanner = CertificateScanner(timeout=5)
        # localhost port 9999 should not be listening
        cert_info, error = scanner.scan("localhost", 9999)

        assert cert_info is None
        assert error is not None
        assert error.error_type == "CONNECTION_REFUSED"

    def test_port_override(self):
        """Test custom port functionality."""
        scanner = CertificateScanner(timeout=10)
        # Test with standard HTTPS port first
        cert_info, error = scanner.scan("google.com", 443)

        assert error is None
        assert cert_info is not None
        assert cert_info.port == 443

    def test_certificate_expiration_calculation(self):
        """Test days until expiration calculation logic."""
        scanner = CertificateScanner(timeout=10)
        cert_info, error = scanner.scan("google.com", 443)

        assert error is None
        assert cert_info is not None
        # Certificate should not be expired for a major domain
        assert cert_info.days_remaining > 0
        # Certificate should not expire within 7 days for a major domain
        assert not cert_info.is_critical

    def test_certificate_info_properties(self):
        """Test CertificateInfo property methods."""
        # Test with far future expiration
        future_cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2025, 1, 1),
            days_remaining=100,
        )
        assert not future_cert.is_expired
        assert not future_cert.is_expiring_soon
        assert not future_cert.is_critical

        # Test with expiring soon (20 days)
        expiring_cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2025, 1, 1),
            days_remaining=20,
        )
        assert not expiring_cert.is_expired
        assert expiring_cert.is_expiring_soon
        assert not expiring_cert.is_critical

        # Test with critical (5 days)
        critical_cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2025, 1, 1),
            days_remaining=5,
        )
        assert not critical_cert.is_expired
        assert critical_cert.is_expiring_soon
        assert critical_cert.is_critical

        # Test with expired certificate
        expired_cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2024, 6, 1),
            days_remaining=-10,
        )
        assert expired_cert.is_expired
        assert not expired_cert.is_expiring_soon
        assert expired_cert.is_critical


class TestScanError:
    """Test suite for ScanError class."""

    def test_scan_error_attributes(self):
        """Test ScanError initialization and attributes."""
        error = ScanError(
            hostname="example.com",
            port=443,
            error_type="TIMEOUT",
            message="Connection timed out",
        )

        assert error.hostname == "example.com"
        assert error.port == 443
        assert error.error_type == "TIMEOUT"
        assert error.message == "Connection timed out"
