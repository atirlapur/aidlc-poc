"""Command-line interface for TLS certificate monitoring."""

import argparse
import sys
from pathlib import Path
from typing import List
from tls_monitor.scanner import CertificateScanner
from tls_monitor.formatter import format_all_results


def validate_hostname(hostname: str) -> bool:
    """Validate hostname format.

    Args:
        hostname: Hostname to validate

    Returns:
        True if valid, False otherwise
    """
    # Basic validation: not empty, contains valid characters
    if not hostname:
        return False

    # Check for invalid characters
    invalid_chars = [" ", "\t", "\n", "\r"]
    if any(char in hostname for char in invalid_chars):
        return False

    return True


def parse_domains_from_file(file_path: str) -> List[str]:
    """Parse domains from a text file (one per line).

    Args:
        file_path: Path to file containing domain list

    Returns:
        List of domain names

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or contains invalid domains
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not path.is_file():
        raise ValueError(f"Not a file: {file_path}")

    domains = []
    with open(path, "r") as f:
        for line_num, line in enumerate(f, 1):
            # Strip whitespace and skip empty lines and comments
            domain = line.strip()
            if not domain or domain.startswith("#"):
                continue

            if not validate_hostname(domain):
                raise ValueError(f"Invalid domain on line {line_num}: {domain}")

            domains.append(domain)

    if not domains:
        raise ValueError(f"No valid domains found in file: {file_path}")

    return domains


def parse_domain_port(domain_spec: str) -> tuple:
    """Parse domain specification that may include port.

    Args:
        domain_spec: Domain specification (e.g., "example.com" or "example.com:8443")

    Returns:
        Tuple of (hostname, port)
    """
    if ":" in domain_spec:
        parts = domain_spec.rsplit(":", 1)
        hostname = parts[0]
        try:
            port = int(parts[1])
            if port < 1 or port > 65535:
                raise ValueError(f"Invalid port number: {port}")
            return hostname, port
        except ValueError:
            raise ValueError(f"Invalid port in domain specification: {domain_spec}")
    else:
        return domain_spec, 443


def create_parser() -> argparse.ArgumentParser:
    """Create command-line argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="tls-monitor",
        description="Check SSL/TLS certificate expiration dates",
        epilog="Example: tls-monitor example.com google.com"
    )

    parser.add_argument(
        "domains",
        nargs="*",
        help="Domain name(s) to check (supports port override: example.com:8443)"
    )

    parser.add_argument(
        "-f", "--file",
        metavar="FILE",
        help="Read domains from file (one per line)"
    )

    parser.add_argument(
        "-p", "--port",
        type=int,
        default=443,
        metavar="PORT",
        help="Default port number (default: 443)"
    )

    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=10,
        metavar="SECONDS",
        help="Connection timeout in seconds (default: 10)"
    )

    parser.add_argument(
        "--no-summary",
        action="store_true",
        help="Suppress summary output for multiple domains"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )

    return parser


def determine_exit_code(results: List[tuple]) -> int:
    """Determine appropriate exit code based on scan results.

    Args:
        results: List of (cert_info, error) tuples

    Returns:
        Exit code:
        - 0: All certificates valid (>30 days)
        - 1: Any certificate expiring soon or expired
        - 2: Connection errors occurred
    """
    has_errors = False
    has_critical = False

    for cert_info, error in results:
        if error is not None:
            has_errors = True
        elif cert_info.is_expired or cert_info.is_critical or cert_info.is_expiring_soon:
            has_critical = True

    if has_errors:
        return 2
    elif has_critical:
        return 1
    else:
        return 0


def main():
    """Main entry point for CLI application."""
    parser = create_parser()
    args = parser.parse_args()

    # Collect domains from command line and/or file
    domains = []

    # Add domains from command-line arguments
    if args.domains:
        domains.extend(args.domains)

    # Add domains from file if specified
    if args.file:
        try:
            file_domains = parse_domains_from_file(args.file)
            domains.extend(file_domains)
        except (FileNotFoundError, ValueError) as e:
            print(f"Error reading domain file: {e}", file=sys.stderr)
            sys.exit(2)

    # Validate we have at least one domain
    if not domains:
        parser.print_help()
        print("\nError: No domains specified. Provide domains as arguments or use --file.", file=sys.stderr)
        sys.exit(2)

    # Validate all hostnames
    for domain_spec in domains:
        hostname, _ = parse_domain_port(domain_spec)
        if not validate_hostname(hostname):
            print(f"Error: Invalid hostname: {hostname}", file=sys.stderr)
            sys.exit(2)

    # Initialize scanner
    scanner = CertificateScanner(timeout=args.timeout)

    # Scan all domains
    results = []
    for domain_spec in domains:
        hostname, port = parse_domain_port(domain_spec)
        
        # Use default port if not specified in domain and --port flag is set
        if port == 443 and args.port != 443:
            port = args.port

        cert_info, error = scanner.scan(hostname, port)
        results.append((cert_info, error))

    # Format and display results
    show_summary = not args.no_summary
    output = format_all_results(results, show_summary=show_summary)
    print(output)

    # Determine exit code
    exit_code = determine_exit_code(results)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
