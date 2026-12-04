import tkinter as tk

# Same colors as gui.py so both windows match
BG = "#F3F4F6"
CARD = "#FFFFFF"
BORDER = "#E5E7EB"
ACCENT = "#4F46E5"
ACCENT_HOVER = "#4338CA"
TEXT = "#111827"
MUTED = "#6B7280"
FONT = "Segoe UI"

# ==========================================
# TUTORIAL CONTENT  (edit the text here)
# Each page = (title, [(bold lead-in, description), ...])
# ==========================================

PAGES = [
    (
        "Welcome",
        [
            (
                "What is this?",
                "This simulator shows how an operating system decides "
                "the order in which it serves disk requests."
            ),
            (
                "Why it matters",
                "The disk head has to physically move to each requested "
                "cylinder. The less it moves, the faster the disk responds."
            ),
            (
                "What you will see",
                "The order the requests are served in, every head "
                "movement, and the total distance travelled."
            ),
        ],
    ),
    (
        "The Algorithms",
        [
            (
                "FCFS (First Come First Served)",
                "Serves requests in the exact order they arrive. "
                "Simple and fair, but the head can jump back and forth a lot."
            ),
            (
                "SSTF (Shortest Seek Time First)",
                "Always goes to the request closest to the current head "
                "position. Usually less movement, but far requests may wait."
            ),
            (
                "SCAN (Elevator)",
                "Moves in one direction serving requests along the way, "
                "reaches the end of the disk, then reverses."
            ),
            (
                "Compare All",
                "Runs all three on the same input and tells you "
                "which one moved the least."
            ),
        ],
    ),
    (
        "How to Use It",
        [
            ("1. Choose an algorithm", "Pick one from the dropdown."),
            (
                "2. Enter the head position",
                "The cylinder where the head starts, for example 53."
            ),
            (
                "3. Enter the request queue",
                "Cylinder numbers separated by commas, "
                "for example 98, 183, 37, 122, 14, 124, 65, 67."
            ),
            (
                "4. SCAN or Compare All only",
                "Also enter the Disk Minimum and Maximum "
                "(for example 0 and 199) and choose Left or Right."
            ),
            ("5. Press RUN", "The results appear on the right."),
        ],
    ),
    (
        "Reading the Results",
        [
            (
                "Service Sequence",
                "The order in which the requests were served."
            ),
            (
                "Movement Details",
                "How far the head moved at every step."
            ),
            (
                "Total Head Movement",
                "The sum of all movements. Lower is better."
            ),
            (
                "Best Algorithm",
                "Shown when you use Compare All. It is the one "
                "with the lowest total movement."
            ),
        ],
    ),
]


# ==========================================
# TUTORIAL WINDOW
# ==========================================

def show_tutorial(root, on_continue):
    """Opens the tutorial. Calls on_continue() when the user finishes it."""

    win = tk.Toplevel(root)
    win.title("How to Use the Simulator")
    win.configure(bg=BG)
    win.resizable(False, False)

    # Center the window on the screen
    w, h = 680, 520
    x = (win.winfo_screenwidth() - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

    # Closing the tutorial with the X closes the whole app
    win.protocol("WM_DELETE_WINDOW", root.destroy)

    page = {"index": 0}

    # ---------- layout ----------

    card = tk.Frame(
        win, bg=CARD,
        highlightthickness=1, highlightbackground=BORDER
    )
    card.pack(fill="both", expand=True, padx=20, pady=20)

    step_label = tk.Label(
        card, font=(FONT, 9), bg=CARD, fg=MUTED, anchor="w"
    )
    step_label.pack(fill="x", padx=28, pady=(24, 0))

    title_label = tk.Label(
        card, font=(FONT, 20, "bold"), bg=CARD, fg=TEXT, anchor="w"
    )
    title_label.pack(fill="x", padx=28, pady=(2, 12))

    body = tk.Frame(card, bg=CARD)
    body.pack(fill="both", expand=True, padx=28)

    footer = tk.Frame(card, bg=CARD)
    footer.pack(fill="x", padx=28, pady=24)

    # ---------- buttons ----------

    def make_button(text, command, primary):

        button = tk.Button(
            footer,
            text=text,
            command=command,
            font=(FONT, 10, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=22,
            pady=8,
            bg=ACCENT if primary else BG,
            fg="white" if primary else TEXT,
            activebackground=ACCENT_HOVER if primary else BORDER,
            activeforeground="white" if primary else TEXT,
        )

        hover = ACCENT_HOVER if primary else BORDER
        normal = ACCENT if primary else BG

        button.bind("<Enter>", lambda e: button.config(bg=hover))
        button.bind("<Leave>", lambda e: button.config(bg=normal))

        return button

    def finish():
        win.destroy()
        on_continue()

    def go_back():
        page["index"] -= 1
        render()

    def go_next():
        if page["index"] == len(PAGES) - 1:
            finish()
        else:
            page["index"] += 1
            render()

    back_button = make_button("Back", go_back, primary=False)
    next_button = make_button("Next", go_next, primary=True)
    skip_button = tk.Button(
        footer, text="Skip", command=finish,
        font=(FONT, 9), relief="flat", bd=0, cursor="hand2",
        bg=CARD, fg=MUTED, activebackground=CARD, activeforeground=TEXT
    )

    skip_button.pack(side="left")
    next_button.pack(side="right")
    back_button.pack(side="right", padx=(0, 8))

    # ---------- draw the current page ----------

    def render():

        index = page["index"]
        title, items = PAGES[index]
        last = index == len(PAGES) - 1

        step_label.config(text=f"STEP {index + 1} OF {len(PAGES)}")
        title_label.config(text=title)

        for child in body.winfo_children():
            child.destroy()

        for lead, description in items:

            tk.Label(
                body, text=lead,
                font=(FONT, 11, "bold"), bg=CARD, fg=ACCENT, anchor="w"
            ).pack(fill="x", pady=(10, 0))

            tk.Label(
                body, text=description,
                font=(FONT, 10), bg=CARD, fg=TEXT,
                anchor="w", justify="left", wraplength=580
            ).pack(fill="x")

        next_button.config(
            text="Continue to Simulator" if last else "Next"
        )

        # Hide Back on the first page and Skip on the last
        if index == 0:
            back_button.pack_forget()
        elif not back_button.winfo_ismapped():
            back_button.pack(side="right", padx=(0, 8))

        if last:
            skip_button.pack_forget()
        elif not skip_button.winfo_ismapped():
            skip_button.pack(side="left")

    render()
    win.focus_force()