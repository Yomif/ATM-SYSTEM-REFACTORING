<div align="center">

<img src="assets/banner.png" alt="Micro-Finance BANK" width="100%"/>

# 🏦 Micro-Finance BANK — ATM Management System

**A fully-featured, professional-grade desktop ATM simulation**  
**built with Python 3.12 · CustomTkinter · SQLite**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.x-00D4FF?style=for-the-badge)](https://github.com/TomSchimansky/CustomTkinter)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-FFD700?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-22C55E?style=for-the-badge)](https://python.org)
[![Version](https://img.shields.io/badge/Version-2.0.0-FF5252?style=for-the-badge)](CHANGELOG.md)

<br/>

> 💰 Simulates a real ATM terminal — register, log in, deposit, withdraw, transfer,  
> verify recipients, generate receipts, and manage every user from the admin panel.

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features at a Glance](#-features-at-a-glance)
- [Screenshots](#-screenshots)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [Default Credentials](#-default-credentials)
- [How It Works](#-how-it-works)
- [Module Breakdown](#-module-breakdown)
- [Database Schema](#-database-schema)
- [Security](#-security)
- [Configuration](#-configuration)
- [Roadmap](#-roadmap)
- [Changelog](#-changelog)
- [Contributing](#-contributing)
- [Author](#-author)
- [License](#-license)

---

## 🌟 Overview

The **Micro-Finance BANK ATM Management System** is a complete desktop banking application that
models the full lifecycle of an ATM terminal — from the moment a new customer registers
an account, through secure two-factor authentication (password + PIN), all the way to
deposits, withdrawals, inter-account transfers, and a full back-office administration panel.

Built as the capstone of an **Intermediate Python Software Development** course, the project
was refactored from a single monolithic script into a clean 6-module architecture using
real-world engineering practices:

| Principle | How It's Applied |
|---|---|
| **Separation of Concerns** | 6 files, each with a single responsibility |
| **Object-Oriented Programming** | `@dataclass` models, Manager class, Screen classes |
| **Database Management** | Normalised SQLite schema, WAL mode, backup, statistics |
| **Security** | SHA-256 hashing, auto-lockout, PIN second-factor |
| **Professional UI** | Dark theme, colour-coded operations, animated feedback |
| **Audit Logging** | Every login, lock, backup, and error written to `atm.log` |

> **Currency:** Nigerian Naira (₦) — configurable in `config.py`

---

## ✨ Features at a Glance

### 👤 Customer
| | Feature | Description |
|:---:|---|---|
| 🆕 | **Account Registration** | Full name · username · email · Nigerian phone · account type (savings/current) · opening balance · 4-digit PIN |
| 🔐 | **Two-Factor Login** | Password authentication → PIN verification screen |
| 💰 | **Deposit** | Quick-preset buttons (₦1K–₦100K) · live balance display · description note · animated success |
| 🏧 | **Withdrawal** | Per-transaction cap (₦500K) · daily rolling limit (₦1M) · intelligent limit messages |
| ↔ | **Transfer** | Type the account number → recipient's **full name is verified live** before you enter the amount |
| 📋 | **Transaction History** | Scrollable list · filter by type · live search by description or reference |
| 🧾 | **Receipts** | Full receipt modal after every operation — save as `.txt` file to your desktop |
| 🔑 | **Forgot Password / Username** | Self-service recovery screens |

### 🔑 Admin
| | Feature | Description |
|:---:|---|---|
| 📊 | **Overview Dashboard** | 6 live stat cards · total deposits · total withdrawals · combined balance across all accounts |
| 👥 | **User Management Table** | Search by name / username / email / phone · see every customer's account number, type, balance, and lock status at a glance |
| 🔒 | **Lock / Unlock Accounts** | Full modal with reason input · optional account deactivation · failed-attempt counter reset |
| 💳 | **System Transactions** | View all transactions across every account with type filter and search |
| 🗄 | **Database Backup** | One-click timestamped `.db` backup stored in `database/backups/` |
| 🚨 | **Auto-Lockout** | Users locked automatically after 3 failed login attempts |

---

## 📸 Screenshots

> 📁 Add your own screenshots to `assets/screenshots/` using the filenames below.  
> Use **Windows Snipping Tool** (`Win + Shift + S`) to capture each screen.

<table>
  <tr>
    <td align="center"><b>Login Screen</b></td>
    <td align="center"><b>Registration</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/login.png" width="380"/></td>
    <td><img src="assets/screenshots/register.png" width="380"/></td>
  </tr>
  <tr>
    <td align="center"><b>PIN Verification</b></td>
    <td align="center"><b>Customer Dashboard</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/pin.png" width="380"/></td>
    <td><img src="assets/screenshots/dashboard.png" width="380"/></td>
  </tr>
  <tr>
    <td align="center"><b>Deposit</b></td>
    <td align="center"><b>Withdrawal</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/deposit.png" width="380"/></td>
    <td><img src="assets/screenshots/withdraw.png" width="380"/></td>
  </tr>
  <tr>
    <td align="center"><b>Transfer — Recipient Verified</b></td>
    <td align="center"><b>Transaction Receipt</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/transfer.png" width="380"/></td>
    <td><img src="assets/screenshots/receipt.png" width="380"/></td>
  </tr>
  <tr>
    <td align="center"><b>Admin Overview</b></td>
    <td align="center"><b>Admin — User Table</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/admin_overview.png" width="380"/></td>
    <td><img src="assets/screenshots/admin_users.png" width="380"/></td>
  </tr>
  <tr>
    <td align="center"><b>Lock Management Modal</b></td>
    <td align="center"><b>Admin Transactions</b></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/lock_modal.png" width="380"/></td>
    <td><img src="assets/screenshots/admin_transactions.png" width="380"/></td>
  </tr>
</table>

---

## 🗂 Project Structure

```
ATM_SYSTEM_REFACTORING/
│
├── 📄 main.py              ← App entry point · ATMApp controller · AdminDashboard · UserDashboard
├── 📄 auth.py              ← Authentication screens (Login, Register, PIN, Admin, Forgot)
├── 📄 database.py          ← Data models (User, Account, Transaction) + DatabaseManager
├── 📄 transactions.py      ← TransactionPanel widget + TransactionManager business logic
├── 📄 utils.py             ← Validators, formatters, hashing, logging, animations
├── 📄 config.py            ← All constants: limits, colours, paths, bank identity
│
├── 📄 requirements.txt     ← pip dependencies (just customtkinter)
├── 📄 LICENSE              ← MIT License
├── 📄 CHANGELOG.md         ← Version history
│
├── 📁 database/
│   ├── atm.db              ← SQLite database (auto-created on first run)
│   └── backups/            ← Admin-created timestamped backups
│
├── 📁 logs/
│   └── atm.log             ← Application event log
│
└── 📁 assets/
    └── screenshots/        ← Add your screenshots here
```

---

## 🛠 Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Language | **Python 3.12** | Modern syntax, type hints, walrus operator |
| GUI | **CustomTkinter 5.x** | Dark-themed modern widgets on top of Tkinter |
| Database | **SQLite 3** | Embedded, zero-config, WAL mode for performance |
| OOP | **Python `@dataclass`** | Clean, typed data models with auto `__init__` |
| Security | **`hashlib` SHA-256** | One-way password and PIN hashing |
| Logging | **`logging` module** | Structured file + console event log |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+** — [Download here](https://python.org/downloads)
- **pip** (included with Python)

### 1 — Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/atm-system-refactoring.git
cd atm-system-refactoring
```

### 2 — Create a virtual environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

> ✅ That installs **one package** — `customtkinter`. Everything else is Python standard library.

### 4 — Run the application

```bash
python main.py
```

The **database** (`database/atm.db`) and **log file** (`logs/atm.log`) are created
automatically on first run. No setup, no migrations, no configuration needed.

---

## 🔐 Default Credentials

### Admin Account
| Field | Value |
|---|---|
| Username | `admin` |
| Password | `Admin@1234` |

> ⚠️ Change `ADMIN_PASSWORD` in `config.py` before sharing or deploying.

### Creating a Customer Account
1. Launch the app → click **Register**
2. Fill in: Full Name, Username, Email, Phone, Account Type, Opening Balance (≥ ₦1,000), PIN, Confirm PIN
3. Complete PIN verification → you're in

---

## 🔎 How It Works

### Authentication Flow

```
  Launch app
      │
      ▼
  LoginScreen  ──── wrong password ──── increment attempts ──── 3 fails → lock
      │
  correct password
      │
      ▼
  PINVerifyScreen  ──── wrong PIN ──── error shown
      │
  correct PIN
      │
      ▼
  UserDashboard
```

### Transfer — Live Name Verification

```
  User types account number
          │
          ▼
  FocusOut / Verify button pressed
          │
          ├── account not found  →  🔴  "Account not found"
          ├── own account        →  🔴  "Cannot transfer to yourself"
          └── valid account      →  ✅  "John Doe · Savings"  (shown above amount field)
                                          │
                                   User enters amount
                                          │
                                   Confirm → transfer executes → receipt shown
```

### Daily Withdrawal Reset

The daily limit resets automatically. Each withdrawal checks whether `last_txn_date`
matches today's date. If it's a new day, `daily_withdrawn` is treated as `0.0` regardless
of what's stored — no scheduled job or midnight cron needed.

---

## 📦 Module Breakdown

### `config.py` — All Settings in One Place
```python
BANK_NAME              = "Micro-Finance BANK"
CURRENCY               = "₦"
MAX_WITHDRAWAL         = 500_000.00      # single transaction
DAILY_WITHDRAWAL_LIMIT = 1_000_000.00   # rolling daily
MIN_OPENING_BALANCE    = 1_000.00
MAX_LOGIN_ATTEMPTS     = 3              # before auto-lock
SESSION_TIMEOUT        = 300            # inactivity seconds
```

### `database.py` — Data Layer
Three `@dataclass` models map directly to SQLite rows:

```python
User        →  user_id, username, password_hash, full_name, email,
               phone, is_admin, is_locked, failed_attempts, created_at

Account     →  account_id, user_id, account_number, account_type,
               balance, pin_hash, is_active, daily_withdrawn, last_txn_date

Transaction →  txn_id, account_id, txn_type, amount, balance_after,
               description, reference, created_at
```

`DatabaseManager` wraps every SQL operation. The rest of the app never writes raw SQL.

Key methods: `create_user` · `get_all_users` · `create_account` · `transfer` ·
`record_transaction` · `get_transactions` · `get_all_transactions` ·
`lock_user` · `unlock_user` · `reset_failed_attempts` ·
`deactivate_account` · `reactivate_account` · `get_statistics` · `backup`

### `auth.py` — Six Screen Classes

| Class | Role |
|---|---|
| `LoginScreen` | Username + password, lockout protection |
| `RegisterScreen` | Full customer onboarding form |
| `PINVerifyScreen` | Masked 4-digit PIN, second-factor |
| `AdminLoginScreen` | Isolated admin credentials |
| `ForgotUsernameScreen` | Recovery via email + phone |
| `ForgotPasswordScreen` | Reset via username verification |

### `transactions.py` — Logic + Widget

- **`TransactionManager.deposit()`** — adds to balance, records transaction, returns updated `Account`
- **`TransactionManager.withdraw()`** — checks balance, per-transaction limit, and daily limit before writing
- **`TransactionPanel`** — reusable `CTkScrollableFrame` widget with type filter + live search; embeds in any screen

### `main.py` — Controller + Dashboards

- **`ATMApp`** — root window; owns the single `DatabaseManager` instance; routes between screens
- **`UserDashboard`** — 4-tab interface (Transactions · Deposit · Withdraw · Transfer) with pill tabs, animated buttons, receipt modal
- **`AdminDashboard`** — 3-tab interface (Overview · Users · Transactions) with full lock management

---

## 🗄 Database Schema

```sql
CREATE TABLE users (
    user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,          -- SHA-256, never plaintext
    full_name       TEXT NOT NULL,
    email           TEXT UNIQUE NOT NULL,
    phone           TEXT NOT NULL,
    is_admin        INTEGER DEFAULT 0,
    is_locked       INTEGER DEFAULT 0,
    failed_attempts INTEGER DEFAULT 0,
    created_at      TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE accounts (
    account_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(user_id),
    account_number  TEXT UNIQUE NOT NULL,   -- 10-digit auto-generated
    account_type    TEXT DEFAULT 'savings', -- savings | current
    balance         REAL DEFAULT 0.0,
    pin_hash        TEXT NOT NULL,
    is_active       INTEGER DEFAULT 1,
    daily_withdrawn REAL DEFAULT 0.0,
    last_txn_date   TEXT DEFAULT '',
    created_at      TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE transactions (
    txn_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id    INTEGER NOT NULL REFERENCES accounts(account_id),
    txn_type      TEXT NOT NULL,     -- deposit | withdrawal | transfer | enquiry
    amount        REAL NOT NULL,
    balance_after REAL NOT NULL,
    description   TEXT DEFAULT '',
    reference     TEXT DEFAULT '',   -- 12-char unique reference code
    created_at    TEXT DEFAULT (datetime('now','localtime'))
);
```

Connections use `PRAGMA journal_mode=WAL` and `PRAGMA foreign_keys=ON`.

---

## 🔒 Security

| Protection | Implementation |
|---|---|
| Password hashing | `hashlib.sha256().hexdigest()` — stored hash only, never plaintext |
| PIN hashing | Same SHA-256 applied to the 4-digit PIN |
| Login lockout | Auto-lock after 3 failed attempts (configurable via `MAX_LOGIN_ATTEMPTS`) |
| Second factor | PIN screen is separate from password — both required to reach dashboard |
| Admin isolation | Admin login is on a completely separate screen; admin and customer sessions never mix |
| Transfer guard | Recipient account is verified against the DB before amount entry — no blind transfers |
| Account deactivation | Admin can disable all transactions on an account independently of user lock |
| Audit log | Every login, lock, unlock, backup, and admin action is written to `atm.log` with timestamp |

> ⚠️ **Known limitation:** SHA-256 without a per-user salt means identical passwords produce identical hashes. A future version will migrate to `bcrypt`. Do not use this system to store real financial data.

---

## ⚙️ Configuration

All settings live in `config.py`. You never need to edit any other file to customise the application:

```python
# Bank identity
BANK_NAME  = "Micro-Finance BANK"   # appears in UI and receipts
BANK_CODE  = "MFB"
CURRENCY   = "₦"                    # change to $ € £ etc.

# Limits
MAX_WITHDRAWAL         = 500_000.00
DAILY_WITHDRAWAL_LIMIT = 1_000_000.00
MIN_OPENING_BALANCE    = 1_000.00

# Security
ADMIN_PASSWORD     = "Admin@1234"   # change before sharing
MAX_LOGIN_ATTEMPTS = 3
SESSION_TIMEOUT    = 300            # seconds

# Window size
WIN_W, WIN_H  = 600, 820
WIN_MIN_W     = 520
WIN_MIN_H     = 720

# Colours (all hex strings)
ACCENT  = "#00D4FF"   # cyan
SUCCESS = "#00E676"   # green
DANGER  = "#FF5252"   # red
GOLD    = "#FFD700"   # balance display
```

---

## 🗺 Roadmap

### ✅ Completed (v2.0.0)
- [x] Multi-file modular architecture (6 modules)
- [x] Full OOP refactor — dataclasses, manager, screen classes
- [x] Normalised SQLite schema with foreign keys
- [x] Admin dashboard — overview, user management, transaction monitor
- [x] Account lock/unlock with reason, deactivation, and attempt reset
- [x] Database backup system
- [x] Live recipient name verification on transfer
- [x] Transaction receipts — modal + save to file
- [x] Quick-amount preset buttons
- [x] Animated UI — pulse error, flash success, live balance chip
- [x] Audit log for all significant events

### 🔜 Planned (v3.0.0)
- [ ] `bcrypt` password hashing with per-user salt
- [ ] Flask web portal — same database, browser-accessible
- [ ] Email transaction notifications via `smtplib`
- [ ] PDF receipt export
- [ ] Account statement export (date-range CSV / PDF)
- [ ] Multi-account support per customer
- [ ] Loan / overdraft module
- [ ] Unit tests with `pytest`

---

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full version history.

**Latest:** [v2.0.0](CHANGELOG.md#200--2026-06-09--major-refactor-release) — Complete refactor, OOP, admin dashboard, transfer name verify, receipts, animations.

---

## 🤝 Contributing

Contributions, bug reports, and feature requests are welcome!

1. **Fork** the repository
2. **Create a branch:** `git checkout -b feature/your-feature`
3. **Commit:** `git commit -m "Add: short description"`
4. **Push:** `git push origin feature/your-feature`
5. **Open a Pull Request**

### Code Style Guidelines
- All constants → `config.py`
- All raw SQL → `DatabaseManager` methods in `database.py`
- New screens → `ctk.CTkFrame` subclass in the appropriate module
- New helpers → `utils.py`
- New business rules → `TransactionManager` in `transactions.py`

---

## 👤 Author

**Proflonge**

[![GitHub](https://img.shields.io/badge/GitHub-Proflonge-181717?style=for-the-badge&logo=github)](https://github.com/Proflonge)

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Micro-Finance BANK ATM Management System**

Built with ❤️ and Python · 2026

_If this project helped you, please consider giving it a_ ⭐ _star!_

</div>
