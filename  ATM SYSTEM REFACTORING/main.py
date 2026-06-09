# ============================================================
#  main.py — ATM Application entry point
# ============================================================

import customtkinter as ctk
from tkinter import messagebox
from config import *
from database import DatabaseManager, User, Account
from auth import (
    LoginScreen, RegisterScreen, PINVerifyScreen,
    AdminLoginScreen, ForgotUsernameScreen, ForgotPasswordScreen,
)
from utils import (logger, fmt_currency, validate_amount,
                   fmt_timestamp, hash_password)
from transactions import TransactionManager, TransactionPanel


# ═══════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════

def _section_label(parent, text):
    ctk.CTkLabel(parent, text=text,
                 font=("Helvetica", 11, "bold"),
                 text_color=TEXT_DIM).pack(anchor="w", padx=4, pady=(10, 2))


def _divider(parent):
    ctk.CTkFrame(parent, height=1, fg_color=BORDER).pack(
        fill="x", pady=6)


# ═══════════════════════════════════════════════════════════════
#  ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════

class AdminDashboard(ctk.CTkFrame):
    """Full admin panel — overview stats + searchable user table."""

    def __init__(self, master, db: DatabaseManager, admin_user, on_logout):
        super().__init__(master, fg_color="transparent")
        self.db         = db
        self.admin_user = admin_user
        self.on_logout  = on_logout
        self._build()

    # ── Build ────────────────────────────────────────────────
    def _build(self):
        # ── Fixed top bar ────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color=CARD_BG,
                              corner_radius=0, border_width=0)
        topbar.pack(fill="x", padx=0, pady=0)

        left_top = ctk.CTkFrame(topbar, fg_color="transparent")
        left_top.pack(side="left", padx=20, pady=10)
        ctk.CTkLabel(left_top, text="🔑  Admin Panel",
                     font=("Georgia", 20, "bold"),
                     text_color=WARNING).pack(side="left", padx=(0, 14))
        ctk.CTkLabel(left_top,
                     text=f"Signed in as: {self.admin_user.username}",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(side="left")

        ctk.CTkButton(topbar, text="⏏  Logout",
                      width=110, height=32, corner_radius=8,
                      fg_color=DANGER, hover_color="#CC3333",
                      font=("Helvetica", 12, "bold"),
                      command=self.on_logout).pack(
            side="right", padx=20, pady=10)

        # ── Tab row ──────────────────────────────────────────
        tab_bar = ctk.CTkFrame(self, fg_color="#0D1525",
                               corner_radius=0)
        tab_bar.pack(fill="x")

        self._tab_btns = {}
        self._tab_content = ctk.CTkFrame(self, fg_color="transparent")
        self._tab_content.pack(fill="both", expand=True)

        for name, icon in [("Overview", "📊"),
                            ("Users",    "👥"),
                            ("Transactions", "💳")]:
            btn = ctk.CTkButton(
                tab_bar, text=f"{icon}  {name}",
                width=150, height=34, corner_radius=0,
                fg_color="transparent",
                hover_color="#1A2840",
                font=("Helvetica", 12),
                command=lambda n=name: self._switch_tab(n))
            btn.pack(side="left", padx=2, pady=4)
            self._tab_btns[name] = btn

        self._switch_tab("Overview")

    def _switch_tab(self, name):
        for n, b in self._tab_btns.items():
            b.configure(
                fg_color=ACCENT if n == name else "transparent",
                text_color=BG_DARK if n == name else "white")
        for w in self._tab_content.winfo_children():
            w.destroy()
        {"Overview": self._tab_overview,
         "Users":    self._tab_users,
         "Transactions": self._tab_transactions}[name]()

    # ── Tab: Overview ────────────────────────────────────────
    def _tab_overview(self):
        scroll = ctk.CTkScrollableFrame(
            self._tab_content, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=16)

        stats = self.db.get_statistics()

        # ── Stat cards grid ──────────────────────────────────
        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 16))
        grid.columnconfigure((0, 1, 2), weight=1)

        def stat_card(parent, row, col, icon, label, value, color):
            card = ctk.CTkFrame(parent, fg_color=CARD_BG,
                                corner_radius=14, border_width=1,
                                border_color=BORDER)
            card.grid(row=row, column=col,
                      padx=6, pady=6, sticky="nsew")
            ctk.CTkLabel(card, text=icon,
                         font=("Helvetica", 28)).pack(pady=(14, 2))
            ctk.CTkLabel(card, text=str(value),
                         font=("Courier", 22, "bold"),
                         text_color=color).pack()
            ctk.CTkLabel(card, text=label,
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM).pack(pady=(2, 14))

        cards = [
            (0, 0, "👤", "Total Customers",    stats.get("total_users", 0),       ACCENT),
            (0, 1, "🔒", "Locked Accounts",    stats.get("locked_users", 0),      DANGER),
            (0, 2, "🏦", "Total Accounts",     stats.get("total_accounts", 0),    SUCCESS),
            (1, 0, "✅", "Active Accounts",    stats.get("active_accounts", 0),   SUCCESS),
            (1, 1, "💳", "Total Transactions", stats.get("total_txns", 0),        WARNING),
            (1, 2, "📅", "Today's Txns",       stats.get("today_txns", 0),        ACCENT),
        ]
        for r, c, ico, lbl, val, clr in cards:
            stat_card(grid, r, c, ico, lbl, val, clr)

        # ── Financial summary ────────────────────────────────
        fin = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                           corner_radius=14, border_width=1,
                           border_color=BORDER)
        fin.pack(fill="x", pady=8)
        inner = ctk.CTkFrame(fin, fg_color="transparent")
        inner.pack(padx=28, pady=20, fill="x")
        ctk.CTkLabel(inner, text="💰  Financial Summary",
                     font=("Helvetica", 13, "bold"),
                     text_color=GOLD).pack(anchor="w", pady=(0, 10))

        fin_rows = [
            ("Total Deposits",    fmt_currency(stats.get("total_deposits", 0)),    SUCCESS),
            ("Total Withdrawals", fmt_currency(stats.get("total_withdrawals", 0)), DANGER),
            ("Total Balance (all accounts)",
             fmt_currency(stats.get("total_balance", 0)), GOLD),
        ]
        for lbl, val, clr in fin_rows:
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=lbl,
                         font=("Helvetica", 12),
                         text_color=TEXT_DIM).pack(side="left")
            ctk.CTkLabel(row, text=val,
                         font=("Courier", 13, "bold"),
                         text_color=clr).pack(side="right")

        # ── Quick actions ────────────────────────────────────
        acts = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                            corner_radius=14, border_width=1,
                            border_color=BORDER)
        acts.pack(fill="x", pady=8)
        inner2 = ctk.CTkFrame(acts, fg_color="transparent")
        inner2.pack(padx=28, pady=20, fill="x")
        ctk.CTkLabel(inner2, text="⚡  Quick Actions",
                     font=("Helvetica", 13, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 10))
        btn_row = ctk.CTkFrame(inner2, fg_color="transparent")
        btn_row.pack(fill="x")
        ctk.CTkButton(btn_row, text="🗄  Backup DB",
                      width=140, height=36, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=self._backup_db).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row, text="🔄  Refresh Stats",
                      width=140, height=36, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=lambda: self._switch_tab("Overview")
                      ).pack(side="left", padx=(0, 10))

    def _backup_db(self):
        ok, msg = self.db.backup()
        messagebox.showinfo("Backup", msg if ok else f"Failed: {msg}")

    # ── Tab: Users ───────────────────────────────────────────
    def _tab_users(self):
        outer = ctk.CTkFrame(self._tab_content, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=24, pady=16)

        # ── Search bar ───────────────────────────────────────
        ctrl = ctk.CTkFrame(outer, fg_color=CARD_BG,
                            corner_radius=12, border_width=1,
                            border_color=BORDER)
        ctrl.pack(fill="x", pady=(0, 10))
        inner = ctk.CTkFrame(ctrl, fg_color="transparent")
        inner.pack(padx=16, pady=10, fill="x")

        ctk.CTkLabel(inner, text="🔍  Search Users:",
                     font=("Helvetica", 12), text_color=TEXT_DIM
                     ).pack(side="left")
        self._user_search = ctk.CTkEntry(
            inner, placeholder_text="name / username / email / phone",
            width=280, height=32, font=("Helvetica", 12),
            fg_color="#0A1020", border_color=BORDER)
        self._user_search.pack(side="left", padx=8)
        self._user_search.bind("<KeyRelease>",
                               lambda e: self._render_user_table())

        ctk.CTkButton(inner, text="⟳ Refresh",
                      width=90, height=32, corner_radius=8,
                      font=("Helvetica", 11),
                      fg_color="#1E2D4A", hover_color="#2A3D5A",
                      command=self._render_user_table).pack(side="left")

        # ── Column headers ───────────────────────────────────
        HDR_BG = "#0D1A2E"
        hdr_bar = ctk.CTkFrame(outer, fg_color=HDR_BG,
                               corner_radius=8)
        hdr_bar.pack(fill="x", pady=(0, 2))
        cols = [
            ("#",           40),  ("Full Name",    160),
            ("Username",    110), ("Email",        180),
            ("Phone",       120), ("Acct No.",     115),
            ("Type",         80), ("Balance",      110),
            ("Status",       80), ("Actions",       80),
        ]
        for lbl, w in cols:
            ctk.CTkLabel(hdr_bar, text=lbl,
                         width=w,
                         font=("Helvetica", 11, "bold"),
                         text_color=ACCENT).pack(side="left", padx=3, pady=6)

        # ── Scrollable table body ────────────────────────────
        self._user_list = ctk.CTkScrollableFrame(
            outer, fg_color="transparent")
        self._user_list.pack(fill="both", expand=True)

        self._render_user_table()

    def _render_user_table(self):
        for w in self._user_list.winfo_children():
            w.destroy()

        search = ""
        try:
            search = self._user_search.get().strip().lower()
        except Exception:
            pass

        users    = self.db.get_all_users()
        accounts = self.db.get_all_accounts()

        # Map user_id → first account
        acct_map: dict[int, Account] = {}
        for a in accounts:
            if a.user_id not in acct_map:
                acct_map[a.user_id] = a

        # Filter
        if search:
            users = [u for u in users if (
                search in u.full_name.lower() or
                search in u.username.lower() or
                search in u.email.lower() or
                search in u.phone)]

        # Skip admin rows
        customers = [u for u in users if not u.is_admin]

        if not customers:
            ctk.CTkLabel(self._user_list,
                         text="No users found.",
                         font=("Helvetica", 12),
                         text_color=TEXT_DIM).pack(pady=24)
            return

        for idx, user in enumerate(customers, 1):
            acc  = acct_map.get(user.user_id)
            self._render_user_row(idx, user, acc)

    def _render_user_row(self, idx: int, user: User,
                         acc: Account | None):
        even         = idx % 2 == 0
        is_locked    = user.is_locked
        row_bg       = "#1A0A0A" if is_locked else ("#0F1E30" if even else "#0A1525")

        row = ctk.CTkFrame(self._user_list, fg_color=row_bg,
                           corner_radius=6,
                           border_width=1 if is_locked else 0,
                           border_color=DANGER if is_locked else row_bg)
        row.pack(fill="x", pady=2, padx=2)

        status_txt   = "🔒 LOCKED" if is_locked else "✅ Active"
        status_color = DANGER     if is_locked else SUCCESS
        acc_no   = acc.account_number  if acc else "—"
        acc_type = acc.account_type.title() if acc else "—"
        balance  = fmt_currency(acc.balance) if acc else "—"
        bal_clr  = (DANGER if acc and acc.balance == 0 else SUCCESS) if acc else TEXT_DIM

        cells = [
            (str(idx),       40,  TEXT_DIM, "Courier"),
            (user.full_name, 155, "white",  "Helvetica"),
            (user.username,  105, ACCENT,   "Courier"),
            (user.email,     175, TEXT_DIM, "Helvetica"),
            (user.phone,     115, "white",  "Courier"),
            (acc_no,         110, GOLD,     "Courier"),
            (acc_type,        75, TEXT_DIM, "Helvetica"),
            (balance,        105, bal_clr,  "Courier"),
        ]
        for text, width, color, fn in cells:
            ctk.CTkLabel(row, text=text, width=width,
                         font=(fn, 11), text_color=color,
                         anchor="w").pack(side="left", padx=3, pady=7)

        # Status badge
        ctk.CTkLabel(row, text=status_txt, width=85,
                     font=("Helvetica", 10, "bold"),
                     text_color=status_color).pack(side="left", padx=3)

        # Manage button — opens full modal
        ctk.CTkButton(
            row, text="⚙ Manage",
            width=85, height=26, corner_radius=6,
            font=("Helvetica", 10, "bold"),
            fg_color=DANGER if is_locked else "#1E2D4A",
            hover_color="#CC2222" if is_locked else "#2A3D5A",
            command=lambda u=user, a=acc: self._open_lock_modal(u, a)
        ).pack(side="left", padx=6)

    # ── Lock management modal ────────────────────────────────
    def _open_lock_modal(self, user: User, acc: Account | None):
        """
        Full-featured modal with:
          • User info summary
          • Lock with reason + optional account deactivation
          • Unlock with re-activation
          • Failed-attempt counter reset
        """
        modal = ctk.CTkToplevel(self)
        modal.title("Manage User Account")
        modal.geometry("500x560")
        modal.resizable(False, False)
        modal.configure(fg_color=BG_DARK)
        modal.grab_set()          # block background
        modal.focus_force()

        # ── Header ───────────────────────────────────────────
        hdr = ctk.CTkFrame(modal, fg_color=CARD_BG,
                           corner_radius=0, border_width=0)
        hdr.pack(fill="x")
        ctk.CTkLabel(hdr,
                     text="⚙  Account Management",
                     font=("Georgia", 18, "bold"),
                     text_color=WARNING).pack(side="left", padx=20, pady=14)
        ctk.CTkButton(hdr, text="✕ Close",
                      width=80, height=28, corner_radius=8,
                      fg_color="#1E2D4A", hover_color=DANGER,
                      font=("Helvetica", 11),
                      command=modal.destroy).pack(side="right", padx=14)

        scroll = ctk.CTkScrollableFrame(modal, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=12)

        # ── User info card ───────────────────────────────────
        info = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                            corner_radius=14, border_width=1,
                            border_color=BORDER)
        info.pack(fill="x", pady=(0, 12))
        ig = ctk.CTkFrame(info, fg_color="transparent")
        ig.pack(padx=20, pady=16, fill="x")

        ctk.CTkLabel(ig, text="👤  User Information",
                     font=("Helvetica", 12, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 8))

        def info_row(label, value, color="white"):
            r = ctk.CTkFrame(ig, fg_color="transparent")
            r.pack(fill="x", pady=2)
            ctk.CTkLabel(r, text=label, width=140,
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM, anchor="w").pack(side="left")
            ctk.CTkLabel(r, text=value,
                         font=("Helvetica", 11, "bold"),
                         text_color=color, anchor="w").pack(side="left")

        info_row("Full Name:",     user.full_name)
        info_row("Username:",      user.username,  ACCENT)
        info_row("Email:",         user.email)
        info_row("Phone:",         user.phone)
        info_row("Joined:",        user.created_at[:10] if user.created_at else "—")
        info_row("Failed Logins:", str(user.failed_attempts),
                 DANGER if user.failed_attempts > 0 else SUCCESS)
        if acc:
            info_row("Account No.:", acc.account_number,     GOLD)
            info_row("Account Type:", acc.account_type.title())
            info_row("Balance:",      fmt_currency(acc.balance), SUCCESS)
            info_row("Acct Status:",
                     "Active" if acc.is_active else "Inactive",
                     SUCCESS if acc.is_active else DANGER)

        # Current lock status banner
        status_bg    = "#2A0A0A" if user.is_locked else "#0A1A0A"
        status_txt   = "🔒  This account is currently LOCKED" if user.is_locked \
                       else "✅  This account is currently ACTIVE"
        status_color = DANGER if user.is_locked else SUCCESS
        banner = ctk.CTkFrame(scroll, fg_color=status_bg,
                              corner_radius=10, border_width=1,
                              border_color=status_color)
        banner.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(banner, text=status_txt,
                     font=("Helvetica", 12, "bold"),
                     text_color=status_color).pack(pady=10)

        # ── Feedback label ───────────────────────────────────
        feedback = ctk.CTkLabel(scroll, text=" ",
                                font=("Helvetica", 11),
                                text_color=SUCCESS, wraplength=440)
        feedback.pack(pady=(0, 6))

        # ── LOCK section (shown only when active) ────────────
        if not user.is_locked:
            lock_card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                                     corner_radius=14, border_width=1,
                                     border_color="#3A1A1A")
            lock_card.pack(fill="x", pady=(0, 10))
            lc = ctk.CTkFrame(lock_card, fg_color="transparent")
            lc.pack(padx=20, pady=16, fill="x")

            ctk.CTkLabel(lc, text="🔒  Lock This Account",
                         font=("Helvetica", 12, "bold"),
                         text_color=DANGER).pack(anchor="w", pady=(0, 6))
            ctk.CTkLabel(lc,
                         text="The user will not be able to log in until unlocked.",
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM).pack(anchor="w", pady=(0, 8))

            ctk.CTkLabel(lc, text="Reason for locking (optional):",
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM).pack(anchor="w")
            reason_entry = ctk.CTkEntry(
                lc, placeholder_text="e.g. Suspicious activity, customer request…",
                height=36, font=("Helvetica", 12),
                fg_color="#0A1020", border_color=BORDER)
            reason_entry.pack(fill="x", pady=(4, 10))

            # Optional account deactivation
            deact_var = ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(lc,
                            text="Also deactivate bank account (blocks all transactions)",
                            variable=deact_var,
                            font=("Helvetica", 11),
                            text_color=WARNING,
                            checkbox_width=18, checkbox_height=18,
                            border_color=WARNING,
                            hover_color=DANGER).pack(anchor="w", pady=(0, 12))

            def do_lock():
                reason = reason_entry.get().strip() or "No reason given"
                self.db.lock_user(user.username)
                if deact_var.get() and acc:
                    self.db.deactivate_account(acc.account_id)
                    logger.info(
                        f"Admin deactivated account {acc.account_number} "
                        f"for user '{user.username}'.")
                logger.info(
                    f"Admin locked user '{user.username}'. Reason: {reason}")
                feedback.configure(
                    text=f"✔  '{user.username}' has been locked.\nReason: {reason}",
                    text_color=DANGER)
                # Disable lock button to prevent double-click
                lock_btn.configure(state="disabled",
                                   text="🔒 Locked",
                                   fg_color="#3A0A0A")
                # Rebuild table in background
                self.after(400, self._render_user_table)

            lock_btn = ctk.CTkButton(
                lc, text="🔒  Lock Account",
                height=40, corner_radius=10,
                font=("Helvetica", 13, "bold"),
                fg_color=DANGER, hover_color="#AA1111",
                text_color="white",
                command=do_lock)
            lock_btn.pack(fill="x")

        # ── UNLOCK section (shown only when locked) ──────────
        if user.is_locked:
            unlock_card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                                       corner_radius=14, border_width=1,
                                       border_color="#0A3A1A")
            unlock_card.pack(fill="x", pady=(0, 10))
            uc = ctk.CTkFrame(unlock_card, fg_color="transparent")
            uc.pack(padx=20, pady=16, fill="x")

            ctk.CTkLabel(uc, text="🔓  Unlock This Account",
                         font=("Helvetica", 12, "bold"),
                         text_color=SUCCESS).pack(anchor="w", pady=(0, 6))
            ctk.CTkLabel(uc,
                         text="The user will be able to log in again immediately.",
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM).pack(anchor="w", pady=(0, 8))

            react_var = ctk.BooleanVar(value=True)
            if acc and not acc.is_active:
                ctk.CTkCheckBox(uc,
                                text="Also reactivate bank account",
                                variable=react_var,
                                font=("Helvetica", 11),
                                text_color=SUCCESS,
                                checkbox_width=18, checkbox_height=18,
                                border_color=SUCCESS,
                                hover_color=SUCCESS).pack(
                    anchor="w", pady=(0, 12))

            def do_unlock():
                self.db.unlock_user(user.username)
                if react_var.get() and acc and not acc.is_active:
                    self.db.reactivate_account(acc.account_id)
                    logger.info(
                        f"Admin reactivated account {acc.account_number}.")
                logger.info(
                    f"Admin unlocked user '{user.username}'.")
                feedback.configure(
                    text=f"✔  '{user.username}' has been unlocked successfully.",
                    text_color=SUCCESS)
                unlock_btn.configure(state="disabled",
                                     text="🔓 Unlocked",
                                     fg_color="#0A3A1A")
                self.after(400, self._render_user_table)

            unlock_btn = ctk.CTkButton(
                uc, text="🔓  Unlock Account",
                height=40, corner_radius=10,
                font=("Helvetica", 13, "bold"),
                fg_color=SUCCESS, hover_color="#00A050",
                text_color=BG_DARK,
                command=do_unlock)
            unlock_btn.pack(fill="x")

        # ── Reset failed attempts ─────────────────────────────
        if user.failed_attempts > 0:
            reset_card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                                      corner_radius=14, border_width=1,
                                      border_color=BORDER)
            reset_card.pack(fill="x", pady=(0, 10))
            rc = ctk.CTkFrame(reset_card, fg_color="transparent")
            rc.pack(padx=20, pady=14, fill="x")

            ctk.CTkLabel(rc,
                         text=f"⚠  {user.failed_attempts} failed login attempt(s) recorded.",
                         font=("Helvetica", 11, "bold"),
                         text_color=WARNING).pack(anchor="w", pady=(0, 8))

            def do_reset():
                self.db.reset_failed_attempts(user.username)
                feedback.configure(
                    text=f"✔  Failed attempts reset for '{user.username}'.",
                    text_color=SUCCESS)
                reset_btn.configure(state="disabled",
                                    text="✔ Reset Done",
                                    fg_color="#152238")
                self.after(400, self._render_user_table)

            reset_btn = ctk.CTkButton(
                rc, text="↺  Reset Failed Attempt Counter",
                height=36, corner_radius=10,
                font=("Helvetica", 12),
                fg_color="#1E3050", hover_color="#2A4070",
                command=do_reset)
            reset_btn.pack(fill="x")

    # ── Tab: Transactions ────────────────────────────────────
    def _tab_transactions(self):
        outer = ctk.CTkFrame(self._tab_content, fg_color="transparent")
        outer.pack(fill="both", expand=True, padx=24, pady=16)

        ctrl = ctk.CTkFrame(outer, fg_color=CARD_BG,
                            corner_radius=12, border_width=1,
                            border_color=BORDER)
        ctrl.pack(fill="x", pady=(0, 10))
        inner = ctk.CTkFrame(ctrl, fg_color="transparent")
        inner.pack(padx=16, pady=10, fill="x")

        ctk.CTkLabel(inner, text="Filter:",
                     font=("Helvetica", 12), text_color=TEXT_DIM
                     ).pack(side="left")
        self._txn_filter = ctk.StringVar(value="all")
        ctk.CTkOptionMenu(
            inner,
            values=["all", "deposit", "withdrawal", "transfer", "enquiry"],
            variable=self._txn_filter,
            width=130, height=30, font=("Helvetica", 11),
            fg_color="#152238", button_color="#1E3050",
            dropdown_fg_color=CARD_BG,
            command=lambda _: self._render_txn_table()
        ).pack(side="left", padx=6)

        ctk.CTkLabel(inner, text="Search:",
                     font=("Helvetica", 12), text_color=TEXT_DIM
                     ).pack(side="left", padx=(10, 0))
        self._txn_search = ctk.CTkEntry(
            inner, placeholder_text="ref / description",
            width=200, height=30, font=("Helvetica", 11),
            fg_color="#0A1020", border_color=BORDER)
        self._txn_search.pack(side="left", padx=6)
        self._txn_search.bind("<KeyRelease>",
                              lambda e: self._render_txn_table())

        ctk.CTkButton(inner, text="⟳ Refresh",
                      width=90, height=30, corner_radius=8,
                      font=("Helvetica", 11),
                      fg_color="#1E2D4A", hover_color="#2A3D5A",
                      command=self._render_txn_table).pack(side="left")

        # Headers
        HDR_BG = "#0D1A2E"
        hdr_bar = ctk.CTkFrame(outer, fg_color=HDR_BG, corner_radius=8)
        hdr_bar.pack(fill="x", pady=(0, 2))
        for lbl, w in [("Time", 140), ("Acct No.", 115), ("Type", 100),
                       ("Description", 220), ("Amount", 120),
                       ("Balance After", 130)]:
            ctk.CTkLabel(hdr_bar, text=lbl, width=w,
                         font=("Helvetica", 11, "bold"),
                         text_color=ACCENT).pack(side="left", padx=3, pady=6)

        self._txn_list = ctk.CTkScrollableFrame(
            outer, fg_color="transparent")
        self._txn_list.pack(fill="both", expand=True)
        self._render_txn_table()

    def _render_txn_table(self):
        for w in self._txn_list.winfo_children():
            w.destroy()

        txn_type = self._txn_filter.get()
        search   = self._txn_search.get().strip() or None
        txns     = self.db.get_all_transactions(
            txn_type=txn_type, search=search, limit=300)

        accounts = {a.account_id: a for a in self.db.get_all_accounts()}

        if not txns:
            ctk.CTkLabel(self._txn_list,
                         text="No transactions found.",
                         font=("Helvetica", 12),
                         text_color=TEXT_DIM).pack(pady=24)
            return

        TXN_COLORS = {
            "deposit": SUCCESS, "withdrawal": DANGER,
            "transfer": WARNING, "enquiry": ACCENT,
        }
        for idx, txn in enumerate(txns):
            even = idx % 2 == 0
            row  = ctk.CTkFrame(
                self._txn_list,
                fg_color="#0F1E30" if even else "#0A1525",
                corner_radius=6)
            row.pack(fill="x", pady=1, padx=2)

            acc   = accounts.get(txn.account_id)
            acc_no = acc.account_number if acc else str(txn.account_id)
            color  = TXN_COLORS.get(txn.txn_type, TEXT_DIM)
            sign   = ("+" if txn.txn_type == "deposit" else
                      "-" if txn.txn_type == "withdrawal" else "")
            desc = (txn.description[:26] + "…"
                    if len(txn.description) > 28 else txn.description)

            for text, width, clr, font_name in [
                (txn.created_at[-19:],             140, TEXT_DIM, "Courier"),
                (acc_no,                           115, GOLD,     "Courier"),
                (txn.txn_type.title(),             100, color,    "Helvetica"),
                (desc,                             220, "white",  "Helvetica"),
                (f"{sign}{fmt_currency(txn.amount)}", 120, color, "Courier"),
                (fmt_currency(txn.balance_after),  130, GOLD,    "Courier"),
            ]:
                ctk.CTkLabel(row, text=text, width=width,
                             font=(font_name, 11),
                             text_color=clr,
                             anchor="w").pack(side="left", padx=3, pady=5)


