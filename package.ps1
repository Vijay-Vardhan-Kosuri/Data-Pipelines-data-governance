$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path $PSScriptRoot).Path
$archivePath = Join-Path (Split-Path $projectRoot -Parent) 'dist\data-governance-pipeline.zip'
$temporaryArchive = Join-Path ([System.IO.Path]::GetTempPath()) 'data-governance-pipeline.zip'
New-Item -ItemType Directory -Force -Path (Split-Path $archivePath -Parent) | Out-Null
if (Test-Path -LiteralPath $temporaryArchive) { Remove-Item -LiteralPath $temporaryArchive -Force }
if (Test-Path -LiteralPath $archivePath) { Remove-Item -LiteralPath $archivePath -Force }
tar.exe -a -c -f $temporaryArchive --exclude=__pycache__ --exclude=.env -C $projectRoot .
Move-Item -LiteralPath $temporaryArchive -Destination $archivePath -Force
Write-Output "Package created: $archivePath"
