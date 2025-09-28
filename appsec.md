## Application Security Interview Notes

### 1) What is the difference between encryption and hashing?

- **Encryption**: Reversible transformation that protects confidentiality using cryptographic keys. Example: encrypt a file so only someone with the key can decrypt it back to the original.
  - **Symmetric encryption (Advanced Encryption Standard in Galois/Counter Mode, AES-GCM)**: The same key encrypts and decrypts; it is fast and suitable for data at rest and data in transit.
  - **Asymmetric encryption (Rivest–Shamir–Adleman, RSA; Elliptic Curve Cryptography, ECC)**: A public key encrypts or verifies signatures and a private key decrypts or creates signatures; useful for key exchange and digital signatures.
  - **Authenticated encryption (Authenticated Encryption with Associated Data, AEAD)**: Modes like GCM, CCM, or ChaCha20-Poly1305 provide confidentiality plus integrity and authenticity in one operation.

- **Hashing**: One-way function that maps input to a fixed-length digest; it cannot be reversed. Example: compute a checksum to detect tampering.
  - **Use cases**: Integrity checks for files, message authentication when combined with a secret key (Hash-based Message Authentication Code, HMAC), and content addressing.
  - **Security properties**: Preimage resistance (hard to find a message that matches a given digest), second-preimage resistance (hard to find a different message with the same digest), and collision resistance (hard to find any two messages with the same digest).
  - **Passwords**: Use an adaptive password hashing algorithm or Key Derivation Function (KDF) such as Argon2id, scrypt, bcrypt, or PBKDF2 with a unique per-user salt; do not store raw Secure Hash Algorithm 256-bit (SHA-256) of passwords.

Examples:

```python
# Encryption (AES-GCM) — reversible
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

key = AESGCM.generate_key(bit_length=256)
aesgcm = AESGCM(key)
nonce = os.urandom(12)

plaintext = b"sensitive data"
aad = b"context"
ciphertext = aesgcm.encrypt(nonce, plaintext, aad)
decrypted = aesgcm.decrypt(nonce, ciphertext, aad)
assert decrypted == plaintext
```

```python
# Hashing — one-way (use for integrity, not for reversible storage)
import hashlib

digest = hashlib.sha256(b"message").hexdigest()
print(digest)
```

```python
# Password hashing (bcrypt example)
import bcrypt

password = b"CorrectHorseBatteryStaple!"
salt = bcrypt.gensalt(rounds=12)
pw_hash = bcrypt.hashpw(password, salt)

assert bcrypt.checkpw(password, pw_hash)
```

### 2) How would you implement security measures in a legacy system?

My approach balances risk reduction with minimal disruption and clear rollback paths:

