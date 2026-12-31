"""Unit tests for output formatter module."""

import pytest
from datetime import datetime
from tls_monitor.scanner import CertificateInfo, ScanError
from tls_monitor.formatter import (
    format_certificate_result,
    format_error_result,
    format_summary,
    format_all_results,
)


class TestFormatCertificateResult:
    """Test suite for format_certificate_result function."""

    def test_format_valid_certificate(self):
        """Test formatting of a valid certificate (>30 days)."""
        cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2025, 1, 1),
            days_remaining=100,
        )

        result = format_certificate_result(cert)

        assert "example.com:443" in result
        assert "VALID" in result
        assert "100 days" in result
        assert "CN=Test CA" in result
        assert "✓" in result

    def test_format_expiring_soon_certificate(self):
        """Test formatting of expiring soon certificate (7-30 days)."""
        cert = CertificateInfo(
            hostname="expiring.com",
            port=443,
            subject="CN=expiring.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2024, 12, 31),
            days_remaining=20,
        )

        result = format_certificate_result(cert)

        assert "expiring.com:443" in result
        assert "EXPIRING SOON" in result
        assert "20 days" in result
        assert "⚠" in result

    def test_format_critical_certificate(self):
        """Test formatting of critical certificate (<7 days)."""
        cert = CertificateInfo(
            hostname="critical.com",
            port=443,
            subject="CN=critical.com",
            issuer="CN=Test CA",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2024, 12, 31),
            days_remaining=3,
        )

        result = format_certificate_result(cert)

        assert "critical.com:443" in result
        assert "CRITICAL" in result
        assert "3 days" in result
        assert "⚠" in result

    def test_format_expired_certificate(self):
        """Test formatting of expired certificate."""
        cert = CertificateInfo(
            hostname="expired.com",
            port=443,
            subject="CN=expired.com",
            issuer="CN=Test CA",
            not_before=datetime(2023, 1, 1),
            not_after=datetime(2024, 1, 1),
            days_remaining=-30,
        )

        result = format_certificate_result(cert)

        assert "expired.com:443" in result
        assert "EXPIRED" in result
        assert "30 days ago" in result
        assert "✗" in result

    def test_format_includes_issuer(self):
        """Test that formatted output includes issuer information."""
        cert = CertificateInfo(
            hostname="example.com",
            port=443,
            subject="CN=example.com",
            issuer="CN=Let's Encrypt Authority X3, O=Let's Encrypt, C=US",
            not_before=datetime(2024, 1, 1),
            not_after=datetime(2025, 1, 1),
            days_remaining=100,
        )

        result = format_certificate_result(cert)

        assert "Let's Encrypt" in result
        assert "Issuer:" in result


class TestFormatErrorResult:
    """Test suite for format_error_result function."""

    def test_format_dns_error(self):
        """Test formatting of DNS resolution error."""
        error = ScanError(
            hostname="nonexistent.com",
            port=443,
            error_type="DNS_ERROR",
            message="DNS resolution failed: Name or service not known",
        )

        result = format_error_result(error)

        assert "nonexistent.com:443" in result
        assert "ERROR" in result
        assert "DNS_ERROR" in result
        assert "DNS resolution failed" in result

    def test_format_timeout_error(self):
        """Test formatting of timeout error."""
        error = ScanError(
            hostname="slow.com",
            port=443,
            error_type="TIMEOUT",
            message="Connection timed out after 10 seconds",
        )

        result = format_error_result(error)

        assert "slow.com:443" in result
        assert "TIMEOUT" in result
        assert "timed out" in result

    def test_format_connection_refused_error(self):
        """Test formatting of connection refused error."""
        error = ScanError(
            hostname="localhost",
            port=9999,
            error_type="CONNECTION_REFUSED",
            message="Connection refused - port may be closed",
        )

        result = format_error_result(error)

        assert "localhost:9999" in result
        assert "CONNECTION_REFUSED" in result
        assert "refused" in result


class TestFormatSummary:
    """Test suite for format_summary function."""

    def test_format_summary_all_valid(self):
        """Test summary with all valid certificates."""
        results = [
            (
                CertificateInfo(
                    "example1.com", 443, "CN=example1.com", "CN=CA", 
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 100
                ),
                None,
            ),
            (
                CertificateInfo(
                    "example2.com", 443, "CN=example2.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 90
                ),
                None,
            ),
        ]

        summary = format_summary(results)

        assert "Total domains checked: 2" in summary
        assert "Valid (>30 days): 2" in summary

    def test_format_summary_mixed_status(self):
        """Test summary with mixed certificate statuses."""
        results = [
            (
                CertificateInfo(
                    "valid.com", 443, "CN=valid.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 100
                ),
                None,
            ),
            (
                CertificateInfo(
                    "expiring.com", 443, "CN=expiring.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2024, 12, 31), 20
                ),
                None,
            ),
            (
                CertificateInfo(
                    "critical.com", 443, "CN=critical.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2024, 12, 31), 3
                ),
                None,
            ),
            (None, ScanError("error.com", 443, "DNS_ERROR", "DNS failed")),
        ]

        summary = format_summary(results)

        assert "Total domains checked: 4" in summary
        assert "Valid (>30 days): 1" in summary
        assert "Expiring soon (7-30 days): 1" in summary
        assert "Critical (<7 days or expired): 1" in summary
        assert "Errors: 1" in summary


class TestFormatAllResults:
    """Test suite for format_all_results function."""

    def test_format_single_result_no_summary(self):
        """Test formatting single result without summary."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 100
                ),
                None,
            )
        ]

        output = format_all_results(results, show_summary=True)

        assert "example.com:443" in output
        # Single result shouldn't show summary
        assert "Summary:" not in output

    def test_format_multiple_results_with_summary(self):
        """Test formatting multiple results with summary."""
        results = [
            (
                CertificateInfo(
                    "example1.com", 443, "CN=example1.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 100
                ),
                None,
            ),
            (
                CertificateInfo(
                    "example2.com", 443, "CN=example2.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 90
                ),
                None,
            ),
        ]

        output = format_all_results(results, show_summary=True)

        assert "example1.com:443" in output
        assert "example2.com:443" in output
        assert "Summary:" in output
        assert "Total domains checked: 2" in output
