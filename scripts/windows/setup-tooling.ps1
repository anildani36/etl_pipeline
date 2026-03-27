function Ensure-ChocoInstalled {
    if (!(Get-Command choco -ErrorAction SilentlyContinue)) {
        Write-Host "Installing Chocolatey..."
        Set-ExecutionPolicy Bypass -Scope Process -Force
        [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
        Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
    } else {
        Write-Host "Chocolatey is already installed."
    }
}

function Ensure-Installed($packageName, $version = "", $params = "") {
    $check = choco list --localonly | Select-String -Pattern "^\s*$packageName\s"
    if ($check) {
        Write-Host "$packageName is already installed. Please verify the version."
    } else {
        if ($version -ne "") {
            Write-Host "Installing $packageName version $version..."
            choco install $packageName --version=$version -y $params
        } else {
            Write-Host "Installing $packageName (latest version)..."
            choco install $packageName -y $params
        }
    }
}

function Ensure-EnvVariable($name, $value) {
    $current = [Environment]::GetEnvironmentVariable($name, "User")
    if ($current -eq $value) {
        Write-Host "Environment variable $name is already set."
    } else {
        Write-Host "Setting environment variable $name=$value"
        [System.Environment]::SetEnvironmentVariable($name, $value, "User")
    }
}

# --- Execution ---

# 1. Ensure Chocolatey is available
Ensure-ChocoInstalled

# 2. Enable WSL and Virtual Machine Platform if not already enabled
$wslFeature = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux
$vmFeature  = Get-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform

if ($wslFeature.State -ne "Enabled") {
    Write-Host "Enabling WSL..."
    Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -NoRestart
}

if ($vmFeature.State -ne "Enabled") {
    Write-Host "Enabling Virtual Machine Platform..."
    Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -NoRestart
}

# 3. Install WSL kernel if required
$wslInstalled = wsl.exe --list --verbose 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing WSL kernel..."
    Invoke-WebRequest -Uri https://wslstorestorage.blob.core.windows.net/wslblob/wsl_update_x64.msi -OutFile "$env:TEMP\wsl_update_x64.msi"
    Start-Process msiexec.exe -ArgumentList "/i $env:TEMP\wsl_update_x64.msi /quiet /norestart" -Wait
}

# 4. Docker Desktop
Ensure-Installed "docker-desktop"

# 5. Node.js 24.11.1
Ensure-Installed "nodejs" "24.11.1"

# 6. Terraform 1.11.2
Ensure-Installed "terraform" "1.11.2"

# 7. Java 17 (Temurin)
Ensure-Installed "temurin17"

# 7.1 Configure JAVA_HOME automatically
$javaPath = Get-ChildItem "C:\Program Files\Eclipse Adoptium\" -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "jdk-17*" } | Sort-Object Name -Descending | Select-Object -First 1

if ($null -ne $javaPath) {
    $javaHome = $javaPath.FullName
    Ensure-EnvVariable "JAVA_HOME" $javaHome
    Write-Host "JAVA_HOME set to $javaHome"
} else {
    Write-Warning "Could not find Temurin 17 installation directory. Please check installation."
}

# 8. Ensure Docker Desktop is running
$dockerProcess = Get-Process -Name "Docker Desktop" -ErrorAction SilentlyContinue

if ($null -eq $dockerProcess) {
    Write-Host "Docker Desktop is not running. Starting..."
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Write-Host "Waiting for Docker Desktop to start..."
    Start-Sleep -Seconds 10

    $maxTries = 30
    $tries = 0
    while ($tries -lt $maxTries) {
        try {
            docker version *>$null 2>&1
            if ($LASTEXITCODE -eq 0) {
                Write-Host "Docker Desktop is ready!"
                break
            }
        } catch {}
        Start-Sleep -Seconds 5
        $tries++
    }

    if ($tries -eq $maxTries) {
        Write-Warning "Docker Desktop did not respond in time. Please check manually."
    }
} else {
    Write-Host "Docker Desktop is already running."
}

# 9. Add docker.exe to PATH if not already present
$dockerPath = "C:\Program Files\Docker\Docker\resources\bin"
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

if (-not $currentPath.Split(";") -contains $dockerPath) {
    Write-Host "Adding $dockerPath to user PATH..."
    [Environment]::SetEnvironmentVariable("Path", "$currentPath;$dockerPath", "User")
} else {
    Write-Host "Docker is already in PATH."
}

# --- 10. Ensure Docker daemon exposed on TCP ---
$dockerSettingsPath = "$env:APPDATA\Docker\settings-store.json"

Write-Host "`nSetup completed! Restart PowerShell to apply WSL and Docker Desktop properly."
Write-Host "Open a new PowerShell window to use all environment variables."