- **Assess and prioritize**: Build an asset inventory, map data flows, and perform a threat model for critical paths; prioritize fixes by exploitability (how easy) and impact (how bad).
- **Wrap before you refactor**: Add compensating controls at the perimeter (for example, a Web Application Firewall or hardened reverse proxy) to reduce risk while you plan deeper code changes.
- **Transport security (Transport Layer Security, TLS, with HTTP Strict Transport Security, HSTS)**: Enforce TLS 1.2 or 1.3 for all traffic; enable HSTS to force HTTPS; restrict weak ciphers. If the app cannot do TLS, terminate it at a reverse proxy.
- **Authentication and authorization (Single Sign-On, SSO; OpenID Connect, OIDC; Security Assertion Markup Language, SAML; Multi-Factor Authentication, MFA)**: Put legacy apps behind SSO at the proxy, require MFA, enforce least privilege, and prefer short-lived tokens to reduce the blast radius.
- **Secrets management**: Remove hard-coded credentials from code and configuration; store them in a secrets manager (for example, HashiCorp Vault or AWS Secrets Manager); rotate them regularly and audit access.
- **Input validation and output encoding**: Validate and normalize inputs; use context-aware output encoding; use parameterized queries to prevent SQL injection (SQLi); if rich HTML is required, sanitize with a vetted library (for example, DOMPurify) before rendering.
- **Logging and monitoring**: Centralize structured logs with audit trails; add anomaly detection and alerts; apply rate limiting and IP reputation filtering at the edge to slow down attacks.
- **Dependency hygiene (Software Bill of Materials, SBOM)**: Generate an SBOM, run dependency scanning, pin versions, and backport security patches; isolate or sandbox risky components to contain compromise.
- **Network controls**: Segment networks so high-value systems are isolated; use firewalls and private networking; implement egress controls; restrict or gate administrative interfaces.
- **Data protection**: Encrypt sensitive data at rest (disk-level and, where feasible, application-level encryption); implement key rotation and envelope encryption (encrypt data keys with a master key).
- **Migration patterns (Strangler Fig, sidecar proxy, feature flags, blue/green)**: Gradually replace legacy components using the Strangler Fig pattern; insert sidecar proxies for control and observability; use feature flags to roll out safely; use blue/green deployments for fast rollback.
- **Secure SDLC uplift (Secure Development Life Cycle; Static and Dynamic testing; Continuous Integration, CI)**: Add Static Application Security Testing (SAST), Dynamic Application Security Testing (DAST), and dependency scanning to CI; add pre-commit secret scanning; implement policy-based gates that fail safely but allow documented exceptions.

Example (reverse proxy hardening in front of a legacy app):

```nginx
server {
  listen 443 ssl http2;
  server_name legacy.example.com;

  ssl_protocols TLSv1.2 TLSv1.3;
  add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
  add_header X-Content-Type-Options nosniff;
  add_header X-Frame-Options DENY;
  add_header Referrer-Policy no-referrer;
  add_header Content-Security-Policy "default-src 'self'" always;

  location / {
    proxy_pass http://legacy_app;
    proxy_set_header X-Forwarded-Proto https;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
  }
}
```

### 3) What are your preferred penetration testing tools and why?

- **Reconnaissance and discovery**: `amass` and `subfinder` enumerate domains and subdomains at scale; `httpx` probes which hosts are alive and identifies technologies for follow-up testing.
- **Port scanning**: `nmap` (with Nmap Scripting Engine, NSE) scans Transmission Control Protocol (TCP) and User Datagram Protocol (UDP) ports with service/version detection; `masscan` provides very fast internet-scale scanning when speed matters.
- **Web application testing**: Burp Suite Professional offers powerful manual testing features (Repeater for crafting requests, Intruder for parameter fuzzing) and an extender ecosystem; OWASP Zed Attack Proxy (ZAP) is a strong open-source alternative for intercepting, scanning, and fuzzing.
- **Content discovery (directory and parameter fuzzing)**: `ffuf` and `dirsearch` brute-force paths and parameters to uncover hidden endpoints, using configurable wordlists and matchers.
- **Template-driven vulnerability checks**: `nuclei` runs community-authored templates to quickly identify known misconfigurations and vulnerabilities across many targets.
- **Injection and protocol-specific testing**: `sqlmap` automates detection and exploitation of SQL injection; `jwt_tool` inspects JSON Web Tokens (JWT) for weak signing or algorithm confusions; `XSStrike` focuses on finding Cross-Site Scripting (XSS) vectors.
- **Credential attack tooling**: `hashcat` and `john` (John the Ripper) crack password hashes using GPU acceleration and rule-based mutations; `hydra` performs online password guessing across many protocols (only within authorized scope).
- **Microsoft Active Directory (AD) and Windows assessments**: `impacket` provides protocol libraries for testing and lateral movement; BloodHound/SharpHound map AD relationships to identify privilege escalation paths.
- **Cloud posture assessment**: ScoutSuite and Prowler review configuration in Amazon Web Services (AWS), Microsoft Azure, and Google Cloud Platform (GCP) against best practices.
- **Wordlists**: SecLists offers curated wordlists for fuzzing content, parameters, and credentials, improving coverage and efficiency.

Example commands:

