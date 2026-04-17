import tkinter as tk
from tkinter import ttk
from collections import deque
from datetime import datetime

# ============================================================
#  SMART BANKING SYSTEM
#  Concepts: OOP, Inheritance, Polymorphism, LRU Cache,
#            Linear Search, Sorting, Observer Pattern
# ============================================================


# --------------------------------------------------------------
#  LRU CACHE — stores last N transactions
# --------------------------------------------------------------
class LRUCache:
    def __init__(self, capacity=10):
        self.cache = deque(maxlen=capacity)
        self.capacity = capacity

    def put(self, transaction):
        # Remove duplicate if exists, then append
        self.cache = deque(
            [t for t in self.cache if t["id"] != transaction["id"]],
            maxlen=self.capacity,
        )
        self.cache.append(transaction)

    def get_all(self):
        return list(reversed(self.cache))


tx_counter = 0
lru = LRUCache(10)


# --------------------------------------------------------------
#  NOTIFICATION SYSTEM — Polymorphism (base + 3 subclasses)
# --------------------------------------------------------------
class Notification:
    def send(self, msg):
        raise NotImplementedError


class SMSNotification(Notification):
    def send(self, msg):
        return {"type": "SMS", "msg": msg, "time": datetime.now().strftime("%I:%M:%S %p")}


class EmailNotification(Notification):
    def send(self, msg):
        return {"type": "Email", "msg": msg, "time": datetime.now().strftime("%I:%M:%S %p")}


class AppNotification(Notification):
    def send(self, msg):
        return {"type": "App", "msg": msg, "time": datetime.now().strftime("%I:%M:%S %p")}


notifiers = [SMSNotification(), EmailNotification(), AppNotification()]


# --------------------------------------------------------------
#  ACCOUNT CLASSES — Inheritance
# --------------------------------------------------------------
class BankAccount:
    def __init__(self, name, acc_id, balance, acc_type):
        self.name = name
        self.acc_id = acc_id
        self.balance = balance
        self.acc_type = acc_type

    def deposit(self, amount):
        self.balance += amount
        return True, ""

    def withdraw(self, amount):
        raise NotImplementedError


class SavingsAccount(BankAccount):
    MIN_BAL = 500

    def __init__(self, name, acc_id, balance):
        super().__init__(name, acc_id, balance, "Savings")

    def withdraw(self, amount):
        if self.balance - amount < self.MIN_BAL:
            return False, f"Minimum balance ₹{self.MIN_BAL} required for Savings"
        self.balance -= amount
        return True, ""


class CheckingAccount(BankAccount):
    OVERDRAFT = 1000

    def __init__(self, name, acc_id, balance):
        super().__init__(name, acc_id, balance, "Checking")

    def withdraw(self, amount):
        if self.balance - amount < -self.OVERDRAFT:
            return False, f"Overdraft limit ₹{self.OVERDRAFT} exceeded"
        self.balance -= amount
        return True, ""


# --------------------------------------------------------------
#  SEARCH — Linear Search
# --------------------------------------------------------------
def search_by_name(accounts, query):
    q = query.lower()
    return [a for a in accounts if q in a.name.lower()]


def search_by_id(accounts, query):
    q = query.lower()
    return [a for a in accounts if q in a.acc_id.lower()]


