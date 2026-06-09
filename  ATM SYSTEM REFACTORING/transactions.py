# ============================================================
#  transactions.py — Transaction history panel with filter/search
# ============================================================

import customtkinter as ctk
import time
from config import *
from utils import flash, fmt_currency
from database import DatabaseManager, Account, Transaction


TXN_ICONS = {
    "deposit":    ("💰  Deposit",    SUCCESS),
    "withdrawal": ("🏧  Withdrawal", DANGER),
    "enquiry":    ("📋  Enquiry",    ACCENT),
    "transfer":   ("↔  Transfer",   WARNING),
}


class TransactionPanel(ctk.CTkFrame):
    """
    Self-contained transaction history widget.
    Embeds inside the DashboardScreen's scrollable area.
    """

    def __init__(self, master, db: DatabaseManager, account: Account):
        super().__init__(master, fg_color=CARD_BG,
                         corner_radius=20, border_width=1,
                         border_color=BORDER)
        self.db      = db
        self.account = account
        self._build()
        self.refresh()

    def _build(self):
        # ── Title row ────────────────────────────────────────
        title_row = ctk.CTkFrame(self, fg_color="transparent")
        title_row.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(title_row, text="RECENT TRANSACTIONS",
                     font=("Helvetica", 11, "bold"),
                     text_color=TEXT_DIM).pack(side="left")
        ctk.CTkButton(title_row, text="⟳ Refresh",
                      width=80, height=24, corner_radius=8,
                      font=("Helvetica", 10),
                      fg_color="#1E2D4A", hover_color="#2A3D5A",
                      command=self.refresh).pack(side="right")

        # ── Filter + Search row ──────────────────────────────
        ctrl = ctk.CTkFrame(self, fg_color="transparent")
        ctrl.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(ctrl, text="Filter:",
                     font=("Helvetica", 11), text_color=TEXT_DIM
                     ).pack(side="left")

        self._filter_var = ctk.StringVar(value="all")
        filter_opts = ["all", "deposit", "withdrawal", "enquiry"]
        self._filter_menu = ctk.CTkOptionMenu(
            ctrl, values=filter_opts,
            variable=self._filter_var,
            width=120, height=28,
            font=("Helvetica", 11),
            fg_color="#152238", button_color="#1E3050",
            dropdown_fg_color=CARD_BG,
            command=lambda _: self.refresh()
        )
        self._filter_menu.pack(side="left", padx=(6, 12))

        ctk.CTkLabel(ctrl, text="Search:",
                     font=("Helvetica", 11),
                     text_color=TEXT_DIM).pack(side="left")

        self._search_var = ctk.StringVar()
        self._search_var.trace_add("write", lambda *a: self.refresh())
        ctk.CTkEntry(ctrl, textvariable=self._search_var,
                     placeholder_text="ref / description",
                     width=160, height=28,
                     font=("Helvetica", 11),
                     fg_color="#0A1020",
                     border_color=BORDER).pack(side="left", padx=4)

        # ── Scrollable list ──────────────────────────────────
        self._list = ctk.CTkScrollableFrame(
            self, fg_color="transparent", height=200)
        self._list.pack(fill="both", expand=True, padx=10, pady=(0, 12))

        # ── Empty label ──────────────────────────────────────
        self._empty_lbl = ctk.CTkLabel(
            self._list, text="No transactions found.",
            font=("Helvetica", 12), text_color=TEXT_DIM)

    def refresh(self):
        # Clear list
        for w in self._list.winfo_children():
            w.destroy()

        txn_type = self._filter_var.get()
        search   = self._search_var.get().strip() or None
        txns     = self.db.get_transactions(
            self.account.account_id,
            txn_type=txn_type,
            search=search,
            limit=100,
        )

        if not txns:
            ctk.CTkLabel(self._list, text="No transactions found.",
                         font=("Helvetica", 12),
                         text_color=TEXT_DIM).pack(pady=20)
            return

        for txn in txns:
            self._render_row(txn)

    def add_live_row(self, txn: Transaction):
        """Immediately prepend a new row without re-fetching DB."""
        self._render_row(txn, prepend=True)

    def _render_row(self, txn: Transaction, prepend=False):
        label, color = TXN_ICONS.get(
            txn.txn_type, (txn.txn_type.title(), TEXT_DIM))

        row = ctk.CTkFrame(self._list, fg_color="#101828", corner_radius=8)
        existing = self._list.winfo_children()
        row.pack(fill="x", pady=3, padx=4)
        if prepend and existing:
            row.lift(existing[0])   # move new row above oldest visible row

        # Timestamp
        ctk.CTkLabel(row, text=f"[{txn.created_at[-8:]}]",
                     font=("Courier", 10), text_color=TEXT_DIM,
                     width=64).pack(side="left", padx=(8, 4), pady=6)

        # Type
        ctk.CTkLabel(row, text=label,
                     font=("Helvetica", 11, "bold"),
                     text_color=color, width=110).pack(side="left")

        # Description
        desc = txn.description[:28] + "…" if len(txn.description) > 30 else txn.description
        ctk.CTkLabel(row, text=desc,
                     font=("Helvetica", 11),
                     text_color="white").pack(side="left", padx=6)

        # Amount
        sign = "+" if txn.txn_type == "deposit" else (
               "-" if txn.txn_type == "withdrawal" else "")
        ctk.CTkLabel(row,
                     text=f"{sign}{fmt_currency(txn.amount)}",
                     font=("Courier", 11), text_color=color,
                     width=120).pack(side="right", padx=4)

        # Balance after
        ctk.CTkLabel(row, text=f"Bal: {fmt_currency(txn.balance_after)}",
                     font=("Courier", 10), text_color=GOLD,
                     width=140).pack(side="right", padx=4)


