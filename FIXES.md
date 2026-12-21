# FIXES (spoilers!)

Try to fix everything yourself first. The full fixed files are in `solutions/`.

| # | Vulnerability | Where | Caught by | Fix |
|---|---|---|---|---|
| 1 | Hardcoded secrets (`SECRET_KEY`, `INTERNAL_API_TOKEN`) | app.py, top | Gitleaks + custom Semgrep rule | Read from environment variables / Azure Key Vault. **Rotate** them, because they stay in git history. |
| 2 | IDOR: any logged-in user reads any note | `/notes/<id>` | ❌ No tool (logic bug) | `WHERE id = ? AND owner_id = ?` → 404 if not yours |
| 3 | SQL injection | `/search` | Semgrep | `conn.execute("... LIKE ?", (f"%{q}%",))` |
| 4 | OS command injection | `/ping` | Semgrep | Validate with `ipaddress.ip_address()`, `subprocess.run(["ping","-c","1",host])` with no shell |
| 5 | Server-side template injection | `/hello` | Semgrep | `render_template_string("<h1>Hello {{ name }}!</h1>", name=name)` |
| 6 | Flask `debug=True` (Werkzeug debugger = RCE) | `app.run` | Semgrep | `debug=os.environ.get("FLASK_DEBUG") == "1"` |
| 7 | Vulnerable dependencies (`requests 2.19.1`, `urllib3 1.23`) | requirements.txt | Trivy (SCA) | Remove them (unused) and upgrade Flask/Werkzeug |
| 8 | Container runs as root | Dockerfile | Trivy (misconfig) | `useradd` + `USER appuser` |
| 9 | Missing security headers | all responses | OWASP ZAP | `@app.after_request` adding nosniff, CSP, X-Frame-Options, Referrer-Policy, Cache-Control |

## Why rotate a secret even after removing it?
Git history keeps the old commit forever, and bots scan public GitHub in seconds. Removing the line doesn't un-leak it. The correct order is: **rotate → check logs for abuse → remove from code → (optionally) rewrite history → add prevention (gitleaks pre-commit + CI, GitHub push protection).**

## Why didn't any tool catch the IDOR?
Because it's an **authorisation logic** flaw. The code is "correct" SQL; only a human who knows that notes belong to owners can see it's wrong. Threat modeling (STRIDE → Information disclosure) and code review catch this class of bug. Great interview point.
