import tkinter as tk
from tkinter import ttk, messagebox

from algorithms import fcfs, sstf, scan
from tutorial import show_tutorial

# Crisp text on high-DPI Windows screens (safe to ignore if it fails)
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass


# ==========================================
# THEME
# ==========================================

BG = "#F3F4F6"          # window background
CARD = "#FFFFFF"        # panels
FIELD = "#F3F4F6"       # entry background
BORDER = "#E5E7EB"
ACCENT = "#4F46E5"      # indigo
ACCENT_HOVER = "#4338CA"
TEXT = "#111827"
MUTED = "#6B7280"
DISABLED_BG = "#E5E7EB"
DISABLED_FG = "#9CA3AF"
SUCCESS = "#059669"

FONT = "Segoe UI"


root = tk.Tk()

root.title(
    "Disk Scheduling Algorithm Simulator"
)

root.geometry("1200x700")
root.minsize(900, 560)
root.configure(bg=BG)


# ==========================================
# TTK STYLES (dropdown, radio buttons, scrollbar)
# ==========================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Modern.TCombobox",
    fieldbackground=FIELD,
    background=FIELD,
    foreground=TEXT,
    arrowcolor=MUTED,
    bordercolor=BORDER,
    lightcolor=FIELD,
    darkcolor=FIELD,
    borderwidth=1,
    relief="flat",
    padding=8,
)

style.map(
    "Modern.TCombobox",
    fieldbackground=[("readonly", FIELD)],
    background=[("readonly", FIELD), ("active", FIELD)],
    foreground=[("readonly", TEXT)],
    bordercolor=[("focus", ACCENT), ("readonly", BORDER)],
    lightcolor=[("focus", FIELD)],
    darkcolor=[("focus", FIELD)],
    arrowcolor=[("active", ACCENT)],
    selectbackground=[("readonly", FIELD)],
    selectforeground=[("readonly", TEXT)],
)

# Popup list of the dropdown
root.option_add("*TCombobox*Listbox.background", CARD)
root.option_add("*TCombobox*Listbox.foreground", TEXT)
root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
root.option_add("*TCombobox*Listbox.selectForeground", "white")
root.option_add("*TCombobox*Listbox.relief", "flat")
root.option_add("*TCombobox*Listbox.borderWidth", 0)
root.option_add("*TCombobox*Listbox.font", (FONT, 10))

style.configure(
    "Modern.TRadiobutton",
    background=CARD,
    foreground=TEXT,
    font=(FONT, 10),
    focuscolor=CARD,
    indicatorbackground=FIELD,
    indicatorforeground=ACCENT,
)

style.map(
    "Modern.TRadiobutton",
    background=[("active", CARD)],
    foreground=[("disabled", DISABLED_FG)],
    indicatorbackground=[
        ("disabled", DISABLED_BG),
        ("selected", ACCENT),
    ],
    indicatorforeground=[
        ("disabled", DISABLED_FG),
        ("selected", "white"),
    ],
)

style.configure(
    "Modern.Vertical.TScrollbar",
    background=BORDER,
    troughcolor=CARD,
    bordercolor=CARD,
    lightcolor=CARD,
    darkcolor=CARD,
    arrowcolor=CARD,
    relief="flat",
    gripcount=0,
)

style.map(
    "Modern.Vertical.TScrollbar",
    background=[("active", MUTED)],
)


# ==========================================
# FUNCTIONS
# ==========================================

def update_algorithm(*args):

    selected = algorithm_var.get()

    if selected in ["SCAN", "Compare All"]:

        disk_min_entry.config(state="normal")
        disk_max_entry.config(state="normal")

        left_radio.config(state="normal")
        right_radio.config(state="normal")

    else:

        disk_min_entry.config(state="disabled")
        disk_max_entry.config(state="disabled")

        left_radio.config(state="disabled")
        right_radio.config(state="disabled")


