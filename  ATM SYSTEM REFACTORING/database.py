# ============================================================
#  database.py — Models + DatabaseManager
# ============================================================

import sqlite3
import os
import shutil
import time
from dataclasses import dataclass
from typing import Optional
from config import DB_PATH, BACKUP_DIR, MIN_OPENING_BALANCE
from utils import hash_password, generate_account_number, logger, fmt_currency


# ═══════════════════════════════════════════════════════════════
#  DATA CLASSES
# ═══════════════════════════════════════════════════════════════

@dataclass
class User:
    user_id:         Optional[int]
    username:        str
    password_hash:   str
    full_name:       str
    email:           str
    phone:           str
    is_admin:        bool = False
    is_locked:       bool = False
    failed_attempts: int  = 0
    created_at:      str  = ""

    @property
    def display_name(self) -> str:
        return self.full_name or self.username


@dataclass
class Account:
    account_id:      Optional[int]
    user_id:         int
    account_number:  str
    account_type:    str
    balance:         float
    pin_hash:        str
    is_active:       bool  = True
    daily_withdrawn: float = 0.0
    last_txn_date:   str   = ""
    created_at:      str   = ""


@dataclass
class Transaction:
    txn_id:        Optional[int]
    account_id:    int
    txn_type:      str
    amount:        float
    balance_after: float
    description:   str = ""
    created_at:    str = ""
    reference:     str = ""


# ═══════════════════════════════════════════════════════════════
#  DATABASE MANAGER
# ═══════════════════════════════════════════════════════════════

