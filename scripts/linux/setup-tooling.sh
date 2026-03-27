#!/bin/bash

# ==========================================================
# FORCE BASH
# ==========================================================
if [ -z "$BASH_VERSION" ]; then
  echo "This script must be run in Bash. Restarting..."
  exec bash "$0" "$@"
  exit 0
fi

touch "$HOME/.bashrc"

# ==========================================================
# DETECT DISTRO USING /etc/os-release
# ==========================================================
detect_distro() {
  if [ ! -f /etc/os-release ]; then
    echo "[ERROR] /etc/os-release not found. Unsupported Linux system."
    exit 1
  fi

  # shellcheck disable=SC1091
  source /etc/os-release

  DISTRO_ID="${ID,,}"
  DISTRO_NAME="$NAME"
  DISTRO_VERSION="$VERSION"

  DISTRO_ID_LIKE=""
  if [[ -n "$ID_LIKE" ]]; then
    DISTRO_ID_LIKE=$(echo "$ID_LIKE" | tr '[:upper:]' '[:lower:]')
  fi

  echo "Detected distro: $DISTRO_NAME ($DISTRO_ID)"
  if [[ -n "$DISTRO_ID_LIKE" ]]; then
    echo "Based on: $DISTRO_ID_LIKE"
  fi
}

detect_distro

# ==========================================================
# INSTALL PREREQUISITES PER DISTRO FAMILY
# (Before installing Homebrew)
# ==========================================================
install_prereqs() {

  # Debian / Ubuntu family
  if [[ "$DISTRO_ID" == "ubuntu" || "$DISTRO_ID" == "debian" || "$DISTRO_ID_LIKE" == *"debian"* || "$DISTRO_ID_LIKE" == *"ubuntu"* ]]; then
    echo "Installing prerequisites for Debian/Ubuntu-based distros..."
    sudo apt update
    sudo apt install -y build-essential curl file git procps

  # Fedora / RHEL / Rocky / CentOS / AlmaLinux
  elif [[ "$DISTRO_ID" == "fedora" || "$DISTRO_ID_LIKE" == *"rhel"* || "$DISTRO_ID_LIKE" == *"fedora"* ]]; then
    echo "Installing prerequisites for Fedora/RHEL..."
    sudo dnf install -y gcc gcc-c++ make curl file git procps-ng

  # Arch / Manjaro
  elif [[ "$DISTRO_ID" == "arch" || "$DISTRO_ID_LIKE" == *"arch"* ]]; then
    echo "Installing prerequisites for Arch Linux..."
    sudo pacman -Sy --needed --noconfirm base-devel curl git procps-ng

  # openSUSE
  elif [[ "$DISTRO_ID" == "opensuse"* || "$DISTRO_ID_LIKE" == *"suse"* ]]; then
    echo "Installing prerequisites for openSUSE..."
    sudo zypper install -y gcc gcc-c++ make curl git procps

  # Alpine Linux (limited support)
  elif [[ "$DISTRO_ID" == "alpine" ]]; then
    echo "Installing prerequisites for Alpine Linux..."
    sudo apk add build-base curl file git procps

  else
    echo "[WARNING] Unknown or unsupported distro family."
    echo "Trying generic prerequisite installation..."
    sudo true 2>/dev/null
  fi
}

install_prereqs

# ==========================================================
# HELPER FUNCTIONS
# ==========================================================
source_bashrc_if_needed() {
  if [ -f "$HOME/.bashrc" ]; then
    source "$HOME/.bashrc"
  fi
}

ensure_env_variable_is_present() {
  VAR="$1"
  VALUE="$2"

  if grep -q "export $VAR=" ~/.bashrc; then
    echo "$VAR already set"
  else
    echo "export $VAR=\"$VALUE\"" >> ~/.bashrc
    source_bashrc_if_needed
  fi
}

# ==========================================================
# INSTALL HOMEBREW
# ==========================================================
install_homebrew() {
  if ! command -v brew &>/dev/null; then
    echo "Installing Homebrew for Linux..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    BREW_PREFIX="/home/linuxbrew/.linuxbrew"

    echo "Adding Homebrew to PATH..."
    echo "eval \"\$(${BREW_PREFIX}/bin/brew shellenv)\"" >> ~/.bashrc
    eval "$(${BREW_PREFIX}/bin/brew shellenv)"
    source_bashrc_if_needed
  else
    echo "Homebrew already installed."
  fi
}

brew_install() {
  eval "$(brew shellenv)"

  if command -v "$1" &>/dev/null; then
    echo "$1 already installed"
  else
    echo "Installing $1 via Homebrew..."
    brew install "$1"
  fi
}

# ==========================================================
# INSTALL ASDF
# ==========================================================
install_asdf() {
  if ! command -v asdf &>/dev/null; then
    brew_install asdf
  else
    echo "ASDF already installed"
  fi

  ASDF_PATH="$(brew --prefix asdf)/libexec/asdf.sh"

  if [ -f "$ASDF_PATH" ]; then
    . "$ASDF_PATH"
  fi

  if ! grep -q 'asdf.sh' ~/.bashrc; then
    echo ". \"$ASDF_PATH\"" >> ~/.bashrc
    echo 'export PATH="$HOME/.asdf/bin:$HOME/.asdf/shims:$PATH"' >> ~/.bashrc
    source_bashrc_if_needed
  fi
}

asdf_install() {
  TOOL="$1"
  VERSION="$2"

  if ! asdf plugin list | grep -q "^$TOOL$"; then
    echo "Adding ASDF plugin: $TOOL"
    asdf plugin add "$TOOL"
  fi

  echo "Installing $TOOL $VERSION..."
  asdf install "$TOOL" "$VERSION"
  asdf set -u "$TOOL" "$VERSION"
}

# ==========================================================
# INSTALL DOCKER STACK (Colima + Docker)
# ==========================================================
install_docker_stack() {
  brew_install colima
  brew_install docker
  brew_install docker-compose
  brew_install docker-buildx
  brew_install docker-credential-helper
  brew_install qemu

  echo "Starting Colima..."
  if ! colima status | grep -q "RUNNING"; then
    colima start --memory 8 --cpu 4
  else
    echo "Colima is already running"
  fi
}

# ==========================================================
# FINAL NOTICE
# ==========================================================
refresh_session_notice() {
  echo ""
  echo "============================================================"
  echo " Environment updated! Open a NEW terminal session."
  echo "============================================================"
}

# ==========================================================
# EXECUTION
# ==========================================================

install_homebrew
install_docker_stack
install_asdf

asdf_install "nodejs" "24.11.1"
asdf_install "terraform" "1.11.2"
asdf_install "java" "latest:adoptopenjdk-17"

ensure_env_variable_is_present "DOCKER_HOST" "unix://$HOME/.config/colima/default/docker.sock"
ensure_env_variable_is_present "TESTCONTAINERS_DOCKER_SOCKET_OVERRIDE" "/var/run/docker.sock"

refresh_session_notice
