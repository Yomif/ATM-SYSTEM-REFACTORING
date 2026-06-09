# ============================================================
#  auth.py — Login, Registration, PIN Verification screens
# ============================================================

import customtkinter as ctk
from tkinter import messagebox
from config import *
from utils import (flash, validate_pin, validate_phone, validate_email,
                   validate_amount, fmt_currency, logger)
from database import DatabaseManager, User, Account


# ═══════════════════════════════════════════════════════════════
#  REUSABLE FORM WIDGETS
# ═══════════════════════════════════════════════════════════════

def _section_label(parent, text):
    ctk.CTkLabel(parent, text=text,
                 font=("Helvetica", 11, "bold"),
                 text_color=TEXT_DIM).pack(anchor="w", padx=4, pady=(10, 2))


def _col_entry(parent, label, placeholder="", show="") -> ctk.CTkEntry:
    _section_label(parent, label)
    e = ctk.CTkEntry(parent, placeholder_text=placeholder,
                     show=show, height=38,
                     font=("Helvetica", 13),
                     fg_color="#0A1020", border_color=BORDER)
    e.pack(fill="x", padx=4)
    return e


def _field(parent, label, placeholder="", show="", width=400) -> ctk.CTkEntry:
    _section_label(parent, label)
    e = ctk.CTkEntry(parent, placeholder_text=placeholder,
                     show=show, width=width, height=38,
                     font=("Helvetica", 13),
                     fg_color="#0A1020", border_color=BORDER)
    e.pack(anchor="w", padx=4)
    return e


def _hint_lbl(parent) -> ctk.CTkLabel:
    lbl = ctk.CTkLabel(parent, text=" ",
                       font=("Helvetica", 11), text_color=DANGER)
    lbl.pack(anchor="w", padx=4)
    return lbl


def _two_col(parent):
    """Returns (row_frame, left_frame, right_frame) for a 2-column layout."""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", pady=2)
    row.columnconfigure(0, weight=1)
    row.columnconfigure(1, weight=1)
    left = ctk.CTkFrame(row, fg_color="transparent")
    left.grid(row=0, column=0, sticky="ew", padx=(0, 8))
    right = ctk.CTkFrame(row, fg_color="transparent")
    right.grid(row=0, column=1, sticky="ew", padx=(8, 0))
    return row, left, right


# ═══════════════════════════════════════════════════════════════
#  LOGIN SCREEN
# ═══════════════════════════════════════════════════════════════

