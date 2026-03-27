$ErrorActionPreference = "Stop"

$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent

Write-Host "Running Client tests...  "
Set-Location "$root/client"
npm run test:ci

Write-Host "Running Server tests...  "
Set-Location "$root/server"
./gradlew test --rerun-tasks

Set-Location $root

Write-Host "Done !"
