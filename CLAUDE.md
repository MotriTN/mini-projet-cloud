# RUNBOOK for Claude Code: finish the mini-projet on this Windows PC (NEW brief, v2)

The professor changed the brief: NO Oracle, NO Azure, NO Hugging Face, NO VM.
Everything runs locally with Docker Desktop + Docker Compose. Deliverables: PDF report, GitHub repo, screenshots, 5–10 min video.
The code, tests, Dockerfiles, compose, CI, diagrams and report (docs/rapport.md / .pdf / .docx) are DONE and tested.
Do NOT rewrite or redesign them. Only: run, verify, push, fill the report, rebuild the PDF.
Save tokens: short messages, no recaps, don't re-read files you don't need. Keep a checklist with TodoWrite.
Project path: C:\dev\mini-projet-cloud. User profile path has a space ("Mohamed Trigui"): always quote paths.
Never print or commit secrets. Keep LF line endings (.gitattributes).

## Step 0: Tools
Check git, gh, python, docker (Docker Desktop running), pandoc. Install missing ones with winget (Git.Git, GitHub.cli, Python.Python.3.12, JohnMacFarlane.Pandoc).
`pip install pytest flask requests "psycopg[binary]" docx2pdf`. If `gh auth status` fails, ask the user to run `gh auth login`.
If an old Compose stack from v1 is running: `docker compose down`.

## Step 1: Part 2 (Docker Desktop)
Run `docker --version` and `docker run hello-world`. Ask the user for Capture 1 (the Docker Desktop window) and Capture 2 (the terminal with both commands; they run these themselves in CMD).

## Step 2: Part 3 (single container)
`cd catalogue && docker build -t mon-app . && docker run -d --name mon-app -p 8000:8000 mon-app`, then curl http://localhost:8000/health.
Ask for Capture 3 (build output: the user runs `docker build -t mon-app .` in their own CMD) and Capture 4 (http://localhost:8000 in the browser; open it with `start http://localhost:8000`).
Then `docker rm -f mon-app` to free port 8000.

## Step 3: Part 4 + Bonus 1 & 2 (Compose)
- Unit tests: pytest in each service folder (11 should pass).
- `docker compose up -d --build`, then `docker ps` (4 containers, healthy).
- Test: POST http://localhost:8001/orders {"email":"client@example.tn","items":[{"product_id":1,"quantity":2}]} → 201, notified=true;
  GET :8000/products/1 → stock 118; GET :8002/notifications; GET :8000/health → storage=postgresql;
  `docker compose exec db psql -U pme -d catalogue -c "SELECT id,name,stock FROM products;"`
- Persistence demo: `docker compose down` then `docker compose up -d` → the order is still in GET :8001/orders.
- Ask for Captures 5–10: 5 docker ps · 6 Postman POST /orders (201) · 7 /products/1 + /notifications · 8 Docker Desktop Containers tab · 9 psql output + /health · 10 `docker volume ls` and `docker network ls`.
  On Windows, PowerShell/CMD curl quoting is painful: use `curl.exe` with a JSON file (`-d @order.json`) or Invoke-RestMethod.

## Step 4: GitHub + Bonus 3
The repo already exists (github.com/MotriTN/mini-projet-cloud) and the v2 merge is on main. Just commit and push new changes: `git add -A && git commit -m "..." && git push`.
Then `gh run watch` on workflow "CI microservices". If it fails: `gh run view --log-failed`, fix, push. Ask for Capture 11 (the green run).
The old Render work lives in annexe-cloud/ and the report's Annexe A: don't touch it.

## Step 5: Report
- The user saves screenshots as docs/captures/capture1.png … capture11.png (Win+Shift+S → Paint → save).
- In docs/rapport.md, replace each italic line `*Capture N : …*` with `![Capture N : …](captures/captureN.png)` for files that exist.
- Replace placeholders: group names in the front matter (ask the user), `<utilisateur>` → MotriTN.
- Rebuild: `cd docs && pandoc rapport.md -o rapport.docx --toc -M toc-title="Sommaire" --resource-path=.`
  then PDF: `python -c "from docx2pdf import convert; convert('rapport.docx','rapport.pdf')"` (uses MS Word). If Word is missing, tell the user to open rapport.docx and choose File → Save as PDF.
- Commit and push.

## Step 6: Video
The report section "Vidéo de démonstration" has the 5–10 min plan. Help the user rehearse: before recording, run `docker compose down -v`, then follow the plan live. Suggest recording with Win+Alt+R (Xbox Game Bar) or OBS.

## Final checklist
rapport.pdf with captures · GitHub link · Dockerfiles · docker-compose.yml · diagrams (docs/img) · CI green · video.
