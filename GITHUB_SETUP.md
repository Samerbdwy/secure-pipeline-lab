# Push to GitHub — watch it go red, then green

Do this on your own machine/GitHub so you have a **real, shareable pipeline** to point to.
~10 minutes. You'll end with a green Actions run you can screenshot and link on your CV/LinkedIn.

## 0. One-time
- Have a GitHub account and `git` installed. (Optional: the `gh` CLI makes repo creation one command.)

## 1. Create the repo
**Option A — gh CLI (fastest):**
```bash
cd path/to/devsecops-project
git init -b main
git add .
git commit -m "NotesVault: vulnerable app + DevSecOps pipeline"
gh repo create secure-pipeline-lab --public --source=. --push
```

**Option B — github.com:**
1. Create a new **public** repo named `secure-pipeline-lab` (no README/gitignore — this folder has them).
2. Then:
```bash
cd path/to/devsecops-project
git init -b main
git add .
git commit -m "NotesVault: vulnerable app + DevSecOps pipeline"
git remote add origin https://github.com/<your-username>/secure-pipeline-lab.git
git push -u origin main
```

> If GitHub **push protection** blocks the push over the hardcoded secret, that's expected — the point of the lab.
> Either click "allow" (it's a fake secret in a learning repo) or push the fixed branch first. The README makes the intent clear.

## 2. Watch it go RED
- Open the repo → **Actions** tab → the running "DevSecOps Pipeline".
- Jobs that fail (red X): **Secrets**, **SAST**, **SCA + Dockerfile**, **Container**, (DAST reports findings).
- Click into each red job and read the log — that's your evidence of what each tool caught.
- Screenshot the red run.

## 3. Make it GREEN
Apply the fixes from `solutions/` and push again:
```bash
cp solutions/app_fixed.py app/app.py
cp solutions/requirements.fixed.txt requirements.txt
cp solutions/Dockerfile.fixed Dockerfile
git add -A
git commit -m "Fix all findings: secrets, SQLi, cmd injection, SSTI, debug, IDOR, deps, non-root image"
git push
```
- Go back to **Actions**. The new run should pass. Screenshot the **green** run.
- Download the artifacts from the run: **sbom-cyclonedx** and **zap-report**.

## 4. Add a badge (nice touch)
Put this at the top of `README.md` (replace `<your-username>`):
```markdown
![DevSecOps](https://github.com/<your-username>/secure-pipeline-lab/actions/workflows/devsecops.yml/badge.svg)
```

## 5. For the interview
- Have the repo open in a tab. If screen-sharing comes up, you can show the red → green runs.
- But you don't need to show it — just **tell the story** (see `INTERVIEW_STORY.md`). The repo is proof it's real.

That's it. Red run = you understand the risks. Green run = you can fix them. The IDOR = you know where tools stop.
