# Thousand Hills Retreat Center Website

Static site generated from the Thousand Hills brochure PDF using [markdown-styles](https://github.com/mixu/markdown-styles). Each brochure section is its own Markdown page.

This README lives in the repo root. Site sources and build/deploy scripts live in the `website/` folder, and tests live in `tests/`. See [AGENTS.md](AGENTS.md) for AI agent guidance.

## Requirements

- [Node.js](https://nodejs.org) (includes npm). Tested with Node 24.
- Windows PowerShell 5.1 or PowerShell 7 for `build.ps1`.

## Building

### Windows (PowerShell)

From the `website` folder:

```powershell
.\build.ps1
```

On the first run this installs the npm packages, then clears `output\` and regenerates every page.

| Option     | Description                                              |
|------------|----------------------------------------------------------|
| `-Open`    | Open `output\index.html` in the default browser after building |
| `-Install` | Force a fresh `npm install`, even if `node_modules\` exists |
| `-NoClean` | Keep the existing `output\` folder instead of deleting it first |

Options can be combined:

```powershell
.\build.ps1 -Install -Open
```

Run `Get-Help .\build.ps1 -Detailed` for the built-in help.

If PowerShell blocks the script because of the execution policy, run it with:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

The script exits with code `0` on success and `1` on failure, so it can be used in CI or other scripts.

### Any OS (npm)

```sh
npm install
npm run build
```

`npm run build` does not clear `output/` first; delete it manually if you have removed pages or images.

## Project structure

| Path | Contents |
|------|----------|
| `input/` | One Markdown file per page |
| `layout/assets/images/` | Photos used on the site (copied to `output/assets/images/` on build) |
| `layout/page.html` | Page template (Handlebars) |
| `layout/partials/nav.html` | Site navigation |
| `layout/partials/footer.html` | Shared footer |
| `layout/assets/css/style.css` | Site styles |
| `output/` | Generated HTML. This is the folder to deploy |
| `build.ps1` | Windows build script |
| `deploy.ps1` | Windows FTP deploy script (Dev and Prod) |
| `.dev.env` / `.env` | FTP credentials — gitignored, never commit |

## Pages

| File | Page | Brochure section |
|------|------|------------------|
| `index.md` | Home | Cover |
| `about.md` | About | Life Moves Fast |
| `grounds.md` | The Grounds | A Place Designed For Renewal |
| `cabins.md` | Cabins | Your Personal Sanctuary |
| `events.md` | Events | Growing Together in Faith |
| `stories.md` | Stories | Restoring Hearts. Strengthening Faith. |
| `donate.md` | Give | Help Others Find Rest |
| `visit.md` | Visit | Come Away and Rest |
| `faq.md` | Frequently Asked Questions | — |

## Adding or editing a page

1. Create or edit `input/<name>.md`. Start the file with front matter:

   ```
   title: Page Title
   slug: name
   description: Short description for search engines.
   ---
   # Page Heading
   ```

   `slug` sets the `page-<slug>` class on `<body>`, which highlights the current item in the navigation.

2. Add a link in `layout/partials/nav.html`:

   ```html
   <li class="n-name"><a href="name.html">Name</a></li>
   ```

3. Add the matching highlight selector (`.page-name .n-name a`) to the active-link rule in `layout/assets/css/style.css`.

4. Rebuild with `.\build.ps1`.

Raw HTML is allowed inside the Markdown files. The pages use `split`, `gallery`, `cards`, and `testimonial` blocks for layout; see the existing pages for examples.

## Deploying with deploy.ps1

`deploy.ps1` uploads everything in `output/` to an FTP server using curl.

### 1. Set up credentials

Create `.dev.env` (Dev) or `.env` (Prod) in the `website` folder and fill in the FTP details:

```powershell
cd website
@'
FTP_HOST=ftp.thousandhillsrc.org
FTP_USER=your-user@example.com
FTP_PASS=your-password
FTP_PATH=/
FTP_PORT=21
'@ | Set-Content .dev.env
```

Both files are gitignored (`*.env`) — never commit credentials.

Required keys:

| Key | Example |
|-----|---------|
| `FTP_HOST` | `ftp.thousandhillsrc.org` |
| `FTP_USER` | `dev.deploy@dev.thousandhillsrc.org` |
| `FTP_PASS` | your FTP password |
| `FTP_PATH` | remote base path, e.g. `/` (optional) |
| `FTP_PORT` | `21` (optional; defaults to 21) |

### 2. Build first

The script uploads whatever is in `output/`, so build before deploying:

```powershell
cd website
.\build.ps1
```

### 3. Deploy

Pass the environment number, or pick from the menu when prompted:

```powershell
.\deploy.ps1 1    # Dev  (reads .dev.env)
.\deploy.ps1 2    # Prod (reads .env)
```

Each file is uploaded with retries (3 attempts), remote folders are created as needed, and the script exits with code `1` if any upload failed.

### 4. Verify on Dev

After a Dev deploy, confirm the live site serves your build (from the repo root):

```powershell
cd ..   # repo root
python -m pytest tests/test_dev_site.py -v
```

Or run all tests from the repo root:

```powershell
python -m pytest tests/
```

These tests check https://dev.thousandhillsrc.org for reachability, correct pages, no unresolved `[LAST_UPDATED]` / `[LAST_TIME]` placeholders, and a build stamp that matches your local output. A stamp mismatch means Dev is serving an older build — rebuild and redeploy.

### Notes

- The Dev site is live at https://dev.thousandhillsrc.org. Verify with `python -m pytest tests/test_dev_site.py -v`.
- The Production site is live at https://thousandhillsrc.org. Check it after a Prod deploy to confirm pages render correctly.
- Do not deploy to Prod unless you clearly intend to — there is no confirmation prompt beyond the environment number you pass.
- Uploads require curl on PATH (`curl.exe` ships with Windows 10/11).

## Other hosting

You can also upload the contents of `output/` to any static web host manually. No server-side code is required.