class LoginScreen(ctk.CTkFrame):
    def __init__(self, master, db: DatabaseManager,
                 on_user_login, on_register, on_admin_login,
                 on_forgot_username, on_forgot_password):
        super().__init__(master, fg_color="transparent")
        self.db                 = db
        self.on_user_login      = on_user_login
        self.on_register        = on_register
        self.on_admin_login     = on_admin_login
        self.on_forgot_username = on_forgot_username
        self.on_forgot_password = on_forgot_password
        self._build()

    def _build(self):
        # ── Bank header ──────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=36, pady=(36, 16))
        ctk.CTkLabel(hdr, text="🏦", font=("Helvetica", 52)).pack(pady=(20, 2))
        ctk.CTkLabel(hdr, text=BANK_NAME,
                     font=("Georgia", 26, "bold"),
                     text_color=ACCENT).pack()
        ctk.CTkLabel(hdr, text="Automated Teller Machine",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(2, 18))

        # ── Login card ───────────────────────────────────────
        card = ctk.CTkFrame(self, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=36, pady=8)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=30, pady=24, fill="x")

        ctk.CTkLabel(inner, text="CUSTOMER LOGIN",
                     font=("Helvetica", 14, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 16))

        self._user_entry = _field(inner, "Username", "Enter your username")
        self._pass_entry = _field(inner, "Password", "Enter your password", show="●")
        self._hint       = _hint_lbl(inner)

        ctk.CTkButton(inner, text="Login  →", height=42, corner_radius=12,
                      font=("Helvetica", 14, "bold"),
                      fg_color=ACCENT, hover_color="#00AACC",
                      text_color=BG_DARK,
                      command=self._login).pack(fill="x", padx=4, pady=(6, 0))

        # ── Forgot links ─────────────────────────────────────
        forgot_row = ctk.CTkFrame(inner, fg_color="transparent")
        forgot_row.pack(fill="x", padx=4, pady=(10, 0))
        ctk.CTkButton(forgot_row, text="Forgot Username?",
                      width=160, height=28, corner_radius=8,
                      fg_color="transparent", hover_color="#1E2D4A",
                      text_color=TEXT_DIM, font=("Helvetica", 11),
                      command=self.on_forgot_username).pack(side="left")
        ctk.CTkButton(forgot_row, text="Forgot Password?",
                      width=160, height=28, corner_radius=8,
                      fg_color="transparent", hover_color="#1E2D4A",
                      text_color=TEXT_DIM, font=("Helvetica", 11),
                      command=self.on_forgot_password).pack(side="right")

        # ── Bottom links ─────────────────────────────────────
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(pady=14)
        ctk.CTkButton(bottom, text="📝  Create Account",
                      width=180, height=36, corner_radius=12,
                      fg_color="#152238", hover_color="#1E3050",
                      font=("Helvetica", 12),
                      command=self.on_register).pack(side="left", padx=6)
        ctk.CTkButton(bottom, text="🔑  Admin Portal",
                      width=150, height=36, corner_radius=12,
                      fg_color="#1A0A00", hover_color="#2A1500",
                      text_color=WARNING, font=("Helvetica", 12),
                      command=self.on_admin_login).pack(side="left", padx=6)

        self._pass_entry.bind("<Return>", lambda e: self._login())

    def _login(self):
        username = self._user_entry.get().strip()
        password = self._pass_entry.get()

        if not username or not password:
            self._hint.configure(text="✖  Fill in all fields.")
            return

        user = self.db.get_user_by_username(username)
        if not user:
            self._hint.configure(text="✖  Username not found.")
            return

        if user.is_locked:
            self._hint.configure(text="🔒  Account locked. Contact admin.")
            return

        from utils import verify_password
        if not verify_password(password, user.password_hash):
            self.db.increment_failed_attempts(username, MAX_LOGIN_ATTEMPTS)
            user = self.db.get_user_by_username(username)
            remaining = MAX_LOGIN_ATTEMPTS - user.failed_attempts
            if remaining > 0:
                self._hint.configure(
                    text=f"✖  Wrong password. {remaining} attempt(s) left.")
            else:
                self._hint.configure(
                    text="🔒  Account locked after too many failures.")
            return

        self.db.reset_failed_attempts(username)
        logger.info(f"User '{username}' logged in.")

        accounts = self.db.get_accounts_for_user(user.user_id)
        if not accounts:
            self.on_register(user=user, first_time=True)
        else:
            active = [a for a in accounts if a.is_active]
            if not active:
                self._hint.configure(
                    text="✖  All your accounts are inactive. Contact admin.")
                return
            self.on_user_login(user, active[0])


# ═══════════════════════════════════════════════════════════════
#  FORGOT USERNAME SCREEN
# ═══════════════════════════════════════════════════════════════

