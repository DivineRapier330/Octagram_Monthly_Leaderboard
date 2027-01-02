import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from rating import bo3

# Always finds players.json in the exact same folder as main.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROSTER_FILE = os.path.join(BASE_DIR, "players.json")


def load_players():
    if not os.path.exists(ROSTER_FILE):
        starter_players = {
            "Kaiba": {"name": "Kaiba", "rating": 1100, "matches": 24},
            "Yugi": {"name": "Yugi", "rating": 1000, "matches": 2},
            "Joey": {"name": "Joey", "rating": 1000, "matches": 5},
        }
        save_players(starter_players)
        return starter_players

    with open(ROSTER_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_players(players):
    with open(ROSTER_FILE, "w", encoding="utf-8") as f:
        json.dump(players, f, indent=2)


class SearchableCombobox(ttk.Combobox):
    """Combobox with a non-blocking floating listbox so typing is never interrupted."""
    def __init__(self, master, all_values, **kwargs):
        super().__init__(master, values=all_values, **kwargs)
        self.all_values = sorted(all_values, key=str.lower)
        self["values"] = self.all_values
        self.popup = None
        self.listbox = None

        self.bind("<KeyRelease>", self._on_keyrelease)
        self.bind("<Down>", self._on_down)
        self.bind("<Return>", self._on_return)
        self.bind("<Escape>", lambda e: self._close_popup())
        self.bind("<FocusOut>", self._on_focus_out)

    def _on_keyrelease(self, event):
        if event.keysym in (
            "Up", "Down", "Left", "Right", "Return", "Tab",
            "Escape", "Shift_L", "Shift_R", "Control_L", "Control_R",
            "Alt_L", "Alt_R", "Caps_Lock"
        ):
            return

        typed = self.get().strip().lower()
        if not typed:
            self["values"] = self.all_values
            self._close_popup()
            return

        filtered = [name for name in self.all_values if typed in name.lower()]
        self["values"] = filtered

        if filtered:
            self._show_popup(filtered)
        else:
            self._close_popup()

    def _show_popup(self, items):
        if not self.popup or not self.popup.winfo_exists():
            self.popup = tk.Toplevel(self)
            self.popup.wm_overrideredirect(True)
            self.popup.configure(bg="#2C3652")

            self.listbox = tk.Listbox(
                self.popup,
                bg="#1E2538",
                fg="#FFFFFF",
                selectbackground="#F5C542",
                selectforeground="#141824",
                highlightthickness=1,
                highlightbackground="#2C3652",
                bd=0,
                font=("Segoe UI", 9),
                activestyle="none",
                exportselection=False
            )
            self.listbox.pack(fill="both", expand=True)
            self.listbox.bind("<ButtonRelease-1>", self._on_listbox_click)

        self.listbox.delete(0, tk.END)
        for item in items:
            self.listbox.insert(tk.END, item)
        self.listbox.selection_set(0)

        self.update_idletasks()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        width = self.winfo_width()
        row_count = min(len(items), 6)
        height = row_count * 20 + 4

        self.popup.geometry(f"{width}x{height}+{x}+{y}")
        self.popup.lift()

    def _close_popup(self):
        if self.popup and self.popup.winfo_exists():
            self.popup.destroy()
        self.popup = None
        self.listbox = None

    def _on_down(self, event):
        if self.popup and self.popup.winfo_exists() and self.listbox:
            cur = self.listbox.curselection()
            idx = (cur[0] + 1) % self.listbox.size() if cur else 0
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(idx)
            self.listbox.see(idx)
            return "break"

    def _on_return(self, event):
        if self.popup and self.popup.winfo_exists() and self.listbox:
            cur = self.listbox.curselection()
            if cur:
                self._select_value(self.listbox.get(cur[0]))
                return "break"

    def _on_listbox_click(self, event):
        if self.listbox:
            cur = self.listbox.curselection()
            if cur:
                self._select_value(self.listbox.get(cur[0]))

    def _select_value(self, value):
        self.delete(0, tk.END)
        self.insert(0, value)
        self.icursor(tk.END)
        self._close_popup()
        self.focus_set()

    def _on_focus_out(self, event):
        self.after(150, self._check_focus)

    def _check_focus(self):
        focused = self.focus_get()
        if focused is not self and focused is not self.listbox:
            self._close_popup()


def show_receipt_window(name_a, name_b, old_a, old_b, player_a, player_b, change_a, change_b, wins_a, wins_b, no_show):
    receipt = tk.Toplevel()
    receipt.title("Official Bo3 Match Receipt")
    receipt.geometry("450x380")
    receipt.configure(bg="#141824")
    receipt.resizable(False, False)

    timestamp = datetime.now().strftime("%b %d, %Y  |  %I:%M %p")

    if no_show == "p1":
        result_text = f"Winner: {name_b} (By {name_a} No-Show)"
        a_won, b_won = False, True
    elif no_show == "p2":
        result_text = f"Winner: {name_a} (By {name_b} No-Show)"
        a_won, b_won = True, False
    else:
        a_won = wins_a > wins_b
        b_won = wins_b > wins_a
        winner_name = name_a if a_won else name_b
        result_text = f"Winner: {winner_name} ({wins_a} - {wins_b})"

    # Header Banner
    header = tk.Frame(receipt, bg="#1E2538", pady=12)
    header.pack(fill="x")
    tk.Label(
        header,
        text="★  OFFICIAL BO3 MATCH RECEIPT  ★",
        font=("Segoe UI", 13, "bold"),
        fg="#F5C542",
        bg="#1E2538"
    ).pack()
    tk.Label(
        header,
        text=timestamp,
        font=("Segoe UI", 9),
        fg="#9AA5B8",
        bg="#1E2538"
    ).pack(pady=(2, 0))

    # Matchup & Score Summary
    summary = tk.Frame(receipt, bg="#141824", pady=10)
    summary.pack(fill="x", padx=20)
    tk.Label(
        summary,
        text=f"{name_a} ({old_a})   vs.   {name_b} ({old_b})",
        font=("Segoe UI", 11, "bold"),
        fg="#56CCF2",
        bg="#141824"
    ).pack()
    tk.Label(
        summary,
        text=result_text,
        font=("Segoe UI", 10, "bold" if no_show else "normal"),
        fg="#F5C542" if no_show else "#FFFFFF",
        bg="#141824"
    ).pack(pady=(3, 0))

    # Player Result Cards
    cards = [
        (a_won, no_show == "p1", name_a, old_a, player_a, change_a),
        (b_won, no_show == "p2", name_b, old_b, player_b, change_b),
    ]

    for is_win, is_noshow, name, old_r, p_data, diff in cards:
        accent = "#2ECC71" if is_win else "#E74C3C"
        if is_noshow:
            badge = "NO-SHOW"
        elif no_show is not None and is_win:
            badge = "FORFEIT WIN"
        else:
            badge = "WIN" if is_win else "LOSS"

        tier = "Placement" if p_data["matches"] <= 20 else "Standard"

        card = tk.Frame(
            receipt,
            bg="#1E2538",
            highlightbackground=accent,
            highlightthickness=2,
            padx=14,
            pady=10
        )
        card.pack(fill="x", padx=20, pady=6)

        top_row = tk.Frame(card, bg="#1E2538")
        top_row.pack(fill="x")
        tk.Label(
            top_row,
            text=f"[{badge}]  {name}",
            font=("Segoe UI", 11, "bold"),
            fg=accent,
            bg="#1E2538"
        ).pack(side="left")
        tk.Label(
            top_row,
            text=f"{old_r}  ➔  {p_data['rating']}  ({diff:+d})",
            font=("Segoe UI", 11, "bold"),
            fg="#FFFFFF",
            bg="#1E2538"
        ).pack(side="right")

        tk.Label(
            card,
            text=f"Sets Played: {p_data['matches']}  •  {tier}",
            font=("Segoe UI", 9),
            fg="#9AA5B8",
            bg="#1E2538"
        ).pack(anchor="w", pady=(3, 0))


def show_leaderboard_window():
    players = load_players()
    sorted_players = sorted(
        players.values(),
        key=lambda p: (-p.get("rating", 1000), -p.get("matches", 0), p.get("name", "").lower())
    )

    lb = tk.Toplevel()
    lb.title("Official Ladder Standings")
    lb.geometry("460x480")
    lb.configure(bg="#141824")
    lb.resizable(False, False)

    timestamp = datetime.now().strftime("%b %d, %Y  |  %I:%M %p")

    # Header Banner
    header = tk.Frame(lb, bg="#1E2538", pady=12)
    header.pack(fill="x")
    tk.Label(
        header,
        text="🏆  OFFICIAL LADDER LEADERBOARD  🏆",
        font=("Segoe UI", 13, "bold"),
        fg="#F5C542",
        bg="#1E2538"
    ).pack()
    tk.Label(
        header,
        text=f"Updated: {timestamp}  •  {len(sorted_players)} Duelists",
        font=("Segoe UI", 9),
        fg="#9AA5B8",
        bg="#1E2538"
    ).pack(pady=(2, 0))

    # Scrollable container for rankings
    container = tk.Frame(lb, bg="#141824")
    container.pack(fill="both", expand=True, padx=16, pady=12)

    canvas = tk.Canvas(container, bg="#141824", highlightthickness=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg="#141824")

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=405)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Render each ranked player card
    for rank, p in enumerate(sorted_players, start=1):
        if rank == 1:
            border_color = "#F5C542"
            rank_color = "#F5C542"
            rank_label = "👑 #1"
        elif rank == 2:
            border_color = "#C0C0C0"
            rank_color = "#C0C0C0"
            rank_label = "#2"
        elif rank == 3:
            border_color = "#CD7F32"
            rank_color = "#CD7F32"
            rank_label = "#3"
        else:
            border_color = "#2C3652"
            rank_color = "#9AA5B8"
            rank_label = f"#{rank}"

        status = "Placement" if p["matches"] < 20 else "Standard"

        row = tk.Frame(
            scroll_frame,
            bg="#1E2538",
            highlightbackground=border_color,
            highlightthickness=2 if rank == 1 else 1,
            padx=12,
            pady=8
        )
        row.pack(fill="x", pady=4)

        tk.Label(
            row,
            text=f"{rank_label:<6} {p['name']}",
            font=("Segoe UI", 11, "bold" if rank <= 3 else "normal"),
            fg=rank_color if rank == 1 else "#FFFFFF",
            bg="#1E2538"
        ).pack(side="left")

        tk.Label(
            row,
            text=f"{p['rating']}  ({p['matches']} sets • {status})",
            font=("Segoe UI", 10, "bold" if rank == 1 else "normal"),
            fg="#56CCF2" if rank == 1 else "#9AA5B8",
            bg="#1E2538"
        ).pack(side="right")