def display_to_results(text):

    results_box.config(
        state="normal"
    )

    results_box.delete(
        "1.0",
        tk.END
    )

    results_box.insert(
        tk.END,
        text
    )

    # Styling only: color the headings and totals
    for number, line in enumerate(
        text.split("\n"),
        start=1
    ):

        start = f"{number}.0"
        end = f"{number}.end"

        if line.startswith("ALGORITHM:"):

            results_box.tag_add("title", start, end)

        elif line in (
            "SERVICE SEQUENCE",
            "MOVEMENT DETAILS"
        ):

            results_box.tag_add("section", start, end)

        elif line.startswith(
            (
                "TOTAL HEAD MOVEMENT",
                "BEST ALGORITHM",
                "LOWEST MOVEMENT"
            )
        ):

            results_box.tag_add("highlight", start, end)

    results_box.config(
        state="disabled"
    )


def format_result(result):

    output = []

    output.append(
        f"ALGORITHM: {result['algorithm']}\n"
    )

    output.append(
        f"Initial Head Position : "
        f"{result['initial_head']}\n"
    )

    output.append(
        f"Request Queue : "
        f"{', '.join(map(str,result['request_queue']))}\n"
    )

    output.append(
        f"Number of Requests : "
        f"{len(result['request_queue'])}\n\n"
    )

    output.append(
        "SERVICE SEQUENCE\n"
    )

    output.append(
        "-" * 40 + "\n"
    )

    output.append(
        " -> ".join(
            map(
                str,
                result["sequence"]
            )
        )
        + "\n\n"
    )

    output.append(
        "MOVEMENT DETAILS\n"
    )

    output.append(
        "-" * 40 + "\n"
    )

    for step, movement in enumerate(
        result["movements"],
        start=1
    ):

        output.append(
            f"Step {step}: "
            f"{movement}\n"
        )

    output.append("\n")

    output.append(
        f"TOTAL HEAD MOVEMENT: "
        f"{result['total_movement']} Cylinders\n"
    )

    return "".join(output)

def valueerrorchecker():
    try:
        head = int(head_entry.get())
        if head < 0:
            raise ValueError("Head position must be a non-negative integer.")
    except ValueError as e:
        messagebox.showerror("Input Error", str(e))
        return False

    try:
        requests = list(map(int, queue_entry.get().split(",")))
        if any(r < 0 for r in requests):
            raise ValueError("All requests must be non-negative integers.")
    except ValueError as e:
        messagebox.showerror("Input Error", str(e))
        return False

    selected = algorithm_var.get()

    if selected == "SCAN" or selected == "Compare All":
        try:
            disk_min = int(disk_min_entry.get())
            disk_max = int(disk_max_entry.get())
            if disk_min < 0 or disk_max < 0:
                raise ValueError("Disk min and max must be non-negative integers.")
            elif disk_min >= disk_max:
                raise ValueError("Disk min must be less than disk max.")
            elif head < disk_min or head > disk_max:
                raise ValueError("Head position must be within the disk range.")
            elif any(r < disk_min or r > disk_max for r in requests):
                raise ValueError("All requests must be within the disk range.")
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return False

    return True