# ============================================================
#  MAIN APPLICATION
# ============================================================
class SmartBankingApp:
    # Color palette
    BG = "#0f1117"
    CARD = "#181a22"
    CARD_ALT = "#1e2130"
    BORDER = "#2a2d3a"
    ACCENT = "#38bdf8"
    ACCENT_DIM = "#1e3a5f"
    GREEN = "#34d399"
    GREEN_DIM = "#0d3b2a"
    RED = "#f87171"
    RED_DIM = "#3b1515"
    YELLOW = "#fbbf24"
    YELLOW_DIM = "#3b2e0a"
    TEXT = "#e4e7ef"
    TEXT_DIM = "#6b7294"
    TEXT_MUTED = "#464b6b"
    WHITE = "#ffffff"

    def __init__(self, root):
        self.root = root
        self.root.title("Smart Banking System")
        self.root.geometry("880x720")
        self.root.configure(bg=self.BG)
        self.root.minsize(780, 650)

        self.accounts = []
        self.existing_ids = set()
        self.notifications = []
        self.selected_index = None

        self._setup_styles()
        self._build_ui()
        self._show_toast("Welcome! Create an account to get started.", "info")

    # ----------------------------------------------------------
    #  STYLES
    # ----------------------------------------------------------
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Card.TFrame", background=self.CARD)
        style.configure("BG.TFrame", background=self.BG)
        style.configure("CardAlt.TFrame", background=self.CARD_ALT)

        style.configure("Title.TLabel", background=self.BG, foreground=self.WHITE,
                         font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=self.BG, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 9))
        style.configure("Card.TLabel", background=self.CARD, foreground=self.TEXT,
                         font=("Segoe UI", 10))
        style.configure("CardBold.TLabel", background=self.CARD, foreground=self.WHITE,
                         font=("Segoe UI", 10, "bold"))
        style.configure("CardDim.TLabel", background=self.CARD, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 9))
        style.configure("CardSection.TLabel", background=self.CARD, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 9, "bold"))

        style.configure("StatLabel.TLabel", background=self.CARD, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 8))
        style.configure("StatAccent.TLabel", background=self.CARD, foreground=self.ACCENT,
                         font=("Consolas", 18, "bold"))
        style.configure("StatGreen.TLabel", background=self.CARD, foreground=self.GREEN,
                         font=("Consolas", 18, "bold"))
        style.configure("StatYellow.TLabel", background=self.CARD, foreground=self.YELLOW,
                         font=("Consolas", 18, "bold"))

        style.configure("Accent.TButton", background=self.ACCENT, foreground=self.BG,
                         font=("Segoe UI", 10, "bold"), borderwidth=0, padding=(12, 8))
        style.map("Accent.TButton",
                   background=[("active", "#60ccf8"), ("pressed", "#2090c8")])

        style.configure("Green.TButton", background=self.GREEN, foreground=self.BG,
                         font=("Segoe UI", 10, "bold"), borderwidth=0, padding=(12, 8))
        style.map("Green.TButton",
                   background=[("active", "#5ee8b5"), ("pressed", "#22b080")])

        style.configure("Red.TButton", background=self.RED, foreground=self.WHITE,
                         font=("Segoe UI", 10, "bold"), borderwidth=0, padding=(12, 8))
        style.map("Red.TButton",
                   background=[("active", "#faa0a0"), ("pressed", "#d04040")])

        style.configure("Tab.TButton", background=self.CARD, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 10, "bold"), borderwidth=0, padding=(16, 10))
        style.map("Tab.TButton",
                   background=[("active", self.CARD_ALT)])

        style.configure("ActiveTab.TButton", background=self.ACCENT, foreground=self.BG,
                         font=("Segoe UI", 10, "bold"), borderwidth=0, padding=(16, 10))

        style.configure("Search.TButton", background=self.CARD_ALT, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 9, "bold"), borderwidth=0, padding=(10, 6))
        style.map("Search.TButton",
                   background=[("active", self.ACCENT_DIM)])

        style.configure("SearchActive.TButton", background=self.ACCENT_DIM, foreground=self.ACCENT,
                         font=("Segoe UI", 9, "bold"), borderwidth=0, padding=(10, 6))

        style.configure("Radio.TRadiobutton", background=self.CARD, foreground=self.TEXT,
                         font=("Segoe UI", 10), indicatorcolor=self.ACCENT)
        style.map("Radio.TRadiobutton",
                   background=[("active", self.CARD)])

        # Treeview
        style.configure("Bank.Treeview",
                         background=self.CARD, foreground=self.TEXT, fieldbackground=self.CARD,
                         borderwidth=0, font=("Segoe UI", 10), rowheight=32)
        style.configure("Bank.Treeview.Heading",
                         background=self.CARD_ALT, foreground=self.TEXT_DIM,
                         font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("Bank.Treeview",
                   background=[("selected", self.ACCENT_DIM)],
                   foreground=[("selected", self.ACCENT)])
        style.map("Bank.Treeview.Heading",
                   background=[("active", self.BORDER)])

    # ----------------------------------------------------------
    #  BUILD UI
    # ----------------------------------------------------------
    def _build_ui(self):
        # Main container with scrollbar support
        main = ttk.Frame(self.root, style="BG.TFrame")
        main.pack(fill="both", expand=True, padx=12, pady=8)

        # ── Header ──
        ttk.Label(main, text="Smart Banking System", style="Title.TLabel").pack(pady=(4, 0))
        ttk.Label(main, text="OOP  ·  LRU CACHE  ·  INHERITANCE  ·  POLYMORPHISM  ·  SEARCH  ·  SORTING",
                  style="Subtitle.TLabel").pack(pady=(0, 8))

        # ── Stats Row ──
        stats_frame = ttk.Frame(main, style="BG.TFrame")
        stats_frame.pack(fill="x", pady=(0, 6))
        stats_frame.columnconfigure((0, 1, 2), weight=1)

        self.stat_balance = self._build_stat(stats_frame, "TOTAL BALANCE", "₹0", "StatAccent.TLabel", 0)
        self.stat_savings = self._build_stat(stats_frame, "SAVINGS", "0", "StatGreen.TLabel", 1)
        self.stat_checking = self._build_stat(stats_frame, "CHECKING", "0", "StatYellow.TLabel", 2)

        # ── Tabs ──
        tab_frame = ttk.Frame(main, style="Card.TFrame")
        tab_frame.pack(fill="x", pady=(0, 6), ipady=2)
        tab_frame.columnconfigure((0, 1, 2), weight=1)

        self.tabs = {}
        self.current_tab = "accounts"
        for i, (key, label) in enumerate([("accounts", "Accounts"), ("create", "Create Account"), ("notifications", "Notifications")]):
            btn = ttk.Button(tab_frame, text=label, style="Tab.TButton",
                             command=lambda k=key: self._switch_tab(k))
            btn.grid(row=0, column=i, sticky="ew", padx=2, pady=2)
            self.tabs[key] = btn

        # ── Content Area ──
        self.content = ttk.Frame(main, style="BG.TFrame")
        self.content.pack(fill="both", expand=True)

        # Build all tab frames
        self._build_accounts_tab()
        self._build_create_tab()
        self._build_notifications_tab()

        self._switch_tab("accounts")

        # ── Toast ──
        self.toast_label = tk.Label(self.root, text="", bg=self.ACCENT, fg=self.BG,
                                     font=("Segoe UI", 10, "bold"), padx=20, pady=8)

        # ── Footer ──
        ttk.Label(main, text="Smart Banking System — Training Project",
                  style="Subtitle.TLabel").pack(pady=(6, 2))

    def _build_stat(self, parent, label, value, val_style, col):
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.grid(row=0, column=col, sticky="ew", padx=3)
        frame.configure(padding=(12, 10))
        ttk.Label(frame, text=label, style="StatLabel.TLabel").pack(anchor="w")
        val_label = ttk.Label(frame, text=value, style=val_style)
        val_label.pack(anchor="w")
        return val_label

    # ----------------------------------------------------------
    #  TAB: CREATE ACCOUNT
    # ----------------------------------------------------------
    def _build_create_tab(self):
        self.create_frame = ttk.Frame(self.content, style="Card.TFrame")
        self.create_frame.configure(padding=16)

        ttk.Label(self.create_frame, text="● NEW ACCOUNT", style="CardSection.TLabel").pack(anchor="w", pady=(0, 12))

        # Row 1: ID + Name
        row1 = ttk.Frame(self.create_frame, style="Card.TFrame")
        row1.pack(fill="x", pady=(0, 8))
        row1.columnconfigure((0, 1), weight=1)

        ttk.Label(row1, text="Account ID", style="CardDim.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.entry_acc_id = tk.Entry(row1, bg=self.BG, fg=self.TEXT, insertbackground=self.TEXT,
                                      font=("Segoe UI", 11), relief="flat", bd=0,
                                      highlightthickness=1, highlightbackground=self.BORDER,
                                      highlightcolor=self.ACCENT)
        self.entry_acc_id.grid(row=1, column=0, sticky="ew", padx=(0, 6), ipady=6)

        ttk.Label(row1, text="Account Name", style="CardDim.TLabel").grid(row=0, column=1, sticky="w", padx=(6, 0))
        self.entry_name = tk.Entry(row1, bg=self.BG, fg=self.TEXT, insertbackground=self.TEXT,
                                    font=("Segoe UI", 11), relief="flat", bd=0,
                                    highlightthickness=1, highlightbackground=self.BORDER,
                                    highlightcolor=self.ACCENT)
        self.entry_name.grid(row=1, column=1, sticky="ew", padx=(6, 0), ipady=6)

        # Row 2: Balance
        ttk.Label(self.create_frame, text="Initial Balance (₹)", style="CardDim.TLabel").pack(anchor="w")
        self.entry_balance = tk.Entry(self.create_frame, bg=self.BG, fg=self.TEXT, insertbackground=self.TEXT,
                                       font=("Segoe UI", 11), relief="flat", bd=0,
                                       highlightthickness=1, highlightbackground=self.BORDER,
                                       highlightcolor=self.ACCENT)
        self.entry_balance.pack(fill="x", ipady=6, pady=(2, 10))

        # Row 3: Account Type
        self.acc_type_var = tk.StringVar(value="savings")
        type_frame = ttk.Frame(self.create_frame, style="Card.TFrame")
        type_frame.pack(fill="x", pady=(0, 14))
        ttk.Radiobutton(type_frame, text="Savings (Min ₹500)", variable=self.acc_type_var,
                         value="savings", style="Radio.TRadiobutton").pack(side="left", padx=(0, 20))
        ttk.Radiobutton(type_frame, text="Checking (₹1000 Overdraft)", variable=self.acc_type_var,
                         value="checking", style="Radio.TRadiobutton").pack(side="left")

        ttk.Button(self.create_frame, text="Create Account", style="Accent.TButton",
                   command=self._create_account).pack(fill="x")

    # ----------------------------------------------------------
    #  TAB: ACCOUNTS (Search + Table + Transactions)
    # ----------------------------------------------------------
    def _build_accounts_tab(self):
        self.accounts_frame = ttk.Frame(self.content, style="BG.TFrame")

        # ── Search Card ──
        search_card = ttk.Frame(self.accounts_frame, style="Card.TFrame")
        search_card.pack(fill="x", pady=(0, 6))
        search_card.configure(padding=12)

        ttk.Label(search_card, text="● SEARCH ACCOUNTS", style="CardSection.TLabel").pack(anchor="w", pady=(0, 8))

        search_row = ttk.Frame(search_card, style="Card.TFrame")
        search_row.pack(fill="x")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_account_tree())
        self.entry_search = tk.Entry(search_row, textvariable=self.search_var,
                                      bg=self.BG, fg=self.TEXT, insertbackground=self.TEXT,
                                      font=("Segoe UI", 11), relief="flat", bd=0,
                                      highlightthickness=1, highlightbackground=self.BORDER,
                                      highlightcolor=self.ACCENT)
        self.entry_search.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))

        self.search_mode = tk.StringVar(value="name")
        self.btn_search_name = ttk.Button(search_row, text="By Name", style="SearchActive.TButton",
                                           command=lambda: self._set_search_mode("name"))
        self.btn_search_name.pack(side="left", padx=(0, 4))
        self.btn_search_id = ttk.Button(search_row, text="By ID", style="Search.TButton",
                                         command=lambda: self._set_search_mode("id"))
        self.btn_search_id.pack(side="left")

        # ── Transaction Card ──
        self.tx_card = ttk.Frame(self.accounts_frame, style="Card.TFrame")
        self.tx_card.configure(padding=12)

        self.tx_header = ttk.Label(self.tx_card, text="● TRANSACTION", style="CardSection.TLabel")
        self.tx_header.pack(anchor="w")
        self.tx_info = ttk.Label(self.tx_card, text="Select an account from the table below", style="CardDim.TLabel")
        self.tx_info.pack(anchor="w", pady=(2, 8))

        tx_row = ttk.Frame(self.tx_card, style="Card.TFrame")
        tx_row.pack(fill="x")

        self.entry_amount = tk.Entry(tx_row, bg=self.BG, fg=self.TEXT, insertbackground=self.TEXT,
                                      font=("Segoe UI", 11), relief="flat", bd=0,
                                      highlightthickness=1, highlightbackground=self.BORDER,
                                      highlightcolor=self.ACCENT)
        self.entry_amount.insert(0, "")
        self.entry_amount.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))

        ttk.Button(tx_row, text="Deposit", style="Green.TButton",
                   command=self._deposit).pack(side="left", padx=(0, 4))
        ttk.Button(tx_row, text="Withdraw", style="Red.TButton",
                   command=self._withdraw).pack(side="left")

        self.tx_card.pack(fill="x", pady=(0, 6))

        # ── Accounts Table ──
        table_card = ttk.Frame(self.accounts_frame, style="Card.TFrame")
        table_card.pack(fill="both", expand=True, pady=(0, 6))
        table_card.configure(padding=12)

        header_row = ttk.Frame(table_card, style="Card.TFrame")
        header_row.pack(fill="x", pady=(0, 8))
        ttk.Label(header_row, text="● ALL ACCOUNTS", style="CardSection.TLabel").pack(side="left")
        ttk.Label(header_row, text="Click row to select  ·  Click header to sort",
                  style="CardDim.TLabel").pack(side="right")

        tree_frame = ttk.Frame(table_card, style="Card.TFrame")
        tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tree_frame, style="Bank.Treeview",
                                  columns=("name", "id", "type", "balance"),
                                  show="headings", selectmode="browse")
        self.tree.heading("name", text="Name", command=lambda: self._sort("name"))
        self.tree.heading("id", text="Account ID", command=lambda: self._sort("id"))
        self.tree.heading("type", text="Type", command=lambda: self._sort("type"))
        self.tree.heading("balance", text="Balance", command=lambda: self._sort("balance"))

        self.tree.column("name", width=180, minwidth=120)
        self.tree.column("id", width=120, minwidth=80)
        self.tree.column("type", width=100, minwidth=70)
        self.tree.column("balance", width=130, minwidth=90, anchor="e")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        self.sort_field = None
        self.sort_dir = "asc"

        # ── Recent Transactions (LRU Cache) ──
        tx_history_card = ttk.Frame(self.accounts_frame, style="Card.TFrame")
        tx_history_card.pack(fill="x", pady=(0, 6))
        tx_history_card.configure(padding=12)

        tx_hist_header = ttk.Frame(tx_history_card, style="Card.TFrame")
        tx_hist_header.pack(fill="x", pady=(0, 8))
        ttk.Label(tx_hist_header, text="● RECENT TRANSACTIONS", style="CardSection.TLabel").pack(side="left")
        ttk.Label(tx_hist_header, text="LRU Cache (last 10)", style="CardDim.TLabel").pack(side="right")

        self.tx_list = tk.Listbox(tx_history_card, bg=self.CARD, fg=self.TEXT,
                                   font=("Consolas", 10), relief="flat", bd=0,
                                   selectbackground=self.ACCENT_DIM, selectforeground=self.ACCENT,
                                   highlightthickness=0, height=5)
        self.tx_list.pack(fill="x")

    # ----------------------------------------------------------
    #  TAB: NOTIFICATIONS
    # ----------------------------------------------------------
    def _build_notifications_tab(self):
        self.notif_frame = ttk.Frame(self.content, style="Card.TFrame")
        self.notif_frame.configure(padding=12)

        ttk.Label(self.notif_frame, text="● NOTIFICATION LOG", style="CardSection.TLabel").pack(anchor="w", pady=(0, 8))

        self.notif_list = tk.Listbox(self.notif_frame, bg=self.CARD, fg=self.TEXT,
                                      font=("Consolas", 10), relief="flat", bd=0,
                                      selectbackground=self.ACCENT_DIM, selectforeground=self.ACCENT,
                                      highlightthickness=0, height=20)
        self.notif_list.pack(fill="both", expand=True)

    # ----------------------------------------------------------
    #  TAB SWITCHING
    # ----------------------------------------------------------
    def _switch_tab(self, tab):
        self.current_tab = tab

        # Hide all
        for frame in (self.accounts_frame, self.create_frame, self.notif_frame):
            frame.pack_forget()

        # Update button styles
        for key, btn in self.tabs.items():
            btn.configure(style="ActiveTab.TButton" if key == tab else "Tab.TButton")

        # Update tab labels with counts
        self.tabs["accounts"].configure(text=f"Accounts ({len(self.accounts)})")
        self.tabs["notifications"].configure(text=f"Notifications ({len(self.notifications)})")

        # Show selected
        if tab == "accounts":
            self.accounts_frame.pack(fill="both", expand=True)
        elif tab == "create":
            self.create_frame.pack(fill="both", expand=True)
        elif tab == "notifications":
            self.notif_frame.pack(fill="both", expand=True)

    # ----------------------------------------------------------
    #  SEARCH MODE TOGGLE
    # ----------------------------------------------------------
    def _set_search_mode(self, mode):
        self.search_mode.set(mode)
        self.search_var.set("")
        if mode == "name":
            self.btn_search_name.configure(style="SearchActive.TButton")
            self.btn_search_id.configure(style="Search.TButton")
            self.entry_search.configure()
        else:
            self.btn_search_name.configure(style="Search.TButton")
            self.btn_search_id.configure(style="SearchActive.TButton")
        self._refresh_account_tree()

    # ----------------------------------------------------------
    #  SORTING
    # ----------------------------------------------------------
    def _sort(self, field):
        if self.sort_field == field:
            self.sort_dir = "desc" if self.sort_dir == "asc" else "asc"
        else:
            self.sort_field = field
            self.sort_dir = "asc"
        self._refresh_account_tree()

    # ----------------------------------------------------------
    #  REFRESH FUNCTIONS
    # ----------------------------------------------------------
    def _refresh_stats(self):
        total = sum(a.balance for a in self.accounts)
        sav = sum(1 for a in self.accounts if a.acc_type == "Savings")
        chk = sum(1 for a in self.accounts if a.acc_type == "Checking")
        self.stat_balance.configure(text=f"₹{total:,.2f}")
        self.stat_savings.configure(text=str(sav))
        self.stat_checking.configure(text=str(chk))

    def _refresh_account_tree(self):
        self.tree.delete(*self.tree.get_children())

        query = self.search_var.get().strip()
        if query:
            if self.search_mode.get() == "name":
                filtered = search_by_name(self.accounts, query)
            else:
                filtered = search_by_id(self.accounts, query)
        else:
            filtered = list(self.accounts)

        # Sort
        if self.sort_field:
            rev = self.sort_dir == "desc"
            if self.sort_field == "name":
                filtered.sort(key=lambda a: a.name.lower(), reverse=rev)
            elif self.sort_field == "id":
                filtered.sort(key=lambda a: a.acc_id.lower(), reverse=rev)
            elif self.sort_field == "type":
                filtered.sort(key=lambda a: a.acc_type, reverse=rev)
            elif self.sort_field == "balance":
                filtered.sort(key=lambda a: a.balance, reverse=rev)

        # Update headings with sort arrows
        for col, label in [("name", "Name"), ("id", "Account ID"), ("type", "Type"), ("balance", "Balance")]:
            arrow = ""
            if self.sort_field == col:
                arrow = " ▲" if self.sort_dir == "asc" else " ▼"
            self.tree.heading(col, text=label + arrow)

        for acc in filtered:
            bal_str = f"₹{acc.balance:,.2f}"
            self.tree.insert("", "end", iid=acc.acc_id,
                             values=(acc.name, acc.acc_id, acc.acc_type, bal_str))

    def _refresh_transactions(self):
        self.tx_list.delete(0, tk.END)
        for tx in lru.get_all():
            icon = "↓ DEPOSIT " if tx["type"] == "deposit" else "↑ WITHDRAW"
            line = f"  {icon}  ₹{tx['amount']:,.2f}   {tx['account']} ({tx['acc_id']})   {tx['time']}"
            self.tx_list.insert(tk.END, line)

    def _refresh_notifications(self):
        self.notif_list.delete(0, tk.END)
        for n in self.notifications:
            line = f"  [{n['type']:>5}]  {n['msg']}    {n['time']}"
            self.notif_list.insert(tk.END, line)

    def _update_tx_card(self):
        if self.selected_index is not None and self.selected_index < len(self.accounts):
            acc = self.accounts[self.selected_index]
            self.tx_header.configure(text=f"● TRANSACTION — {acc.name}")
            info = f"Balance: ₹{acc.balance:,.2f}"
            if acc.acc_type == "Savings":
                info += "  ·  Min: ₹500"
            else:
                info += "  ·  Overdraft: ₹1,000"
            self.tx_info.configure(text=info)
        else:
            self.tx_header.configure(text="● TRANSACTION")
            self.tx_info.configure(text="Select an account from the table below")

    # ----------------------------------------------------------
    #  TREE SELECTION
    # ----------------------------------------------------------
    def _on_tree_select(self, event):
        sel = self.tree.selection()
        if sel:
            acc_id = sel[0]
            for i, acc in enumerate(self.accounts):
                if acc.acc_id == acc_id:
                    self.selected_index = i
                    break
        else:
            self.selected_index = None
        self._update_tx_card()

    # ----------------------------------------------------------
    #  NOTIFY ALL — Observer / Polymorphism
    # ----------------------------------------------------------
    def _notify_all(self, msg):
        for n in notifiers:
            entry = n.send(msg)
            if entry:
                self.notifications.insert(0, entry)
        # Keep last 50
        self.notifications = self.notifications[:50]
        self._refresh_notifications()
        self._switch_tab(self.current_tab)  # Update tab counts

    # ----------------------------------------------------------
    #  TOAST NOTIFICATION (instead of spamming messageboxes)
    # ----------------------------------------------------------
    def _show_toast(self, msg, toast_type="info"):
        colors = {
            "info": self.ACCENT,
            "success": self.GREEN,
            "error": self.RED,
        }
        fg = self.BG if toast_type != "error" else self.WHITE
        self.toast_label.configure(text=msg, bg=colors.get(toast_type, self.ACCENT), fg=fg)
        self.toast_label.place(relx=0.5, y=8, anchor="n")
        self.root.after(3000, self._hide_toast)

    def _hide_toast(self):
        self.toast_label.place_forget()

    # ----------------------------------------------------------
    #  OPERATIONS
    # ----------------------------------------------------------
    def _create_account(self):
        acc_id = self.entry_acc_id.get().strip()
        name = self.entry_name.get().strip()
        bal_str = self.entry_balance.get().strip()

        if not acc_id or not name or not bal_str:
            return self._show_toast("All fields are required", "error")
        if acc_id in self.existing_ids:
            return self._show_toast("Account ID already exists", "error")

        try:
            balance = float(bal_str)
        except ValueError:
            return self._show_toast("Enter a valid number for balance", "error")

        if balance < 0:
            return self._show_toast("Balance cannot be negative", "error")

        acc_type = self.acc_type_var.get()

        if acc_type == "savings" and balance < 500:
            return self._show_toast("Savings account needs minimum ₹500", "error")

        if acc_type == "savings":
            acc = SavingsAccount(name, acc_id, balance)
        else:
            acc = CheckingAccount(name, acc_id, balance)

        self.accounts.append(acc)
        self.existing_ids.add(acc_id)

        # Clear fields
        self.entry_acc_id.delete(0, tk.END)
        self.entry_name.delete(0, tk.END)
        self.entry_balance.delete(0, tk.END)

        self._refresh_account_tree()
        self._refresh_stats()
        self._notify_all(f"Account created for {name} ({acc_type.title()})")
        self._show_toast(f"Account created for {name}", "success")

    def _deposit(self):
        if self.selected_index is None:
            return self._show_toast("Select an account first", "error")

        try:
            amount = float(self.entry_amount.get().strip())
        except ValueError:
            return self._show_toast("Enter a valid amount", "error")

        if amount <= 0:
            return self._show_toast("Amount must be greater than 0", "error")

        acc = self.accounts[self.selected_index]
        ok, err = acc.deposit(amount)
        if not ok:
            return self._show_toast(err, "error")

        global tx_counter
        tx_counter += 1
        lru.put({"id": tx_counter, "type": "deposit", "amount": amount,
                 "account": acc.name, "acc_id": acc.acc_id,
                 "time": datetime.now().strftime("%I:%M:%S %p")})

        self.entry_amount.delete(0, tk.END)
        self._refresh_account_tree()
        self._refresh_stats()
        self._refresh_transactions()
        self._update_tx_card()
        self._notify_all(f"₹{amount:,.2f} credited to {acc.name}")
        self._show_toast(f"₹{amount:,.2f} deposited to {acc.name}", "success")

        # Re-select the account in the tree
        if acc.acc_id in self.tree.get_children():
            self.tree.selection_set(acc.acc_id)

    def _withdraw(self):
        if self.selected_index is None:
            return self._show_toast("Select an account first", "error")

        try:
            amount = float(self.entry_amount.get().strip())
        except ValueError:
            return self._show_toast("Enter a valid amount", "error")

        if amount <= 0:
            return self._show_toast("Amount must be greater than 0", "error")

        acc = self.accounts[self.selected_index]
        ok, err = acc.withdraw(amount)
        if not ok:
            return self._show_toast(err, "error")

        global tx_counter
        tx_counter += 1
        lru.put({"id": tx_counter, "type": "withdraw", "amount": amount,
                 "account": acc.name, "acc_id": acc.acc_id,
                 "time": datetime.now().strftime("%I:%M:%S %p")})

        self.entry_amount.delete(0, tk.END)
        self._refresh_account_tree()
        self._refresh_stats()
        self._refresh_transactions()
        self._update_tx_card()
        self._notify_all(f"₹{amount:,.2f} debited from {acc.name}")
        self._show_toast(f"₹{amount:,.2f} withdrawn from {acc.name}", "success")

        if acc.acc_id in self.tree.get_children():
            self.tree.selection_set(acc.acc_id)


# ============================================================
#  RUN
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = SmartBankingApp(root)
    root.mainloop()