# Requirements Analysis Questions

## Context
The [[intent-statement]] establishes a **POC scope** for a Python CLI tool that checks SSL certificate expiration dates across domains. This questionnaire fills gaps in functional requirements, non-functional requirements, and technical constraints.

---

## 1. Domain Input Format

**Question**: How should users specify which domain(s) to check?

A. Single domain as command-line argument (e.g., `tls-monitor check example.com`)  
B. Multiple domains as space-separated arguments (e.g., `tls-monitor check domain1.com domain2.com`)  
C. Read domains from a simple text file (one per line)  
D. Support both CLI arguments AND file input  
E. Interactive prompt asking for domain(s)  
X. Other (please specify)

[Answer]:

---

## 2. Port Configuration

**Question**: Should the tool support non-standard ports, or only default HTTPS (443)?

A. Always use port 443 (HTTPS default)  
B. Allow optional port override (e.g., `example.com:8443`)  
C. Support port configuration per domain in a file  
D. Auto-detect common alternate ports (443, 8443, 9443)  
X. Other (please specify)

[Answer]:

---

## 3. Output Detail Level

**Question**: What level of detail should the CLI output provide for each certificate?

A. Minimal: Domain name, days until expiration, valid/expiring/expired status  
B. Standard: Above + issuer, expiration date, key type/size  
C. Detailed: Above + subject alternative names (SANs), serial number  
D. Configurable verbosity flag (e.g., `-v` for verbose)  
X. Other (please specify)

[Answer]:

---

## 4. Expiration Warning Thresholds

**Question**: What thresholds should determine "expiring soon" vs "valid" status?

A. Fixed thresholds: < 7 days = critical, 7-30 days = warning, > 30 days = valid  
B. Configurable thresholds via CLI flags (e.g., `--warn-days 30 --critical-days 7`)  
C. Single configurable threshold (e.g., `--warn-days 14`)  
D. No thresholds — just show days remaining and let user decide  
X. Other (please specify)

[Answer]:

---

## 5. Error Handling Behavior

**Question**: How should the tool handle connection failures or invalid certificates?

A. Display error message and continue checking remaining domains  
B. Display error message and exit immediately (fail-fast)  
C. Skip failed domains silently, only report successful checks  
D. Retry failed connections once before reporting error  
X. Other (please specify)

[Answer]:

---

## 6. Certificate Validation Strictness

**Question**: Should the tool validate certificate chains and trust, or just extract expiration data?

A. Accept any certificate (self-signed, expired, untrusted) — just report expiration  
B. Validate against system trust store — warn but continue on untrusted certs  
C. Fail on untrusted certificates (strict validation)  
D. Configurable validation mode via CLI flag  
X. Other (please specify)

[Answer]:

---

## 7. Exit Code Behavior

**Question**: How should the tool signal status via exit codes (for scripting/automation)?

A. Exit 0 = all certs valid; Exit 1 = any cert expiring/expired/error  
B. Exit 0 = success (tool ran); Exit 1 = tool error (not cert status)  
C. Detailed exit codes: 0 = all valid, 1 = warnings, 2 = critical, 3 = errors  
D. No special exit codes — always exit 0 if tool completes  
X. Other (please specify)

[Answer]:

---

## 8. Performance Expectations

**Question**: What is the acceptable response time for checking a single domain?

A. < 1 second per domain  
B. < 3 seconds per domain  
C. < 5 seconds per domain  
D. No hard requirement — whatever Python's SSL module delivers  
X. Other (please specify)

[Answer]:

---

## 9. Python Version and Dependencies

**Question**: What Python version and dependency constraints apply?

A. Python 3.8+ with only standard library (no external dependencies)  
B. Python 3.10+ with standard library  
C. Any Python 3.x with minimal external dependencies (e.g., `cryptography` for parsing)  
D. Latest Python (3.12+) with any necessary dependencies  
X. Other (please specify)

[Answer]:

---

## 10. Timeout Configuration

**Question**: Should the tool enforce connection timeouts to prevent hanging on unresponsive domains?

A. Fixed 5-second timeout per domain  
B. Fixed 10-second timeout per domain  
C. Configurable timeout via CLI flag (e.g., `--timeout 10`)  
D. No explicit timeout — rely on system defaults  
X. Other (please specify)

[Answer]:

---

## 11. Output Format for Multi-Domain Checks

**Question**: When checking multiple domains, how should results be presented?

A. One line per domain (compact table format)  
B. Detailed block per domain (separated by blank lines)  
C. Summary table at the end showing all results  
D. Sorted output (e.g., most urgent expirations first)  
X. Other (please specify)

[Answer]:

---

## 12. Installation and Distribution

**Question**: How should the tool be packaged and installed?

A. Single Python script (no installation needed)  
B. Python package with setup.py (install via `pip install .`)  
C. Poetry/pyproject.toml package  
D. Executable with `pip install -e .` for development  
X. Other (please specify)

[Answer]:

---

## 13. Logging and Debugging

**Question**: Should the tool provide diagnostic logging for troubleshooting?

A. No logging — output only  
B. Optional debug mode via flag (e.g., `--debug` shows connection details)  
C. Log to file for every run  
D. Structured logging to stdout/stderr  
X. Other (please specify)

[Answer]:

---

## 14. Hostname Validation

**Question**: Should the tool validate hostname format before attempting connection?

A. No pre-validation — attempt connection and report errors  
B. Basic validation (must contain dot, no spaces, valid characters)  
C. Strict DNS-compliant validation  
D. Accept IP addresses in addition to hostnames  
X. Other (please specify)

[Answer]:

---

## 15. Certificate Chain Retrieval

**Question**: Should the tool retrieve and display the full certificate chain, or only the leaf certificate?

A. Only leaf certificate (the domain's certificate)  
B. Full chain (leaf + intermediates + root)  
C. Leaf + immediate issuer only  
D. Configurable via CLI flag  
X. Other (please specify)

[Answer]:

---