def build_main_window():
    players = load_players()
    player_names = list(players.keys())

    root = tk.Tk()
    root.title("Bo3 Rating Match Logger")
    root.geometry("410x395")
    root.configure(bg="#141824")
    root.resizable(False, False)

    tk.Label(
        root,
        text="LOG BEST-OF-3 MATCH",
        font=("Segoe UI", 13, "bold"),
        fg="#F5C542",
        bg="#141824"
    ).pack(pady=(16, 12))

    form = tk.Frame(root, bg="#141824")
    form.pack(padx=26, fill="x")

    # Player A Live Search
    tk.Label(form, text="Player A:", fg="#FFFFFF", bg="#141824").grid(row=0, column=0, sticky="w", pady=6)
    combo_a = SearchableCombobox(form, all_values=player_names, width=20)
    combo_a.grid(row=0, column=1, padx=8, sticky="w")

    # Player A Score Spinbox
    tk.Label(form, text="Player A Wins:", fg="#FFFFFF", bg="#141824").grid(row=1, column=0, sticky="w", pady=6)
    wins_a_var = tk.IntVar(value=2)
    spin_a = tk.Spinbox(
        form,
        from_=0,
        to=2,
        textvariable=wins_a_var,
        width=5,
        state="readonly",
        readonlybackground="#1E2538",
        fg="#FFFFFF",
        buttonbackground="#2C3652"
    )
    spin_a.grid(row=1, column=1, sticky="w", padx=8)

    # Player B Live Search
    tk.Label(form, text="Player B:", fg="#FFFFFF", bg="#141824").grid(row=2, column=0, sticky="w", pady=6)
    combo_b = SearchableCombobox(form, all_values=player_names, width=20)
    combo_b.grid(row=2, column=1, padx=8, sticky="w")

    # Player B Score Spinbox
    tk.Label(form, text="Player B Wins:", fg="#FFFFFF", bg="#141824").grid(row=3, column=0, sticky="w", pady=6)
    wins_b_var = tk.IntVar(value=1)
    spin_b = tk.Spinbox(
        form,
        from_=0,
        to=1,
        textvariable=wins_b_var,
        width=5,
        state="readonly",
        readonlybackground="#1E2538",
        fg="#FFFFFF",
        buttonbackground="#2C3652"
    )
    spin_b.grid(row=3, column=1, sticky="w", padx=8)

    # Block 2-2 automatically whenever either spinner changes
    def sync_score_limits(*args):
        try:
            val_a = wins_a_var.get()
            val_b = wins_b_var.get()
        except tk.TclError:
            return

        if val_a == 2:
            if val_b == 2:
                wins_b_var.set(1)
            spin_b.config(to=1)
        else:
            spin_b.config(to=2)

        if val_b == 2:
            if val_a == 2:
                wins_a_var.set(1)
            spin_a.config(to=1)
        else:
            spin_a.config(to=2)

    wins_a_var.trace_add("write", sync_score_limits)
    wins_b_var.trace_add("write", sync_score_limits)

    # No-Show Option Dropdown
    tk.Label(form, text="No-Show:", fg="#F5C542", bg="#141824").grid(row=4, column=0, sticky="w", pady=6)
    noshow_var = tk.StringVar(value="None")
    combo_noshow = ttk.Combobox(
        form,
        textvariable=noshow_var,
        values=["None", "Player A No-Show", "Player B No-Show"],
        state="readonly",
        width=20
    )
    combo_noshow.grid(row=4, column=1, padx=8, sticky="w")

    def on_noshow_change(event=None):
        if noshow_var.get() == "None":
            spin_a.config(state="readonly")
            spin_b.config(state="readonly")
        else:
            spin_a.config(state="disabled")
            spin_b.config(state="disabled")

    combo_noshow.bind("<<ComboboxSelected>>", on_noshow_change)

    def on_submit():
        current_players = load_players()
        name_a = combo_a.get().strip()
        name_b = combo_b.get().strip()
        w_a = wins_a_var.get()
        w_b = wins_b_var.get()

        noshow_choice = noshow_var.get()
        if noshow_choice == "Player A No-Show":
            dc_flag = "p1"
        elif noshow_choice == "Player B No-Show":
            dc_flag = "p2"
        else:
            dc_flag = None

        if name_a not in current_players or name_b not in current_players:
            messagebox.showerror("Player Not Found", "Please select valid players from the roster list.")
            return
        if name_a == name_b:
            messagebox.showerror("Invalid Matchup", "Player A and Player B must be different.")
            return
        if dc_flag is None and (w_a == w_b or max(w_a, w_b) != 2):
            messagebox.showerror("Invalid Bo3 Score", "A Best-of-3 must end 2-0 or 2-1.")
            return

        player_a = current_players[name_a]
        player_b = current_players[name_b]
        old_a, old_b = player_a["rating"], player_b["rating"]

        player_a, player_b, change_a, change_b = bo3(
            player_a, player_b, w_a, w_b, no_show=dc_flag
        )
        save_players(current_players)

        show_receipt_window(
            name_a, name_b, old_a, old_b,
            player_a, player_b, change_a, change_b,
            w_a, w_b, dc_flag
        )

    # Action Buttons
    btn_frame = tk.Frame(root, bg="#141824")
    btn_frame.pack(pady=16)

    tk.Button(
        btn_frame,
        text="Calculate & Generate Receipt",
        font=("Segoe UI", 10, "bold"),
        bg="#F5C542",
        fg="#141824",
        padx=14,
        pady=7,
        bd=0,
        cursor="hand2",
        command=on_submit
    ).pack(pady=(0, 8), fill="x")

    tk.Button(
        btn_frame,
        text="🏆 View Leaderboard",
        font=("Segoe UI", 10, "bold"),
        bg="#2C3652",
        fg="#FFFFFF",
        padx=14,
        pady=7,
        bd=0,
        cursor="hand2",
        command=show_leaderboard_window
    ).pack(fill="x")

    # Forces window to pop up in front of VS Code
    root.lift()
    root.attributes("-topmost", True)
    root.after(200, lambda: root.attributes("-topmost", False))

    root.mainloop()


if __name__ == "__main__":
    build_main_window()
