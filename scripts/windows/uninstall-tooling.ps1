function Remove-EnvVariable($name) {
    $current = [Environment]::GetEnvironmentVariable($name, "User")
    if ($null -ne $current) {
        Write-Host "Removing environment variable $name..."
        [System.Environment]::SetEnvironmentVariable($name, $null, "User")
    } else {
        Write-Host "Environment variable $name not found."
    }
}

function Remove-From-UserPath($value) {
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($currentPath -match [regex]::Escape($value)) {
        $newPath = ($currentPath -split ";") | Where-Object { $_ -ne $value }
        $newPathString = [string]::Join(";", $newPath)
        Write-Host "Removing $value from user PATH..."
        [System.Environment]::SetEnvironmentVariable("Path", $newPathString, "User")
    } else {
        Write-Host "$value not found in user PATH."
    }
}

function Uninstall-ChocoPackage($packageName) {
    $check = choco list --localonly | Select-String -Pattern "^\s*$packageName\s"
    if ($check) {
        Write-Host "Uninstalling $packageName..."
        choco uninstall $packageName -y
    } else {
        Write-Host "$packageName is not installed."
    }
}

# --------------------------
# Stop Docker Desktop
# --------------------------
$dockerProcess = Get-Process -Name "Docker Desktop" -ErrorAction SilentlyContinue
if ($null -ne $dockerProcess) {
    Write-Host "Stopping Docker Desktop..."
    Stop-Process -Id $dockerProcess.Id -Force
} else {
    Write-Host "Docker Desktop not running."
}

# --------------------------
# Remove Docker PATH
# --------------------------
$dockerPath = "C:\Program Files\Docker\Docker\resources\bin"
Remove-From-UserPath $dockerPath

# --------------------------
# Remove environment variables
# --------------------------
Remove-EnvVariable "JAVA_HOME"

# --------------------------
# Uninstall Chocolatey Packages
# --------------------------
$packages = @("docker-desktop", "nodejs", "terraform", "temurin17")
foreach ($pkg in $packages) {
    Uninstall-ChocoPackage $pkg
}

# --------------------------
# Uninstall Chocolatey itself
# --------------------------
$chocoInstalled = Get-Command choco -ErrorAction SilentlyContinue
if ($null -ne $chocoInstalled) {
    Write-Host "Uninstalling Chocolatey..."
    # Remove Chocolatey folder
    Remove-Item "C:\ProgramData\chocolatey" -Recurse -Force -ErrorAction SilentlyContinue
    # Remove choco from PATH
    Remove-From-UserPath "C:\ProgramData\chocolatey\bin"
} else {
    Write-Host "Chocolatey not installed."
}

# --------------------------
# Remove WSL distros and kernel
# --------------------------
$wslInstalled = Get-Command wsl.exe -ErrorAction SilentlyContinue
if ($null -ne $wslInstalled) {
    Write-Host "Listing WSL distros..."
    $distros = wsl.exe --list --quiet
    foreach ($distro in $distros) {
        Write-Host "Unregistering WSL distro: $distro"
        wsl.exe --unregister $distro
    }

    Write-Host "Disabling WSL feature..."
    Disable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -NoRestart
    Write-Host "Disabling Virtual Machine Platform feature..."
    Disable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -NoRestart

    $wslMsi = "$env:TEMP\wsl_update_x64.msi"
    if (Test-Path $wslMsi) {
        Write-Host "Removing WSL kernel MSI $wslMsi..."
        Remove-Item $wslMsi -Force
    } else {
        Write-Host "WSL kernel MSI not found."
    }
} else {
    Write-Host "WSL not installed."
}

Write-Host "`nFull system cleanup completed! Please restart your computer to finalize all changes."