# ═══════════════════════════════════════════════════════════════
#  USER DASHBOARD
# ═══════════════════════════════════════════════════════════════

class UserDashboard(ctk.CTkFrame):
    """Customer dashboard — premium redesigned Deposit / Withdraw / Transfer."""

    # Tab accent colours
    _TAB_COLORS = {
        "Transactions": ACCENT,
        "Deposit":      SUCCESS,
        "Withdraw":     DANGER,
        "Transfer":     WARNING,
    }
    _TAB_ICONS = {
        "Transactions": "📋",
        "Deposit":      "💰",
        "Withdraw":     "🏧",
        "Transfer":     "↔",
    }

    def __init__(self, master, db: DatabaseManager,
                 user: User, account: Account, on_logout):
        super().__init__(master, fg_color="transparent")
        self.db         = db
        self.user       = user
        self.account    = account
        self.on_logout  = on_logout
        self._txn_mgr   = TransactionManager(db)
        self._txn_panel = None
        self._build()

    # ════════════════════════════════════════════════════════
    #  SHELL
    # ════════════════════════════════════════════════════════
    def _build(self):
        # ── Glowing header bar ───────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="#080D18",
                           corner_radius=0, border_width=0)
        hdr.pack(fill="x")

        # Left — identity
        id_col = ctk.CTkFrame(hdr, fg_color="transparent")
        id_col.pack(side="left", padx=22, pady=14)

        ctk.CTkLabel(id_col,
                     text=f"  {self.user.full_name}",
                     font=("Helvetica", 17, "bold"),
                     text_color="#E8F4FF").pack(anchor="w")

        meta = (f"  {self.account.account_number}"
                f"   ·   {self.account.account_type.title()}"
                f"   ·   {self.user.phone}")
        ctk.CTkLabel(id_col, text=meta,
                     font=("Courier", 10),
                     text_color=TEXT_DIM).pack(anchor="w", pady=(2, 0))

        # Right — balance + logout
        right_col = ctk.CTkFrame(hdr, fg_color="transparent")
        right_col.pack(side="right", padx=22, pady=10)

        bal_frame = ctk.CTkFrame(right_col,
                                  fg_color="#0C1A2E",
                                  corner_radius=12,
                                  border_width=1,
                                  border_color=GOLD)
        bal_frame.pack(anchor="e")
        ctk.CTkLabel(bal_frame,
                     text="AVAILABLE BALANCE",
                     font=("Helvetica", 8, "bold"),
                     text_color=TEXT_DIM).pack(padx=18, pady=(8, 0))
        self._bal_lbl = ctk.CTkLabel(
            bal_frame,
            text=fmt_currency(self.account.balance),
            font=("Courier", 24, "bold"),
            text_color=GOLD)
        self._bal_lbl.pack(padx=18, pady=(0, 8))

        ctk.CTkButton(right_col, text="⏏  Logout",
                      width=100, height=28, corner_radius=8,
                      fg_color="#1A0808", hover_color=DANGER,
                      text_color="#FF8080",
                      font=("Helvetica", 11),
                      command=self.on_logout).pack(
            anchor="e", pady=(8, 0))

        # ── Pill tab bar ─────────────────────────────────────
        tab_wrap = ctk.CTkFrame(self, fg_color="#060B14",
                                corner_radius=0)
        tab_wrap.pack(fill="x")

        pill_bar = ctk.CTkFrame(tab_wrap, fg_color="transparent")
        pill_bar.pack(pady=10, padx=20, anchor="w")

        self._tab_btns = {}
        for name in ["Transactions", "Deposit", "Withdraw", "Transfer"]:
            icon  = self._TAB_ICONS[name]
            color = self._TAB_COLORS[name]
            btn = ctk.CTkButton(
                pill_bar,
                text=f"{icon}  {name}",
                width=138, height=36,
                corner_radius=18,
                fg_color="transparent",
                hover_color="#12233A",
                border_width=1,
                border_color="#1E2D4A",
                font=("Helvetica", 12),
                text_color=TEXT_DIM,
                command=lambda n=name: self._switch_tab(n))
            btn.pack(side="left", padx=4)
            self._tab_btns[name] = btn

        # ── Content area ─────────────────────────────────────
        self._tab_body = ctk.CTkFrame(self, fg_color="transparent")
        self._tab_body.pack(fill="both", expand=True)
        self._switch_tab("Transactions")

    def _switch_tab(self, name):
        accent = self._TAB_COLORS[name]
        for n, b in self._tab_btns.items():
            if n == name:
                b.configure(fg_color=accent,
                            text_color=BG_DARK,
                            border_color=accent,
                            font=("Helvetica", 12, "bold"))
            else:
                b.configure(fg_color="transparent",
                            text_color=TEXT_DIM,
                            border_color="#1E2D4A",
                            font=("Helvetica", 12))
        for w in self._tab_body.winfo_children():
            w.destroy()
        {"Transactions": self._tab_transactions,
         "Deposit":      self._tab_deposit,
         "Withdraw":     self._tab_withdraw,
         "Transfer":     self._tab_transfer}[name]()

    def _refresh_balance(self):
        acc = self.db.get_account_by_id(self.account.account_id)
        if acc:
            self.account = acc
        self._bal_lbl.configure(text=fmt_currency(self.account.balance))

    # ════════════════════════════════════════════════════════
    #  TAB: TRANSACTIONS
    # ════════════════════════════════════════════════════════
    def _tab_transactions(self):
        frame = ctk.CTkFrame(self._tab_body, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=14)
        self._txn_panel = TransactionPanel(frame, self.db, self.account)
        self._txn_panel.pack(fill="both", expand=True)

    # ════════════════════════════════════════════════════════
    #  TAB: DEPOSIT
    # ════════════════════════════════════════════════════════
    def _tab_deposit(self):
        self._build_operation_panel(
            op         = "deposit",
            icon       = "💰",
            title      = "Deposit Funds",
            subtitle   = "Add money to your account instantly.",
            accent     = SUCCESS,
            btn_text   = "Confirm Deposit",
            btn_hover  = "#00A050",
            quick_amts = [1_000, 5_000, 10_000, 20_000,
                          50_000, 100_000],
            has_dest   = False,
            on_submit  = self._do_deposit,
        )

    def _do_deposit(self, amount, desc, extra):
        desc = desc.strip() or "Cash deposit"
        ok, msg, self.account, txn = self._txn_mgr.deposit(
            self.account, amount, desc)
        self._refresh_balance()
        if ok and txn and self._txn_panel:
            try:
                self._txn_panel.add_live_row(txn)
            except Exception:
                pass
        return ok, msg, {}

    # ════════════════════════════════════════════════════════
    #  TAB: WITHDRAW
    # ════════════════════════════════════════════════════════
    def _tab_withdraw(self):
        self._build_operation_panel(
            op         = "withdraw",
            icon       = "🏧",
            title      = "Withdraw Cash",
            subtitle   = f"Single max {fmt_currency(MAX_WITHDRAWAL)}  ·  Daily limit {fmt_currency(DAILY_WITHDRAWAL_LIMIT)}",
            accent     = DANGER,
            btn_text   = "Confirm Withdrawal",
            btn_hover  = "#AA1111",
            quick_amts = [2_000, 5_000, 10_000, 20_000,
                          50_000, 100_000],
            has_dest   = False,
            on_submit  = self._do_withdraw,
        )

    def _do_withdraw(self, amount, desc, extra):
        desc = desc.strip() or "Cash withdrawal"
        ok, msg, self.account, txn = self._txn_mgr.withdraw(
            self.account, amount, desc)
        self._refresh_balance()
        if ok and txn and self._txn_panel:
            try:
                self._txn_panel.add_live_row(txn)
            except Exception:
                pass
        return ok, msg, {}

    # ════════════════════════════════════════════════════════
    #  TAB: TRANSFER  (has extra account-verify field)
    # ════════════════════════════════════════════════════════
    def _tab_transfer(self):
        self._build_operation_panel(
            op          = "transfer",
            icon        = "↔",
            title       = "Transfer Funds",
            subtitle    = "Send money to any account number.",
            accent      = WARNING,
            btn_text    = "Send Money",
            btn_hover   = "#CC7700",
            quick_amts  = [5_000, 10_000, 20_000, 50_000,
                           100_000, 200_000],
            has_dest    = True,
            on_submit   = self._do_transfer,
        )

    def _do_transfer(self, amount, desc, dest_acc_no):
        dest = dest_acc_no.strip()
        if not dest:
            return False, "Enter the destination account number.", None
        if dest == self.account.account_number:
            return False, "Cannot transfer to your own account.", None
        ok, msg = self.db.transfer(self.account.account_id, dest, amount)
        self._refresh_balance()
        if ok:
            dest_acc = self.db.get_account_by_number(dest)
            dest_user = (self.db.get_user_by_id(dest_acc.user_id)
                         if dest_acc else None)
            receipt_extra = {
                "Recipient Acct": dest,
                "Recipient Name": dest_user.full_name if dest_user else "—",
            }
            return True, msg, receipt_extra
        return False, msg, None

    # ════════════════════════════════════════════════════════
    #  PREMIUM OPERATION PANEL BUILDER
    # ════════════════════════════════════════════════════════
    def _build_operation_panel(self, op, icon, title, subtitle,
                                accent, btn_text, btn_hover,
                                quick_amts, has_dest, on_submit):

        # Scrollable so tall transfer card never clips
        outer = ctk.CTkScrollableFrame(
            self._tab_body, fg_color="transparent")
        outer.pack(fill="both", expand=True)

        # Centre card via weight-1 spacer columns
        outer.columnconfigure(0, weight=1)
        outer.columnconfigure(1, weight=0)
        outer.columnconfigure(2, weight=1)

        card = ctk.CTkFrame(
            outer,
            fg_color="#0B1423",
            corner_radius=24,
            border_width=2,
            border_color=accent,
            width=460)
        card.grid(row=0, column=1, padx=0, pady=20, sticky="n")
        card.grid_propagate(True)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=30, pady=26, fill="x")

        # ── Title strip ──────────────────────────────────────
        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, 4))
        ctk.CTkFrame(title_row, fg_color=accent,
                     width=4, corner_radius=2
                     ).pack(side="left", fill="y", padx=(0, 12))
        title_col = ctk.CTkFrame(title_row, fg_color="transparent")
        title_col.pack(side="left")
        ctk.CTkLabel(title_col,
                     text=f"{icon}  {title}",
                     font=("Helvetica", 20, "bold"),
                     text_color=accent).pack(anchor="w")
        ctk.CTkLabel(title_col, text=subtitle,
                     font=("Helvetica", 10),
                     text_color=TEXT_DIM).pack(anchor="w")

        # ── Live balance chip ────────────────────────────────
        chip = ctk.CTkFrame(inner, fg_color="#0C1A2E",
                             corner_radius=10, border_width=1,
                             border_color=GOLD)
        chip.pack(fill="x", pady=(14, 0))
        ci = ctk.CTkFrame(chip, fg_color="transparent")
        ci.pack(padx=16, pady=10, fill="x")
        ctk.CTkLabel(ci, text="CURRENT BALANCE",
                     font=("Helvetica", 8, "bold"),
                     text_color=TEXT_DIM).pack(side="left")
        self._op_bal_lbl = ctk.CTkLabel(
            ci, text=fmt_currency(self.account.balance),
            font=("Courier", 16, "bold"), text_color=GOLD)
        self._op_bal_lbl.pack(side="right")

        ctk.CTkFrame(inner, height=1,
                     fg_color=BORDER).pack(fill="x", pady=14)

        # ════════════════════════════════════════════════════
        #  TRANSFER DESTINATION + LIVE ACCOUNT VERIFY
        # ════════════════════════════════════════════════════
        dest_entry   = None
        verify_frame = None

        if has_dest:
            ctk.CTkLabel(inner,
                         text="Recipient Account Number",
                         font=("Helvetica", 11, "bold"),
                         text_color=TEXT_DIM).pack(anchor="w", pady=(0, 4))

            dest_row = ctk.CTkFrame(inner, fg_color="transparent")
            dest_row.pack(fill="x")
            dest_row.columnconfigure(0, weight=1)
            dest_row.columnconfigure(1, weight=0)

            dest_entry = ctk.CTkEntry(
                dest_row,
                placeholder_text="Enter 10-digit account number",
                height=42,
                font=("Courier", 14),
                fg_color="#060E1C",
                border_color=accent,
                border_width=1,
                corner_radius=10)
            dest_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

            verify_btn = ctk.CTkButton(
                dest_row,
                text="Verify",
                width=80, height=42,
                corner_radius=10,
                font=("Helvetica", 11, "bold"),
                fg_color="#1A3050",
                hover_color=accent,
                text_color="white")
            verify_btn.grid(row=0, column=1)

            # ── Verify result — ALWAYS packed here, height=0 until used ──
            # Using a wrapper with fixed height=0 avoids the tkinter
            # pack-order problem where pack() appends to the bottom.
            verify_wrapper = ctk.CTkFrame(
                inner, fg_color="transparent", height=0)
            verify_wrapper.pack(fill="x")
            verify_wrapper.pack_propagate(False)   # hold zero height by default

            verify_frame = ctk.CTkFrame(
                verify_wrapper,
                fg_color="#071320",
                corner_radius=10,
                border_width=1,
                border_color="#1E2D4A")

            verify_lbl = ctk.CTkLabel(
                verify_frame,
                text="",
                font=("Helvetica", 12, "bold"),
                text_color=TEXT_DIM,
                wraplength=380)
            verify_lbl.pack(padx=16, pady=10)

            def _show_verify(text, color, border):
                verify_frame.configure(border_color=border)
                verify_lbl.configure(text=text, text_color=color)
                verify_frame.pack(fill="x")
                verify_wrapper.configure(height=44)
                verify_wrapper.pack_propagate(False)

            def _hide_verify():
                verify_frame.pack_forget()
                verify_wrapper.configure(height=0)

            def _do_verify(_event=None):
                acc_no = dest_entry.get().strip()
                if not acc_no:
                    _hide_verify()
                    return
                acc = self.db.get_account_by_number(acc_no)
                if not acc:
                    dest_entry.configure(border_color=DANGER)
                    _show_verify("✖  Account not found",
                                 DANGER, DANGER)
                    return
                if acc.account_number == self.account.account_number:
                    dest_entry.configure(border_color=DANGER)
                    _show_verify("✖  This is your own account",
                                 DANGER, DANGER)
                    return
                dest_user = self.db.get_user_by_id(acc.user_id)
                name = dest_user.full_name if dest_user else "Unknown"
                dest_entry.configure(border_color=SUCCESS)
                _show_verify(
                    f"✔  {name}  ·  {acc.account_type.title()}",
                    SUCCESS, SUCCESS)

            verify_btn.configure(command=_do_verify)
            dest_entry.bind("<FocusOut>", _do_verify)
            dest_entry.bind("<Return>",   _do_verify)

            ctk.CTkFrame(inner, height=1,
                         fg_color=BORDER).pack(fill="x", pady=12)

        # ── Amount entry ─────────────────────────────────────
        ctk.CTkLabel(inner, text="Amount  (₦)",
                     font=("Helvetica", 11, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", pady=(0, 4))

        amount_entry = ctk.CTkEntry(
            inner,
            placeholder_text="0.00",
            height=52,
            font=("Courier", 26, "bold"),
            fg_color="#060E1C",
            border_color=accent,
            border_width=2,
            corner_radius=12,
            text_color=accent,
            justify="right")
        amount_entry.pack(fill="x")

        # ── Quick-amount grid ────────────────────────────────
        ctk.CTkLabel(inner, text="Quick amounts:",
                     font=("Helvetica", 10),
                     text_color=TEXT_DIM).pack(anchor="w", pady=(10, 4))

        qa_grid = ctk.CTkFrame(inner, fg_color="transparent")
        qa_grid.pack(fill="x")
        qa_grid.columnconfigure((0, 1, 2), weight=1)

        def _set_amount(v):
            amount_entry.delete(0, "end")
            amount_entry.insert(0, f"{v:,.0f}")

        for i, amt in enumerate(quick_amts):
            r, c = divmod(i, 3)
            lbl = (f"₦{amt//1000}K" if amt < 1_000_000
                   else f"₦{amt//1_000_000}M")
            ctk.CTkButton(
                qa_grid, text=lbl,
                height=30, corner_radius=8,
                font=("Helvetica", 11, "bold"),
                fg_color="#0F1E30", hover_color="#1A3050",
                border_width=1, border_color="#1A3050",
                text_color=accent,
                command=lambda v=amt: _set_amount(v)
            ).grid(row=r, column=c, padx=3, pady=3, sticky="ew")

        # ── Description ──────────────────────────────────────
        ctk.CTkLabel(inner, text="Description  (optional)",
                     font=("Helvetica", 11, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", pady=(12, 4))
        desc_entry = ctk.CTkEntry(
            inner,
            placeholder_text="Add a note…",
            height=36,
            font=("Helvetica", 12),
            fg_color="#060E1C",
            border_color="#1E2D4A",
            corner_radius=10)
        desc_entry.pack(fill="x")

        # ── Feedback label ───────────────────────────────────
        hint = ctk.CTkLabel(inner, text=" ",
                            font=("Helvetica", 11, "bold"),
                            text_color=DANGER,
                            wraplength=400, justify="left")
        hint.pack(anchor="w", pady=(8, 0))

        # ── Submit ───────────────────────────────────────────
        def submit():
            raw = amount_entry.get().replace(",", "").strip()
            ok_v, amt, err = validate_amount(raw)
            if not ok_v:
                hint.configure(text=f"✖  {err}", text_color=DANGER)
                _pulse_error(amount_entry, accent)
                return

            dest_val = dest_entry.get() if dest_entry else ""
            result   = on_submit(amt, desc_entry.get(), dest_val)

            # on_submit returns (ok, msg) for deposit/withdraw
            # and (ok, msg, receipt_extra) for transfer
            if len(result) == 3:
                ok, msg, receipt_extra = result
            else:
                ok, msg = result
                receipt_extra = {}

            if ok:
                hint.configure(text=f"✔  {msg}", text_color=SUCCESS)
                # Refresh balance chip
                self._op_bal_lbl.configure(
                    text=fmt_currency(self.account.balance))
                _flash_success(submit_btn, accent)
                # Show receipt
                self._show_receipt(
                    op=op, icon=icon, accent=accent,
                    amount=amt,
                    description=desc_entry.get().strip() or btn_text,
                    balance_after=self.account.balance,
                    extra=receipt_extra or {},
                )
                # Clear fields
                amount_entry.delete(0, "end")
                desc_entry.delete(0, "end")
                if dest_entry:
                    dest_entry.delete(0, "end")
                if has_dest:
                    _hide_verify()
                    dest_entry.configure(border_color=accent)
            else:
                hint.configure(text=f"✖  {msg}", text_color=DANGER)
                _pulse_error(amount_entry, accent)

        submit_btn = ctk.CTkButton(
            inner,
            text=f"  {btn_text}  →",
            height=48, corner_radius=14,
            font=("Helvetica", 15, "bold"),
            fg_color=accent, hover_color=btn_hover,
            text_color=BG_DARK,
            command=submit)
        submit_btn.pack(fill="x", pady=(10, 0))

        amount_entry.bind("<Return>", lambda e: submit())

        def _clear_all():
            amount_entry.delete(0, "end")
            desc_entry.delete(0, "end")
            if dest_entry:
                dest_entry.delete(0, "end")
                dest_entry.configure(border_color=accent)
            if has_dest:
                _hide_verify()
            hint.configure(text=" ")

        ctk.CTkButton(
            inner, text="✕  Clear",
            height=32, corner_radius=10,
            font=("Helvetica", 11),
            fg_color="transparent", hover_color="#0F1E30",
            text_color=TEXT_DIM,
            command=_clear_all
        ).pack(fill="x", pady=(4, 0))

    # ════════════════════════════════════════════════════════
    #  RECEIPT MODAL
    # ════════════════════════════════════════════════════════
    def _show_receipt(self, op, icon, accent,
                      amount, description, balance_after, extra):
        import time as _time

        modal = ctk.CTkToplevel(self)
        modal.title("Transaction Receipt")
        modal.geometry("420x580")
        modal.resizable(False, False)
        modal.configure(fg_color="#060C18")
        modal.grab_set()
        modal.focus_force()

        ref = "".join(__import__("random").choices(
            __import__("string").ascii_uppercase +
            __import__("string").digits, k=12))
        ts  = _time.strftime("%d %b %Y  %H:%M:%S")

        inner = ctk.CTkFrame(modal, fg_color="transparent")
        inner.pack(padx=30, pady=24, fill="both", expand=True)

        # ── Top success badge ─────────────────────────────────
        badge = ctk.CTkFrame(inner,
                              fg_color="#071A0E",
                              corner_radius=50,
                              border_width=2,
                              border_color=SUCCESS)
        badge.pack(pady=(0, 16))
        ctk.CTkLabel(badge,
                     text="✔  Transaction Successful",
                     font=("Helvetica", 13, "bold"),
                     text_color=SUCCESS).pack(padx=20, pady=10)

        # ── Bank header ───────────────────────────────────────
        ctk.CTkLabel(inner, text=BANK_NAME,
                     font=("Georgia", 15, "bold"),
                     text_color=ACCENT).pack()
        ctk.CTkLabel(inner, text="OFFICIAL TRANSACTION RECEIPT",
                     font=("Helvetica", 8),
                     text_color=TEXT_DIM).pack(pady=(0, 12))

        # ── Receipt card ──────────────────────────────────────
        rcard = ctk.CTkFrame(inner,
                              fg_color="#0B1423",
                              corner_radius=16,
                              border_width=1,
                              border_color=accent)
        rcard.pack(fill="x")
        ri = ctk.CTkFrame(rcard, fg_color="transparent")
        ri.pack(padx=20, pady=18, fill="x")

        def r_row(label, value, val_color="white", bold=False):
            row = ctk.CTkFrame(ri, fg_color="transparent")
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=label, width=150,
                         font=("Helvetica", 11),
                         text_color=TEXT_DIM,
                         anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value,
                         font=("Courier", 12,
                               "bold" if bold else "normal"),
                         text_color=val_color,
                         anchor="e").pack(side="right")

        # Coloured amount
        sign = ("+" if op == "deposit" else
                "-" if op in ("withdraw", "transfer") else "")
        amt_color = (SUCCESS if op == "deposit" else
                     DANGER  if op == "withdraw" else WARNING)

        r_row("Transaction Type", f"{icon}  {op.title()}", accent, True)
        r_row("Amount",
              f"{sign}{fmt_currency(amount)}", amt_color, True)

        ctk.CTkFrame(ri, height=1,
                     fg_color=BORDER).pack(fill="x", pady=6)

        r_row("Sender Account",   self.account.account_number, GOLD)
        r_row("Sender Name",      self.user.full_name)

        for k, v in extra.items():
            r_row(k, v, GOLD if "Acct" in k else SUCCESS)

        ctk.CTkFrame(ri, height=1,
                     fg_color=BORDER).pack(fill="x", pady=6)

        r_row("Description",  description or "—")
        r_row("Balance After", fmt_currency(balance_after), GOLD, True)
        r_row("Date & Time",   ts, TEXT_DIM)
        r_row("Reference",     ref, TEXT_DIM)

        # ── Buttons ───────────────────────────────────────────
        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x", pady=(16, 0))
        btn_row.columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            btn_row, text="🖨  Print / Save",
            height=40, corner_radius=10,
            font=("Helvetica", 12, "bold"),
            fg_color="#152238", hover_color="#1E3050",
            command=lambda: self._print_receipt(
                op, icon, accent, amount, description,
                balance_after, extra, ref, ts)
        ).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(
            btn_row, text="✕  Close",
            height=40, corner_radius=10,
            font=("Helvetica", 12, "bold"),
            fg_color=accent, hover_color=btn_hover if hasattr(self, '_last_btn_hover') else "#007A50",
            text_color=BG_DARK,
            command=modal.destroy
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    # ════════════════════════════════════════════════════════
    #  PRINT / SAVE RECEIPT  (plain-text file)
    # ════════════════════════════════════════════════════════
    def _print_receipt(self, op, icon, accent, amount,
                       description, balance_after, extra, ref, ts):
        import os, time as _time
        sign = ("+" if op == "deposit" else
                "-" if op in ("withdraw", "transfer") else "")

        lines = [
            "=" * 44,
            f"  {BANK_NAME}",
            f"  TRANSACTION RECEIPT",
            "=" * 44,
            f"  Type        : {icon} {op.title()}",
            f"  Amount      : {sign}{fmt_currency(amount)}",
            "-" * 44,
            f"  Sender Acct : {self.account.account_number}",
            f"  Sender Name : {self.user.full_name}",
        ]
        for k, v in extra.items():
            lines.append(f"  {k:<12}: {v}")
        lines += [
            "-" * 44,
            f"  Description : {description or '—'}",
            f"  Bal. After  : {fmt_currency(balance_after)}",
            f"  Date & Time : {ts}",
            f"  Reference   : {ref}",
            "=" * 44,
            "  Thank you for banking with us.",
            "=" * 44,
        ]
        text = "\n".join(lines)

        # Save to desktop or home
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        folder  = desktop if os.path.isdir(desktop) else os.path.expanduser("~")
        fname   = f"receipt_{ref}.txt"
        path    = os.path.join(folder, fname)
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo(
                "Receipt Saved",
                f"Receipt saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))

    # ════════════════════════════════════════════════════════
    #  MICRO-ANIMATION HELPERS  (pure tkinter after-loops)
    # ════════════════════════════════════════════════════════
    def _pulse_error_entry(self, widget, original_color):
        """Flash border red × 3."""
        states = [DANGER, original_color] * 3 + [original_color]

        def step(i=0):
            if i >= len(states):
                return
            try:
                widget.configure(border_color=states[i])
            except Exception:
                return
            widget.after(120, lambda: step(i + 1))
        step()


def _pulse_error(widget, original):
    """Flash border to DANGER 3 times."""
    seq = [DANGER, original] * 3 + [original]

    def step(i=0):
        if i >= len(seq):
            return
        try:
            widget.configure(border_color=seq[i])
        except Exception:
            return
        widget.after(110, lambda: step(i + 1))
    step()


def _flash_success(btn, original_color):
    """Briefly turn button white-green then back."""
    seq = ["#FFFFFF", "#00FF88", original_color]

    def step(i=0):
        if i >= len(seq):
            return
        try:
            btn.configure(fg_color=seq[i])
        except Exception:
            return
        btn.after(180, lambda: step(i + 1))
    step()


# ═══════════════════════════════════════════════════════════════
#  MAIN APP CONTROLLER
# ═══════════════════════════════════════════════════════════════

class ATMApp(ctk.CTk):
    """Root window and screen router."""

    def __init__(self):
        super().__init__()
        self.title(BANK_NAME + " — ATM")
        self.geometry(f"{WIN_W}x{WIN_H}")
        self.minsize(WIN_MIN_W, WIN_MIN_H)
        self.configure(fg_color=BG_DARK)
        ctk.set_appearance_mode("dark")

        self.db       = DatabaseManager()
        self._current = None
        self._show_login()

    # ── Screen switcher ──────────────────────────────────────
    def _clear(self):
        if self._current:
            self._current.destroy()
            self._current = None

    def _show(self, widget):
        self._clear()
        self._current = widget
        widget.pack(fill="both", expand=True)

    # ── Screens ──────────────────────────────────────────────
    def _show_login(self):
        self._show(LoginScreen(
            self,
            db                 = self.db,
            on_user_login      = self._on_user_login,
            on_register        = self._show_register,
            on_admin_login     = self._show_admin_login,
            on_forgot_username = self._show_forgot_username,
            on_forgot_password = self._show_forgot_password,
        ))

    def _show_register(self, user=None, first_time=False):
        self._show(RegisterScreen(
            self,
            db            = self.db,
            on_success    = self._on_register_success,
            on_back       = self._show_login,
            existing_user = user,
            first_time    = first_time,
        ))

    def _show_admin_login(self):
        self._show(AdminLoginScreen(
            self,
            db         = self.db,
            on_success = self._on_admin_login,
            on_back    = self._show_login,
        ))

    def _show_forgot_username(self):
        self._show(ForgotUsernameScreen(
            self,
            db      = self.db,
            on_back = self._show_login,
        ))

    def _show_forgot_password(self):
        self._show(ForgotPasswordScreen(
            self,
            db      = self.db,
            on_back = self._show_login,
        ))

    # ── Auth callbacks ───────────────────────────────────────
    def _on_user_login(self, user, account):
        self._show(PINVerifyScreen(
            self,
            account    = account,
            on_success = lambda: self._show_user_dashboard(user, account),
            on_cancel  = self._show_login,
        ))

    def _on_register_success(self, user, account):
        self._on_user_login(user, account)

    def _on_admin_login(self, admin_user):
        self._show(AdminDashboard(
            self,
            db         = self.db,
            admin_user = admin_user,
            on_logout  = self._show_login,
        ))

    # ── Dashboards ───────────────────────────────────────────
    def _show_user_dashboard(self, user, account):
        self._show(UserDashboard(
            self,
            db        = self.db,
            user      = user,
            account   = account,
            on_logout = self._show_login,
        ))


# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    logger.info("ATM System starting up.")
    app = ATMApp()
    app.mainloop()
    logger.info("ATM System shut down.")