# ═══════════════════════════════════════════════════════════════
#  TRANSACTION LOGIC (deposit / withdraw / enquiry)
# ═══════════════════════════════════════════════════════════════

class TransactionManager:
    """Handles deposit / withdrawal business rules."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def deposit(self, account: Account,
                amount: float, description: str = "Cash deposit"
                ) -> tuple[bool, str, Account, Transaction | None]:
        new_bal = account.balance + amount
        self.db.update_balance(account.account_id, new_bal)
        txn = self.db.record_transaction(
            account.account_id, "deposit", amount, new_bal, description)
        account.balance = new_bal
        return True, f"Deposit of {fmt_currency(amount)} successful.", account, txn

    def withdraw(self, account: Account,
                 amount: float, description: str = "Cash withdrawal"
                 ) -> tuple[bool, str, Account, Transaction | None]:

        if amount > account.balance:
            return False, "Insufficient funds.", account, None

        if amount > MAX_WITHDRAWAL:
            return False, (f"Single withdrawal limit is "
                           f"{fmt_currency(MAX_WITHDRAWAL)}."), account, None

        # Reset daily limit if new day
        today = time.strftime("%Y-%m-%d")
        daily = account.daily_withdrawn if account.last_txn_date == today else 0.0

        if daily + amount > DAILY_WITHDRAWAL_LIMIT:
            remaining = DAILY_WITHDRAWAL_LIMIT - daily
            return False, (f"Daily withdrawal limit reached. "
                           f"Remaining today: {fmt_currency(remaining)}."), account, None

        new_bal  = account.balance - amount
        new_daily = daily + amount
        self.db.update_balance(account.account_id, new_bal, new_daily)
        txn = self.db.record_transaction(
            account.account_id, "withdrawal", amount, new_bal, description)
        account.balance       = new_bal
        account.daily_withdrawn = new_daily
        account.last_txn_date = today
        return True, f"Withdrawal of {fmt_currency(amount)} successful.", account, txn

    def enquiry(self, account: Account) -> Transaction:
        txn = self.db.record_transaction(
            account.account_id, "enquiry", 0.0,
            account.balance, "Balance enquiry")
        return txn