# Changelog

All notable changes to the **Micro-Finance BANK ATM Management System** are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [2.0.0] — 2026-06-09 — Major Refactor Release

### 🏗 Architecture
- **Refactored** entire codebase from a single monolithic script into 6 focused modules
- `main.py` — app entry point, screen router, dashboards
- `auth.py` — all authentication and registration screens
- `database.py` — data models and all database operations
- `transactions.py` — transaction business logic and history widget
- `utils.py` — shared helpers, validators, formatters, logging
- `config.py` — centralised constants and settings

### ✨ New Features
- **Transfer tab** — send money to any account with real-time recipient name verification
- **Transaction receipts** — modal receipt after every operation with Print/Save to `.txt`
- **Admin Dashboard** — full 3-tab admin panel (Overview, Users, Transactions)
- **User lock management modal** — lock/unlock with reason, optional account deactivation, failed-attempt reset
- **Database statistics** — live stats cards: total users, locked accounts, deposits, withdrawals, combined balance
- **Database backup** — one-click timestamped backup from admin panel
- **Forgot Username / Forgot Password** screens
- **Quick-amount buttons** — preset ₦1K–₦200K buttons on all operation tabs
- **Premium UI** — pill-style tabs, glowing accent borders per operation, animated submit button, error pulse animation

### 🔧 Improvements
- **OOP refactor** — all screens are `ctk.CTkFrame` subclasses; data entities are Python `@dataclass`
- **SQLite WAL mode** + `PRAGMA foreign_keys=ON` on every connection
- **Normalised 3-table schema** — `users`, `accounts`, `transactions` with foreign key constraints
- **Daily withdrawal limit** — tracked per-account with automatic reset at midnight
- **Balance chip** — live balance display always visible during operations
- **System-wide admin transaction view** — admin can see all transactions across all accounts

### 🐛 Bug Fixes
- Fixed `pack(before=widget)` TclError in `TransactionPanel.add_live_row()`
- Fixed `os.makedirs("")` crash on bare database filename
- Fixed geometry manager conflict — eliminated all `place()` calls, standardised to `pack`/`grid`
- Fixed transfer recipient name appearing below amount field (zero-height placeholder wrapper)
- Fixed deposit/withdraw tabs rendering blank due to stale `extra_field=` keyword argument
- Fixed 2-tuple vs 3-tuple return value mismatch in operation callbacks

---

## [1.0.0] — 2026-06-07 — Initial Release

### Added
- Single-file ATM prototype
- Basic login screen with username and password
- Customer registration with name, email, phone, PIN
- Deposit and withdrawal functionality
- SQLite database storage
- Transaction history view
- Admin login with hardcoded credentials

---

_Future releases will be tagged and documented here._
