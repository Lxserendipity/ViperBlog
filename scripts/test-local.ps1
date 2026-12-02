[CmdletBinding()]
param([switch]$Rebuild, [switch]$NoBrowser)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$address = 'http://127.0.0.1:18780'
Set-Location -LiteralPath $root

Write-Host 'Starting the LxsBBS local test environment...'
$launcher = Join-Path $PSScriptRoot 'start-local.ps1'
$launchArguments = @('-NoBrowser')
if ($Rebuild) { $launchArguments += '-Rebuild' }
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $launcher @launchArguments
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

function Invoke-LocalCheck([string]$path, [string]$name) {
    $result = Invoke-WebRequest -UseBasicParsing -Uri ($address + $path) -TimeoutSec 10
    if ($result.StatusCode -ne 200) {
        throw "$name returned HTTP $($result.StatusCode)."
    }
    return $result
}

$health = Invoke-LocalCheck '/healthz' 'API health check'
if (($health.Content | ConvertFrom-Json).status -ne 'ok') {
    throw 'API health response did not report status ok.'
}

$homepage = Invoke-LocalCheck '/' 'Homepage check'
if ($homepage.Content -notmatch '<title[^>]*>\s*LxsBBS\b[^<]*</title>') {
    throw 'The homepage did not return the LxsBBS page title.'
}

$null = Invoke-LocalCheck '/api/columns' 'Columns API check'
$consoleCheck = [Net.HttpWebRequest]::Create($address + '/api/admin/console')
$consoleCheck.Timeout = 10000
try {
    $consoleCheck.GetResponse().Close()
    throw 'The site console accepted an anonymous request.'
} catch [Net.WebException] {
    $reply = $_.Exception.Response
    if (-not $reply) { throw }
    try {
        $reader = New-Object IO.StreamReader($reply.GetResponseStream())
        if ([int]$reply.StatusCode -ne 401 -or ($reader.ReadToEnd() | ConvertFrom-Json).code -ne 100104) {
            throw 'The site console did not return its authentication response.'
        }
    } finally { $reply.Close() }
}

Write-Host "Local checks passed (API, columns, console and homepage): $address"
if (-not $NoBrowser) { Start-Process $address }