```bash
# Fast TCP top-ports with service detection
nmap -sC -sV --top-ports 1000 -oN scan.txt target.example.com

# Directory fuzzing
ffuf -u https://app.example.com/FUZZ -w /path/to/SecLists/Discovery/Web-Content/common.txt -mc 200,204,301,302,307,401,403

# Probe HTTP services and pull tech fingerprints
httpx -l hosts.txt -title -tech-detect -status-code -o httpx_out.txt
```

### 4) Can you explain what a Cross-Site Scripting (XSS) attack is?

**Cross-Site Scripting (XSS)** allows an attacker to run arbitrary JavaScript in a victim’s browser under a trusted site’s origin. Impacts include stealing session cookies, capturing credentials, initiating Cross-Site Request Forgery (CSRF) actions, defacing pages, and delivering malware.

Types:
- **Reflected XSS**: The payload comes from the user’s request (for example, a query parameter) and is reflected by the server into the response without proper encoding.
- **Stored XSS**: The payload is saved on the server (for example, a comment) and delivered to many users who view that content.
- **DOM-based XSS (Document Object Model)**: Client-side JavaScript modifies the DOM using untrusted data (for example, `innerHTML`) without proper sanitization or encoding.

Vulnerable vs safe examples:

```javascript
// Vulnerable: using innerHTML with untrusted input
const params = new URLSearchParams(location.search);
const name = params.get('name');
document.getElementById('greet').innerHTML = `Hello, ${name}!`;

// Safe: textContent avoids HTML interpretation
document.getElementById('greet').textContent = `Hello, ${name}!`;
```

```javascript
// Sanitizing rich HTML when truly needed (DOMPurify)
import DOMPurify from 'dompurify';
const dirty = userSuppliedHtml;
const clean = DOMPurify.sanitize(dirty, { ALLOWED_TAGS: ['b','i','a'] });
container.innerHTML = clean;
```

```javascript
// Express.js: set secure headers with helmet (CSP, etc.)
import express from 'express';
import helmet from 'helmet';

const app = express();
app.use(helmet({
  contentSecurityPolicy: {
    useDefaults: true,
    directives: {
      "default-src": ["'self'"],
      "script-src": ["'self'", "'strict-dynamic'"],
      "object-src": ["'none'"],
    },
  },
}));
```

Core mitigations:
- **Context-aware output encoding**: Encode output based on where it is placed (HTML body, HTML attribute, JavaScript, Cascading Style Sheets, CSS, or URL) because each context has different rules.
- **Content Security Policy (CSP)**: Use CSP with nonces or hashes to restrict which scripts can run, reducing the impact of XSS; avoid wildcard sources like `*`.
- **Cookie protections (HttpOnly, Secure, SameSite)**: Mark session cookies `HttpOnly` (inaccessible to JavaScript), `Secure` (sent only over HTTPS), and `SameSite` (limits cross-site transmission) to reduce theft and misuse.
- **Avoid dangerous browser APIs**: Do not use `innerHTML` or `document.write` with untrusted input; use templating engines with automatic escaping or safe properties like `textContent`.
- **Validate and normalize inputs**: Enforce length, type, and format; when rich HTML is truly needed, sanitize with a well-maintained library before rendering.

### 5) How do you stay updated with the latest security threats and technologies?

