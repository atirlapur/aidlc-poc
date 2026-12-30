# TLS & Quantum-Safe Readiness Monitor

Enterprise-grade CLI tool and API for monitoring SSL/TLS certificates and quantum-safe cryptography readiness.

## Overview

Monitor your SSL/TLS certificates for expiration, security issues, and quantum-safe readiness across your entire infrastructure.

## Business Value

**Problems Solved:**
- 🚨 Prevent certificate expiration outages (avg cost: $5M/hour)
- 🔐 Identify weak cryptography before breaches
- 🔮 Prepare for post-quantum cryptography transition (NIST deadline: 2030-2035)
- 📊 Compliance reporting (SOC 2, PCI-DSS, HIPAA)
- 👁️ Single pane of glass for TLS security posture

**ROI:**
- Prevent 1 cert expiration outage = Project pays for itself 100x
- Automated monitoring vs manual checks = 95% time savings
- Early quantum threat detection = Competitive advantage

## Features

### Phase 1: SSL Certificate Monitoring ✅
- [x] Certificate expiration checking
- [x] Multi-domain monitoring
- [x] CLI int- [x] CLI int- [x] CLI int- [x] CLIConfigurable al- [x] CLI int- [x]# Phase 2: Security Analysis 🔄
- [ ] Certificate chain validation
- [ ] Weak cipher suite detection
- [ ] TLS version verification (TLS 1.2 mini- [ ] TLS version verification (TLS 1.2 mini- [ ] TLS version verification (TLS 1.2 mini- [ ] TLS version verification (TLS## Phas- 3: Quantum-Safe Readiness 🚀
- [ ] P- [ ] P- [ ] P- [ ] P- [ ] P- [ ] P- [ ] P- ection
- [ ] Hybrid mode support check (classical + PQC)
- [ ] NIST PQC standard compliance (ML-KEM, ML-DSA, SLH-DSA)
- [ ] Cryptographic agility assessment
- [ ] Quantum threat timeline estimation
- [ ] Migration readiness score

### Phase 4: Enterprise Features �### Ph[ ] REST API server
- [ ] Scheduled monitoring (cron)
- [ ] Webhook/Slack/Email alerts
- [ ] Dashboard (web UI)
- [ ] Multi-tenant support
- [ ] Historical trending
- [ ] Compliance repo- [ ] Compick Start

```bash
# Install
npm install -g tls-quantum-monitor

# Check single domain
tls-monitor check example.cotls-monitor check example.cotls-monitor check example.cotls-monitor check example.cotls-monitor c configuration filtls-monitor check example.cotlomains.json

# Continuous monitoring
tltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltltls-monitor report --format pdf --output security-report.pdf
```

## Certificate Checks

### Basic Information
- 📅 **Expiration Date** - Days until expiry
- 🏢 **Issuer** - Certificate Authority
- 🔑 **Key Size** - RSA 2048/4096, ECDSA - 🔑 **Key Size** - RSA 2048/4096, ECDSA - �(SANs)** - All covered domains
- 🔗 **Certificate Chain** - Complete chain validation

### Security Analysis
- 🔐 **TLS Ver- 🔐 **TLS Ver- 🔐 **TLS Ver- 🔐 **Tded)
- 🛡️ **Cipher Suites** - Strong ciphers only (no RC4, 3DES, MD5)
- ⏰ **Valid Time Range** - Not expired, not future-dated
- 🚫 **Revocation Status** - Not revoked (OCSP stapling preferred)
- 📜 **Certificate Transparency** - CT log presence
- 🎯 **Hostname Matching** - Correct SANs for domain

### Quantum-Safe Readiness
- 🔮 **PQC Algorithm Detection** - ML-KEM-768, ML-DSA-65, SLH-DSA-128
- 🔄 **Hybrid Mode** - Classical + PQC dual support
- 📊 **Migration Score*- 📊 **Migration Score*- 📊 **Migration Score*- 📊 **Migration Score*- 📊 until vulnerable
- 📋 **NIST Compliance** - FIPS 203/204/205 compliance

## Output Formats

### CLI Output (Default)
```
✓ example.com - Valid (expires in 87 days)
  Certificate: Let's Enc  Certificate: Let's Enc  Certificate: Let's Enc  Certificate: Let's Enc  Certificate: Let's Enc  Certificate: Letm - Expires Soon (12 days)
  Certificate: DigiCert
  TLS: 1.2 (Acceptable)
  Key: RSA 2048 (Weak - upgrade to 4096 or ECDSA)
  Quantum-Safe: No (Score: 0/100) ⚠️

✗ old.example.com - EXPIRED (5 days ago)
  Certificate: Comodo
  TLS: 1.1 (INSECURE - upgrade required)
  Key: RSA 1024 (CRITICALLY WEAK)
  Quantum-Safe: No (Score: 0/100) ⚠️
```

### JSON Output
```json
{
  "scan_time": "2024-01-15T10:30:00Z",
  "domains": [
    {
      "domain": "example.com",
      "status": "valid",
      "certificate": {
        "subject": "CN=example.com",
        "issuer": "Let's Encrypt R3",
        "valid_from": "2023-10-15T00:00:00Z",
        "valid_to": "2024-04-15T23:59:59Z",
        "days_remaining": 87,
        "serial": "03:ab:cd...",
        "key_type": "ECDSA",
        "key_size": 256,
        "san": ["example.com", "www.example.com"]
      },
      "tls": {
        "version": "1.3",
        "ciphers": ["TLS_AES_128_GCM_SHA256"],
        "supports_tls13": true,
        "perfect_forward_secrecy": true
      },
      "security": {
        "chain_valid": true        "chain_valid":alse,
        "ct_logged": true,
        "weak_ciphe        "weak_ciphe        "weak_y_score": 0
      },
      "quantum_safe": {
        "pqc_enabled": false,        "pqc_enabled":: false,
        "algorithms": [],
        "readiness_score": 0,
        "time_to_threat_years": 8,
        "recommendation":        "recommendation":    g"
      }
    }
  ],
  "summary": {
    "total": 10,
    "valid": 7,
    "expiring_soon": 2,
    "expired": 1,
    "quantum_ready": 0,
    "critical_issues": 1
  }
}
```

## Configuration File

`domains.json`:
```json
{
  "domains  "domains  "domains  "dme": "example.com",
      "port": 443,
      "alerts": {
        "expiry_warning_days": 30,
        "expiry_critical_days": 7
      }
    },
    {
      "hostname": "api.example.com",
      "port": 8443,
      "custom_ca": "/path/to/ca.pem"
    }
  ],
  "notifications": {
    "email": ["security@example.com"],
    "slack_webhook": "https://hooks.slack.com/...",
    "pagerduty_key":     "pagerduty_key":     "pagerduty_key"led": true,
    "nist_compliance_check": true,
    "migration_deadline": "2030-12-31"
  }
}
```

## Quantum-Safe Cryptography Context

### ### ### ### ### ### ### ### ### ### ### ### ##will break current RSA/ECDSA encryption
**Timeline:** Practical quantum attacks estimated 2030-2035
**Risk:** "Harvest now, decrypt later" - attackers collecting encrypted data today

**NIST Post-Quantum Standards (2024):**
- **FIPS 203** - ML-KEM (Module-Lattice-Based Key Encapsulation)
- **FIPS 204** - ML-DSA (Module-Lattice-Based Digital Signatures)
- **FIPS 205** - SLH-DSA (Stateless Hash-Based Signatures)

**Migration Strategy:**
1. **Phase 1 (2024-2026):** Inventory & assess cryptographic assets
2. **Phase 2 (2027-2029):** Deploy hybrid classical+PQC solutions
3. **Phase 3 (2030+):** Transition to PQC-only where possible

### What This Tool Checks

- ✅ Detects PQC algorithms in use
- ✅ Validates NIST compliance
- ✅ Checks hybrid mode support
- ✅ Assesses migration readiness
- ✅ Estimates time to vulnerability
- ✅ Provides- ✅ Provides- ✅ Provides- ✅lert Thresholds

| Days Remaining | Status | Alert Level |
|----------------|--------|----|----------------|--------|----|----------------|--------|----|----------------|--| 7-14 | 🚨 Urgent | Critical |
| < 7 | 💥 Imminent | Emergency |
| 0 (expired) | ❌ Expired | Outage |

## Compliance Mapping

| Standard | Requirement | Check |
|----------|-------------|-------|
| **SOC 2** | Monitor certificate expiry | ✅ Expiration tracking |
| **PCI-DSS** | Strong cryptography | ✅ Cipher suite analysis |
| **HIPAA** | Encryption in transit | ✅ TLS version check |
| **NIST 800-53** | Cryptographic protection | ✅ Algorithm validation |
||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||||l |

## Tech Stack

**Core:**
- Node.js 18+ (ES modules)
- Commander.js (CLI framework)
- Native `tls` module (certificate inspection)

**Libraries:**
- `node-forge` - Certificate parsing & validation
- `chalk` - Terminal colors
- `table` - ASCII table formatting
- `axios` - HTTP/HTTPS requests
- `cron` - Scheduled monitoring

**Testing:**
- Jest (unit tests)
- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Supertest (- Suact (dashboard UI)
- Prometheus (metrics export)
- Prometheus (metrics export)
pertestitop/
├── bin/
│   └── cli.js                 # CLI entry point
├── src/
│   ├── core/
│   │   ├── scanner.js         # TLS connection & cert fetching
│   │   ├── analyzer.js        #│   │   ├── analyzer.js        #│   │  .js       # Security validation
│   │   └── quantum.js         # Quantum-│   │   └── quantum.js         # Qua��   ├── console.js         # CLI output
│   │   ├── json│            # JSON export
│   │   ├── csv.js             # CSV export
│   │  │   │  │   │  │   │  │reports
│   ├── alerts/
│   │   ├── email.js           # Email notifications
│   │   ├── slack.js           # Slack webhooks
│   │   └── webhook.js         # Generic webhooks
│   ├── api/                   # REST API (Phase 4)
│   └── daemon.js              # Background monitoring
├── tests/
├── config/
│   └── example.json           # Example config
├── docs/
│   ├── QUANTUM-READINESS.md   # PQC guide
│   ��── API.md       │   ��── API.md       │   ��─�ckage.json
└── README.md
```

## Development

```bash
# Install dependencies
npm install

# Run locally
npm link
tls-monitor check example.com

# Run tests
npm test

# Lint
npm run lint

# Build (if TypeScript)
npm run build
```

## Roadmap

### v1.0 - SSL Monitoring Core
- ✅ Certificate expiration checking
- ✅ Multi-domain support
- ✅ Basic se- ✅ Basic se- ✅ Basic se- ✅ Basic se- ✅ SV export

### v1.1 - Enhanced Security
- 🔄 TLS version enforcement
- 🔄 Cipher suite analysis
- 🔄 Certificate chain validation
- 🔄 Revocation checking

### v2.0 - Quantum-Safe Readiness
- 🚀 PQC algorithm detection
- 🚀 NIST compliance checking
- 🚀 Readiness scoring
- 🚀 Migration recommendations

### v2### v2### v2### v2### v2### v2### v2### 
- 📊 Web dashboard
- 📊 Historical - 📊 HistoricaAdvanced alerting

### v3.0 - Full Platform
- 🏢 Multi-tenant
- 🏢 SSO integration
- 🏢 Compliance reports
- 🏢 Integration marketplace

## Use Cases

### DevOps Teams
- Monitor staging/production certificates
- Prevent expiration outages
- Automate cert rotation verification

### Security Teams
- Security posture assessment
- Vulnerability identification
- Quantum threat preparation

### Compliance Officers
- SOC 2 / PCI-DSS evidence
- Audit trail generation
- Risk reporting

### CTOs / CISOs
- Exec- Exe dashboards
- Quantum readiness status
- Strategic planning insights

## Contributing

See [CONSee [CONSee [CCONTRIBUTING.md)

## License

MIT

## References

- [NIST Post-Quantum Cryptography](https://csrc.nist.gov/proj- [NIST Poquantum-cryptograp- [NIST Post-Quantum Cryptrtificat- [NISTps://tools.ietf.org/html- [NIST Post-Qua 8446 - TLS 1.3](https://tools.ietf.org/html/rfc8446)
- [OWASP Transport Layer Protection](https://cheatsheetseries.owasp.- [OWASP Trants/Transport_Layer_Protection_Cheat_Sheet.html)
