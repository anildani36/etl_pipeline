#!/bin/zsh

# Ensure the script runs under Zsh
if [ -z "$ZSH_VERSION" ]; then
  echo "This script must be run in Zsh. Restarting in Zsh..."
  exec zsh "$0" "$@"
  exit 0
fi

# Ensure ~/.zshrc exists
touch "$HOME/.zshrc"

# === Functions ===

source_zshrc_if_needed() {
  if [ -f "$HOME/.zshrc" ]; then
    echo "Sourcing updated .zshrc..."
    source "$HOME/.zshrc"
  fi
}

ensure_env_variable_is_present() {
  touch "$HOME/.zshrc"
  if grep -q "export $1=$2" ~/.zshrc; then
    printf "%s already set\n" "$1"
  else
    printf "Exporting %s as %s\n" "$1" "$2"
    printf "export %s=%s\n" "$1" "$2" >> ~/.zshrc
    source_zshrc_if_needed
  fi
}

install_homebrew() {
  if ! command -v brew &>/dev/null; then
    echo "Installing Homebrew and XCode Command Line Tools"
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
    eval "$(/opt/homebrew/bin/brew shellenv)"
    source_zshrc_if_needed
  else
    echo "Homebrew already installed"
  fi
}

install_asdf() {
  if ! command -v asdf &>/dev/null; then
    brew_install "asdf"
  else
    echo "asdf already installed"
  fi

  ASDF_PATH="$(brew --prefix asdf)/libexec/asdf.sh"
  if [ -f "$ASDF_PATH" ]; then
    . "$ASDF_PATH"
  else
    echo "Warning: Unable to source asdf.sh"
  fi

  if ! grep -q 'asdf.sh' ~/.zshrc; then
    echo ". \"$ASDF_PATH\"" >> ~/.zshrc
    echo 'export PATH="$HOME/.asdf/bin:$HOME/.asdf/shims:$PATH"' >> ~/.zshrc
    source_zshrc_if_needed
  fi
}

base_install() {
  if command -v "$1" &>/dev/null; then
    printf "%s is already installed\n" "$1"
  else
    printf "\nInstalling %s\n" "$1"
    eval "$2"
  fi
}

brew_install() {
  eval "$(/opt/homebrew/bin/brew shellenv)"
  base_install "$1" "brew install $1"
}

brew_arm64_install() {
  eval "$(/opt/homebrew/bin/brew shellenv)"
  base_install "$1" "arch -arm64 brew install $2"
}

asdf_install() {
  if ! asdf plugin list | grep -q "^$1$"; then
    asdf plugin add "$1"
  else
    printf "%s plugin already installed in asdf\n" "$1"
  fi

  printf "Installing %s version %s\n" "$1" "$2"
  asdf install "$1" "$2"
  asdf set -u "$1" "$2"
}

install_docker() {
  brew_install "colima"
  brew_install "docker"
  brew_install "docker-compose"
  brew_install "docker-credential-helper"
  brew_install "qemu"  # Ensures Colima can run x86 containers on Apple Silicon


  if ! colima status | grep -q "RUNNING"; then
    colima start --memory 8 --cpu 4
  else
    echo "Colima is already running"
  fi
}

refresh_session_notice() {
  printf "\nHi!\n  Some changes have been applied immediately.\n"
  printf "  However, to ensure everything works correctly, please open a new terminal session.\nBye!\n"
}

# === Execute ===

install_homebrew
install_docker
install_asdf

asdf_install "nodejs" "24.11.1"
asdf_install "terraform" "1.11.2"
asdf_install "java" "openjdk-17"

ensure_env_variable_is_present "DOCKER_HOST" "unix://$HOME/.colima/docker.sock"
ensure_env_variable_is_present "TESTCONTAINERS_DOCKER_SOCKET_OVERRIDE" "/var/run/docker.sock"

refresh_session_notice