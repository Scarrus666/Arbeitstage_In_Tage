import datetime
import calendar
import tkinter as tk
from tkinter import ttk, messagebox
from logic import add_weekdays


class ScrollableFrame(ttk.Frame):
    """A frame with vertical scrolling support."""
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        canvas = tk.Canvas(self, bg="#EBECEF", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas, style="TFrame")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="n")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # smooth scroll on macOS trackpad
        self.scrollable_frame.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Werktage Rechner")
        self.geometry("440x500")
        self.minsize(400, 460)
        self.configure(bg="#EBECEF")
        self.attributes("-alpha", 0.95)

        self.frames = {}
        for F in (WelcomeFrame, WorkdaysToEndDateFrame, DateRangeFrame):
            frame = F(self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(WelcomeFrame)

    def show_frame(self, frame_class):
        self.frames[frame_class].tkraise()


# === Welcome screen ===
class WelcomeFrame(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller, bg="#EBECEF")
        self.controller = controller

        tk.Label(self, text="Willkommen 👋", font=("SF Pro Display", 18, "bold"), bg="#EBECEF").pack(pady=(50, 15))
        tk.Label(self, text="Wähle eine Funktion:", font=("SF Pro Text", 13), bg="#EBECEF").pack(pady=(0, 25))

        ttk.Button(
            self, text="📅 Werktage → Enddatum",
            command=lambda: controller.show_frame(WorkdaysToEndDateFrame)
        ).pack(pady=10, ipadx=8, ipady=3)

        ttk.Button(
            self, text="🕒 Start/Ende → Werktage",
            command=lambda: controller.show_frame(DateRangeFrame)
        ).pack(pady=10, ipadx=8, ipady=3)


# === Function 1: Werktage → Enddatum ===
class WorkdaysToEndDateFrame(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller, bg="#EBECEF")
        BG = "#EBECEF"

        tk.Button(self, text="← Zurück", command=lambda: controller.show_frame(WelcomeFrame)).pack(anchor="w", padx=10, pady=10)
        tk.Label(self, text="Werktage → Enddatum", font=("SF Pro Display", 15, "bold"), bg=BG).pack(pady=(5, 10))

        content = tk.Frame(self, bg=BG)
        content.pack(expand=True)

        # === Start date selection ===
        tk.Label(content, text="Startdatum auswählen:", font=("SF Pro Text", 12, "bold"), bg=BG).pack(pady=(5, 5))
        frame_date = tk.Frame(content, bg=BG)
        frame_date.pack()

        tk.Label(frame_date, text="Jahr", bg=BG).grid(row=0, column=0, padx=10)
        tk.Label(frame_date, text="Monat", bg=BG).grid(row=0, column=1, padx=10)
        tk.Label(frame_date, text="Tag", bg=BG).grid(row=0, column=2, padx=10)

        today = datetime.date.today()
        years = list(range(2020, 2036))
        months = list(range(1, 13))

        self.combo_year = ttk.Combobox(frame_date, values=years, width=6, state="readonly", justify="center")
        self.combo_year.set(today.year)
        self.combo_year.grid(row=1, column=0, padx=10, pady=5)

        self.combo_month = ttk.Combobox(frame_date, values=months, width=4, state="readonly", justify="center")
        self.combo_month.set(today.month)
        self.combo_month.grid(row=1, column=1, padx=10, pady=5)

        _, last_day = calendar.monthrange(today.year, today.month)
        self.combo_day = ttk.Combobox(frame_date, values=list(range(1, last_day + 1)), width=4, state="readonly", justify="center")
        self.combo_day.set(today.day)
        self.combo_day.grid(row=1, column=2, padx=10, pady=5)

        self.combo_year.bind("<<ComboboxSelected>>", self.update_days)
        self.combo_month.bind("<<ComboboxSelected>>", self.update_days)

        # === Werktage input ===
        tk.Label(content, text="Anzahl der Werktage:", font=("SF Pro Text", 11), bg=BG).pack(pady=(20, 0))
        self.entry_days = ttk.Entry(content, justify="center", width=10)
        self.entry_days.insert(0, "30")
        self.entry_days.pack(pady=6)

        ttk.Button(content, text="Berechnen", command=self.calculate).pack(pady=15)
        self.result_label = tk.Label(content, text="", font=("SF Pro Text", 12), bg=BG, justify="center")
        self.result_label.pack(pady=15)

    def update_days(self, *args):
        try:
            year = int(self.combo_year.get())
            month = int(self.combo_month.get())
            _, last_day = calendar.monthrange(year, month)
            self.combo_day["values"] = list(range(1, last_day + 1))
            if not self.combo_day.get() or int(self.combo_day.get()) > last_day:
                self.combo_day.set(last_day)
        except Exception:
            pass

    def calculate(self):
        try:
            year = int(self.combo_year.get())
            month = int(self.combo_month.get())
            day = int(self.combo_day.get())
            start_date = datetime.date(year, month, day)
            workdays = int(self.entry_days.get())
            end_date, total_days = add_weekdays(start_date, workdays)

            weekday_de = {
                "Monday": "Montag", "Tuesday": "Dienstag", "Wednesday": "Mittwoch",
                "Thursday": "Donnerstag", "Friday": "Freitag", "Saturday": "Samstag", "Sunday": "Sonntag"
            }[end_date.strftime("%A")]

            self.result_label.config(
                text=f"📅 Enddatum: {weekday_de}, {end_date.strftime('%d.%m.%Y')}\nKalendertage: {total_days}"
            )
        except ValueError:
            messagebox.showerror("Fehler", "Bitte gültiges Datum und Zahl eingeben.")


# === Function 2: Start/Ende → Werktage ===
class DateRangeFrame(tk.Frame):
    def __init__(self, controller):
        super().__init__(controller, bg="#EBECEF")
        BG = "#EBECEF"

        # Back button and title
        tk.Button(self, text="← Zurück", command=lambda: controller.show_frame(WelcomeFrame)).pack(anchor="w", padx=10, pady=10)
        tk.Label(self, text="Start/Ende → Werktage", font=("SF Pro Display", 15, "bold"), bg=BG).pack(pady=(5, 10))

        # --- Scrollable content area ---
        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg=BG)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scroll_frame, anchor="n")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Center the inner content
        self.center_frame = tk.Frame(self.scroll_frame, bg=BG)
        self.center_frame.pack(anchor="center", expand=True, pady=20)

        # --- Start and End date frames ---
        self.start_frame = self.make_date_selector(self.center_frame, "Startdatum:", BG)
        self.start_frame.pack(pady=15)

        self.end_frame = self.make_date_selector(self.center_frame, "Enddatum:", BG)
        self.end_frame.pack(pady=15)

        self.btn_calc = ttk.Button(self.center_frame, text="Berechnen", command=self.calculate)
        self.btn_calc.pack(pady=20, ipadx=10, ipady=3)

        self.result_label = tk.Label(self.center_frame, text="", font=("SF Pro Text", 12), bg=BG, justify="center")
        self.result_label.pack(pady=15)

        # --- Scrollwheel binding ---
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        # For macOS and Windows
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))  # Linux scroll up
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))   # Linux scroll down

        # Hide scrollbar if not needed
        self.after(700, lambda: self._hide_scrollbar_if_unneeded(canvas, scrollbar))

    def _hide_scrollbar_if_unneeded(self, canvas, scrollbar):
        try:
            bbox = canvas.bbox("all")
            if bbox and bbox[3] <= canvas.winfo_height():
                scrollbar.pack_forget()
            else:
                scrollbar.pack(side="right", fill="y")
        except Exception:
            pass

    def make_date_selector(self, parent, title, bg):
        frame = tk.LabelFrame(parent, text=title, bg=bg, font=("SF Pro Text", 11, "bold"), labelanchor="n", padx=10, pady=10)
        tk.Label(frame, text="Jahr", bg=bg).grid(row=0, column=0, padx=10)
        tk.Label(frame, text="Monat", bg=bg).grid(row=0, column=1, padx=10)
        tk.Label(frame, text="Tag", bg=bg).grid(row=0, column=2, padx=10)

        years = list(range(2020, 2036))
        months = list(range(1, 13))
        today = datetime.date.today()

        combo_year = ttk.Combobox(frame, values=years, width=6, state="readonly", justify="center")
        combo_month = ttk.Combobox(frame, values=months, width=4, state="readonly", justify="center")
        combo_day = ttk.Combobox(frame, values=list(range(1, 32)), width=4, state="readonly", justify="center")

        combo_year.set(today.year)
        combo_month.set(today.month)
        combo_day.set(today.day)

        combo_year.grid(row=1, column=0, padx=10, pady=5)
        combo_month.grid(row=1, column=1, padx=10, pady=5)
        combo_day.grid(row=1, column=2, padx=10, pady=5)

        frame.combo_year, frame.combo_month, frame.combo_day = combo_year, combo_month, combo_day
        return frame

    def calculate(self):
        try:
            s = self.start_frame
            e = self.end_frame
            start_date = datetime.date(int(s.combo_year.get()), int(s.combo_month.get()), int(s.combo_day.get()))
            end_date = datetime.date(int(e.combo_year.get()), int(e.combo_month.get()), int(e.combo_day.get()))

            if end_date < start_date:
                messagebox.showerror("Fehler", "Enddatum darf nicht vor dem Startdatum liegen.")
                return

            total_days = (end_date - start_date).days
            workdays = sum(1 for i in range(total_days + 1)
                           if (start_date + datetime.timedelta(days=i)).weekday() < 5)

            self.result_label.config(
                text=f"📅 Kalendertage: {total_days}\n💼 Werktage: {workdays}"
            )
        except ValueError:
            messagebox.showerror("Fehler", "Bitte gültige Daten eingeben.")