def run_algorithm():

    try:
        if not valueerrorchecker():
            return
        head = int(
            head_entry.get()
        )

        requests = list(
            map(
                int,
                queue_entry.get().split(",")
            )
        )

        selected = (
            algorithm_var.get()
        )

        if selected == "FCFS":

            result = fcfs(
                head,
                requests
            )

            display_to_results(
                format_result(result)
            )

        elif selected == "SSTF":

            result = sstf(
                head,
                requests
            )

            display_to_results(
                format_result(result)
            )

        elif selected == "SCAN":

            disk_min = int(
                disk_min_entry.get()
            )

            disk_max = int(
                disk_max_entry.get()
            )

            direction = (
                direction_var.get()
            )

            result = scan(
                head,
                requests,
                disk_min,
                disk_max,
                direction
            )

            display_to_results(
                format_result(result)
            )

        elif selected == "Compare All":

            disk_min = int(
                disk_min_entry.get()
            )

            disk_max = int(
                disk_max_entry.get()
            )

            direction = (
                direction_var.get()
            )

            fcfs_result = fcfs(
                head,
                requests
            )

            sstf_result = sstf(
                head,
                requests
            )

            scan_result = scan(
                head,
                requests,
                disk_min,
                disk_max,
                direction
            )

            output = ""

            output += (
                format_result(
                    fcfs_result
                )
                + "\n\n"
            )

            output += (
                format_result(
                    sstf_result
                )
                + "\n\n"
            )

            output += (
                format_result(
                    scan_result
                )
                + "\n\n"
            )

            best = min(
                [
                    fcfs_result,
                    sstf_result,
                    scan_result
                ],
                key=lambda x:
                x["total_movement"]
            )

            output += (
                "\n"
                + "=" * 50
                + "\n"
            )

            output += (
                "BEST ALGORITHM: "
                + best["algorithm"]
                + "\n"
            )

            output += (
                f"LOWEST MOVEMENT: "
                f"{best['total_movement']}"
            )

            display_to_results(
                output
            )

    except Exception as error:

        messagebox.showerror(
            "Input Error",
            str(error)
        )


# ==========================================
# GUI HELPERS (design only)
# ==========================================

def make_label(parent, text, first=False):

    tk.Label(
        parent,
        text=text,
        font=(FONT, 10, "bold"),
        bg=CARD,
        fg=TEXT,
        anchor="w"
    ).pack(
        fill="x",
        pady=(0 if first else 16, 6)
    )


def make_entry(parent):

    entry = tk.Entry(
        parent,
        font=(FONT, 11),
        relief="flat",
        bd=0,
        bg=FIELD,
        fg=TEXT,
        insertbackground=TEXT,
        disabledbackground=DISABLED_BG,
        disabledforeground=DISABLED_FG,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=ACCENT
    )

    entry.pack(
        fill="x",
        ipady=7
    )

    return entry


# ==========================================
# LEFT FRAME
# ==========================================

left_frame = tk.Frame(
    root,
    bg=CARD,
    width=320,
    highlightthickness=1,
    highlightbackground=BORDER
)

left_frame.pack(
    side="left",
    padx=(20, 10),
    pady=20,
    fill="y"
)

left_frame.pack_propagate(False)

left_inner = tk.Frame(
    left_frame,
    bg=CARD
)

left_inner.pack(
    fill="both",
    expand=True,
    padx=24,
    pady=24
)

title = tk.Label(
    left_inner,
    text="Input Parameters",
    font=(FONT, 16, "bold"),
    bg=CARD,
    fg=TEXT,
    anchor="w"
)

title.pack(
    fill="x"
)

tk.Label(
    left_inner,
    text="Configure the simulation",
    font=(FONT, 9),
    bg=CARD,
    fg=MUTED,
    anchor="w"
).pack(
    fill="x",
    pady=(0, 20)
)

# Algorithm

make_label(left_inner, "Algorithm", first=True)

algorithm_var = tk.StringVar()

algorithm_dropdown = ttk.Combobox(
    left_inner,
    textvariable=algorithm_var,
    style="Modern.TCombobox",
    font=(FONT, 11),
    values=[
        "FCFS",
        "SSTF",
        "SCAN",
        "Compare All"
    ],
    state="readonly",
)

algorithm_dropdown.pack(
    fill="x"
)

algorithm_dropdown.current(0)

algorithm_dropdown.bind(
    "<<ComboboxSelected>>",
    update_algorithm
)

# Head

make_label(left_inner, "Initial Head Position")

head_entry = make_entry(left_inner)

# Queue

make_label(left_inner, "Request Queue")

queue_entry = make_entry(left_inner)

tk.Label(
    left_inner,
    text="Comma-separated, e.g. 98, 183, 37, 122",
    font=(FONT, 8),
    bg=CARD,
    fg=MUTED,
    anchor="w"
).pack(
    fill="x",
    pady=(4, 0)
)

# Disk Min / Max (side by side)

range_frame = tk.Frame(
    left_inner,
    bg=CARD
)

range_frame.pack(
    fill="x",
    pady=(16, 0)
)

