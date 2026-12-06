#!/bin/sh
# Install ellied.service for this checkout, wherever it lives, and (re)start it.
set -e
cd "$(dirname "$0")"
dir="$(pwd)"

sed "s|@ELLIED_DIR@|$dir|g" ellied.service | sudo tee /etc/systemd/system/ellied.service > /dev/null
sudo systemctl daemon-reload
sudo systemctl enable ellied
sudo systemctl restart ellied

echo "Installed for $dir. Logs: journalctl -u ellied -f"