class ForgotUsernameScreen(ctk.CTkFrame):
    def __init__(self, master, db: DatabaseManager, on_back):
        super().__init__(master, fg_color="transparent")
        self.db      = db
        self.on_back = on_back
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        hdr = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=36, pady=(36, 16))
        ctk.CTkLabel(hdr, text="🔍  Forgot Username",
                     font=("Georgia", 22, "bold"),
                     text_color=ACCENT).pack(pady=(20, 4))
        ctk.CTkLabel(hdr,
                     text="Enter your registered email or phone to find your username.",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(0, 18))

        card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=36, pady=8)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=30, pady=24, fill="x")

        ctk.CTkLabel(inner, text="Search by:",
                     font=("Helvetica", 12, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 6))

        self._method = ctk.StringVar(value="email")
        method_row = ctk.CTkFrame(inner, fg_color="transparent")
        method_row.pack(anchor="w", pady=(0, 10))
        for val, lbl in [("email", "📧 Email"), ("phone", "📱 Phone")]:
            ctk.CTkRadioButton(method_row, text=lbl,
                               variable=self._method, value=val,
                               font=("Helvetica", 12),
                               text_color="white").pack(side="left", padx=10)

        self._search_entry = _field(inner, "Email / Phone",
                                    "Enter your email or phone number")

        self._hint = ctk.CTkLabel(inner, text=" ",
                                  font=("Helvetica", 12),
                                  text_color=DANGER, wraplength=400)
        self._hint.pack(anchor="w", padx=4, pady=(6, 0))

        self._result_box = ctk.CTkFrame(inner, fg_color="#0A1020",
                                        corner_radius=10)

        ctk.CTkButton(inner, text="Find My Username",
                      height=40, corner_radius=10,
                      fg_color=ACCENT, hover_color="#00AACC",
                      text_color=BG_DARK,
                      font=("Helvetica", 13, "bold"),
                      command=self._search).pack(fill="x", padx=4, pady=(10, 6))

        ctk.CTkButton(inner, text="← Back to Login",
                      height=36, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=self.on_back).pack(fill="x", padx=4, pady=(4, 0))

    def _search(self):
        value  = self._search_entry.get().strip()
        method = self._method.get()

        if not value:
            self._hint.configure(
                text="✖  Please enter your email or phone.", text_color=DANGER)
            return

        users = self.db.get_all_users()
        found = None
        for u in users:
            if method == "email" and u.email.lower() == value.lower():
                found = u
                break
            elif method == "phone" and u.phone == value:
                found = u
                break

        if not found:
            self._hint.configure(
                text="✖  No account found with that detail.", text_color=DANGER)
            for w in self._result_box.winfo_children():
                w.destroy()
            self._result_box.pack_forget()
            return

        self._hint.configure(text=" ")
        for w in self._result_box.winfo_children():
            w.destroy()
        self._result_box.pack(fill="x", padx=4, pady=10)

        ctk.CTkLabel(self._result_box,
                     text="✔  Account Found!",
                     font=("Helvetica", 12, "bold"),
                     text_color="#00E676").pack(pady=(12, 4))
        ctk.CTkLabel(self._result_box,
                     text=f"Your Username:  {found.username}",
                     font=("Courier", 16, "bold"),
                     text_color=ACCENT).pack(pady=(4, 12))


# ═══════════════════════════════════════════════════════════════
#  FORGOT PASSWORD SCREEN
# ═══════════════════════════════════════════════════════════════

