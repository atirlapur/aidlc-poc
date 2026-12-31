# TLS Certificate Expiration Checker

Simple Python CLI tool for monitoring SSL/TLS certificate expiration dates.

## Overview

This tool connects to domains via SSL/TLS, extracts certificate expiration information, and displays results in a clear, color-coded format. Perfect for DevOps/SRE teams managing certificate lifecycles across multiple domains.

**POC Scope**: This is a proof-of-concept implementation focused on basic certificate expiration checking. Advanced features (security analysis, quantum-safe readiness) are planned for future phases.

## Features

✅ **Current (POC)**:
- Check certificate expiration for 1-5 domains
- Color-coded output (green/yellow/red based on days remaining)
- Support for single domain, multiple domains, or file-based input
- Custom port support (default: 443)
- Configurable connection timeout
- Exit codes for scripting/automation
- Accept self-signed and expired certificates for analysis

🚧 **Future Phases**:
- JSON/CSV export formats
- Security analysis (cipher suites, TLS versions, certificate chain validation)
- Quantum-safe cryptography readiness assessment
- Alert integrations (Slack, email, webhooks)
- Scheduled monitoring / daemon mode
- Web dashboard

## Installation

### Requirements
- Python 3.8 or higher
- No external runtime dependencies (uses Python standard library)

### Install with Poetry (recommended)

```bash
# Clone the repository
git clone <repository-url>
cd tls-monitor

# Install with Poetry
poetry install

# Run the tool
poetry run tls-monitor example.com
```

### Install with pip

```bash
# Install in development mode
pip install -e .

# Run the tool
tls-monitor example.com
```

### Run as Python module (no installation)

```bash
# From the project root
python -m src.tls_monitor example.com
```

## Usage

### Check a Single Domain

```bash
tls-monitor example.com
```

Output:
```
✓ example.com:443 - VALID
  Issuer: CN=Let's Encrypt Authority X3, O=Let's Encrypt, C=US
  Expires: 2024-12-31 23:59:59 UTC
  Days Remaining: 90 days
```

### Check Multiple Domains

```bash
tls-monitor example.com google.com github.com
```

Output:
```
✓ example.com:443 - VALID
  Issuer: CN=Example CA
  Expires: 2024-12-31 23:59:59 UTC
  Days Remaining: 100 days

✓ google.com:443 - VALID
  Issuer: CN=GTS CA 1C3
  Expires: 2024-11-15 10:30:00 UTC
  Days Remaining: 65 days

⚠ github.com:443 - EXPIRING SOON
  Issuer: CN=DigiCert TLS Hybrid ECC SHA384 2020 CA1
  Expires: 2024-10-20 12:00:00 UTC
  Days Remaining: 25 days

Summary:
  Total domains checked: 3
  ✓ Valid (>30 days): 2
  ⚠ Expiring soon (7-30 days): 1
```

### Check Domains from File

Create a file `domains.txt`:
```
example.com
google.com
github.com
# Comments are supported
```

Run:
```bash
tls-monitor --file domains.txt
```

### Custom Port

```bash
# Single domain with custom port
tls-monitor example.com:8443

# Or use the --port flag for all domains
tls-monitor --port 8443 example.com google.com
```

### Configure Timeout

```bash
# Set 5-second timeout (default is 10 seconds)
tls-monitor --timeout 5 example.com
```

### Suppress Summary

```bash
# Don't show summary for multiple domains
tls-monitor --no-summary example.com google.com github.com
```

## Command-Line Options

```
usage: tls-monitor [-h] [-f FILE] [-p PORT] [-t SECONDS] [--no-summary] [--version] [domains ...]

Check SSL/TLS certificate expiration dates

positional arguments:
  domains               Domain name(s) to check (supports port override: example.com:8443)

options:
  -h, --help            show this help message and exit
  -f FILE, --file FILE  Read domains from file (one per line)
  -p PORT, --port PORT  Default port number (default: 443)
  -t SECONDS, --timeout SECONDS
                        Connection timeout in seconds (default: 10)
  --no-summary          Suppress summary output for multiple domains
  --version             show program's version number and exit
```

## Exit Codes

The tool uses exit codes to signal status for scripting and automation:

