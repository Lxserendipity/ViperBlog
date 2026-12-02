[CmdletBinding()]
param([switch]$Rebuild, [switch]$NoBrowser)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$address = 'http://127.0.0.1:18780'
Set-Location -LiteralPath $root

function Test-DockerReady {
    $ErrorActionPreference = 'Continue'
    docker info --format '{{.OSType}}' *> $null
    return $LASTEXITCODE -eq 0
}

function Start-LocalDocker {
    $ErrorActionPreference = 'Continue'
    docker desktop start --detach *> $null
    if ($LASTEXITCODE -eq 0) { return }
    $ErrorActionPreference = 'Stop'
    $registryPaths = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Docker Desktop',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Docker Desktop'
    $roots = @(Get-ItemProperty -Path $registryPaths -Name InstallLocation -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty InstallLocation)
    $roots += Join-Path $env:ProgramFiles 'Docker\Docker'
    foreach ($directory in $roots) {
        $desktop = Join-Path $directory 'Docker Desktop.exe'
        if (Test-Path -LiteralPath $desktop -PathType Leaf) {
            Start-Process -FilePath $desktop -WindowStyle Hidden
            return
        }
    }
    throw 'Start your local Docker engine, then run this launcher again.'
}

function Invoke-Compose([string[]]$Command) {
    & docker @compose @Command
    if ($LASTEXITCODE -ne 0) { throw "Docker Compose failed: $($Command -join ' ')" }
}

function Initialize-LocalSettings($path) {
    if (Test-Path -LiteralPath $path) { return }
    $settings = @('MYSQL_USER=forum', 'MYSQL_DATABASE=forum', 'DB_AUTO_CREATE=false')
    $generator = [Security.Cryptography.RandomNumberGenerator]::Create()
    $temporary = Join-Path $root ('.env.' + [guid]::NewGuid().ToString('N') + '.local')
    try {
        foreach ($name in 'MYSQL_ROOT_PASSWORD', 'MYSQL_PASSWORD', 'SECRET_KEY', 'JWT_SECRET_KEY') {
            $bytes = New-Object byte[] 32
            $generator.GetBytes($bytes)
            $settings += "$name=$([BitConverter]::ToString($bytes).Replace('-', ''))"
        }
        [IO.File]::WriteAllLines($temporary, $settings, [Text.Encoding]::ASCII)
        try { [IO.File]::Move($temporary, $path) }
        catch [IO.IOException] { if (-not (Test-Path -LiteralPath $path)) { throw } }
    } finally {
        $generator.Dispose()
        if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary }
    }
}

try {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        throw 'Install Docker Desktop for Windows with Linux containers, then run this launcher again.'
    }
    if (-not (Test-DockerReady)) {
        Write-Host 'Starting Docker Desktop...'
        Start-LocalDocker
        $deadline = (Get-Date).AddMinutes(3)
        while (-not (Test-DockerReady)) {
            if ((Get-Date) -ge $deadline) { throw 'Docker Desktop did not become ready in 3 minutes.' }
            Start-Sleep -Seconds 2
        }
    }

    $preview = '.git/lxsbbs-review'
    $privateFiles = @("$preview/compose.env", "$preview/compose.override.yml", "$preview/preview-copy.yml")
    $found = @($privateFiles | Where-Object { Test-Path -LiteralPath $_ })
    if ($found.Count -eq $privateFiles.Count) {
        $compose = @('compose', '-p', 'lxsbbs-review-1201', '--env-file', $privateFiles[0],
            '-f', 'docker-compose.yml', '-f', 'compose.local.yml', '-f', $privateFiles[1], '-f', $privateFiles[2])
    } elseif ($found.Count -gt 0) {
        throw "The existing preview configuration is incomplete. Restore its missing files in $preview."
    } else {
        Initialize-LocalSettings (Join-Path $root '.env.local')
        $compose = @('compose', '-p', 'lxsbbs-local', '--env-file', '.env.local',
            '-f', 'docker-compose.yml', '-f', 'compose.local.yml')
    }

    # Read only resolved image names. Compose also reads the local database passwords.
    $images = Invoke-Compose @('config', '--images', 'api', 'frontend', 'image-cleanup') | Sort-Object -Unique
    $needsBuild = $Rebuild
    foreach ($image in $images) {
        $cached = docker image ls --quiet --filter "reference=$image"
        if ($LASTEXITCODE -ne 0) { throw "Could not check the local image: $image" }
        if (-not $cached) { $needsBuild = $true }
    }
    if ($needsBuild) { Invoke-Compose @('build', 'api', 'frontend') }
    Invoke-Compose @('up', '-d', '--wait', '--wait-timeout', '180', 'mysql', 'redis')
    Invoke-Compose @('run', '--rm', '--no-deps', '-T', '-e', 'DB_AUTO_CREATE=false',
        'api', 'python', '-m', 'models.database.migrate')
    Invoke-Compose @('up', '-d', '--no-build', '--wait', '--wait-timeout', '120')
    $health = Invoke-WebRequest -UseBasicParsing -Uri "$address/healthz" -TimeoutSec 10
    if ($health.StatusCode -ne 200) { throw "Health check failed at $address/healthz" }
    Write-Host "LxsBBS is ready at $address"
    if (-not $NoBrowser) { Start-Process $address }
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