class ForgotPasswordScreen(ctk.CTkFrame):
    def __init__(self, master, db: DatabaseManager, on_back):
        super().__init__(master, fg_color="transparent")
        self.db      = db
        self.on_back = on_back
        self._user   = None
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        hdr = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=36, pady=(36, 16))
        ctk.CTkLabel(hdr, text="🔒  Forgot Password",
                     font=("Georgia", 22, "bold"),
                     text_color=ACCENT).pack(pady=(20, 4))
        ctk.CTkLabel(hdr,
                     text="Verify your identity then set a new password.",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(0, 18))

        card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=36, pady=8)
        self._inner = ctk.CTkFrame(card, fg_color="transparent")
        self._inner.pack(padx=30, pady=24, fill="x")

        self._build_step1()

    def _build_step1(self):
        """Step 1 — verify identity via username + email."""
        for w in self._inner.winfo_children():
            w.destroy()

        ctk.CTkLabel(self._inner,
                     text="Step 1 of 2 — Verify Your Identity",
                     font=("Helvetica", 13, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 10))

        _, l, r = _two_col(self._inner)
        self._uname_entry = _col_entry(l, "Username *", "Your username")
        self._email_entry = _col_entry(r, "Registered Email *",
                                       "yourname@example.com")

        self._hint1 = ctk.CTkLabel(self._inner, text=" ",
                                   font=("Helvetica", 11),
                                   text_color=DANGER)
        self._hint1.pack(anchor="w", padx=4, pady=(8, 0))

        ctk.CTkButton(self._inner, text="Verify Identity  →",
                      height=40, corner_radius=10,
                      fg_color=ACCENT, hover_color="#00AACC",
                      text_color=BG_DARK,
                      font=("Helvetica", 13, "bold"),
                      command=self._verify_identity).pack(
            fill="x", padx=4, pady=(8, 6))

        ctk.CTkButton(self._inner, text="← Back to Login",
                      height=36, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=self.on_back).pack(fill="x", padx=4)

    def _verify_identity(self):
        username = self._uname_entry.get().strip()
        email    = self._email_entry.get().strip()

        if not username or not email:
            self._hint1.configure(
                text="✖  Fill in both fields.", text_color=DANGER)
            return

        user = self.db.get_user_by_username(username)
        if not user or user.email.lower() != email.lower():
            self._hint1.configure(
                text="✖  Username and email do not match any account.",
                text_color=DANGER)
            return

        self._user = user
        self._build_step2()

    def _build_step2(self):
        """Step 2 — set new password."""
        for w in self._inner.winfo_children():
            w.destroy()

        ctk.CTkLabel(self._inner,
                     text="Step 2 of 2 — Set New Password",
                     font=("Helvetica", 13, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(self._inner,
                     text=f"Welcome back, {self._user.full_name} 👋",
                     font=("Helvetica", 12),
                     text_color="#00E676").pack(anchor="w", padx=4, pady=(0, 10))

        _, l, r = _two_col(self._inner)
        self._pw1_entry = _col_entry(l, "New Password *",
                                     "Min 6 characters", show="●")
        self._pw2_entry = _col_entry(r, "Confirm New Password *",
                                     "Re-enter password", show="●")

        self._hint2 = ctk.CTkLabel(self._inner, text=" ",
                                   font=("Helvetica", 11),
                                   text_color=DANGER)
        self._hint2.pack(anchor="w", padx=4, pady=(8, 0))

        ctk.CTkButton(self._inner, text="Reset Password  ✔",
                      height=40, corner_radius=10,
                      fg_color=SUCCESS, hover_color="#00B860",
                      text_color=BG_DARK,
                      font=("Helvetica", 13, "bold"),
                      command=self._reset_password).pack(
            fill="x", padx=4, pady=(8, 6))

        ctk.CTkButton(self._inner, text="← Back",
                      height=36, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=self._build_step1).pack(fill="x", padx=4)

    def _reset_password(self):
        pw1 = self._pw1_entry.get()
        pw2 = self._pw2_entry.get()

        if not pw1 or not pw2:
            self._hint2.configure(
                text="✖  Fill in both password fields.", text_color=DANGER)
            return

        if pw1 != pw2:
            self._hint2.configure(
                text="✖  Passwords do not match.", text_color=DANGER)
            return

        if len(pw1) < 6:
            self._hint2.configure(
                text="✖  Password must be at least 6 characters.",
                text_color=DANGER)
            return

        from utils import hash_password
        new_hash = hash_password(pw1)
        self.db.update_user_password(self._user.username, new_hash)

        self._hint2.configure(
            text="✔  Password reset successfully! Returning to login…",
            text_color=SUCCESS)
        self.after(2000, self.on_back)


# ═══════════════════════════════════════════════════════════════
#  REGISTRATION SCREEN
# ═══════════════════════════════════════════════════════════════

class RegisterScreen(ctk.CTkFrame):
    def __init__(self, master, db: DatabaseManager,
                 on_success, on_back,
                 existing_user: User = None, first_time: bool = False):
        super().__init__(master, fg_color="transparent")
        self.db            = db
        self.on_success    = on_success
        self.on_back       = on_back
        self.existing_user = existing_user
        self.first_time    = first_time
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # ── Header ───────────────────────────────────────────
        hdr = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=36, pady=(30, 12))
        ctk.CTkLabel(hdr, text="📝  New Customer Registration",
                     font=("Georgia", 20, "bold"),
                     text_color=ACCENT).pack(pady=(20, 4))
        ctk.CTkLabel(hdr, text="Fill in the form below to open your account.",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(0, 18))

        # ── Form card ─────────────────────────────────────────
        card = ctk.CTkFrame(scroll, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=36, pady=8)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=30, pady=24, fill="x")

        # ── PERSONAL DETAILS (2-column grid) ─────────────────
        if not self.existing_user:
            ctk.CTkLabel(inner, text="— Personal Details —",
                         font=("Helvetica", 13, "bold"),
                         text_color=ACCENT).pack(anchor="w", pady=(0, 4))

            _, l, r = _two_col(inner)
            self._fname = _col_entry(l, "Full Name *", "e.g. Amaka Okafor")
            self._uname = _col_entry(r, "Username *",  "Choose a username")

            _, l, r = _two_col(inner)
            self._email = _col_entry(l, "Email Address *", "yourname@example.com")
            self._phone = _col_entry(r, "Phone Number *",  "e.g. 08012345678")

            _, l, r = _two_col(inner)
            self._pw1 = _col_entry(l, "Password *",         "Min 6 characters", show="●")
            self._pw2 = _col_entry(r, "Confirm Password *", "Re-enter password", show="●")

            ctk.CTkLabel(inner, text="― ― ― ― ― ― ― ― ― ― ― ―",
                         font=("Helvetica", 10),
                         text_color=BORDER).pack(pady=10)

        # ── ACCOUNT DETAILS (2-column grid) ──────────────────
        ctk.CTkLabel(inner, text="— Account Details —",
                     font=("Helvetica", 13, "bold"),
                     text_color=ACCENT).pack(anchor="w", pady=(0, 4))

        _, l, r = _two_col(inner)
        self._pin1 = _col_entry(l, "4-Digit ATM PIN *", "Choose a 4-digit PIN", show="●")
        self._pin2 = _col_entry(r, "Confirm PIN *",     "Re-enter your PIN",    show="●")

        _, l, r = _two_col(inner)

        _section_label(l, "Account Type *")
        self._acc_type = ctk.StringVar(value="savings")
        type_row = ctk.CTkFrame(l, fg_color="transparent")
        type_row.pack(anchor="w", padx=4, pady=(2, 6))
        for val, lbl in [("savings", "💳 Savings"), ("current", "🏢 Current")]:
            ctk.CTkRadioButton(type_row, text=lbl, variable=self._acc_type,
                               value=val, font=("Helvetica", 12),
                               text_color="white").pack(side="left", padx=8)

        _section_label(r, f"Opening Deposit * (min {fmt_currency(MIN_OPENING_BALANCE)})")
        dep_row = ctk.CTkFrame(r, fg_color="transparent")
        dep_row.pack(fill="x", padx=4)
        ctk.CTkLabel(dep_row, text=CURRENCY,
                     font=("Georgia", 18, "bold"),
                     text_color=ACCENT).pack(side="left")
        self._deposit_entry = ctk.CTkEntry(dep_row,
                                           placeholder_text="e.g. 5000",
                                           height=38, font=("Helvetica", 13),
                                           fg_color="#0A1020",
                                           border_color=BORDER)
        self._deposit_entry.pack(side="left", fill="x", expand=True, padx=6)

        # ── Hint ─────────────────────────────────────────────
        self._hint = ctk.CTkLabel(inner, text=" ",
                                  font=("Helvetica", 11),
                                  text_color=DANGER, wraplength=500)
        self._hint.pack(anchor="w", padx=4, pady=(12, 0))

        # ── Buttons ──────────────────────────────────────────
        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack(fill="x", padx=4, pady=(8, 4))
        ctk.CTkButton(btn_row, text="← Back",
                      width=110, height=40, corner_radius=10,
                      fg_color="#152238", hover_color="#1E3050",
                      command=self.on_back).pack(side="left")
        ctk.CTkButton(btn_row, text="Open Account  →",
                      height=40, corner_radius=10,
                      fg_color=SUCCESS, hover_color="#00B860",
                      text_color=BG_DARK,
                      font=("Helvetica", 13, "bold"),
                      command=self._submit).pack(side="right")

    def _submit(self):
        self._hint.configure(text=" ", text_color=DANGER)

        pin1 = self._pin1.get()
        pin2 = self._pin2.get()
        ok, msg = validate_pin(pin1)
        if not ok:
            self._hint.configure(text=f"✖  {msg}")
            return
        if pin1 != pin2:
            self._hint.configure(text="✖  PINs do not match.")
            return

        dep_ok, dep_amt, dep_msg = validate_amount(self._deposit_entry.get())
        if not dep_ok:
            self._hint.configure(text=f"✖  Opening deposit: {dep_msg}")
            return
        if dep_amt < MIN_OPENING_BALANCE:
            self._hint.configure(
                text=f"✖  Minimum opening deposit is {fmt_currency(MIN_OPENING_BALANCE)}.")
            return

        if self.existing_user:
            user = self.existing_user
        else:
            fname = self._fname.get().strip()
            uname = self._uname.get().strip()
            email = self._email.get().strip()
            phone = self._phone.get().strip()
            pw1   = self._pw1.get()
            pw2   = self._pw2.get()

            if not all([fname, uname, email, phone, pw1]):
                self._hint.configure(text="✖  Fill in all required fields.")
                return
            if pw1 != pw2:
                self._hint.configure(text="✖  Passwords do not match.")
                return
            if len(pw1) < 6:
                self._hint.configure(
                    text="✖  Password must be at least 6 characters.")
                return

            e_ok, e_msg = validate_email(email)
            if not e_ok:
                self._hint.configure(text=f"✖  {e_msg}")
                return
            p_ok, p_msg = validate_phone(phone)
            if not p_ok:
                self._hint.configure(text=f"✖  {p_msg}")
                return

            ok, msg, user = self.db.create_user(uname, pw1, fname, email, phone)
            if not ok:
                self._hint.configure(text=f"✖  {msg}")
                return

        ok, msg, account = self.db.create_account(
            user.user_id, pin1, self._acc_type.get(), dep_amt)
        if not ok:
            self._hint.configure(text=f"✖  {msg}")
            return

        messagebox.showinfo(
            "Account Opened!",
            f"Welcome, {user.full_name}!\n\n"
            f"Account Number: {account.account_number}\n"
            f"Type: {account.account_type.title()}\n"
            f"Opening Balance: {fmt_currency(account.balance)}\n\n"
            "Please save your account number and PIN safely."
        )
        self.on_success(user, account)


