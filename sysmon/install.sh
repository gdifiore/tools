#!/bin/bash

# Installation script for sysmon

# Install psutil if not already installed
echo "Installing psutil..."
pip3 install psutil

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