# === run the app ===
if __name__ == "__main__":
    app = App()
    app.mainloop()



"""
import datetime
import calendar
import tkinter as tk
from tkinter import ttk, messagebox
from logic import add_weekdays

# === macOS Frosted Glass Effect (optional) ===
try:
    from Cocoa import NSVisualEffectView, NSApp
except ImportError:
    NSVisualEffectView = NSApp = None  # Not on macOS or Cocoa unavailable

def make_frosted_mac(window):
    # Apply macOS frosted blur safely (optional)
    if NSVisualEffectView is None or NSApp is None:
        return  # do nothing if macOS Cocoa unavailable
    try:
        windows = NSApp.windows()
        if not windows:
            return
        ns_window = windows[0]
        ns_window.setOpaque_(False)
        ns_window.setBackgroundColor_(None)
        content_view = ns_window.contentView()
        blur_view = NSVisualEffectView.alloc().initWithFrame_(content_view.frame())
        blur_view.setAutoresizingMask_(18)
        blur_view.setBlendingMode_(0)
        blur_view.setMaterial_(1)
        blur_view.setState_(1)
        content_view.addSubview_positioned_relativeTo_(blur_view, 0, None)
    except Exception:
        pass  # fail silently — prevents crashes

# --- update day combobox ---
def update_days(*args):
    try:
        year = int(combo_year.get())
        month = int(combo_month.get())
        _, last_day = calendar.monthrange(year, month)
        combo_day["values"] = list(range(1, last_day + 1))
        if not combo_day.get() or int(combo_day.get()) > last_day:
            combo_day.set(last_day)
    except Exception:
        pass

# --- calculate end date ---
def calculate():
    try:
        year = int(combo_year.get())
        month = int(combo_month.get())
        day = int(combo_day.get())
        start_date = datetime.date(year, month, day)
        workdays = int(entry_days.get())
        end_date, total_days = add_weekdays(start_date, workdays)
        weekday_de_map = {
            "Monday": "Montag",
            "Tuesday": "Dienstag",
            "Wednesday": "Mittwoch",
            "Thursday": "Donnerstag",
            "Friday": "Freitag",
            "Saturday": "Samstag",
            "Sunday": "Sonntag"
        }
        weekday_de = weekday_de_map.get(end_date.strftime("%A"), "")
        result_label.config(
            text=f"📅 Enddatum: {weekday_de}, {end_date.strftime('%d.%m.%Y')}\n"
                 f"Kalendertage: {total_days}"
        )
    except ValueError:
        messagebox.showerror("Fehler", "Bitte gültiges Datum und Zahl eingeben.")

# === main window setup ===
root = tk.Tk()
root.title("Arbeitstage Rechner")
root.geometry("420x360")
root.resizable(False, False)
root.attributes("-topmost", False)

# --- Simple cross-platform transparency ---
root.attributes("-alpha", 0.92)  # ~92% opaque

# --- background and style ---
BG = "#EBECEF"
BLUE = "#007AFF"
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")
style.configure("TLabel", background=BG, font=("SF Pro Text", 11))
style.configure("TButton",
                font=("SF Pro Text", 11, "bold"),
                padding=(10,6),
                relief="flat",
                background=BLUE,
                foreground="white")
style.map("TButton", background=[("active", "#0A84FF"), ("disabled", "#A0A0A0")])
style.configure("TCombobox", padding=6, relief="flat", borderwidth=0, fieldbackground="white", background="white")
style.configure("TEntry", padding=6, relief="flat", fieldbackground="white")

# --- UI elements ---
tk.Label(root, text="Startdatum auswählen:", font=("SF Pro Display", 13, "bold"), bg=BG).pack(pady=(15,5))

frame_date = tk.Frame(root, bg=BG)
frame_date.pack()

tk.Label(frame_date, text="Jahr", bg=BG).grid(row=0, column=0, padx=10)
tk.Label(frame_date, text="Monat", bg=BG).grid(row=0, column=1, padx=10)
tk.Label(frame_date, text="Tag", bg=BG).grid(row=0, column=2, padx=10)

today = datetime.date.today()
years = list(range(2020, 2036))
months = list(range(1,13))
combo_year = ttk.Combobox(frame_date, values=years, width=6, state="readonly", justify="center")
combo_year.set(today.year)
combo_year.grid(row=1, column=0, padx=10, pady=5)

combo_month = ttk.Combobox(frame_date, values=months, width=4, state="readonly", justify="center")
combo_month.set(today.month)
combo_month.grid(row=1, column=1, padx=10, pady=5)

_, last_day = calendar.monthrange(today.year, today.month)
combo_day = ttk.Combobox(frame_date, values=list(range(1, last_day+1)), width=4, state="readonly", justify="center")
combo_day.set(today.day)
combo_day.grid(row=1, column=2, padx=10, pady=5)

combo_year.bind("<<ComboboxSelected>>", update_days)
combo_month.bind("<<ComboboxSelected>>", update_days)

tk.Label(root, text="Anzahl der Arbeitstage:", font=("SF Pro Text", 11), bg=BG).pack(pady=(20,0))
entry_days = ttk.Entry(root, justify="center", width=10)
entry_days.insert(0,"30")
entry_days.pack(pady=6)

ttk.Button(root, text="Berechnen", command=calculate).pack(pady=15)

result_label = tk.Label(root, text="", font=("SF Pro Text", 12), bg=BG, justify="center")
result_label.pack(pady=15)

# --- safely apply macOS blur after window is created ---
# root.after(500, lambda: make_frosted_mac(root))

root.mainloop()
"""