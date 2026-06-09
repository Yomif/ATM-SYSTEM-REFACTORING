# ============================================================
#  utils.py — Shared helpers: formatting, logging, flash FX
# ============================================================

import logging
import hashlib
import re
import os
import time
import random
import string
from config import LOG_PATH, CURRENCY

# ── Logging setup ────────────────────────────────────────────
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("ATM")


# ── Password hashing ─────────────────────────────────────────
def hash_password(password: str) -> str:
    """Return SHA-256 hex digest of password."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


# ── Validators ───────────────────────────────────────────────
def validate_pin(pin: str) -> tuple[bool, str]:
    if not pin.isdigit():
        return False, "PIN must contain digits only."
    if len(pin) != 4:
        return False, "PIN must be exactly 4 digits."
    return True, ""


def validate_phone(phone: str) -> tuple[bool, str]:
    cleaned = re.sub(r"[\s\-()]", "", phone)
    if re.match(r"^(\+234|0)[789]\d{9}$", cleaned):
        return True, ""
    return False, "Enter a valid Nigerian phone number (e.g. 08012345678)."


def validate_email(email: str) -> tuple[bool, str]:
    if re.match(r"^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$", email):
        return True, ""
    return False, "Enter a valid email address."


def validate_amount(text: str) -> tuple[bool, float, str]:
    try:
        val = float(str(text).replace(",", "").strip())
        if val <= 0:
            raise ValueError
        return True, val, ""
    except ValueError:
        return False, 0.0, "Enter a valid positive amount."


# ── Formatting ───────────────────────────────────────────────
def fmt_currency(value: float) -> str:
    return f"{CURRENCY}{value:,.2f}"


def fmt_timestamp(ts: str | None = None) -> str:
    return ts or time.strftime("%Y-%m-%d %H:%M:%S")


def generate_account_number() -> str:
    """10-digit account number: last 6 digits of timestamp + 4 random digits."""
    return str(int(time.time()))[-6:] + str(random.randint(1000, 9999))


def generate_reference() -> str:
    """Random 10-character uppercase reference code."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=10))


# ── UI helper — colour flash ──────────────────────────────────
def flash(widget, color: str, original: str,
          times: int = 4, interval: int = 180):
    """Flash a label colour to signal success / error."""
    def _flash(n):
        if n <= 0:
            widget.configure(text_color=original)
            return
        widget.configure(text_color=color if n % 2 == 0 else original)
        widget.after(interval, lambda: _flash(n - 1))
    _flash(times)