- **Advisories and vulnerability feeds**: National Vulnerability Database (NVD), Common Vulnerabilities and Exposures (CVE) lists, Cybersecurity and Infrastructure Security Agency Known Exploited Vulnerabilities (CISA KEV), vendor bulletins (for example, Cisco, Microsoft, Apple, OpenSSL), and GitHub Security Advisories help prioritize patching.
- **Professional communities**: Open Worldwide Application Security Project (OWASP) projects and local chapters, security-focused Slack and Discord groups, and bug bounty platforms (HackerOne, Intigriti) including public write-ups (Hacktivity) provide practical, current insights.
- **Research blogs**: Trail of Bits, Google Project Zero, NCC Group, PortSwigger Research, Bishop Fox, and reputable industry publications share deep technical analyses and real-world exploitation techniques.
- **Automation and tooling**: Dependabot and Renovate for automatic dependency updates, Open Source Vulnerabilities (OSV.dev) database, Trivy for container and Infrastructure as Code scanning, and GitHub code scanning to surface issues early with alerts on packages we use.
- **Conferences and training**: Black Hat and DEF CON for cutting-edge talks, OWASP AppSec and BSides for community knowledge, SANS courses for structured training, and regular lab time plus Capture The Flag (CTF) exercises to keep hands-on skills sharp.
- **Standards and drafts**: Internet Engineering Task Force (IETF) drafts and Request for Comments (RFCs) for Transport Layer Security (TLS), OAuth 2.0, and OpenID Connect (OIDC), and National Institute of Standards and Technology (NIST) Special Publication (SP) 800 series for vetted guidance.

Practically, I maintain curated RSS feeds, scheduled time each week to review high-signal sources, and I continuously prototype defenses in a lab to understand operational trade-offs before rolling changes into production.

### 6) What do you find most challenging about working in application security?

- **Balancing security and delivery speed**: Product timelines can conflict with security depth. Example: placing a Web Application Firewall (WAF) with virtual patches buys time while a proper code fix is prioritized for the next sprint.
- **Legacy systems with limited context**: Missing tests and documentation increase risk. Example: introduce a hardened reverse proxy first (Transport Layer Security, TLS; HTTP Strict Transport Security, HSTS; Content Security Policy, CSP), then gradually refactor internals.
- **Developer enablement at scale**: Thousands of services need consistent controls. Example: publish a “paved road” library for authentication, authorization, logging, and secure Hypertext Transfer Protocol (HTTP) clients so teams adopt secure defaults by design.
- **Software supply chain risk**: Third-party and transitive dependencies can introduce Common Vulnerabilities and Exposures (CVEs). Example: generate a Software Bill of Materials (SBOM), enable automated updates (Dependabot/Renovate), and gate builds on critical advisories.
- **Cloud Identity and Access Management (IAM) sprawl**: Over-permissive roles create lateral movement paths. Example: adopt least privilege reviews with Access Analyzer, apply resource-scoped policies, and time-bound elevated access.
- **Tool signal vs noise**: Static and dynamic scanners can produce false positives. Example: tune rules, add baselines, and require proof-of-exploit for high-severity findings to focus attention.
- **Runtime visibility gaps**: Lack of context in logs slows incident response. Example: enforce structured logging with correlation/trace identifiers and preserve security-relevant fields (actor, action, target, result).

### 7) Describe a significant security flaw you identified and resolved in an application.

- **Issue (Insecure Direct Object Reference, IDOR)**: A document download endpoint returned any document by numeric identifier without checking ownership.
- **Impact**: An authenticated user could access another customer’s invoice by guessing identifiers.
- **Fix**: Enforce authorization by scoping queries to the authenticated user identifier, add server-side checks, and negative tests. Also improved logging and added a temporary WAF rule.

Vulnerable vs fixed (Node.js with Express):

```javascript
// Vulnerable: missing authorization check (Insecure Direct Object Reference, IDOR)
app.get('/invoices/:id', async (req, res) => {
  const invoiceId = Number(req.params.id); // parses user-supplied ID
  const invoice = await db.invoices.findById(invoiceId); // may return another user's invoice
  if (!invoice) return res.status(404).send('Not found'); // -> 404 when ID doesn't exist
  return res.json(invoice); // -> 200 and returns invoice, even if not owned by requester
});

// Fixed: scope by authenticated user identifier and deny mismatches
app.get('/invoices/:id', async (req, res) => {
  const userId = req.auth.sub; // authenticated subject identifier from token/session
  const invoiceId = Number(req.params.id);
  const invoice = await db.invoices.findOne({ id: invoiceId, owner_id: userId });
  if (!invoice) return res.status(403).send('Forbidden'); // -> 403 when not owned by requester
  return res.json(invoice); // -> 200 and returns only the requester's invoice
});
```

