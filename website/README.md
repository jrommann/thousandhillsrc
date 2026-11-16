# Thousand Hills Retreat Center Website

Static site generated from the Thousand Hills brochure PDF using [markdown-styles](https://github.com/mixu/markdown-styles). Each brochure section is its own Markdown page.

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
| `layout/assets/images/` | Photos extracted from the brochure (copied to `output/assets/images/` on build) |
| `layout/page.html` | Page template (Handlebars) |
| `layout/partials/nav.html` | Site navigation |
| `layout/partials/footer.html` | Shared footer |
| `layout/assets/css/style.css` | Site styles |
| `output/` | Generated HTML. This is the folder to deploy |
| `build.ps1` | Windows build script |

## Pages

| File | Page | Brochure section |
|------|------|------------------|
| `index.md` | Home | Cover |
| `about.md` | About | Life Moves Fast |
| `grounds.md` | The Grounds | A Place Designed For Renewal |
| `cabins.md` | Cabins | Your Personal Sanctuary |
| `events.md` | Events | Growing Together in Faith |
| `stories.md` | Stories | Restoring Hearts. Strengthening Faith. |
| `give.md` | Give | Help Others Find Rest |
| `visit.md` | Visit | Come Away and Rest |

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

## Deploying

Upload the contents of `output/` to any static web host. No server-side code is required.