# ═══════════════════════════════════════════════════════════════
#  PIN VERIFICATION
# ═══════════════════════════════════════════════════════════════

class PINVerifyScreen(ctk.CTkFrame):
    def __init__(self, master, account: Account,
                 on_success, on_cancel):
        super().__init__(master, fg_color="transparent")
        self.account    = account
        self.on_success = on_success
        self.on_cancel  = on_cancel
        self._digits    = []
        self._attempts  = 0
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=40, pady=(40, 20))
        ctk.CTkLabel(hdr, text="🏦", font=("Helvetica", 52)).pack(pady=(20, 2))
        ctk.CTkLabel(hdr, text=BANK_NAME,
                     font=("Georgia", 26, "bold"),
                     text_color=ACCENT).pack()
        ctk.CTkLabel(hdr, text="Enter your ATM PIN",
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(2, 18))

        card = ctk.CTkFrame(self, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=40)

        ctk.CTkLabel(card, text=f"Account: {self.account.account_number}",
                     font=("Courier", 13), text_color=GOLD
                     ).pack(pady=(20, 4))

        self._pin_var = ctk.StringVar()
        self._pin_lbl = ctk.CTkLabel(
            card, textvariable=self._pin_var,
            font=("Courier", 34, "bold"), text_color=ACCENT,
            width=200, height=54)
        self._pin_lbl.pack(pady=6)

        self._hint = ctk.CTkLabel(card, text=" ",
                                  font=("Helvetica", 12),
                                  text_color=DANGER)
        self._hint.pack(pady=(0, 6))

        numpad = ctk.CTkFrame(card, fg_color="transparent")
        numpad.pack(padx=30, pady=(0, 24))
        keys = [["1","2","3"],["4","5","6"],["7","8","9"],["⌫","0","✔"]]
        for r, row in enumerate(keys):
            for c, k in enumerate(row):
                fg = {"⌫": "#1E2D4A", "✔": "#005C4B"}.get(k, "#152238")
                hv = {"⌫": "#2A3D5A", "✔": "#007A63"}.get(k, "#1E3050")
                ctk.CTkButton(numpad, text=k, width=72, height=52,
                              corner_radius=10,
                              font=("Helvetica", 18, "bold"),
                              fg_color=fg, hover_color=hv,
                              text_color="white",
                              command=lambda x=k: self._key(x)
                              ).grid(row=r, column=c, padx=5, pady=5)

        ctk.CTkButton(self, text="← Cancel / Back",
                      width=160, height=36, corner_radius=10,
                      fg_color="#1E2D4A", hover_color=DANGER,
                      command=self.on_cancel).pack(pady=12)

        self.master.bind("<Key>", self._kb)

    def _key(self, k):
        if k == "⌫":
            self._digits = self._digits[:-1]
        elif k == "✔":
            self._verify()
            return
        elif len(self._digits) < 4:
            self._digits.append(k)
        self._pin_var.set("●" * len(self._digits))

    def _kb(self, event):
        if event.char.isdigit():
            self._key(event.char)
        elif event.keysym == "BackSpace":
            self._key("⌫")
        elif event.keysym == "Return":
            self._verify()

    def _verify(self):
        from utils import verify_password
        pin = "".join(self._digits)
        if verify_password(pin, self.account.pin_hash):
            self._hint.configure(text="✔  Access Granted", text_color=SUCCESS)
            self.master.after(600, self.on_success)
        else:
            self._attempts += 1
            self._digits = []
            self._pin_var.set("")
            remaining = MAX_LOGIN_ATTEMPTS - self._attempts
            if remaining <= 0:
                self._hint.configure(
                    text="🔒  Too many wrong PINs. Session ended.",
                    text_color=DANGER)
                self.master.after(2000, self.on_cancel)
            else:
                self._hint.configure(
                    text=f"✖  Wrong PIN. {remaining} attempt(s) left.",
                    text_color=DANGER)
            flash(self._hint, DANGER, DANGER)


