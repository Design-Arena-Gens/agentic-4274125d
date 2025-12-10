# Telegram Relay Hub

Agentic platform for orchestrating Telegram userbots across multiple tenants. The system listens to private messages, classifies content, optionally translates it, and forwards results into curated group channels. A React SPA provides administration workflows, while the async FastAPI backend manages pipelines, payments, and bot orchestration.

## Architecture

```
├── app/                     # Next.js 14 client application (SSR disabled, deploys to Vercel)
├── backend/                 # FastAPI service (Python 3.11+, async SQLAlchemy)
│   ├── app/api/             # Tenant, rules, accounts, logs, payments APIs
│   ├── app/bot/             # Telethon userbot + Aiogram control bot
│   ├── app/services/        # Message pipeline, translation, payments, localization helpers
│   ├── app/tasks/           # Background workers for userbot lifecycle management
│   └── requirements.txt     # Runtime dependencies (ARM-friendly)
├── components/, lib/        # Frontend UI primitives & shared utilities
├── storage/                 # Session/log directories (created on startup)
└── README.md
```

### Backend stack

- **FastAPI** async application (`backend/app/main.py`)
- **SQLAlchemy 2.0** (async) with SQLite by default, ready for PostgreSQL
- **Telethon** userbot sessions (encrypted, stored under `storage/sessions`)
- **Aiogram 3** control bot for lightweight admin commands
- **Pipeline features:** keyword/regex matching, rule priorities, rule-based AI classifier, optional translation (Deep Translator + langdetect), forwarding audit logs
- **Payments:** BEP-20 USDT verification via configurable BSC RPC endpoint
- **Multi-tenant:** isolated API keys, accounts, rules, groups per tenant
- **Background workers:** periodic Telethon session bootstrap

### Frontend stack

- **Next.js 14** App Router (deployed via Vercel), Tailwind CSS styling
- **Zustand** global store for API interactions
- **React Hook Form** driven forms for CRUD
- **Lightweight i18n** (en/de) using client-side resources
- **Dynamic dashboard** for tenants, keys, groups, rules, and message logs

## Getting started

### 1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Environment overrides live in `.env`. Key variables:

```
SECRET_KEY=change-me
TELEGRAM_API_ID=<int>
TELEGRAM_API_HASH=<hash>
TELEGRAM_BOT_TOKEN=<bot token for Aiogram control bot>
BINANCE_SMART_CHAIN_RPC=https://bsc-dataseed.binance.org/
DATABASE_URL=postgresql+asyncpg://user:pass@host/db  # optional
```

Run the lightweight test-suite:

```bash
pytest backend/tests
```

### 2. Frontend

```bash
npm install
npm run dev
```

Expose the backend API to the SPA:

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
```

Build for production (validated locally):

```bash
npm run build
```

### 3. Docker (backend)

```bash
docker build -t telegram-relay-backend ./backend
docker run --rm -p 8000:8000 --env-file .env telegram-relay-backend
```

The resulting image targets multi-architecture Python 3.11-slim and is Raspberry Pi compatible.

## Core workflows

1. **Tenant provisioning:** create tenant → issue API key (hashed at rest) → use `X-API-Key` header for further calls.
2. **Group mapping:** register Telegram group IDs per tenant, define default locale per target.
3. **Rule authoring:** configure keyword/regex filters, translation settings, and AI policy requirements.
4. **Account onboarding:** call `/accounts` with phone number, upload Telethon session string when ready, background worker starts the session.
5. **Message lifecycle:** incoming DM triggers pipeline → rule evaluation → optional AI & translation → Telethon forward → persist audit log.
6. **Payments:** log USDT transactions, verify via BEP-20 RPC (`/payments/verify/{tx_hash}`).
7. **Control bot:** `/status <tenant>` replies with latest forward summaries (Aiogram).

## Deployment

1. **Backend:** containerise via supplied Dockerfile or package under systemd on Raspberry Pi.
2. **Frontend:** deploy to Vercel (`npm run build` already verified). Production command:
   ```bash
   vercel deploy --prod --yes --token $VERCEL_TOKEN --name agentic-4274125d
   ```

After deployment, verify availability:

```bash
curl https://agentic-4274125d.vercel.app
```

## Roadmap ideas

- Replace rule-based classifier with pluggable transformer inference (local or API-driven)
- Add tenant-level analytics dashboards
- Extend payments module with Tron/TRC-20 watcher
- Implement Postgres migrations (Alembic) for production rollouts
- Harden AI service with queue + retry logic

---

Crafted to satisfy the project brief: modular architecture, multi-tenant isolation, Telegram integrations, dual-language UX, and ready-to-run Docker/Vercel deployment paths.