class DatabaseManager:

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        os.makedirs(BACKUP_DIR, exist_ok=True)
        self._init_schema()
        self._seed_admin()

    # ── Connection ───────────────────────────────────────────
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    # ── Schema ───────────────────────────────────────────────
    def _init_schema(self):
        with self._connect() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
                username        TEXT UNIQUE NOT NULL,
                password_hash   TEXT NOT NULL,
                full_name       TEXT NOT NULL,
                email           TEXT UNIQUE NOT NULL,
                phone           TEXT NOT NULL,
                is_admin        INTEGER DEFAULT 0,
                is_locked       INTEGER DEFAULT 0,
                failed_attempts INTEGER DEFAULT 0,
                created_at      TEXT DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS accounts (
                account_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER NOT NULL REFERENCES users(user_id),
                account_number  TEXT UNIQUE NOT NULL,
                account_type    TEXT DEFAULT 'savings',
                balance         REAL DEFAULT 0.0,
                pin_hash        TEXT NOT NULL,
                is_active       INTEGER DEFAULT 1,
                daily_withdrawn REAL DEFAULT 0.0,
                last_txn_date   TEXT DEFAULT '',
                created_at      TEXT DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS transactions (
                txn_id        INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id    INTEGER NOT NULL REFERENCES accounts(account_id),
                txn_type      TEXT NOT NULL,
                amount        REAL NOT NULL,
                balance_after REAL NOT NULL,
                description   TEXT DEFAULT '',
                reference     TEXT DEFAULT '',
                created_at    TEXT DEFAULT (datetime('now','localtime'))
            );
            """)
        logger.info("Database schema initialised.")

    # ── Admin seed ───────────────────────────────────────────
    def _seed_admin(self):
        from config import ADMIN_USERNAME, ADMIN_PASSWORD
        with self._connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM users WHERE username=?", (ADMIN_USERNAME,)
            ).fetchone()
            if not exists:
                conn.execute("""
                    INSERT INTO users
                    (username, password_hash, full_name, email, phone, is_admin)
                    VALUES (?,?,?,?,?,1)
                """, (
                    ADMIN_USERNAME,
                    hash_password(ADMIN_PASSWORD),
                    "System Administrator",
                    "admin@mfbank.ng",
                    "08000000000",
                ))
                logger.info("Default admin account created.")

    # ══════════════════════════════════════════════════════════
    #  USER OPERATIONS
    # ══════════════════════════════════════════════════════════

    def create_user(self, username, password, full_name,
                    email, phone) -> tuple[bool, str, Optional[User]]:
        try:
            with self._connect() as conn:
                conn.execute("""
                    INSERT INTO users
                    (username, password_hash, full_name, email, phone)
                    VALUES (?,?,?,?,?)
                """, (username, hash_password(password), full_name, email, phone))
                uid = conn.execute(
                    "SELECT user_id FROM users WHERE username=?", (username,)
                ).fetchone()[0]
            user = self.get_user_by_id(uid)
            logger.info(f"User created: {username} (id={uid})")
            return True, "Account created successfully.", user
        except sqlite3.IntegrityError as e:
            msg = ("Username already taken." if "username" in str(e)
                   else "Email already registered.")
            return False, msg, None

    def create_admin(self, username: str, password_hash: str):
        try:
            with self._connect() as conn:
                conn.execute("""
                    INSERT INTO users
                    (username, password_hash, full_name, email, phone, is_admin)
                    VALUES (?,?,?,?,?,1)
                """, (username, password_hash,
                      "System Administrator",
                      "admin@mfbank.ng",
                      "08000000000"))
        except sqlite3.IntegrityError:
            pass

    def get_user_by_username(self, username: str) -> Optional[User]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username=?", (username,)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE user_id=?", (user_id,)
            ).fetchone()
        return self._row_to_user(row) if row else None

    def get_all_users(self) -> list[User]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM users ORDER BY created_at DESC"
            ).fetchall()
        return [self._row_to_user(r) for r in rows]

    def increment_failed_attempts(self, username: str, max_attempts: int):
        with self._connect() as conn:
            conn.execute("""
                UPDATE users SET failed_attempts = failed_attempts + 1
                WHERE username=?
            """, (username,))
            row = conn.execute(
                "SELECT failed_attempts FROM users WHERE username=?", (username,)
            ).fetchone()
            if row and row[0] >= max_attempts:
                conn.execute(
                    "UPDATE users SET is_locked=1 WHERE username=?", (username,)
                )
                logger.warning(
                    f"User '{username}' locked after {max_attempts} failed attempts.")

    def reset_failed_attempts(self, username: str):
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET failed_attempts=0 WHERE username=?", (username,)
            )

    def lock_user(self, username: str):
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET is_locked=1 WHERE username=?", (username,))
        logger.warning(f"User '{username}' locked by admin.")

    def unlock_user(self, username: str):
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET is_locked=0, failed_attempts=0 WHERE username=?",
                (username,))
        logger.info(f"User '{username}' unlocked by admin.")

    def update_user_password(self, username: str, new_hash: str):
        with self._connect() as conn:
            conn.execute(
                "UPDATE users SET password_hash=? WHERE username=?",
                (new_hash, username)
            )
        logger.info(f"Password updated for user '{username}'.")

    def _row_to_user(self, row) -> User:
        return User(
            user_id=row["user_id"],
            username=row["username"],
            password_hash=row["password_hash"],
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            is_admin=bool(row["is_admin"]),
            is_locked=bool(row["is_locked"]),
            failed_attempts=row["failed_attempts"],
            created_at=row["created_at"],
        )

    # ══════════════════════════════════════════════════════════
    #  ACCOUNT OPERATIONS
    # ══════════════════════════════════════════════════════════

    def create_account(self, user_id: int, pin: str,
                       account_type: str = "savings",
                       opening_balance: float = 0.0
                       ) -> tuple[bool, str, Optional[Account]]:
        try:
            acc_no = generate_account_number()
            with self._connect() as conn:
                conn.execute("""
                    INSERT INTO accounts
                    (user_id, account_number, account_type, balance, pin_hash)
                    VALUES (?,?,?,?,?)
                """, (user_id, acc_no, account_type,
                      opening_balance, hash_password(pin)))
                aid = conn.execute(
                    "SELECT account_id FROM accounts WHERE account_number=?",
                    (acc_no,)
                ).fetchone()[0]
            account = self.get_account_by_id(aid)
            logger.info(f"Account created: {acc_no} (user_id={user_id})")
            return True, "Account created successfully.", account
        except sqlite3.IntegrityError as e:
            return False, f"Account creation failed: {e}", None

    def get_account_by_number(self, acc_no: str) -> Optional[Account]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM accounts WHERE account_number=?", (acc_no,)
            ).fetchone()
        return self._row_to_account(row) if row else None

    def get_account_by_id(self, account_id: int) -> Optional[Account]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM accounts WHERE account_id=?", (account_id,)
            ).fetchone()
        return self._row_to_account(row) if row else None

    def get_accounts_for_user(self, user_id: int) -> list[Account]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM accounts WHERE user_id=?", (user_id,)
            ).fetchall()
        return [self._row_to_account(r) for r in rows]

    def get_all_accounts(self) -> list[Account]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM accounts ORDER BY created_at DESC"
            ).fetchall()
        return [self._row_to_account(r) for r in rows]

    def update_balance(self, account_id: int, new_balance: float,
                       daily_withdrawn: float = None):
        today = time.strftime("%Y-%m-%d")
        with self._connect() as conn:
            if daily_withdrawn is not None:
                conn.execute("""
                    UPDATE accounts SET balance=?, daily_withdrawn=?,
                    last_txn_date=? WHERE account_id=?
                """, (new_balance, daily_withdrawn, today, account_id))
            else:
                conn.execute("""
                    UPDATE accounts SET balance=?, last_txn_date=?
                    WHERE account_id=?
                """, (new_balance, today, account_id))

    def transfer(self, from_account_id: int, to_account_number: str,
                 amount: float) -> tuple[bool, str]:
        to_acc = self.get_account_by_number(to_account_number)
        if not to_acc:
            return False, "Destination account number not found."
        if not to_acc.is_active:
            return False, "Destination account is inactive."
        from_acc = self.get_account_by_id(from_account_id)
        if not from_acc:
            return False, "Source account not found."
        if from_acc.account_number == to_account_number:
            return False, "Cannot transfer to the same account."
        if amount > from_acc.balance:
            return False, "Insufficient funds."
        from config import MAX_WITHDRAWAL
        if amount > MAX_WITHDRAWAL:
            return False, f"Transfer limit is {fmt_currency(MAX_WITHDRAWAL)}."

        new_from_bal = from_acc.balance - amount
        new_to_bal   = to_acc.balance   + amount

        self.update_balance(from_acc.account_id, new_from_bal)
        self.update_balance(to_acc.account_id,   new_to_bal)

        desc_out = f"Transfer to {to_account_number}"
        desc_in  = f"Transfer from {from_acc.account_number}"
        self.record_transaction(from_acc.account_id, "transfer",
                                amount, new_from_bal, desc_out)
        self.record_transaction(to_acc.account_id, "transfer",
                                amount, new_to_bal, desc_in)
        logger.info(
            f"Transfer of {fmt_currency(amount)} from "
            f"{from_acc.account_number} to {to_account_number}")
        return True, f"Transfer of {fmt_currency(amount)} successful."

    def deactivate_account(self, account_id: int):
        with self._connect() as conn:
            conn.execute(
                "UPDATE accounts SET is_active=0 WHERE account_id=?",
                (account_id,))

    def reactivate_account(self, account_id: int):
        with self._connect() as conn:
            conn.execute(
                "UPDATE accounts SET is_active=1 WHERE account_id=?",
                (account_id,))

    def _row_to_account(self, row) -> Account:
        return Account(
            account_id=row["account_id"],
            user_id=row["user_id"],
            account_number=row["account_number"],
            account_type=row["account_type"],
            balance=row["balance"],
            pin_hash=row["pin_hash"],
            is_active=bool(row["is_active"]),
            daily_withdrawn=row["daily_withdrawn"],
            last_txn_date=row["last_txn_date"],
            created_at=row["created_at"],
        )

    # ══════════════════════════════════════════════════════════
    #  TRANSACTION OPERATIONS
    # ══════════════════════════════════════════════════════════

    def record_transaction(self, account_id: int, txn_type: str,
                           amount: float, balance_after: float,
                           description: str = "",
                           reference: str = "") -> Transaction:
        import random, string
        ref = reference or "".join(
            random.choices(string.ascii_uppercase + string.digits, k=10))
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO transactions
                (account_id, txn_type, amount, balance_after, description, reference)
                VALUES (?,?,?,?,?,?)
            """, (account_id, txn_type, amount, balance_after, description, ref))
            tid = conn.execute(
                "SELECT last_insert_rowid()").fetchone()[0]
            row = conn.execute(
                "SELECT * FROM transactions WHERE txn_id=?", (tid,)
            ).fetchone()
        return self._row_to_txn(row)

    def get_transactions(self, account_id: int,
                         txn_type: str = None,
                         search: str = None,
                         limit: int = 100) -> list[Transaction]:
        query  = "SELECT * FROM transactions WHERE account_id=?"
        params: list = [account_id]
        if txn_type and txn_type != "all":
            query += " AND txn_type=?"
            params.append(txn_type)
        if search:
            query += " AND (description LIKE ? OR reference LIKE ?)"
            params += [f"%{search}%", f"%{search}%"]
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_txn(r) for r in rows]

    def get_all_transactions(self, txn_type=None, search=None,
                             limit=500) -> list[Transaction]:
        query  = "SELECT * FROM transactions WHERE 1=1"
        params: list = []
        if txn_type and txn_type != "all":
            query += " AND txn_type=?"
            params.append(txn_type)
        if search:
            query += " AND (description LIKE ? OR reference LIKE ?)"
            params += [f"%{search}%", f"%{search}%"]
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_txn(r) for r in rows]

    def _row_to_txn(self, row) -> Transaction:
        return Transaction(
            txn_id=row["txn_id"],
            account_id=row["account_id"],
            txn_type=row["txn_type"],
            amount=row["amount"],
            balance_after=row["balance_after"],
            description=row["description"],
            reference=row["reference"],
            created_at=row["created_at"],
        )

    # ══════════════════════════════════════════════════════════
    #  STATISTICS
    # ══════════════════════════════════════════════════════════

    def get_statistics(self) -> dict:
        with self._connect() as conn:
            stats = {}
            stats["total_users"]       = conn.execute(
                "SELECT COUNT(*) FROM users WHERE is_admin=0").fetchone()[0]
            stats["locked_users"]      = conn.execute(
                "SELECT COUNT(*) FROM users WHERE is_locked=1").fetchone()[0]
            stats["total_accounts"]    = conn.execute(
                "SELECT COUNT(*) FROM accounts").fetchone()[0]
            stats["active_accounts"]   = conn.execute(
                "SELECT COUNT(*) FROM accounts WHERE is_active=1").fetchone()[0]
            stats["total_balance"]     = conn.execute(
                "SELECT COALESCE(SUM(balance),0) FROM accounts").fetchone()[0]
            stats["total_txns"]        = conn.execute(
                "SELECT COUNT(*) FROM transactions").fetchone()[0]
            stats["total_deposits"]    = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE txn_type='deposit'"
            ).fetchone()[0]
            stats["total_withdrawals"] = conn.execute(
                "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE txn_type='withdrawal'"
            ).fetchone()[0]
            stats["today_txns"]        = conn.execute(
                "SELECT COUNT(*) FROM transactions WHERE DATE(created_at)=DATE('now','localtime')"
            ).fetchone()[0]
        return stats

    # ══════════════════════════════════════════════════════════
    #  BACKUP
    # ══════════════════════════════════════════════════════════

    def backup(self) -> tuple[bool, str]:
        try:
            ts   = time.strftime("%Y%m%d_%H%M%S")
            dest = os.path.join(BACKUP_DIR, f"atm_backup_{ts}.db")
            shutil.copy2(self.db_path, dest)
            logger.info(f"Database backed up to {dest}")
            return True, dest
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False, str(e)

    def list_backups(self) -> list[str]:
        try:
            files = sorted(
                [f for f in os.listdir(BACKUP_DIR) if f.endswith(".db")],
                reverse=True)
            return [os.path.join(BACKUP_DIR, f) for f in files]
        except Exception:
            return []

    def restore_backup(self, backup_path: str) -> tuple[bool, str]:
        try:
            shutil.copy2(backup_path, self.db_path)
            logger.info(f"Database restored from {backup_path}")
            return True, "Database restored successfully."
        except Exception as e:
            logger.error(f"Restore failed: {e}")
            return False, str(e)