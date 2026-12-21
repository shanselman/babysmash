#requires -Version 7.0
[CmdletBinding()]
param([switch]$NoBuild)

$ErrorActionPreference = 'Stop'
if (-not $IsWindows) { throw 'Windows settings verification requires Windows and the .NET 10 SDK.' }

Push-Location (Split-Path $PSScriptRoot)
try {
    $revision = git rev-parse HEAD
    if ($LASTEXITCODE) { throw 'Could not identify the checkout.' }
    $changes = git status --porcelain
    if ($LASTEXITCODE) { throw 'Could not determine working tree state.' }
    if ($changes) { $revision += ' + local changes' }
    Write-Host "BabySmash Windows: $revision"

    if (-not $NoBuild) {
        dotnet build BabySmash.csproj -c Release
        if ($LASTEXITCODE) { throw 'Windows build failed.' }
    }

    $app = (Resolve-Path 'bin\Release\net10.0-windows\win-x64\BabySmash.dll').Path
    Write-Host "BabySmash.dll SHA256: $((Get-FileHash $app).Hash)"
    # The settings provider truncates company names to 25 characters.
    $profile = 'BSVerify' + [guid]::NewGuid().ToString('N').Substring(0, 16)
    dotnet run --file .\scripts\VerifySettings.cs "-p:Company=$profile" -- $app $profile
    if ($LASTEXITCODE) { throw 'Windows settings verification failed.' }
    Write-Host 'Not checked: installer, WPF startup, gameplay or online updates.'
}
finally {
    Pop-Location
}
