# Threat Model: NotesVault (STRIDE)

## 1. What are we working on?
NotesVault is a JSON API where users log in and read or search their private notes.

### Data flow diagram (draw it properly in OWASP Threat Dragon: https://owasp.org/www-project-threat-dragon/)
```
 [User browser] --HTTPS--> | TRUST BOUNDARY: internet | --> [Flask API] --> [(SQLite notes.db)]
                                                              |
                                                              +--> [OS: ping command]
 [GitHub Actions CI] --builds--> [Container image] --> (deploy target)
```
**Assets:** user credentials, session cookies, private notes, the SECRET_KEY, the CI pipeline.
**Trust boundaries:** internet → API; API → OS shell; CI → artifacts.

## 2. What can go wrong? (STRIDE)
| STRIDE | Threat | Affected | Mitigation | Status |
|---|---|---|---|---|
| **S**poofing | Forged session cookie because SECRET_KEY is hardcoded and public | Login/session | Secret from env / Key Vault, rotate, strong random key | Fixed |
| **S**poofing | Credential stuffing / brute force on /login | /login | Rate limit per account + IP, MFA, lockout with care | TODO |
| **T**ampering | SQL injection modifies or reads data | /search | Parameterised queries, least-privilege DB user | Fixed |
| **T**ampering | Malicious dependency or compromised GitHub Action in the build | CI/CD | SCA, SBOM, pin actions to SHAs, minimal token permissions | Partly |
| **R**epudiation | No audit log of who read which note | /notes | Log user, note id, timestamp (no sensitive content) | TODO |
| **I**nformation disclosure | IDOR: user reads another user's notes | /notes/<id> | Ownership check in every query | Fixed |
| **I**nformation disclosure | Debug mode leaks stack traces and the interactive console | whole app | debug off, generic errors | Fixed |
| **D**enial of service | Expensive /search or /ping abuse | /search, /ping | Rate limiting, timeouts, input length limits | TODO |
| **E**levation of privilege | Command injection gives a shell on the server | /ping | Validate input, no shell, non-root container | Fixed |
| **E**levation of privilege | SSTI leads to remote code execution | /hello | Data as template variables only | Fixed |
| (your turn) | | | | |
| (your turn) | | | | |

## 3. What are we going to do about it?
Fixes are tracked in FIXES.md; prevention is automated in `.github/workflows/devsecops.yml`.

## 4. Did we do a good job?
- Pipeline green after the fixes (link the run here).
- Remaining TODOs are accepted risks for a lab; in production they'd be backlog items with owners.
