# secure-pipeline-lab: NotesVault DevSecOps Pipeline

A small Flask notes API with **deliberately planted vulnerabilities**, and a **GitHub Actions DevSecOps pipeline** that catches them:

| Stage | Tool | What it catches here |
|---|---|---|
| Secrets scanning | Gitleaks | Hardcoded API token in `app.py` |
| SAST | Semgrep (registry rules + my own custom rules in `.semgrep/rules.yml`) | SQL injection, command injection, SSTI, Flask debug mode, hardcoded `SECRET_KEY` |
| SCA + IaC | Trivy (filesystem) | Vulnerable `requests` / `urllib3` versions, Dockerfile running as root |
| SBOM | Trivy (CycloneDX) | Full inventory of components (artifact) |
| Container scan | Trivy (image) | Critical CVEs in the built image |
| DAST | OWASP ZAP baseline | Missing security headers and other runtime issues (HTML report artifact) |

> ⚠️ For learning only. Run locally or in CI. Never deploy the vulnerable version to the internet.

---

## Step-by-step (Windows)

### 0. One-time setup
1. Install **Git for Windows**: https://git-scm.com/download/win
2. Install **Python 3.12**: https://www.python.org/downloads/ (tick "Add python.exe to PATH")
3. (Optional, for running containers locally) **Docker Desktop**: https://www.docker.com/products/docker-desktop/
4. A GitHub account.

### 1. Create the repo and push (pipeline goes RED, which is the point)
1. On GitHub: **New repository** → name it `secure-pipeline-lab` → Public → **don't** add a README → Create.
2. Open **PowerShell** inside this `devsecops-project` folder, then run:
```powershell
git init
git add .
git commit -m "NotesVault: vulnerable baseline + DevSecOps pipeline"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/secure-pipeline-lab.git
git push -u origin main
```
> If GitHub **blocks the push** because it detected a secret: that's GitHub push protection doing its job. The token is fake, so follow the link GitHub shows to allow it for this lab. Mention this in your interview, because it's a real control.

3. Open the **Actions** tab. Most jobs will fail. 📸 **Screenshot every red job** and read its log. This is your "before".

### 2. Run the app locally (optional, to exploit the bugs yourself)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app\app.py
```
Then try (in a second PowerShell, or with Burp Suite):
- SSTI: open http://localhost:5000/hello?name={{7*7}} and you'll see **49**
- IDOR: log in as bob, then read Alice's private note:
```powershell
$s = New-Object Microsoft.PowerShell.Commands.WebRequestSession
Invoke-RestMethod -Uri http://localhost:5000/login -Method Post -ContentType "application/json" -Body '{"username":"bob","password":"bob-pass-456"}' -WebSession $s
Invoke-RestMethod -Uri http://localhost:5000/notes/2 -WebSession $s
```
- SQLi: `http://localhost:5000/search?q=' UNION SELECT id, username||':'||password_hash FROM users--`

(`/ping` uses the Linux `ping -c` flag, so test it in Docker or in CI rather than on Windows.)

### 3. Fix everything (try yourself first!)
Use **FIXES.md** only when stuck. The full fixed files are in `solutions/`.
1. SQL injection → parameterised query
2. Command injection → validate + no shell
3. IDOR → ownership check in the query
4. SSTI → pass data as template variables
5. Hardcoded secrets → environment variables (and **rotate** them in real life)
6. Debug mode → off
7. Dependencies → remove unused `requests`/`urllib3`, upgrade Flask/Werkzeug
8. Dockerfile → non-root user

```powershell
git add .
git commit -m "Fix: SQLi, command injection, IDOR, SSTI, secrets, debug, deps, non-root container"
git push
```

### 4. Pipeline GREEN ✅
- Screenshot the green run. This is your "after".
- Download the **sbom-cyclonedx** artifact and open the JSON. Find Flask in it.
- Download the **zap-report** artifact, open `zap-report.html`, and fix at least 1 missing header (the solution adds an `after_request` security-headers hook).

### 5. Threat model
Finish `THREAT_MODEL.md` (STRIDE). Add 2 threats of your own.

### 6. Write the Results section below + pin the repo on your GitHub profile

---

## Results (fill this in)
- **Before:** X jobs failed. Gitleaks found ___, Semgrep found ___ issues, Trivy found ___ HIGH/CRITICAL.
- **After:** all jobs green.
- **What the tools did NOT catch:** the **IDOR**. No scanner knows which notes belong to which user. I found it through manual code review and the threat model (STRIDE: Information disclosure). That's why AppSec needs automation AND humans.
- **What I'd add next:** pin every GitHub Action to a full commit SHA and every Docker image by digest (supply chain), CodeQL, SARIF upload to GitHub code scanning, image signing with cosign, branch protection so red pipelines can't merge, and deploying to Azure with OIDC federation (no stored cloud secrets).

## Interview story (60 seconds)
"I built a small Flask API with planted vulnerabilities and a GitHub Actions pipeline to catch them: gitleaks for secrets, Semgrep for SAST including custom rules I wrote, Trivy for dependencies, Dockerfile and container scanning, a CycloneDX SBOM, and an OWASP ZAP baseline scan as DAST against the running app. The first run went red. I fixed each issue and got it green. The interesting lesson was that no tool caught the IDOR; I found it in manual review and my STRIDE threat model. That's why I think AppSec needs both automation and people who understand the business logic."