- **0**: All certificates valid (> 30 days remaining)
- **1**: One or more certificates expiring soon (≤ 30 days) or expired
- **2**: Connection errors occurred (DNS failure, timeout, SSL errors)

Example script usage:
```bash
#!/bin/bash
tls-monitor example.com
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo "All certificates valid"
elif [ $EXIT_CODE -eq 1 ]; then
    echo "Certificate expiring soon - action required!"
    # Send alert, create ticket, etc.
elif [ $EXIT_CODE -eq 2 ]; then
    echo "Connection errors - check network/DNS"
fi
```

## Output Color Coding

The tool uses color-coded output to quickly identify certificate status:

- 🟢 **Green (✓ VALID)**: Certificate valid, > 30 days remaining
- 🟡 **Yellow (⚠ EXPIRING SOON)**: Certificate expires in 7-30 days
- 🔴 **Red (⚠ CRITICAL)**: Certificate expires in < 7 days
- 🔴 **Red (✗ EXPIRED)**: Certificate has already expired
- ⚪ **Gray (✗ ERROR)**: Connection or scan error

## Development

### Running Tests

```bash
# Run all tests with coverage
poetry run pytest

# Run specific test file
poetry run pytest tests/test_scanner.py

# Run with verbose output
poetry run pytest -v

# Run without coverage report
poetry run pytest --no-cov
```

### Project Structure

```
tls-monitor/
├── src/
│   └── tls_monitor/
│       ├── __init__.py      # Package initialization
│       ├── __main__.py      # Entry point for python -m
│       ├── scanner.py       # Certificate fetching logic
│       ├── formatter.py     # Output formatting
│       └── cli.py           # Command-line interface
├── tests/
│   ├── test_scanner.py      # Scanner unit tests
│   ├── test_formatter.py    # Formatter unit tests
│   └── test_cli.py          # CLI integration tests
├── examples/
│   └── domains.txt          # Example domain list
├── pyproject.toml           # Poetry configuration
├── pytest.ini               # Test configuration
└── README.md                # This file
```

## Troubleshooting

### "Connection timed out"
- Increase timeout: `tls-monitor --timeout 30 example.com`
- Check network connectivity
- Verify domain is accessible

### "DNS resolution failed"
- Verify domain name is correct
- Check DNS configuration
- Try with IP address if applicable

### "Connection refused"
- Verify the port is correct (default: 443)
- Check if the service is running
- Verify firewall rules

### "SSL handshake failed"
- Domain may not support TLS/SSL on this port
- TLS version mismatch (tool uses Python's default SSL context)
- Certificate chain issues (tool accepts self-signed certs)

## Roadmap

This POC demonstrates core certificate expiration checking. Future development is planned in phases:

### Phase 1: Enhanced Monitoring (Post-POC)
- Multi-domain configuration file support
- JSON/CSV export formats
- Configurable alert thresholds
- Email/webhook alert integrations

### Phase 2: Security Analysis
- Cipher suite analysis
- TLS version validation
- Certificate chain verification
- Weak key detection

### Phase 3: Quantum-Safe Readiness
- Post-quantum cryptography algorithm detection
- Quantum-safe readiness scoring
- NIST PQC compliance checking
- Migration planning tools

### Phase 4: Enterprise Features
- REST API server
- Web dashboard
- Historical trend analysis
- Compliance reporting (SOC 2, PCI-DSS)
- Multi-tenant support

## Technical Notes

### Certificate Validation
The tool intentionally sets `CERT_NONE` for SSL verification to allow checking:
- Self-signed certificates
- Expired certificates
- Certificates with invalid chains

This is appropriate for a monitoring tool where the goal is to **report** certificate status, not to **validate** trust.

### Quantum-Safe Readiness (Future)
Phase 3 will implement quantum-safe cryptography assessment based on NIST Post-Quantum Cryptography (PQC) standards:
- Detection of quantum-vulnerable algorithms (RSA, ECC with insufficient key sizes)
- Identification of quantum-safe algorithms (CRYSTALS-Kyber, CRYSTALS-Dilithium, SPHINCS+)
- Scoring framework aligned with NIST PQC migration timeline (2030-2035)

The POC architecture supports future extension to quantum-safe analysis without requiring major refactoring.

## Contributing

This is a proof-of-concept for internal use. For feature requests or bug reports, contact the DevOps team.

## License

Internal use only - proprietary.