Testing the fix (behavioral expectations):

```bash
# Requests own invoice -> expect 200 with JSON body
curl -H "Authorization: Bearer <token_of_user_A>" https://api.example.com/invoices/101
# -> HTTP/1.1 200 OK

# Requests someone else's invoice -> expect 403 Forbidden
curl -H "Authorization: Bearer <token_of_user_A>" https://api.example.com/invoices/202
# -> HTTP/1.1 403 Forbidden
```

### 8) What is SQL Injection and how can it be prevented?

- **Definition**: Structured Query Language Injection (SQLi) occurs when untrusted input is concatenated into a query, allowing attackers to alter the query’s structure.
- **Consequences**: Data exfiltration, tampering, authentication bypass, and remote code execution depending on the database.
- **Primary prevention**: Use parameterized queries (prepared statements) or an Object-Relational Mapping (ORM) that parameterizes under the hood.
- **Additional controls**: Use least-privilege database roles, input validation (allowlists), query timeouts, and monitoring for anomalous patterns.

Vulnerable vs safe (Python with SQLite for demonstration):

```python
import sqlite3

conn = sqlite3.connect(':memory:')
cur = conn.cursor()
cur.execute('CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
cur.executemany('INSERT INTO users(username, password) VALUES(?, ?)', [
    ('alice', 'hash1'), ('bob', 'hash2'), ('charlie', 'hash3')
])
conn.commit()

malicious = "' OR 1=1 --"  # attacker-controlled input intended to bypass filters

# Vulnerable: string concatenation enables SQL injection
query_vuln = f"SELECT id, username FROM users WHERE username = '{malicious}'" 
print(query_vuln)  # -> SELECT id, username FROM users WHERE username = '' OR 1=1 --'
rows_vuln = cur.execute(query_vuln).fetchall()
print(rows_vuln)  # -> returns ALL users due to 'OR 1=1' condition

# Safe: parameterized query treats input as data, not code
query_safe = "SELECT id, username FROM users WHERE username = ?"
print(query_safe)  # -> SELECT id, username FROM users WHERE username = ?
rows_safe = cur.execute(query_safe, (malicious,)).fetchall()
print(rows_safe)  # -> [] (no username literally matching "' OR 1=1 --")
```

### 9) Can you explain the principle of least privilege and its importance in application security?

- **Definition**: The Principle of Least Privilege (PoLP) states that an identity (user, service, or process) should have only the minimum permissions necessary to perform its tasks.
- **Why it matters**: Reduces the blast radius of compromised credentials or code, supports regulatory compliance, and limits accidental misuse.
- **How to apply**: Scope access to resources narrowly, use role-based access control (RBAC), prefer short-lived credentials, and continuously review permissions.

