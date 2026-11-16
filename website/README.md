# Thousand Hills Retreat Center website

Static site generated from the brochure PDF with [markdown-styles](https://github.com/mixu/markdown-styles).

- `input/` — one Markdown file per brochure section, plus `img/` (photos extracted from the PDF)
- `layout/` — custom markdown-styles layout (`page.html`, `partials/nav.html`, `partials/footer.html`, `assets/css/style.css`)
- `output/` — generated HTML (deploy this folder)

Build (Windows):

    .\build.ps1            # installs deps on first run, cleans and rebuilds output\
    .\build.ps1 -Open      # build, then open output\index.html
    .\build.ps1 -Install   # force a fresh npm install
    .\build.ps1 -NoClean   # build without deleting output\ first

If scripts are blocked: powershell -ExecutionPolicy Bypass -File .\build.ps1

Build (any OS):

    npm install
    npm run build

To add a page: create `input/<name>.md` with `title:` and `slug:` front matter, then add a link in `layout/partials/nav.html`.
