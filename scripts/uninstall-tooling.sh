#!/bin/zsh

# Ensure the script runs under Zsh
if [ -z "$ZSH_VERSION" ]; then
    echo "This script must be run in Zsh. Restarting in Zsh..."
    exec zsh "$0" "$@"
    exit 0
fi

# Ensure asdf is sourced
ASDF_PATH="$(brew --prefix asdf)/libexec/asdf.sh"
if [ -f "$ASDF_PATH" ]; then
    . "$ASDF_PATH"
else
    echo "Warning: Unable to source asdf.sh. Make sure asdf is installed correctly."
    exit 1
fi

echo "Uninstalling all tools installed via asdf..."

# List all installed plugins and uninstall their versions
for plugin in $(asdf plugin list); do
    echo "Uninstalling all versions of $plugin..."
    for version in $(asdf list $plugin); do
        asdf uninstall "$plugin" "$version"
    done
    echo "Removing plugin $plugin..."
    asdf plugin remove "$plugin"
done

# Remove ~/.tool-versions file if it exists
if [ -f "$HOME/.tool-versions" ]; then
    rm "$HOME/.tool-versions"
    echo "Removed global .tool-versions file."
fi

echo "All asdf-managed tools and plugins have been uninstalled."