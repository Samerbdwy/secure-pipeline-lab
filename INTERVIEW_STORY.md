# Your DevSecOps project — the interview story

## The 30-second version (say this)

> "I built a small Flask notes API with six planted vulnerabilities, then wrote a GitHub Actions
> pipeline with six security stages around it. I pushed it, the pipeline went red, I read each
> failure, fixed the bugs, and got it green. The point was to learn how layered scanning works —
> each tool catches a different class of bug, and none catches everything."

## What each tool caught (the 5-line version)

1. **gitleaks (secrets)** — found two hardcoded secrets (`SECRET_KEY`, API token). Fix: load from env / Key Vault.
2. **Semgrep (SAST)** — found SQL injection, command injection, SSTI, `debug=True`, and the hardcoded key.
   I wrote **my own rules**, so I could tune them and cut false positives.
3. **Trivy / pip-audit (SCA)** — flagged 25+ CVEs in old `requests`, `urllib3`, `werkzeug`. Fix: remove unused deps, upgrade.
4. **Trivy (container)** — the image ran as **root**. Fix: a non-root `USER` and a pinned base image.
5. **OWASP ZAP (DAST)** — attacked the running app: missing security headers, info leakage.

Plus the **SBOM** (CycloneDX) so I have an ingredient list for the next Log4Shell.

## The killer point (use it)

> "The one bug none of the scanners found was the **IDOR** — any user could read any note.
> That's a logic flaw, so SAST can't see it. I only caught it with two accounts and manual testing.
> That taught me where automation stops and a human has to threat-model."

This single point separates you from someone who just ran tools. It's exactly Muhammad's world.

## If they push deeper, you can say:
- **"Why gitleaks first?"** — a leaked secret is instant, pre-auth compromise, and cheap to catch.
- **"How do you avoid annoying developers?"** — gate only on *new* critical findings, baseline old ones, tune noisy rules, put results in the pull request with a fix.
- **"What's an SBOM for?"** — when the next critical dependency CVE drops, I grep my SBOMs and know my exposure in minutes.