# ═══════════════════════════════════════════════════════════════
#  ADMIN LOGIN SCREEN
# ═══════════════════════════════════════════════════════════════

class AdminLoginScreen(ctk.CTkFrame):
    def __init__(self, master, db: DatabaseManager,
                 on_success, on_back):
        super().__init__(master, fg_color="transparent")
        self.db         = db
        self.on_success = on_success
        self.on_back    = on_back
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=CARD_BG,
                           corner_radius=20, border_width=1,
                           border_color=BORDER)
        hdr.pack(fill="x", padx=40, pady=(40, 20))
        ctk.CTkLabel(hdr, text="🔑", font=("Helvetica", 52)).pack(pady=(20, 2))
        ctk.CTkLabel(hdr, text="Admin Portal",
                     font=("Georgia", 24, "bold"),
                     text_color=WARNING).pack()
        ctk.CTkLabel(hdr, text=BANK_NAME,
                     font=("Helvetica", 12),
                     text_color=TEXT_DIM).pack(pady=(0, 18))

        card = ctk.CTkFrame(self, fg_color=CARD_BG,
                            corner_radius=20, border_width=1,
                            border_color=BORDER)
        card.pack(fill="x", padx=40)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=30, pady=24, fill="x")

        self._uname = _field(inner, "Admin Username", "admin")
        self._pw    = _field(inner, "Admin Password", "", show="●")
        self._hint  = _hint_lbl(inner)

        ctk.CTkButton(inner, text="Access Admin Panel  →",
                      height=42, corner_radius=12,
                      font=("Helvetica", 14, "bold"),
                      fg_color=WARNING, hover_color="#E65100",
                      text_color=BG_DARK,
                      command=self._login).pack(fill="x", pady=(6, 0))

        ctk.CTkButton(self, text="← Back to Login",
                      width=160, height=36, corner_radius=10,
                      fg_color="#1E2D4A", hover_color="#2A3D5A",
                      command=self.on_back).pack(pady=14)

        self._pw.bind("<Return>", lambda e: self._login())

    def _login(self):
        from utils import verify_password
        uname = self._uname.get().strip()
        pw    = self._pw.get()
        user  = self.db.get_user_by_username(uname)
        if not user or not user.is_admin:
            self._hint.configure(text="✖  Invalid admin credentials.")
            return
        if not verify_password(pw, user.password_hash):
            self._hint.configure(text="✖  Wrong password.")
            return
        logger.info(f"Admin '{uname}' logged in.")
        self.on_success(user)