# AGENTS.md

This file gives AI coding agents the basic facts about this project. Read it before you make changes.

## Project Overview

This is the static website for **Thousand Hills Retreat Center**, a free, Christ-centered retreat in Clarkson, Kentucky. The site is built from Markdown files and published to an FTP server.

- Repository: https://github.com/jrommann/thousandhillsrc.git
- Main language for scripts: PowerShell (Windows)
- Site generator: `markdown-styles` (npm package), run with the `generate-md` command
- No web framework, no database. This is a static site.

## Project Structure

```
./
├── sources/            # Source images and brochure PDFs (reference material only)
├── website/
│   ├── input/          # One Markdown file per page (content source of truth)
│   ├── layout/         # HTML templates, CSS, images used on the site
│   │   ├── page.html   # Main page template (Handlebars-style placeholders)
│   │   ├── partials/   # nav.html and footer.html fragments
│   │   └── assets/     # css/style.css and all site images
│   ├── output/         # Generated HTML. Do not edit by hand.
│   ├── build.ps1       # Builds the site
│   ├── deploy.ps1      # Uploads output/ to FTP via curl
│   ├── list_ftp_contents.py  # Helper: lists files on the dev FTP server
│   └── package.json    # npm config; dependency is markdown-styles
└── AGENTS.md           # This file
```

## Content Rules

- Each page lives in `website/input/<name>.md`.
- Every Markdown file must start with a YAML front matter block that has these keys: `title`, `slug`, `description`. The `slug` sets the output filename (example: `cabins.md` becomes `cabins.html`).
- Page content is mixed Markdown and raw HTML. Use HTML elements for layout blocks (`div.hero`, `div.cards`, `div.split`) and Markdown for text.
- Image paths in content use relative URLs like `assets/images/...`. These files live in `website/layout/assets/`.
- Nav links are defined in `website/layout/partials/nav.html`. If you add a page, add its link there too.

## Build Commands

Run these from the `website/` folder on Windows PowerShell:

```powershell
cd website
.\build.ps1            # Clean output folder, then build all pages
.\build.ps1 -Install   # Force a fresh npm install
.\build.ps1 -Open      # Open the built index.html in a browser
```

Requirements: Node.js and npm must be on PATH. The build script calls `npm.cmd` directly because the `npm.ps1` shim can fail under restricted execution policies.

The build script also replaces `[LAST_UPDATED]` and `[LAST_TIME]` placeholders in the output with the current date and time, and writes files as UTF-8 without BOM. Keep this behavior intact.

## Deploy Commands

```powershell
cd website
.\deploy.ps1 1         # Deploy to Dev (reads .dev.env)
.\deploy.ps1 2         # Deploy to Prod (reads .env)
```

- Credentials come from `.dev.env` or `.env`. Keys: `FTP_HOST`, `FTP_USER`, `FTP_PASS`, `FTP_PATH`, `FTP_PORT`.
- The Dev site is live at **https://dev.thousandhillsrc.org**. After a Dev deploy, check the site there to confirm pages render correctly.
- The Production site is live at **https://thousandhillsrc.org**.
- These env files are gitignored. Never commit credentials and never print them in logs or output.
- Deployment uploads every file in `output/` with curl. It uses `--ftp-create-dirs` and retries failed uploads 3 times.

## Important Warnings

- **Never edit files in `website/output/`.** They are generated. Changes must go into `input/`, `layout/`, or the scripts, then rebuild.
- **Do not commit `.env` or `.dev.env` files.** The `.gitignore` blocks `*.env`, but check before any commit.
- **Do not run deploy against Prod unless the user clearly asks for it.** Verify changes on Dev first, then check https://thousandhillsrc.org after a Prod deploy to confirm pages render correctly.
- Keep encoding consistent: write text files as UTF-8 without BOM. PowerShell 5.x can add a BOM by default, which breaks some pages. Use `[System.IO.File]::WriteAllText` with `UTF8Encoding` if you script file writes.
- The site has no automated tests. After content or layout changes, run the build and open the output to verify pages render correctly.

## Style Notes

- Tone of the site: warm, welcoming, faith-centered. Match this tone when writing new copy.
- Keep page descriptions short (one sentence) for SEO.
- Accessibility matters: keep `alt` text on images and the skip-to-content link in the header.

## Tests

Tests live in `tests/` and check that the build output is correct. Run them from the repo root:

```powershell
python -m pytest tests/
```

The tests verify:
- All expected pages exist in `website/output/`.
- Each page is a valid HTML document with required elements (title, meta description, skip link, stylesheet).
- Body classes match the slugs from front matter.
- Image references point to files that exist in the output.
- Navigation links are consistent across all pages.
- `[LAST_UPDATED]` and `[LAST_TIME]` placeholders are replaced.
- Source files have valid front matter.

**Known issue (fixed):** `build.ps1` previously wrote a UTF-8 BOM. It now uses `[System.Text.UTF8Encoding]($false)` so output has no BOM. The test `test_no_utf8_bom_in_output` guards against regressions.

### Post-deploy verification (Dev)

After deploying to Dev (`deploy.ps1 1` in `website/`), run:

```powershell
python -m pytest tests/test_dev_site.py -v
```

These tests make real HTTP requests to **https://dev.thousandhillsrc.org** and verify:
- The site is reachable and returns HTTP 200.
- Every expected page serves successfully.
- Pages are full HTML documents with the right content.
- No unresolved `[LAST_UPDATED]` / `[LAST_TIME]` placeholders remain.
- The "Last updated" stamp on Dev matches the local build. A mismatch means Dev is serving an older build; rebuild and redeploy.