Examples:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject"],
      "Resource": ["arn:aws:s3:::company-reports/*"]
    }
  ]
}
// -> Amazon Web Services Identity and Access Management (AWS IAM) policy allowing only read on a specific Simple Storage Service (S3) bucket path
```

```sql
-- PostgreSQL: create a read-only role for reporting
CREATE ROLE report_user LOGIN PASSWORD 'strong-secret';
GRANT CONNECT ON DATABASE appdb TO report_user; -- -> can connect
GRANT USAGE ON SCHEMA public TO report_user;   -- -> can use schema
GRANT SELECT ON ALL TABLES IN SCHEMA public TO report_user; -- -> read-only
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO report_user; -- -> future tables too
```

### 10) What are the key differences between static and dynamic application security testing?

- **Static Application Security Testing (SAST)**: Analyzes source code or compiled artifacts without executing the program. Finds issues like unsafe functions, hardcoded secrets, or injection risks before runtime.
- **Dynamic Application Security Testing (DAST)**: Tests a running application from the outside. Finds issues like Cross-Site Scripting (XSS), authentication flows, and misconfigurations observable at runtime.

Key differences:

- **Execution model**: SAST inspects code statically; DAST interacts with the deployed app over Hypertext Transfer Protocol (HTTP) and other protocols.
- **Coverage**: SAST can see all code paths (including rarely executed ones); DAST sees only what is exercised during testing.
- **Signal**: SAST may raise more false positives without full context; DAST may miss issues not reachable via the test paths (false negatives).
- **Speed and cost**: SAST is fast and fits early in Continuous Integration (CI); DAST requires a deployed environment and more time.
- **Output**: SAST points to file and line numbers; DAST produces proof like requests/responses showing exploitability.

Mini examples:

```python
# SAST example: weak hash usage that static tools flag
import hashlib
print('computing...')  # -> computing...
digest = hashlib.md5(b'sample').hexdigest()  # insecure: Message-Digest Algorithm 5 (MD5) is cryptographically broken
print(digest)  # -> 5e8ff9bf55ba3508199d22e984129be6
# A SAST tool (e.g., Semgrep/Bandit) would report: "Use of weak cryptographic hash MD5"
```

```bash
# DAST example: using OWASP Zed Attack Proxy (ZAP) to spider and active-scan a target
zap-baseline.py -t https://test.example.com -r report.html
# -> Generates report.html summarizing issues found against the running site
```

### 11) How would you implement security in a DevOps environment?

- **DevSecOps (Development, Security, and Operations)**: Integrate security into every stage of Continuous Integration and Continuous Delivery/Deployment (CI/CD) so checks are automatic and repeatable.
- **Pre-commit and repository hygiene**: Secret scanning with tools like `gitleaks` or `trufflehog` to prevent committing keys.
- **Static analysis (Static Application Security Testing, SAST)**: Run tools like Semgrep or Bandit on each pull request to catch insecure patterns early.
- **Dependency and supply chain security (Software Composition Analysis, SCA)**: Use `osv-scanner`, `pip-audit`, `npm audit`, or `yarn audit` to find known vulnerabilities; fail builds on critical issues.
- **Container and image scanning**: Scan Docker images with Trivy or Grype before pushing to registries; use minimal base images and multi-stage builds.
- **Infrastructure as Code (IaC) checks**: Validate Terraform/CloudFormation with `tfsec`, `checkov`, and policy-as-code using Open Policy Agent (OPA) and Conftest.
- **Secrets management**: Store secrets in a manager (HashiCorp Vault, cloud Key Management Service, KMS), use short-lived tokens, and avoid plaintext in environment variables.
- **Runtime hardening and monitoring**: Enforce Linux security modules (AppArmor/SELinux), seccomp profiles, non-root containers; monitor with Falco and centralized logging (OpenTelemetry).
- **Software Bill of Materials (SBOM)**: Generate SBOMs with Syft to inventory components and track exposure.
- **Release safety**: Use feature flags, canary and blue/green deployments to limit blast radius; include rollback procedures.

Example: GitHub Actions CI workflow snippet—fails on high severity findings.

```yaml
name: security-ci
on: [pull_request]
jobs:
  sast-and-sca:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install tools
        run: pip install semgrep pip-audit
      - name: Run Semgrep (SAST)
        run: semgrep --error --config p/owasp-top-ten .
        # -> Fails the job if Semgrep finds blocking rules
      - name: Run pip-audit (SCA)
        run: pip-audit --strict
        # -> Exits non-zero if known vulnerabilities are found

  container-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build image
        run: docker build -t app:ci .
        # -> Outputs image digest on success
      - name: Scan with Trivy
        uses: aquasecurity/trivy-action@0.20.0
        with:
          image-ref: app:ci
          severity: CRITICAL,HIGH
          exit-code: '1'
        # -> Fails if CRITICAL/HIGH issues are found
```

- **OPA/Conftest policy example (deny public S3 buckets)**:

```rego
package terraform.s3

