#!/usr/bin/env bash
# ============================================================
# Deeniyat Madarasa Management System — One-Click Install
# ============================================================
# Usage:
#   chmod +x install.sh
#   ./install.sh
#
# Ye script Docker check karta hai, .env banaata hai (agar nahi),
# image build karta hai, aur container start karta hai.
# ============================================================
set -euo pipefail

echo "=============================================="
echo " Deeniyat Madarasa Management System — Install"
echo "=============================================="

# 1. Docker check
if ! command -v docker >/dev/null 2>&1; then
  echo "[ERROR] Docker install nahi hai. Pehle Docker install karo:"
  echo "  curl -fsSL https://get.docker.com | sh"
  exit 1
fi
echo "[OK] Docker mila: $(docker --version)"

# 2. Docker Compose check (compose plugin ya docker-compose)
COMPOSE=""
if docker compose version >/dev/null 2>&1; then
  COMPOSE="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE="docker-compose"
else
  echo "[ERROR] Docker Compose nahi mila. Install karo:"
  echo "  sudo apt install docker-compose-plugin   # ya docker-compose"
  exit 1
fi
echo "[OK] Compose mila: $($COMPOSE version 2>/dev/null | head -1)"

# 3. .env banao agar nahi hai
if [ ! -f .env ]; then
  cp .env.example .env
  echo "[OK] .env bana diya (.env.example se). Ab .env kholo aur values badlo:"
  echo "     nano .env"
  echo "     (ADMIN_PASSWORD, MASTER_PASSWORD, SECRET_KEY zaroor badlo)"
else
  echo "[OK] .env pehle se hai — use hoga."
fi

# 4. data folder (DB persist ke liye)
mkdir -p data
echo "[OK] data/ folder ready."

# 5. Build + start
echo "[..] Image build + container start ho raha hai..."
$COMPOSE up -d --build

echo ""
echo "=============================================="
echo " Done! Browser me kholo: http://127.0.0.1:8001"
echo "   Landing:  /"
echo "   Login:    /login"
echo "   Register: /register"
echo "   Master:   /admin"
echo "=============================================="
