import string
import secrets
import tkinter as tk
from tkinter import messagebox
import pyperclip

class CyberKeyGen:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXUS KEYGEN TERMINAL")
        self.root.geometry("450x580")
        self.root.resizable(False, False)
        
        # Cyberpunk Theme Colors
        self.bg_main = "#0a0a0c"
        self.bg_alt = "#111116"
        self.fg_neon = "#00ffcc"
        self.fg_alert = "#ff003c"
        self.fg_warn = "#ff9500"
        
        self.root.configure(bg=self.bg_main)
        self.history = []
        
        # Variables
        self.len_var = tk.IntVar(value=16)
        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.num_var = tk.BooleanVar(value=True)
        self.sym_var = tk.BooleanVar(value=True)
        self.ambig_var = tk.BooleanVar(value=False)
        
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Label(self.root, text="[ SYSTEM: SECURE KEYGEN ]", font=("Courier", 16, "bold"), bg=self.bg_main, fg=self.fg_neon)
        header.pack(pady=(20, 10))

        # Password Display
        self.pwd_display = tk.Entry(self.root, font=("Courier", 18, "bold"), bg=self.bg_alt, fg="#ffffff", justify="center", bd=1, insertbackground=self.fg_neon)
        self.pwd_display.pack(fill="x", padx=20, pady=10, ipady=8)
        self.pwd_display.insert(0, "WAITING_FOR_EXECUTION...")
        self.pwd_display.config(state="readonly")

        # Strength Indicator
        self.strength_lbl = tk.Label(self.root, text="STRENGTH: --", font=("Courier", 12, "bold"), bg=self.bg_main, fg="#555555")
        self.strength_lbl.pack(pady=(0, 15))

        # Controls Panel
        panel = tk.Frame(self.root, bg=self.bg_alt, bd=1, relief="ridge")
        panel.pack(fill="x", padx=20, pady=5, ipadx=10, ipady=10)

        # Length Slider
        len_frame = tk.Frame(panel, bg=self.bg_alt)
        len_frame.pack(fill="x", pady=5)
        tk.Label(len_frame, text="LENGTH (8-64):", font=("Courier", 10), bg=self.bg_alt, fg=self.fg_neon).pack(side="left", padx=5)
        self.len_val_lbl = tk.Label(len_frame, text="16", font=("Courier", 10, "bold"), bg=self.bg_alt, fg="#ffffff")
        self.len_val_lbl.pack(side="right", padx=10)
        
        len_slider = tk.Scale(panel, from_=8, to_=64, orient="horizontal", variable=self.len_var, bg=self.bg_alt, fg=self.fg_neon, highlightthickness=0, showvalue=0, command=self._update_len_lbl)
        len_slider.pack(fill="x", padx=10, pady=5)

        # Checkboxes (Custom Styled for Dark Mode)
        chk_opts = {"bg": self.bg_alt, "fg": "#ffffff", "selectcolor": self.bg_main, "activebackground": self.bg_alt, "activeforeground": self.fg_neon, "font": ("Courier", 10)}
        
        tk.Checkbutton(panel, text="UPPERCASE (A-Z)", variable=self.upper_var, **chk_opts).pack(anchor="w", padx=10, pady=2)
        tk.Checkbutton(panel, text="LOWERCASE (a-z)", variable=self.lower_var, **chk_opts).pack(anchor="w", padx=10, pady=2)
        tk.Checkbutton(panel, text="NUMBERS (0-9)", variable=self.num_var, **chk_opts).pack(anchor="w", padx=10, pady=2)
        tk.Checkbutton(panel, text="SYMBOLS (!@#...)", variable=self.sym_var, **chk_opts).pack(anchor="w", padx=10, pady=2)
        tk.Checkbutton(panel, text="EXCLUDE AMBIGUOUS (I,l,O,0,1)", variable=self.ambig_var, **chk_opts).pack(anchor="w", padx=10, pady=2)

        # Generate Button
        tk.Button(self.root, text="GENERATE & COPY", font=("Courier", 14, "bold"), bg=self.bg_main, fg=self.fg_neon, activebackground=self.fg_neon, activeforeground="black", bd=1, command=self.generate).pack(pady=20, ipadx=10, ipady=5)

        # History Box
        hist_frame = tk.Frame(self.root, bg=self.bg_alt)
        hist_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        tk.Label(hist_frame, text="[ RECENT GENERATIONS ]", font=("Courier", 10), bg=self.bg_alt, fg="#555555").pack(pady=5)
        
        self.history_list = tk.Listbox(hist_frame, bg=self.bg_main, fg="#888888", font=("Courier", 10), bd=0, highlightthickness=0, justify="center")
        self.history_list.pack(fill="both", expand=True, padx=5, pady=5)

    def _update_len_lbl(self, val):
        self.len_val_lbl.config(text=str(val))

    def generate(self):
        length = self.len_var.get()
        use_u, use_l, use_n, use_s = self.upper_var.get(), self.lower_var.get(), self.num_var.get(), self.sym_var.get()
        exclude_ambig = self.ambig_var.get()

        if not any([use_u, use_l, use_n, use_s]):
            messagebox.showwarning("AUTH ERROR", "Select at least one character type to execute.")
            return

        ambiguous = "Il1O0"
        pool = ""
        guaranteed = []
        
        # Build pools and ensure at least 1 of each selected type
        if use_u:
            chars = string.ascii_uppercase
            if exclude_ambig: chars = "".join(c for c in chars if c not in ambiguous)
            pool += chars
            guaranteed.append(secrets.choice(chars))
            
        if use_l:
            chars = string.ascii_lowercase
            if exclude_ambig: chars = "".join(c for c in chars if c not in ambiguous)
            pool += chars
            guaranteed.append(secrets.choice(chars))
            
        if use_n:
            chars = string.digits
            if exclude_ambig: chars = "".join(c for c in chars if c not in ambiguous)
            pool += chars
            guaranteed.append(secrets.choice(chars))
            
        if use_s:
            chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
            pool += chars
            guaranteed.append(secrets.choice(chars))

        # Fill remaining length
        remaining = length - len(guaranteed)
        if remaining < 0:
            remaining = 0
            
        password_chars = guaranteed + [secrets.choice(pool) for _ in range(remaining)]
        
        # Secure shuffle
        sys_random = secrets.SystemRandom()
        sys_random.shuffle(password_chars)
        password = "".join(password_chars)

        # UI Update
        self.pwd_display.config(state="normal")
        self.pwd_display.delete(0, tk.END)
        self.pwd_display.insert(0, password)
        self.pwd_display.config(state="readonly")

        try:
            pyperclip.copy(password)
        except pyperclip.PyperclipException as exc:
            messagebox.showwarning("CLIPBOARD WARNING", f"Password generated, but clipboard copy failed:\n{exc}")

        # History (Max 5)
        self.history.insert(0, password)
        if len(self.history) > 5:
            self.history.pop()
        
        self.history_list.delete(0, tk.END)
        for p in self.history:
            self.history_list.insert(tk.END, p)

        # Strength Analysis
        types_count = sum([use_u, use_l, use_n, use_s])
        if length >= 14 and types_count >= 3:
            self.strength_lbl.config(text="STRENGTH: OPTIMAL (STRONG)", fg=self.fg_neon)
        elif length >= 10 and types_count >= 2:
            self.strength_lbl.config(text="STRENGTH: ACCEPTABLE (MEDIUM)", fg=self.fg_warn)
        else:
            self.strength_lbl.config(text="STRENGTH: VULNERABLE (WEAK)", fg=self.fg_alert)

if __name__ == "__main__":
    root = tk.Tk()
    app = CyberKeyGen(root)
    root.mainloop()