deny[msg] {
  input.resource.aws_s3_bucket[bucket]
  bucket.acl == "public-read"
  msg := sprintf("S3 bucket %s must not be public-read", [bucket.name])
}
# -> Running `conftest test` will report a denial if any bucket is public
```

### 12) Explain the term ‘threat modeling’ and its importance in application security.

- **Definition**: Threat modeling is a structured approach to identify, assess, and mitigate potential security threats for a system before they are exploited.
- **Why it matters**: It helps teams discover design flaws early, prioritize defenses where they matter most, and communicate risks clearly.
- **Typical steps**:
  - Define scope and assets (what you protect and why).
  - Decompose architecture (diagrams and data flows between components).
  - Identify threats using a framework like STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege).
  - Rate risks (for example, Common Vulnerability Scoring System, CVSS) and prioritize mitigations.
  - Validate mitigations with tests and update as the design changes.

Mini example using STRIDE for a login service:
- **Spoofing**: An attacker pretends to be a user. Mitigation: Multi-Factor Authentication (MFA) and short-lived tokens.
- **Tampering**: Modify requests or tokens. Mitigation: Transport Layer Security (TLS) and signature validation.
- **Repudiation**: Deny performing an action. Mitigation: Signed, immutable audit logs with user and request identifiers.
- **Information disclosure**: Leak user data. Mitigation: Encrypt sensitive fields and minimize Personally Identifiable Information (PII).
- **Denial of service**: Overwhelm the service. Mitigation: Rate limiting and auto-scaling with back-pressure.
- **Elevation of privilege**: Gain admin access. Mitigation: Role-Based Access Control (RBAC) and least privilege.

### 13) What measures would you take to secure an API?

- **Strong authentication**: Prefer OpenID Connect (OIDC) on top of OAuth 2.0 for user login; use short-lived JSON Web Tokens (JWTs) with audience (`aud`), issuer (`iss`), issued-at (`iat`), and expiration (`exp`) claims.
- **Granular authorization**: Enforce Role-Based Access Control (RBAC) or Attribute-Based Access Control (ABAC); verify scopes and ownership on each request.
- **Transport security**: Enforce TLS 1.2/1.3; consider mutual TLS (mTLS) for service-to-service authentication.
- **Input validation**: Validate requests with a schema (for example, JSON Schema or Joi) and reject extra/unknown fields.
- **Rate limiting and quotas**: Limit requests per client to prevent abuse; use idempotency keys for safe retries.
- **Replay protection**: Require timestamps and nonces for sensitive endpoints; store recent nonces to detect replays.
- **CORS and content types**: Configure Cross-Origin Resource Sharing (CORS) safely; set `Content-Type: application/json` and `X-Content-Type-Options: nosniff`.
- **Error handling**: Return consistent error codes without leaking internals; prefer 400/401/403/429 for client errors.
- **Logging and tracing**: Add correlation identifiers (for example, `X-Request-ID`) and structured logs for incident response.
- **Data minimization**: Return only necessary fields; mask or omit sensitive data; paginate results by default.

Express.js example API with validation, security headers, rate limiting, and JWT verification:

```javascript
import express from 'express';
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';
import cors from 'cors';
import jwt from 'jsonwebtoken';
import Joi from 'joi';

const app = express();
app.use(express.json());
app.use(helmet()); // -> sets security headers (Content Security Policy, X-Frame-Options, etc.)
app.use(cors({ origin: 'https://app.example.com' })); // -> allows only this origin

const limiter = rateLimit({ windowMs: 60_000, max: 60 });
app.use(limiter); // -> limits to 60 requests per minute per IP; 429 on exceed

// Simple JWT verification middleware
function authenticate(req, res, next) {
  const header = req.headers.authorization || ''; // -> e.g., 'Bearer <token>'
  const token = header.startsWith('Bearer ') ? header.slice(7) : null;
  if (!token) return res.status(401).json({ error: 'Missing token' }); // -> 401 if absent
  try {
    const payload = jwt.verify(token, process.env.JWT_PUBLIC_KEY, { algorithms: ['RS256'], audience: 'api', issuer: 'auth.example.com' });
    req.user = payload; // -> contains sub (subject), scope, etc.
    return next(); // -> proceeds when valid
  } catch (e) {
    return res.status(401).json({ error: 'Invalid token' }); // -> 401 if signature/claims invalid
  }
}

