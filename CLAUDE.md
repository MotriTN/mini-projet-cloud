# RUNBOOK for Claude Code: finish the mini-projet on this Windows PC

The code, tests, Dockerfiles, compose, CI workflow, diagrams and report are DONE and tested.
Do NOT rewrite or redesign them. Only: install, run, deploy, fix errors, fill the report.
Save tokens: short messages, no recaps, do not re-read files you don't need.
Project folder: C:\dev\mini-projet-cloud (no spaces). User profile has a space ("Mohamed Trigui"): always quote paths.
Deadline: 30 Nov 2026. Keep a checklist with TodoWrite and tick steps as you go.

## Rules
- Never print, log or commit secrets (HF token, Supabase keys, SSH keys). Ask the user to type them into commands that prompt for them (gh secret set reads stdin).
- When a step needs a human (browser login, web console, screenshot), give the user ONE short numbered instruction, then wait.
- Line endings must stay LF (.gitattributes handles it).

## Step 0: Tools check
Check: git, gh, python, docker (Docker Desktop running), ssh, pandoc.
Install missing ones with winget (Git.Git, GitHub.cli, Python.Python.3.12, Docker.DockerDesktop, JohnMacFarlane.Pandoc).
`pip install -U huggingface_hub pytest flask requests`.
Check logins: `gh auth status`, `hf auth whoami`. If not logged in, ask the user to run `gh auth login` / `hf auth login` themselves (token with WRITE access).

## Step 1: Local tests + Docker Desktop (Bonus B)
- Run pytest in each service folder (11 tests should pass).
- `docker compose up -d --build`, wait about 10 s, then test:
  - GET http://localhost:7861/products
  - POST http://localhost:7862/orders  {"email":"client@example.tn","items":[{"product_id":1,"quantity":2}]} → expect 201 and notified=true
  - GET http://localhost:7861/products/1 → stock 118 ; GET http://localhost:7863/notifications → 1 email
- `docker compose ps`. Then tell the user to take Capture 8 (docker compose ps) and a local Postman capture if they want.
- Leave the stack running until the user has their screenshots, then `docker compose down`.

## Step 2: GitHub
`git init -b main`, `git add .`, `git commit -m "Mini-projet cloud: microservices"`,
`gh repo create mini-projet-cloud --public --source=. --push`. Save the repo URL.

## Step 3: Hugging Face deployment (Part 3 + Part 4 + Bonus C)
- Get the HF username: `hf auth whoami`.
- `gh secret set HF_USERNAME --body <username>`; for the token, run `gh secret set HF_TOKEN` and let the user paste it.
- Trigger: `gh workflow run deploy.yml` (or push), then `gh run watch`. If a job fails: `gh run view --log-failed`, fix, push again.
- Wait until the 3 Spaces are built: poll `https://<user>-pme-catalogue.hf.space/health` (and commandes, notifications) every 30 s, up to about 10 min. Space subdomains are lowercase.
- Test POST /orders on the commandes Space and check the stock decrease on catalogue. Save the 3 URLs.
- Ask the user for: Capture 3 (HF build "Running"), Capture 4 (catalogue page in the browser), Capture 5 (Postman POST /orders on HF → 201), Capture 6 (GET /products/1 + /notifications), Capture 9 (green Actions run). Open the pages for them with `start <url>`.

## Step 4: Oracle VM (Part 2)
Creating the instance needs the web console. Give the user these instructions:
1. cloud.oracle.com → Compute → Instances → Create instance.
2. Image: Ubuntu 22.04. Shape: VM.Standard.A1.Flex, 2 OCPU, 12 GB.
3. "Save private key" → save it as C:\dev\keys\oracle.key. Create, then copy the public IP.
   If you see "Out of capacity", try another availability domain, or Azure for Students (B1s, Ubuntu 22.04).
Then fix key permissions (Windows OpenSSH refuses keys that other users can read):
`icacls C:\dev\keys\oracle.key /inheritance:r /grant:r "%USERNAME%:R"`
SSH non-interactively (`ssh -i C:\dev\keys\oracle.key -o StrictHostKeyChecking=accept-new ubuntu@IP "<cmd>"`) and run:
`sudo apt update && sudo DEBIAN_FRONTEND=noninteractive apt upgrade -y && sudo apt install -y docker.io && sudo systemctl enable docker && sudo systemctl start docker && sudo usermod -aG docker ubuntu && sudo docker --version && sudo docker run hello-world && sudo docker ps -a`
Extra (shows the same app on IaaS): `git clone <repo>` on the VM, then `cd mini-projet-cloud/catalogue && sudo docker build -t mon-app . && sudo docker run -d -p 8000:7860 mon-app`.
(Port 8000 is only reachable from inside unless an ingress rule is added. That's optional; `curl localhost:8000/health` on the VM is enough.)
Ask the user for Capture 1 (instance Running in the console) and Capture 2 (an SSH terminal they open themselves showing `docker --version` and `docker ps`).

## Step 5: Supabase (Bonus A, optional, skip if the user says so)
The user creates a FREE project in THEIR OWN Supabase account (not the IEEE org). In the dashboard SQL Editor, they paste supabase/schema.sql and run it.
They give you nothing in chat. Ask them to add 2 secrets on the HF Space pme-catalogue (Settings → Variables and secrets): SUPABASE_URL and SUPABASE_KEY (service_role key).
Then call `/health` on catalogue and expect "storage":"supabase". Ask for Capture 7 (the products table + /health).

## Step 6: Report
- Screenshots: the user saves them as docs/captures/capture1.png … capture9.png (Win+Shift+S, then paste into Paint and save).
- In docs/rapport.md replace each italic line "*Capture N : …*" with `![Capture N : …](captures/captureN.png)` for files that exist.
- Replace placeholders: group names (ask the user), `___.___.___.___` (VM IP), `<utilisateur>` (HF username, lowercase), the GitHub URL.
- Regenerate: `cd docs && pandoc rapport.md -o rapport.docx --toc -M toc-title="Sommaire" --resource-path=.`
- Commit and push the final version.

## Step 7: Final checklist to show the user
GitHub repo URL · 3 HF URLs · VM IP · captures 1–9 present · rapport.docx regenerated · Actions green.
Deliverables to submit: rapport.docx, GitHub link, HF URLs, architecture images (docs/img/).

## Technical notes
- HF Spaces: port 7860 (`app_port` in each service README), containers run as UID 1000, free Spaces sleep (first call about 30 s).
- The commandes Space gets CATALOGUE_URL / NOTIFICATIONS_URL set automatically by scripts/deploy_hf.py.
- Space file storage is ephemeral (resets on restart). This is expected and explained in the report.
