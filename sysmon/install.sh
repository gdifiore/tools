#!/bin/bash

# Installation script for sysmon

# Install psutil via system package manager
echo "Installing psutil..."
if command -v apt &> /dev/null; then
    sudo apt install -y python3-psutil
elif command -v dnf &> /dev/null; then
    sudo dnf install -y python3-psutil
elif command -v pacman &> /dev/null; then
    sudo pacman -S --noconfirm python-psutil
else
    echo "Please install psutil manually: pip3 install --user psutil"
fi

# Copy script to user's local bin
mkdir -p ~/.local/bin
cp sysmon.py ~/.local/bin/sysmon
chmod +x ~/.local/bin/sysmon

# Add to PATH if not already there
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    echo "Added ~/.local/bin to PATH in ~/.bashrc"
    echo "Run 'source ~/.bashrc' or restart your terminal"
fi

echo "Installation complete! Run 'sysmon' to use."
