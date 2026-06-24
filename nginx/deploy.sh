#!/usr/bin/env bash
# VPS deploy helper — run once after cloning to /var/www/weather-dice
# Tested on Ubuntu 22.04 / Debian 12

set -euo pipefail

APP_DIR="/var/www/weather-dice"

echo "==> Building React frontend…"
cd "$APP_DIR/frontend"
npm ci
npm run build
cd "$APP_DIR"

echo "==> Installing Python backend dependencies…"
pip3 install -r backend/requirements.txt

echo "==> Installing systemd service…"
sudo cp nginx/weather-dice-api.service /etc/systemd/system/weather-dice-api.service
echo "    !! Edit /etc/systemd/system/weather-dice-api.service to set your API key before continuing"
read -rp "    Press Enter once you've set the API key…"
sudo systemctl daemon-reload
sudo systemctl enable --now weather-dice-api

echo "==> Configuring nginx…"
sudo cp nginx/nginx.conf /etc/nginx/sites-available/weather-dice
echo "    !! Edit /etc/nginx/sites-available/weather-dice — set server_name to your domain"
read -rp "    Press Enter once you've updated server_name…"
sudo ln -sf /etc/nginx/sites-available/weather-dice /etc/nginx/sites-enabled/weather-dice
sudo nginx -t
sudo systemctl reload nginx

echo "==> Done. Check: sudo systemctl status weather-dice-api"
