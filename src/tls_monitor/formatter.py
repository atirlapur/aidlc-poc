"""Output formatting module for certificate scan results."""

from typing import List, Tuple
from tls_monitor.scanner import CertificateInfo, ScanError


# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for terminal formatting."""

    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    GRAY = "\033[90m"
    RESET = "\033[0m"
    BOLD = "\033[1m"


def format_certificate_result(cert_info: CertificateInfo) -> str:
    """Format a successful certificate scan result.

    Args:
        cert_info: Certificate information to format

    Returns:
        Formatted string with color codes
    """
    # Determine status and color based on expiration
    if cert_info.is_expired:
        status_symbol = "✗"
        status_text = "EXPIRED"
        color = Colors.RED
    elif cert_info.is_critical:
        status_symbol = "⚠"
        status_text = "CRITICAL"
        color = Colors.RED
    elif cert_info.is_expiring_soon:
        status_symbol = "⚠"
        status_text = "EXPIRING SOON"
        color = Colors.YELLOW
    else:
        status_symbol = "✓"
        status_text = "VALID"
        color = Colors.GREEN

    # Format the output
    lines = []
    
    # Header line with status
    header = f"{color}{status_symbol} {cert_info.hostname}:{cert_info.port} - {status_text}{Colors.RESET}"
    lines.append(header)

    # Certificate details
    lines.append(f"  Issuer: {cert_info.issuer}")
    lines.append(f"  Expires: {cert_info.not_after.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    
    # Days remaining with appropriate color
    if cert_info.is_expired:
        days_text = f"{abs(cert_info.days_remaining)} days ago"
        days_line = f"  {color}Status: Expired {days_text}{Colors.RESET}"
    else:
        days_text = f"{cert_info.days_remaining} days"
        days_line = f"  {color}Days Remaining: {days_text}{Colors.RESET}"
    
    lines.append(days_line)

    return "\n".join(lines)


def format_error_result(error: ScanError) -> str:
    """Format an error scan result.

    Args:
        error: Scan error to format

    Returns:
        Formatted string with color codes
    """
    lines = []
    
    # Header line with error symbol
    header = f"{Colors.GRAY}✗ {error.hostname}:{error.port} - ERROR{Colors.RESET}"
    lines.append(header)

    # Error details
    lines.append(f"  {Colors.GRAY}Type: {error.error_type}{Colors.RESET}")
    lines.append(f"  {Colors.GRAY}Message: {error.message}{Colors.RESET}")

    return "\n".join(lines)


def format_summary(
    results: List[Tuple[CertificateInfo, ScanError]]
) -> str:
    """Format a summary of multiple scan results.

    Args:
        results: List of (cert_info, error) tuples

    Returns:
        Formatted summary string
    """
    total = len(results)
    valid_count = 0
    expiring_count = 0
    critical_count = 0
    error_count = 0

    for cert_info, error in results:
        if error is not None:
            error_count += 1
        elif cert_info.is_expired or cert_info.is_critical:
            critical_count += 1
        elif cert_info.is_expiring_soon:
            expiring_count += 1
        else:
            valid_count += 1

    lines = []
    lines.append(f"\n{Colors.BOLD}Summary:{Colors.RESET}")
    lines.append(f"  Total domains checked: {total}")
    
    if valid_count > 0:
        lines.append(f"  {Colors.GREEN}✓ Valid (>30 days): {valid_count}{Colors.RESET}")
    
    if expiring_count > 0:
        lines.append(f"  {Colors.YELLOW}⚠ Expiring soon (7-30 days): {expiring_count}{Colors.RESET}")
    
    if critical_count > 0:
        lines.append(f"  {Colors.RED}✗ Critical (<7 days or expired): {critical_count}{Colors.RESET}")
    
    if error_count > 0:
        lines.append(f"  {Colors.GRAY}✗ Errors: {error_count}{Colors.RESET}")

    return "\n".join(lines)


def format_all_results(
    results: List[Tuple[CertificateInfo, ScanError]], show_summary: bool = True
) -> str:
    """Format all scan results with optional summary.

    Args:
        results: List of (cert_info, error) tuples
        show_summary: Whether to include summary at the end

    Returns:
        Formatted string with all results
    """
    output_lines = []

    # Format individual results
    for cert_info, error in results:
        if error is not None:
            output_lines.append(format_error_result(error))
        else:
            output_lines.append(format_certificate_result(cert_info))
        output_lines.append("")  # Blank line between results

    # Add summary if requested and multiple results
    if show_summary and len(results) > 1:
        output_lines.append(format_summary(results))

    return "\n".join(output_lines)
