# Deeniyat Madarasa Management System

Ek free, self-hosted madarasa management system — attendance, fees, aur students ka pura record ek jagah. **₹0 budget**, kisi bhi server/VPS pe install ho sakta hai.

> Neverskip jaisa, lekin bilkul free aur aapke apne server pe. Upto 100+ students ke liye perfect.

---

## Features

- **Multi-tenant**: Ek hi install pe kai madarasa register kar sakte hain. Har madarasa ka apna login, apna data.
- **Master admin**: Sab madarasa ko approve/reject/delete karta hai.
- **Students**: Add/edit/delete, class-wise filter, profile modal.
- **Attendance**: Daily mark (Present/Absent/Late), monthly report, class-wise filter, Sunday holiday auto-block.
- **Fees**: Monthly fee set/pay, partial payment, receipt/print, summary, history.
- **Analytics**: Dashboard pe aaj ki attendance, total paid, total balance.
- **CSV export**: Students, attendance, fees — sab export.
- **Multi-language**: English + Urdu (اردو), RTL support, Noto Nastaliq font.
- **PWA**: Installable web app, offline shell cache.
- **Security**: CSRF check, brute-force lockout (10 attempts/15min), secure cookie, password min 8 chars, change-password.

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.11 + FastAPI |
| Database | SQLite (single file, zero config) |
| Frontend | Vanilla HTML/CSS/JS + PWA |
| Deploy | Docker / Docker Compose |

---

## Quick Start (Docker Compose — recommended)

Prerequisite: **Docker** + **Docker Compose** installed.

```bash
# 1. Clone / copy this folder
git clone <your-repo-url> madrasa-app
cd madrasa-app

# 2. Environment file banao aur apne values bharo
cp .env.example .env
nano .env        # ADMIN_PASSWORD, MASTER_PASSWORD, SECRET_KEY zaroor badlo

# 3. Build + start
docker compose up -d --build

# 4. Verify
docker ps        # madrasa-app Up dikhna chahiye
```

Browser me kholo: **http://127.0.0.1:8001**

- Landing page: `/`
- Madrasa login: `/login` (default madrasa id=1, username = `MASTER_USERNAME` se nahi — madrasa ka apna login)
- Register naya madrasa: `/register`
- Master admin: `/admin`

> **Note:** Agar dusre device/LAN se access karna ho, to `docker-compose.yml` me `BIND_HOST=0.0.0.0` set karo (ya `BIND_HOST=0.0.0.0 docker compose up -d`). Production me HTTPS ke liye reverse proxy (Caddy/Nginx/Cloudflare Tunnel) use karo aur `COOKIE_SECURE=1` rakho.

---

## One-Click Install (install.sh)

```bash
chmod +x install.sh
./install.sh
```

Ye script:
1. Docker check karta hai (install nahi karta — pehle khud install karo).
2. `.env` nahi hai to `.env.example` se copy karta hai.
3. Image build karta hai aur container start karta hai.

---

## Manual Docker (bina compose)

```bash
docker build -t madrasa-app:latest .
docker run -d --name madrasa-app \
  --env-file .env \
  -v "$(pwd)/data:/app/data" \
  -p 127.0.0.1:8001:8000 \
  --restart unless-stopped \
  madrasa-app:latest
```

---

## Environment Variables

`.env` me ye values set karo (`.env.example` se copy karke):

| Variable | Default | Kya karta hai |
|----------|---------|---------------|
| `MADRASA_NAME` | `Macca Masjid Deeniyat Madarasa` | Default madrasa (id=1) ka naam |
| `ADMIN_PASSWORD` | `admin123` | Default madrasa ka admin password (min 8 chars) |
| `MASTER_USERNAME` | `master` | Master admin username |
| `MASTER_PASSWORD` | `master123` | Master admin password |
| `SECRET_KEY` | `madrasa-secret-key` | Session signing secret — **random rakho** |
| `COOKIE_SECURE` | `1` | `1` = HTTPS, `0` = HTTP |

> **Security:** Production me `ADMIN_PASSWORD`, `MASTER_PASSWORD`, aur `SECRET_KEY` zaroor badlo. `SECRET_KEY` ke liye `openssl rand -hex 32` use karo.

---

## Multi-Tenant Setup

1. Master admin se login karo (`/admin`, `MASTER_USERNAME`/`MASTER_PASSWORD`).
2. Naya madrasa `/register` se register hota hai → status `pending`.
3. Master admin approve karta hai → madrasa login kar sakta hai.
4. Har madrasa ka data alag (`madrasa_id` column se) — koi doosre ka data nahi dekh sakta.

---

## Backup

SQLite DB ek hi file hai: `data/madrasa.db`. Backup ke liye bas ye file copy karo:

```bash
cp data/madrasa.db backups/madrasa-$(date +%Y%m%d_%H%M%S).db
```

> Live container ke saath copy karte waqt `sqlite3 data/madrasa.db ".backup backups/madrasa.db"` use karna safe hai (WAL mode me).

---

## Project Structure

```
madrasa-app/
├── app/
│   ├── __init__.py
│   ├── db.py          # SQLite connection + schema
│   └── main.py        # FastAPI routes + auth
├── static/
│   ├── *.html         # Landing, login, register, dashboard, students, attendance, fees, admin
│   ├── i18n.js        # EN/UR translations
│   ├── sw.js          # Service worker (PWA)
│   └── manifest.json
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── install.sh
└── requirements.txt
```

---

## License

Free to use for all, modify, and self-host. Kisi bhi madarasa ke liye.
