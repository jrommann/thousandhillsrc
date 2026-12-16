<#
.SYNOPSIS
  Builds the Thousand Hills Retreat Center static site with markdown-styles.

.DESCRIPTION
  Installs npm dependencies if needed, cleans the output folder, and runs
  generate-md using the custom layout in .\layout.

.PARAMETER Install
  Force a fresh "npm install" even if node_modules already exists.

.PARAMETER NoClean
  Keep the existing output folder instead of deleting it first.

.PARAMETER Open
  Open output\index.html in the default browser after building.

.EXAMPLE
  .\build.ps1
.EXAMPLE
  .\build.ps1 -Install -Open
#>
[CmdletBinding()]
param(
    [switch]$Install,
    [switch]$NoClean,
    [switch]$Open
)

$ErrorActionPreference = 'Stop'

$root   = Split-Path -Parent $MyInvocation.MyCommand.Path
$input_ = Join-Path $root 'input'
$layout = Join-Path $root 'layout'
$output = Join-Path $root 'output'

Push-Location $root
try {
    # Check prerequisites
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
        throw 'Node.js was not found on PATH. Install it from https://nodejs.org and try again.'
    }
    # Call npm.cmd directly; the npm.ps1 shim can fail under restricted execution policies.
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if (-not $npm) { throw 'npm was not found on PATH.' }
    foreach ($p in @($input_, $layout)) {
        if (-not (Test-Path $p)) { throw "Missing required folder: $p" }
    }

    # Install dependencies
    $generateMd = Join-Path $root 'node_modules\.bin\generate-md.cmd'
    if ($Install -or -not (Test-Path $generateMd)) {
        Write-Host 'Installing npm dependencies...' -ForegroundColor Cyan
        & $npm.Source install --no-audit --no-fund
        if ($LASTEXITCODE -ne 0) { throw "npm install failed (exit code $LASTEXITCODE)." }
    }

    # Clean output
    if (-not $NoClean -and (Test-Path $output)) {
        Write-Host 'Cleaning output folder...' -ForegroundColor Cyan
        Remove-Item -Recurse -Force $output
    }

    # Build
    Write-Host 'Building site...' -ForegroundColor Cyan
    & $generateMd --layout $layout --input $input_ --output $output
    if ($LASTEXITCODE -ne 0) { throw "generate-md failed (exit code $LASTEXITCODE)." }

        $currentDate = Get-Date -Format "yyyy-MM-dd"
    $currentTime = Get-Date -Format "HH:mm:ss"
    $pages = Get-ChildItem -Path $output -Filter *.html -File
    foreach ($page in $pages) {
        # Use [System.IO.File] to read the content to avoid PowerShell's default encoding issues
        $content = [System.IO.File]::ReadAllText($page.FullName)  # strips any existing BOM
        
        $content = $content.Replace("[LAST_UPDATED]", $currentDate)
        $content = $content.Replace("[LAST_TIME]", $currentTime)
        
        # Use .NET to write the file as pure UTF-8 without BOM.
        # NOTE: [System.Text.Encoding]::UTF8 includes a BOM. The new
        # UTF8Encoding($false) instance writes no BOM.
        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($page.FullName, $content, $utf8NoBom)
    }

    Write-Host ("Done. Built {0} page(s) into {1}" -f $pages.Count, $output) -ForegroundColor Green

    if ($Open) {
        Start-Process (Join-Path $output 'index.html')
    }
}
catch {
    Write-Host "Build failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
finally {
    Pop-Location
}
