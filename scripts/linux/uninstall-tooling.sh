#!/bin/bash

# ==========================================================
# UNINSTALL SCRIPT - Reverte setup-tooling.sh
# ==========================================================

if [ -z "$BASH_VERSION" ]; then
  echo "This script must be run in Bash. Restarting..."
  exec bash "$0" "$@"
  exit 0
fi

# ==========================================================
# HELPERS
# ==========================================================

log() {
  printf "\033[1;33m[UNINSTALL]\033[0m %s\n" "$1"
}

error() {
  printf "\033[1;31m[ERROR]\033[0m %s\n" "$1"
}

success() {
  printf "\033[1;32m[SUCCESS]\033[0m %s\n" "$1"
}

confirm() {
  read -p "$1 (y/n): " -n 1 -r
  echo
  [[ $REPLY =~ ^[Yy]$ ]]
}

# ==========================================================
# STOP & REMOVE COLIMA
# ==========================================================

remove_colima() {
  log "Stopping Colima..."
  if command -v colima &>/dev/null; then
    colima stop 2>/dev/null || true
    colima delete -f 2>/dev/null || true
    success "Colima stopped"
  fi

  log "Removing Colima config..."
  rm -rf ~/.colima
  rm -rf ~/.config/colima
}

# ==========================================================
# REMOVE HOMEBREW PACKAGES
# ==========================================================

remove_homebrew_packages() {
  if ! command -v brew &>/dev/null; then
    log "Homebrew not found, skipping package removal"
    return
  fi

  eval "$(brew shellenv)"

  log "Removing Docker stack..."
  brew uninstall --force colima 2>/dev/null || true
  brew uninstall --force docker 2>/dev/null || true
  brew uninstall --force docker-compose 2>/dev/null || true
  brew uninstall --force docker-buildx 2>/dev/null || true
  brew uninstall --force docker-credential-helper 2>/dev/null || true
  brew uninstall --force qemu 2>/dev/null || true

  log "Removing ASDF..."
  brew uninstall --force asdf 2>/dev/null || true

  success "Homebrew packages removed"
}

# ==========================================================
# REMOVE ASDF TOOLS & PLUGINS
# ==========================================================

remove_asdf_tools() {
  if command -v asdf &>/dev/null; then
    log "Removing ASDF tools..."

    # Remove installed versions
    asdf uninstall nodejs 24.11.1 2>/dev/null || true
    asdf uninstall terraform 1.11.2 2>/dev/null || true
    asdf uninstall java latest:adoptopenjdk-17 2>/dev/null || true

    # Remove plugins
    asdf plugin remove nodejs 2>/dev/null || true
    asdf plugin remove terraform 2>/dev/null || true
    asdf plugin remove java 2>/dev/null || true

    success "ASDF tools removed"
  fi

  log "Removing ASDF directories..."
  rm -rf ~/.asdf
  rm -rf ~/.tool-versions
}

# ==========================================================
# REMOVE HOMEBREW COMPLETELY
# ==========================================================

remove_homebrew() {
  if ! command -v brew &>/dev/null; then
    log "Homebrew not installed"
    return
  fi

  log "Removing Homebrew..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/uninstall.sh)"

  # Remove remaining directories
  sudo rm -rf /home/linuxbrew/.linuxbrew 2>/dev/null || true
  rm -rf ~/.cache/Homebrew 2>/dev/null || true

  success "Homebrew removed"
}

# ==========================================================
# CLEAN .bashrc
# ==========================================================

clean_bashrc() {
  if [ ! -f ~/.bashrc ]; then
    log "No .bashrc found"
    return
  fi

  log "Cleaning .bashrc..."

  # Backup
  cp ~/.bashrc ~/.bashrc.backup.$(date +%Y%m%d_%H%M%S)

  # Remove Homebrew lines
  sed -i '/eval.*brew shellenv/d' ~/.bashrc

  # Remove ASDF lines
  sed -i '/asdf.sh/d' ~/.bashrc
  sed -i '/asdf\/shims/d' ~/.bashrc

  # Remove environment variables
  sed -i '/DOCKER_HOST/d' ~/.bashrc
  sed -i '/TESTCONTAINERS_DOCKER_SOCKET_OVERRIDE/d' ~/.bashrc

  success ".bashrc cleaned (backup created)"
}

# ==========================================================
# CLEAN DOCKER CONFIGS
# ==========================================================

clean_docker_configs() {
  log "Cleaning Docker configs..."
  rm -rf ~/.docker 2>/dev/null || true
  rm -f ~/.docker-java.properties 2>/dev/null || true
  success "Docker configs cleaned"
}

# ==========================================================
# EXECUTION
# ==========================================================

log "Removing everything..."
remove_colima
remove_asdf_tools
remove_homebrew_packages
clean_docker_configs
remove_homebrew
clean_bashrc
success "Complete uninstall finished!"

echo ""
echo "============================================================"
echo "✅ Uninstall Complete!"
echo "============================================================"
echo "Reload your shell: source ~/.bashrc"
echo "Or open a new terminal session"
echo "============================================================"
