$BASEDIR = Split-Path -Parent $MyInvocation.MyCommand.Path
. "$BASEDIR\shared.ps1"

$ErrorActionPreference = "Stop"

step "Setup the base"
npm ci

step "Setup the client"
Push-Location "$BASEDIR\..\..\client"
npm ci
Pop-Location

step "Setup the server"
Push-Location "$BASEDIR\..\..\server"
& ".\gradlew.bat" clean build
Pop-Location

step "Setup E2E"
Push-Location "$BASEDIR\..\..\e2e-test"
npm ci
Pop-Location

success "Done"
