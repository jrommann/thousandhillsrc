# Deploys the website to an FTP server using curl.
# Prompts the user to select a deployment environment (Dev or Prod).
# Reads credentials from .dev.env or .env and uploads the 'output' folder to the FTP server.

[CmdletBinding()]
param(
    [Parameter(Mandatory=$false)]
    [ValidateSet("1", "2")]
    [string]$Env
)

$ErrorActionPreference = 'Stop'

$scriptDir = $PSScriptRoot
$envFile = ""

if ($Env) {
    if ($Env -eq "1") {
        $envFile = Join-Path $scriptDir ".dev.env"
    } else {
        $envFile = Join-Path $scriptDir ".env"
    }
} else {
    $choice = Read-Host "Select environment: 1. Dev, 2. Prod"
    if ($choice -eq "1") {
        $envFile = Join-Path $scriptDir ".dev.env"
    } elseif ($choice -eq "2") {
        $envFile = Join-Path $scriptDir ".env"
    } else {
        Write-Error "Invalid selection. Please enter 1 or 2."
        exit
    }
}

if (-not (Test-Path $envFile)) {
    Write-Error "File $envFile not found. Please create it first."
    exit
}

# Parse .env file into a hash table
$envData = @{}
Get-Content $envFile | ForEach-Object {
    if ($_ -match "^\s*([^=]+)=(.*)$") {
        $key = $matches[1].Trim()
        $value = $matches[2].Trim()
        $envData[$key] = $value
    }
}

$ftpHost = $envData["FTP_HOST"]
$user = $envData["FTP_USER"]
$pass = if ([string]::IsNullOrWhiteSpace($envData["FTP_PASS"])) { "" } else { $envData["FTP_PASS"] }
$remoteBase = $envData["FTP_PATH"]
$port = if ([string]::IsNullOrWhiteSpace($envData["FTP_PORT"])) { "21" } else { $envData["FTP_PORT"] }

if (-not $ftpHost -or -not $user) {
    Write-Error "Missing required credentials in $envFile file (FTP_HOST, FTP_USER)."
    exit
}

# The output folder is inside the website directory
$sourceDir = Join-Path $scriptDir "output"

if (-not (Test-Path $sourceDir)) {
    Write-Error "Output folder not found at $sourceDir"
    exit
}

Write-Host "--- Starting Deployment ---"
Write-Host "Environment File: $envFile"
Write-Host "Source Directory: $sourceDir"

$remoteBase = $remoteBase.Trim().Trim('/')
$sourceRoot = (Resolve-Path $sourceDir).Path.TrimEnd('\')
$files = Get-ChildItem -Path $sourceRoot -Recurse -File
Write-Host "Found $($files.Count) files to upload."
Write-Host "----------------------------"

$failed = 0
foreach ($file in $files) {
    $relativePath = $file.FullName.Substring($sourceRoot.Length).TrimStart('\') -replace '\\', '/'
    $encoded = ($relativePath -split '/' | ForEach-Object { [Uri]::EscapeDataString($_) }) -join '/'

    $path = if ($remoteBase) { "$remoteBase/$encoded" } else { $encoded }
    $url  = "ftp://${ftpHost}:${port}/$path"

    Write-Host "Uploading: $relativePath -> $url"

    $curlArgs = @(
        '--user', "${user}:${pass}",
        '--upload-file', $file.FullName,
        '--ftp-create-dirs',
        '--ftp-skip-pasv-ip',
        '--disable-epsv',
        '--connect-timeout', '30',
        '--max-time', '300',
        '--retry', '3',
        '--fail',
        '--silent', '--show-error',
        $url
    )

    & curl.exe @curlArgs
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Success: $relativePath" -ForegroundColor Green
    } else {
        $failed++
        Write-Host "Error: $relativePath failed with exit code $LASTEXITCODE" -ForegroundColor Red
    }
}

Write-Host "--- Deployment Complete: $failed failed ---"
if ($failed -gt 0) { exit 1 }