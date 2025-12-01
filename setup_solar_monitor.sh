#!/bin/bash
# Setup script for Solar Guitars Monitor

echo "Setting up Solar Guitars Monitor..."
echo ""

# Install playwright
echo "1. Installing Playwright..."
pip3 install playwright

# Install browser binaries
echo ""
echo "2. Installing Chromium browser for Playwright..."
python3 -m playwright install chromium

echo ""
echo "✓ Setup complete!"
echo ""
echo "To run the monitor:"
echo "  python3 solar_guitar_monitor.py"
echo ""
echo "The script will check every 2 minutes and play a sound alert when guitars are available."
