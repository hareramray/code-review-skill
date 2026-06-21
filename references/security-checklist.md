# Security Checklist

Load this when auditing a change for vulnerabilities. Map findings to the
relevant category and cite the exact line.

## Input handling & injection

- **SQL injection:** queries built by concatenation/f-strings. Require
  parameterized queries / prepared statements.
- **Command injection:** user input reaching `os.system`, `subprocess(..., shell=True)`,
  backticks. Require argument lists and no shell.
- **Path traversal:** user-controlled paths joined without normalization/allowlist
  (`../../etc/passwd`).
- **SSRF:** server fetches a user-supplied URL without host allowlisting.
- **Deserialization:** `pickle`, `yaml.load`, `marshal` on untrusted bytes.
- **XSS / template injection:** unescaped user data rendered into HTML or templates.

## AuthN / AuthZ

- Every privileged action checks *both* authentication and authorization.
- Object-level access control: can user A act on user B's resource by changing an ID?
- No security decisions made on the client side only.
- Session/token handling: expiry, rotation, invalidation on logout.

## Secrets & crypto

- No hardcoded passwords, API keys, tokens, or private keys.
- Secrets read from env/secret manager, never logged.
- Passwords hashed with a slow KDF (bcrypt/argon2/scrypt), never MD5/SHA1.
- TLS not disabled (`verify=False`, `rejectUnauthorized: false`).
- Randomness for tokens uses a CSPRNG (`secrets`, `crypto.randomBytes`), not `random`.

## Data exposure & errors

- Error responses / logs don't leak stack traces, secrets, or PII to clients.
- Sensitive fields excluded from serialization and analytics.
- Rate limiting / lockout on auth endpoints to slow brute force.

## Dependencies & config

- New dependencies are reputable and pinned; no obviously abandoned packages.
- Debug mode, default credentials, and permissive CORS are not shipped to prod.
