# Scan results — red → green

Real output from running the pipeline's scanners against NotesVault.
(SAST + SCA + secrets were run locally; container scan and DAST run in CI on GitHub, which has Docker.)

## RED — the vulnerable app (`app/app.py`, `requirements.txt`)

| Stage | Tool | Caught |
| --- | --- | --- |
| **Secrets** | gitleaks / grep | 2 hardcoded secrets: `SECRET_KEY` and `INTERNAL_API_TOKEN` |
| **SAST** | Semgrep (my custom rules) | **5 findings** — see below |
| **SCA** | pip-audit / Trivy | 25+ CVEs across `requests 2.19.1`, `urllib3 1.23`, `werkzeug 3.0.6`, `flask 3.0.3` |
| **Container** | Trivy image (CI) | image runs as **root**, no pinned base digest |
| **DAST** | OWASP ZAP (CI) | missing security headers, server banner, reflected input |

### The 5 SAST findings (Semgrep, custom rules)

| Line | Rule | Vulnerability | CWE |
| --- | --- | --- | --- |
| 21 | `hardcoded-flask-secret-key` | Hardcoded `SECRET_KEY` | CWE-798 |
| 95 | `sql-built-with-fstring` | SQL injection in `/search` (f-string query) | CWE-89 |
| 103 | `subprocess-with-shell-true` | Command injection in `/ping` (`shell=True`) | CWE-78 |
| 110 | `template-built-from-string-concat` | SSTI / RCE in `/hello` | CWE-1336 |
| 115 | `flask-debug-enabled` | `debug=True` (Werkzeug debugger RCE) | CWE-489 |

### The 6th bug SAST did NOT catch

The **IDOR** in `/notes/<id>` (any logged-in user can read any note — no ownership check).
This is a *logic* flaw, so a code scanner can't see it. You find it with **two accounts + manual testing**,
or **DAST/threat modeling**. **This is the best point to make in the interview** — it shows you understand
what automated tools can and can't do.

## GREEN — after the fixes (`solutions/`)

| Stage | Result |
| --- | --- |
| **Secrets** | 0 — loaded from env vars (`os.environ`), never in code |
| **SAST** | **0 findings** — parameterised queries, no shell, template variables, debug off, secret from env |
| **SCA** | **clean** — removed unused `requests`/`urllib3`; upgraded to `flask 3.1.3`, `werkzeug 3.1.9` |
| **IDOR** | fixed — `/notes/<id>` now checks `note.owner_id == current_user()` |
| **Container** | non-root `USER appuser`, pinned base image |

**Lesson baked in:** the "fixed" deps had to be bumped *again* when this was re-run, because new CVEs
(PYSEC-2026-*) appeared after the first pin. That's why SCA runs on **every build**, not once.

## Artifacts produced
- `artifacts/sbom.original.cdx.json` — CycloneDX SBOM of the vulnerable app (4 components)
- `artifacts/sbom.fixed.cdx.json` — CycloneDX SBOM after the fix (2 components)
- In CI: `zap-report.html`, `sbom.cdx.json`, container scan report (download from the Actions run)
