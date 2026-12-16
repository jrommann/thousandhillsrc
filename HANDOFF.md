# Thousand Hills Retreat Center — Project Handoff

This document is the starting point for anyone picking up this project.

## Repository

- **GitHub:** https://github.com/jrommann/thousandhillsrc.git
- Main branch: `main`
- Clone with: `git clone https://github.com/jrommann/thousandhillsrc.git`

## Hosting

The website is hosted on **Namecheap**.

### FTP accounts for deployment

FTP credentials are managed in Namecheap under **cPanel → FTP Accounts**. The deploy scripts read credentials from env files in the `website/` folder:

| Environment | Env file | Live site |
|---|---|---|
| Dev  | `website/.dev.env` | https://dev.thousandhillsrc.org |
| Prod | `website/.env`     | https://thousandhillsrc.org |

FTP host: `ftp.thousandhillsrc.org`, port 21.

**Never commit the `.env` or `.dev.env` files.** They are gitignored (`*.env`).

## How deploys work

1. Build the site:
   ```powershell
   cd website
   .\build.ps1
   ```
2. Deploy to Dev (or Prod):
   ```powershell
   cd website
   .\deploy.ps1 1    # Dev
   .\deploy.ps1 2    # Prod — only with clear intent
   ```
3. Verify the deploy:
   ```powershell
   python -m pytest tests/test_dev_site.py -v   # after a Dev deploy
   ```

`deploy.ps1` uploads everything in `website/output/` over FTP using curl, with retries and automatic directory creation.

## Where to find things

| Path | Purpose |
|---|---|
| `README.md` | Build/deploy usage guide (repo root) |
| `AGENTS.md` | Guidance for AI coding agents; content rules, warnings |
| `website/input/` | Page content — Markdown files, one per page |
| `website/layout/` | Templates, CSS, images |
| `website/output/` | Generated site — deploy this folder, never edit by hand |
| `tests/` | Pytest suite; post-deploy checks hit the live sites |

## Key rules (from AGENTS.md)

- Content changes go in `website/input/`, then rebuild — never edit `output/`.
- Keep text files UTF-8 without BOM.
- Do not deploy to Prod unless clearly asked; verify on Dev first.
- Keep secrets out of git and logs.

## Open tasks

- Deploy to production
- Build a blog app