range_frame.columnconfigure(0, weight=1, uniform="range")
range_frame.columnconfigure(1, weight=1, uniform="range")

min_col = tk.Frame(range_frame, bg=CARD)
min_col.grid(row=0, column=0, sticky="ew", padx=(0, 6))

max_col = tk.Frame(range_frame, bg=CARD)
max_col.grid(row=0, column=1, sticky="ew", padx=(6, 0))

make_label(min_col, "Disk Minimum", first=True)

disk_min_entry = make_entry(min_col)

make_label(max_col, "Disk Maximum", first=True)

disk_max_entry = make_entry(max_col)

# Direction

direction_var = tk.StringVar(
    value="right"
)

make_label(left_inner, "SCAN Direction")

direction_frame = tk.Frame(
    left_inner,
    bg=CARD
)

direction_frame.pack(
    fill="x"
)

left_radio = ttk.Radiobutton(
    direction_frame,
    text="Left",
    variable=direction_var,
    value="left",
    style="Modern.TRadiobutton"
)

left_radio.pack(
    side="left",
    padx=(0, 20)
)

right_radio = ttk.Radiobutton(
    direction_frame,
    text="Right",
    variable=direction_var,
    value="right",
    style="Modern.TRadiobutton"
)

right_radio.pack(
    side="left"
)

# Run Button

run_button = tk.Button(
    left_inner,
    text="RUN",
    font=(FONT, 11, "bold"),
    bg=ACCENT,
    fg="white",
    activebackground=ACCENT_HOVER,
    activeforeground="white",
    relief="flat",
    bd=0,
    cursor="hand2",
    command=run_algorithm
)

run_button.pack(
    side="bottom",
    fill="x",
    ipady=8
)

run_button.bind(
    "<Enter>",
    lambda e: run_button.config(bg=ACCENT_HOVER)
)

run_button.bind(
    "<Leave>",
    lambda e: run_button.config(bg=ACCENT)
)

# ==========================================
# RIGHT FRAME
# ==========================================

right_frame = tk.Frame(
    root,
    bg=CARD,
    highlightthickness=1,
    highlightbackground=BORDER
)

right_frame.pack(
    side="right",
    fill="both",
    expand=True,
    padx=(10, 20),
    pady=20
)

tk.Label(
    right_frame,
    text="Results",
    font=(FONT, 16, "bold"),
    bg=CARD,
    fg=TEXT,
    anchor="w"
).pack(
    fill="x",
    padx=24,
    pady=(24, 12)
)

results_container = tk.Frame(
    right_frame,
    bg=CARD
)

results_container.pack(
    fill="both",
    expand=True,
    padx=(24, 12),
    pady=(0, 24)
)

results_scroll = ttk.Scrollbar(
    results_container,
    orient="vertical",
    style="Modern.Vertical.TScrollbar"
)

results_scroll.pack(
    side="right",
    fill="y"
)

results_box = tk.Text(
    results_container,
    wrap="word",
    font=("Consolas", 11),
    bg=CARD,
    fg=TEXT,
    relief="flat",
    bd=0,
    highlightthickness=0,
    padx=4,
    pady=4,
    spacing1=2,
    spacing3=2,
    yscrollcommand=results_scroll.set
)

results_box.pack(
    side="left",
    fill="both",
    expand=True
)

results_scroll.config(
    command=results_box.yview
)

# Text colors for headings and totals
results_box.tag_configure(
    "title",
    font=("Consolas", 13, "bold"),
    foreground=ACCENT,
    spacing1=10
)

results_box.tag_configure(
    "section",
    font=("Consolas", 11, "bold"),
    foreground=MUTED
)

results_box.tag_configure(
    "highlight",
    font=("Consolas", 11, "bold"),
    foreground=SUCCESS
)

results_box.config(
    state="disabled"
)

update_algorithm()

# Hide the main window, show the tutorial first,
# and reveal the simulator when "Continue" is clicked
root.withdraw()

show_tutorial(root, root.deiconify)

root.mainloop()
