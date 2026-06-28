<#
.SYNOPSIS
  Log into a paid platform and return ONLY data as JSON. The password never enters the
  caller's (agent's) context.

.DESCRIPTION
  Decrypts the DPAPI-protected ipe-<platform>.cred in-process, then launches the Python
  Playwright fetcher (ipe_fetch.py), passing the secret via an environment variable
  (NOT argv, so it never appears in the process list). Prints the fetcher's JSON to stdout.
  The decrypted password is zeroed and the env vars cleared in a finally block.

.EXAMPLE
  powershell -File .\ipe-login.ps1 -Platform valueresearch -Query "some-fund"
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][ValidateNotNullOrEmpty()][string]$Platform,
  [Parameter(Mandatory = $true)][ValidateNotNullOrEmpty()][string]$Query,
  [switch]$Headful
)

$ErrorActionPreference = "Stop"
$Platform = $Platform.ToLower()

$base     = Join-Path $env:USERPROFILE ".claude\agent-memory\india-portfolio-evaluator\secrets"
$credFile = Join-Path $base "ipe-$Platform.cred"
$metaFile = Join-Path $base "ipe-$Platform.meta.json"

if (-not (Test-Path $credFile)) {
  Write-Output (@{ ok = $false; error = "no stored credential for '$Platform' — run ipe-store-credential.ps1 first (paid platforms are optional)" } | ConvertTo-Json -Compress)
  exit 2
}

$meta = if (Test-Path $metaFile) { Get-Content $metaFile -Raw | ConvertFrom-Json } else { [pscustomobject]@{ username = ""; login_url = "" } }

# DPAPI decrypt (this user only) into a transient plaintext string.
$secure = Get-Content $credFile | ConvertTo-SecureString
$bstr   = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$plain  = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)

try {
  # Hand the secret to the child process via environment ONLY.
  $env:IPE_USER      = $meta.username
  $env:IPE_PASS      = $plain
  $env:IPE_LOGIN_URL = $meta.login_url

  $py = Join-Path $PSScriptRoot "ipe_fetch.py"
  $pyArgs = @($py, "--platform", $Platform, "--query", $Query)
  if ($Headful) { $pyArgs += "--headful" }

  # Returns the fetcher's JSON (data only) to stdout.
  & python @pyArgs
}
finally {
  if ($plain) { $plain = $null }
  $env:IPE_PASS      = $null
  $env:IPE_USER      = $null
  $env:IPE_LOGIN_URL = $null
  [System.GC]::Collect()
}
