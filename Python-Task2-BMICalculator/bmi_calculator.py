import os
import sqlite3
import datetime
import tkinter as tk
from contextlib import contextmanager
from tkinter import messagebox
import matplotlib.pyplot as plt

# ================= DATABASE SETUP =================
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus_bmi_tracker.db")

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_NAME, timeout=10.0)
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db():
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bmi_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    weight REAL NOT NULL,
                    height REAL NOT NULL,
                    bmi REAL NOT NULL,
                    category TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
    except sqlite3.Error as e:
        messagebox.showerror("DB Error", f"System Database Failure:\n{e}")

# ================= GUI APPLICATION =================
class CyberBMITracker:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXUS BMI TERMINAL")
        self.root.geometry("400x480")
        self.root.resizable(False, False)
        
        # Cyberpunk Color Palette
        self.bg_color = "#0a0a0c"
        self.fg_color = "#00ffcc"
        self.accent_color = "#ff003c"
        self.btn_bg = "#111116"
        self.root.configure(bg=self.bg_color)
        
        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Label(self.root, text="[ SYSTEM: BMI TRACKER ]", font=("Courier", 16, "bold"), bg=self.bg_color, fg=self.accent_color)
        header.pack(pady=(20, 15))

        # Input Frame
        frame = tk.Frame(self.root, bg=self.bg_color)
        frame.pack(pady=10)

        # User Name
        tk.Label(frame, text="USER_ID:", font=("Courier", 12), bg=self.bg_color, fg=self.fg_color).grid(row=0, column=0, sticky="e", pady=8, padx=5)
        self.user_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.user_var, font=("Courier", 12), bg="#1c1c24", fg="#ffffff", insertbackground=self.fg_color, bd=1).grid(row=0, column=1, pady=8)

        # Weight
        tk.Label(frame, text="WEIGHT (KG):", font=("Courier", 12), bg=self.bg_color, fg=self.fg_color).grid(row=1, column=0, sticky="e", pady=8, padx=5)
        self.weight_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.weight_var, font=("Courier", 12), bg="#1c1c24", fg="#ffffff", insertbackground=self.fg_color, bd=1).grid(row=1, column=1, pady=8)

        # Height
        tk.Label(frame, text="HEIGHT (M):", font=("Courier", 12), bg=self.bg_color, fg=self.fg_color).grid(row=2, column=0, sticky="e", pady=8, padx=5)
        self.height_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.height_var, font=("Courier", 12), bg="#1c1c24", fg="#ffffff", insertbackground=self.fg_color, bd=1).grid(row=2, column=1, pady=8)

        # Buttons
        btn_frame = tk.Frame(self.root, bg=self.bg_color)
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="EXECUTE", font=("Courier", 12, "bold"), bg=self.btn_bg, fg=self.fg_color, activebackground=self.fg_color, activeforeground="black", bd=1, command=self.calculate_save).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="PLOT_DATA", font=("Courier", 12, "bold"), bg=self.btn_bg, fg=self.accent_color, activebackground=self.accent_color, activeforeground="white", bd=1, command=self.plot_trend).grid(row=0, column=1, padx=10)

        # Output Display
        self.result_lbl = tk.Label(self.root, text="STATUS: WAITING FOR INPUT", font=("Courier", 14, "bold"), bg=self.bg_color, fg="#555555")
        self.result_lbl.pack(pady=(20, 5))

        self.cat_lbl = tk.Label(self.root, text="", font=("Courier", 12), bg=self.bg_color, fg="#ffffff")
        self.cat_lbl.pack()

    def calculate_save(self):
        user = self.user_var.get().strip().upper()
        if not user:
            messagebox.showwarning("AUTH ERROR", "USER_ID cannot be empty.")
            return

        try:
            w = float(self.weight_var.get())
            h = float(self.height_var.get())
            if w <= 0 or h <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("DATA ERROR", "Invalid numerical data. Use positive numbers.")
            return

        # Core Calculation
        bmi = round(w / (h ** 2), 2)
        
        # Classification & Color Routing
        if bmi < 18.5:
            cat, color = "UNDERWEIGHT", "#f5a623"
        elif bmi < 25.0:
            cat, color = "OPTIMAL", "#00ffcc"
        elif bmi < 30.0:
            cat, color = "OVERWEIGHT", "#ff9500"
        else:
            cat, color = "OBESE", "#ff003c"

        # Update UI
        self.result_lbl.config(text=f"BMI: {bmi}", fg=color)
        self.cat_lbl.config(text=f"CLASS: {cat}", fg=color)

        # Save to DB
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with get_db() as conn:
                conn.execute("INSERT INTO bmi_logs (username, weight, height, bmi, category, timestamp) VALUES (?, ?, ?, ?, ?, ?)", (user, w, h, bmi, cat, ts))
        except sqlite3.Error as e:
            messagebox.showerror("DB Write Error", str(e))

    def plot_trend(self):
        user = self.user_var.get().strip().upper()
        if not user:
            messagebox.showwarning("AUTH ERROR", "Enter USER_ID to fetch telemetry.")
            return

        try:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT timestamp, bmi FROM bmi_logs WHERE username=? ORDER BY id ASC", (user,))
                rows = cursor.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("DB Read Error", str(e))
            return

        if not rows:
            messagebox.showinfo("NO DATA", f"No records found for user: {user}")
            return

        # Setup Matplotlib Dark Theme
        plt.style.use('dark_background')
        fig, ax = plt.subplots(figsize=(8, 4))
        fig.patch.set_facecolor('#0a0a0c')
        ax.set_facecolor('#0a0a0c')

        dates = [r[0].split()[0] + f"\n({i+1})" for i, r in enumerate(rows)]
        bmis = [r[1] for r in rows]

        ax.plot(dates, bmis, color='#00ffcc', marker='o', linestyle='-', linewidth=2, markersize=6)
        
        # Risk thresholds
        ax.axhline(18.5, color='#f5a623', linestyle='--', linewidth=1, alpha=0.7, label='Underweight')
        ax.axhline(25.0, color='#ff9500', linestyle='--', linewidth=1, alpha=0.7, label='Overweight Limit')
        ax.axhline(30.0, color='#ff003c', linestyle='--', linewidth=1, alpha=0.7, label='Obese Limit')

        ax.set_title(f"BMI TELEMETRY: {user}", color='#ff003c', fontweight='bold')
        ax.set_ylabel("BMI Value", color='#00ffcc')
        ax.grid(color='#222222', linestyle='-', linewidth=0.5)
        ax.legend(facecolor='#111116', edgecolor='#333333')
        
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = CyberBMITracker(root)
    root.mainloop()