// Schema validation with Joi
const createWidgetSchema = Joi.object({
  name: Joi.string().min(3).max(50).required(),
  price: Joi.number().min(0).precision(2).required(),
}).options({ allowUnknown: false });

app.post('/widgets', authenticate, async (req, res) => {
  const { error, value } = createWidgetSchema.validate(req.body);
  if (error) return res.status(400).json({ error: error.message }); // -> 400 on schema violations
  const widget = await db.widgets.create({ owner_id: req.user.sub, ...value });
  return res.status(201).json(widget); // -> 201 Created with JSON body
});

app.listen(3000, () => console.log('API listening on 3000')); // -> prints server start message
```

### 14) Describe the importance of security in the Software Development Life Cycle (SDLC).

- **Requirements phase**: Capture security requirements and misuse/abuse cases (for example, privacy constraints and regulatory requirements like General Data Protection Regulation, GDPR).
- **Design phase**: Perform threat modeling and choose secure architectures (for example, zero trust network segmentation, token-based authentication).
- **Implementation phase**: Follow secure coding standards, code reviews, and use linters and SAST to catch common errors.
- **Build and test phase**: Add dependency scanning, secret scanning, Dynamic Application Security Testing (DAST), and, where available, Interactive Application Security Testing (IAST) to test running code with instrumentation.
- **Deployment phase**: Harden configurations, rotate secrets, and verify Infrastructure as Code (IaC) security checks.
- **Operate and monitor phase**: Centralize logs, monitor metrics, set alerts, and patch regularly; conduct incident response drills.
- **Continuous improvement**: Use post-incident reviews and metrics (mean time to detect and respond) to improve controls.

Example: Add a security stage to a CI pipeline to fail builds with critical issues.

```bash
semgrep --error --config p/owasp-top-ten .
# -> Exits non-zero if rules find blocking issues
osv-scanner -r .
# -> Prints any known vulnerabilities by dependency; exits non-zero on critical
```

### 15) What is a Web Application Firewall (WAF) and how does it work?

- **Definition**: A Web Application Firewall (WAF) is a Layer 7 (application layer) security control that inspects HTTP/S traffic to and from a web application and blocks or allows requests based on rules.
- **How it works**: Uses rule sets (for example, OWASP Core Rule Set, CRS), signature matching, positive security models (allow known-good), and sometimes anomaly scoring or machine learning to detect attacks like SQL injection, Cross-Site Scripting (XSS), and file inclusion.
- **Deployment modes**: Can run as a reverse proxy, a module (for example, ModSecurity), a sidecar, or a cloud-managed service; operates in detection-only or blocking mode.
- **Strengths**: Provides rapid “virtual patches” before code fixes; adds visibility and rate limiting.
- **Limitations**: Can generate false positives and cannot fix vulnerable business logic; tuning and maintenance are required.

Example: ModSecurity with OWASP Core Rule Set (CRS) blocking a simple SQL injection attempt.

```apache
SecRuleEngine On
Include /etc/modsecurity/crs/crs-setup.conf
Include /etc/modsecurity/rules/*.conf
# -> Enables ModSecurity and loads CRS rules

# Custom rule: block common tautology pattern in query parameters
SecRule ARGS "(?i)(or\s+1=1)" "id:1000001,phase:2,deny,status:403,msg:'SQLi pattern blocked'"
# -> Returns 403 Forbidden when 'or 1=1' is detected in any parameter
```

Testing the WAF rule:

```bash
curl 'https://app.example.com/search?q=a%27%20or%201%3D1' -i
# -> HTTP/1.1 403 Forbidden

curl 'https://app.example.com/search?q=normal' -i
# -> HTTP/1.1 200 OK
```

