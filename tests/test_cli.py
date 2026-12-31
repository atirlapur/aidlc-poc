"""Integration tests for CLI interface."""

import pytest
import tempfile
from pathlib import Path
from tls_monitor.cli import (
    validate_hostname,
    parse_domains_from_file,
    parse_domain_port,
    create_parser,
    determine_exit_code,
)
from tls_monitor.scanner import CertificateInfo, ScanError
from datetime import datetime


class TestValidateHostname:
    """Test suite for hostname validation."""

    def test_valid_hostname(self):
        """Test validation of valid hostnames."""
        assert validate_hostname("example.com") is True
        assert validate_hostname("sub.example.com") is True
        assert validate_hostname("example-site.com") is True
        assert validate_hostname("example.co.uk") is True

    def test_invalid_hostname(self):
        """Test validation of invalid hostnames."""
        assert validate_hostname("") is False
        assert validate_hostname("example with spaces.com") is False
        assert validate_hostname("example\tcom") is False
        assert validate_hostname("example\ncom") is False


class TestParseDomainPort:
    """Test suite for domain:port parsing."""

    def test_parse_domain_without_port(self):
        """Test parsing domain without port specification."""
        hostname, port = parse_domain_port("example.com")
        assert hostname == "example.com"
        assert port == 443

    def test_parse_domain_with_port(self):
        """Test parsing domain with port specification."""
        hostname, port = parse_domain_port("example.com:8443")
        assert hostname == "example.com"
        assert port == 8443

    def test_parse_domain_with_subdomain_and_port(self):
        """Test parsing subdomain with port."""
        hostname, port = parse_domain_port("api.example.com:9443")
        assert hostname == "api.example.com"
        assert port == 9443

    def test_parse_invalid_port(self):
        """Test error handling for invalid port."""
        with pytest.raises(ValueError, match="Invalid port"):
            parse_domain_port("example.com:99999")

        with pytest.raises(ValueError, match="Invalid port"):
            parse_domain_port("example.com:0")

        with pytest.raises(ValueError, match="Invalid port"):
            parse_domain_port("example.com:abc")


class TestParseDomainsFromFile:
    """Test suite for file-based domain parsing."""

    def test_parse_simple_domain_file(self):
        """Test parsing a simple domain file."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("example.com\n")
            f.write("google.com\n")
            f.write("github.com\n")
            temp_path = f.name

        try:
            domains = parse_domains_from_file(temp_path)
            assert len(domains) == 3
            assert "example.com" in domains
            assert "google.com" in domains
            assert "github.com" in domains
        finally:
            Path(temp_path).unlink()

    def test_parse_file_with_comments_and_blank_lines(self):
        """Test parsing file with comments and blank lines."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("# This is a comment\n")
            f.write("example.com\n")
            f.write("\n")
            f.write("   \n")
            f.write("google.com\n")
            f.write("# Another comment\n")
            temp_path = f.name

        try:
            domains = parse_domains_from_file(temp_path)
            assert len(domains) == 2
            assert "example.com" in domains
            assert "google.com" in domains
        finally:
            Path(temp_path).unlink()

    def test_parse_file_with_whitespace(self):
        """Test parsing file with leading/trailing whitespace."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("  example.com  \n")
            f.write("\tgoogle.com\n")
            temp_path = f.name

        try:
            domains = parse_domains_from_file(temp_path)
            assert len(domains) == 2
            assert "example.com" in domains
            assert "google.com" in domains
        finally:
            Path(temp_path).unlink()

    def test_parse_nonexistent_file(self):
        """Test error handling for nonexistent file."""
        with pytest.raises(FileNotFoundError):
            parse_domains_from_file("/nonexistent/file.txt")

    def test_parse_empty_file(self):
        """Test error handling for empty file."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("\n\n")
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match="No valid domains"):
                parse_domains_from_file(temp_path)
        finally:
            Path(temp_path).unlink()

    def test_parse_file_with_invalid_domain(self):
        """Test error handling for file with invalid domain."""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".txt") as f:
            f.write("example.com\n")
            f.write("invalid domain with spaces\n")
            temp_path = f.name

        try:
            with pytest.raises(ValueError, match="Invalid domain on line"):
                parse_domains_from_file(temp_path)
        finally:
            Path(temp_path).unlink()


class TestCreateParser:
    """Test suite for argument parser creation."""

    def test_parser_with_domains(self):
        """Test parser with domain arguments."""
        parser = create_parser()
        args = parser.parse_args(["example.com", "google.com"])

        assert args.domains == ["example.com", "google.com"]
        assert args.port == 443
        assert args.timeout == 10

    def test_parser_with_file_flag(self):
        """Test parser with --file flag."""
        parser = create_parser()
        args = parser.parse_args(["--file", "domains.txt"])

        assert args.file == "domains.txt"

    def test_parser_with_port_flag(self):
        """Test parser with --port flag."""
        parser = create_parser()
        args = parser.parse_args(["example.com", "--port", "8443"])

        assert args.domains == ["example.com"]
        assert args.port == 8443

    def test_parser_with_timeout_flag(self):
        """Test parser with --timeout flag."""
        parser = create_parser()
        args = parser.parse_args(["example.com", "--timeout", "5"])

        assert args.domains == ["example.com"]
        assert args.timeout == 5

    def test_parser_with_no_summary_flag(self):
        """Test parser with --no-summary flag."""
        parser = create_parser()
        args = parser.parse_args(["example.com", "--no-summary"])

        assert args.no_summary is True

    def test_parser_defaults(self):
        """Test parser default values."""
        parser = create_parser()
        args = parser.parse_args(["example.com"])

        assert args.port == 443
        assert args.timeout == 10
        assert args.no_summary is False
        assert args.file is None


class TestDetermineExitCode:
    """Test suite for exit code determination."""

    def test_exit_code_all_valid(self):
        """Test exit code 0 for all valid certificates."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2025, 1, 1), 100
                ),
                None,
            )
        ]

        assert determine_exit_code(results) == 0

    def test_exit_code_expiring_soon(self):
        """Test exit code 1 for expiring certificates."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2024, 12, 31), 20
                ),
                None,
            )
        ]

        assert determine_exit_code(results) == 1

    def test_exit_code_critical(self):
        """Test exit code 1 for critical certificates."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2024, 12, 31), 3
                ),
                None,
            )
        ]

        assert determine_exit_code(results) == 1

    def test_exit_code_expired(self):
        """Test exit code 1 for expired certificates."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2023, 1, 1), datetime(2024, 1, 1), -30
                ),
                None,
            )
        ]

        assert determine_exit_code(results) == 1

    def test_exit_code_error(self):
        """Test exit code 2 for connection errors."""
        results = [
            (None, ScanError("example.com", 443, "TIMEOUT", "Connection timed out"))
        ]

        assert determine_exit_code(results) == 2

    def test_exit_code_mixed_error_and_critical(self):
        """Test exit code 2 for errors (takes precedence over critical)."""
        results = [
            (
                CertificateInfo(
                    "example.com", 443, "CN=example.com", "CN=CA",
                    datetime(2024, 1, 1), datetime(2024, 12, 31), 3
                ),
                None,
            ),
            (None, ScanError("error.com", 443, "DNS_ERROR", "DNS failed")),
        ]

        assert determine_exit_code(results) == 2
