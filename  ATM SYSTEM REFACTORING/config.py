# ============================================================
#  config.py — App-wide constants and settings
# ============================================================

import os

# ── Paths ────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DB_PATH       = os.path.join(BASE_DIR, "database", "atm.db")
LOG_PATH      = os.path.join(BASE_DIR, "logs",     "atm.log")
BACKUP_DIR    = os.path.join(BASE_DIR, "database", "backups")

# ── Bank Identity ────────────────────────────────────────────
BANK_NAME     = "Micro-Finance BANK"
BANK_CODE     = "MFB"
CURRENCY      = "₦"
CURRENCY_NAME = "Nigerian Naira (NGN)"

# ── Security ─────────────────────────────────────────────────
ADMIN_USERNAME     = "admin"
ADMIN_PASSWORD     = "Admin@1234"   # hashed on first run
MAX_LOGIN_ATTEMPTS = 3              # lockout after N failures
LOCKOUT_MINUTES    = 30
SESSION_TIMEOUT    = 300            # seconds of inactivity → logout
BALANCE_HIDE_SECS  = 5             # auto-hide balance after N sec

# ── Accounts ─────────────────────────────────────────────────
MIN_OPENING_BALANCE = 1_000.00
MAX_WITHDRAWAL      = 500_000.00
DAILY_WITHDRAWAL_LIMIT = 1_000_000.00

# ── UI Colours ───────────────────────────────────────────────
ACCENT   = "#00D4FF"   # cyan-blue
SUCCESS  = "#00E676"   # green
DANGER   = "#FF5252"   # red
GOLD     = "#FFD700"   # balance display
WARNING  = "#FFA726"   # amber
BG_DARK  = "#0A0E1A"   # deep navy
CARD_BG  = "#0F1629"   # card panel
BORDER   = "#1E2D4A"   # subtle border
TEXT_DIM = "#5A7A9A"   # muted text

# ── Window ───────────────────────────────────────────────────
WIN_W, WIN_H   = 600, 820
WIN_MIN_W      = 520
WIN_MIN_H      = 720