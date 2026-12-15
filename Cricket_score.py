import customtkinter as ctk
import tkinter.messagebox as tkmb

# Appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Main window
root = ctk.CTk()
root.title("Cricket Scoreboard")
root.geometry("600x750")

# Game variables
runs = 0
wickets = 0
balls_bowled = 0
max_wickets = 10
overs_limit = 20
free_hit = False
history = []
game_over = False

# ------------------------------------------------
# SAVE STATE
# ------------------------------------------------


def save_state():
    history.append(
        {
            "runs": runs,
            "wickets": wickets,
            "balls": balls_bowled,
            "free_hit": free_hit,
            "game_over": game_over,
        }
    )

    if len(history) > 20:
        history.pop(0)


# ------------------------------------------------
# UPDATE DISPLAY
# ------------------------------------------------


def update_display():
    overs = balls_bowled // 6
    balls = balls_bowled % 6

    label_score.configure(text=f"{runs}/{wickets}")
    label_overs.configure(text=f"Overs: {overs}.{balls}")

    if free_hit:
        label_freehit.configure(text="FREE HIT!", text_color="#f1c40f")
    else:
        label_freehit.configure(text="")


# ------------------------------------------------
# CHECK INNINGS
# ------------------------------------------------


def check_game_over():
    global game_over

    if wickets >= max_wickets:
        game_over = True
        toggle_buttons(False)
        tkmb.showinfo("All Out!", "All batsmen are out! Innings complete.")

    elif balls_bowled >= overs_limit * 6:
        game_over = True
        toggle_buttons(False)
        tkmb.showinfo("Innings Complete", "Overs completed!")


# ------------------------------------------------
# BUTTON CONTROL
# ------------------------------------------------


def toggle_buttons(enable):
    for widget in scoring_frame.winfo_children():
        widget.configure(state="normal" if enable else "disabled")

    for widget in extras_frame.winfo_children():
        widget.configure(state="normal" if enable else "disabled")

    button_undo.configure(state="normal" if history else "disabled")
    button_reset.configure(state="normal")


# ------------------------------------------------
# SCORING
# ------------------------------------------------


def add_runs(value):
    global runs, balls_bowled, free_hit

    if game_over:
        return

    save_state()

    runs += value
    balls_bowled += 1
    free_hit = False

    update_display()
    check_game_over()


def add_dot_ball():
    global balls_bowled, free_hit

    if game_over:
        return

    save_state()

    balls_bowled += 1
    free_hit = False

    update_display()
    check_game_over()


# ------------------------------------------------
# EXTRAS
# ------------------------------------------------


def add_wide():
    global runs

    if game_over:
        return

    save_state()

    runs += 1

    # Wide does not consume a free hit
    update_display()


def add_no_ball():
    global runs, free_hit

    if game_over:
        return

    save_state()

    runs += 1

    # Free hit only in T20 and ODI
    if mode_menu.get() != "Test":
        free_hit = True
    else:
        free_hit = False

    update_display()


# ------------------------------------------------
# WICKET
# ------------------------------------------------


def add_wicket():
    global wickets, balls_bowled, free_hit

    if game_over:
        return

    if free_hit and mode_menu.get() != "Test":
        tkmb.showinfo("Free Hit", "Wicket only possible through a runout!")

    save_state()

    wickets += 1
    balls_bowled += 1
    free_hit = False

    update_display()
    check_game_over()


# ------------------------------------------------
# UNDO
# ------------------------------------------------


def undo_last_action():
    global runs, wickets, balls_bowled, free_hit, game_over

    if not history:
        tkmb.showinfo("Undo", "No actions to undo.")
        return

    state = history.pop()

    runs = state["runs"]
    wickets = state["wickets"]
    balls_bowled = state["balls"]
    free_hit = state["free_hit"]
    game_over = state["game_over"]

    update_display()
    toggle_buttons(not game_over)


# ------------------------------------------------
# RESET
# ------------------------------------------------


def reset_score():
    global runs, wickets, balls_bowled, free_hit, history, game_over

    confirm = tkmb.askyesno("Reset Score", "Are you sure you want to reset the score?")

    if confirm:
        save_state()

        runs = 0
        wickets = 0
        balls_bowled = 0
        free_hit = False
        game_over = False

        update_display()
        toggle_buttons(True)


# ------------------------------------------------
# CHANGE MATCH MODE
# ------------------------------------------------


def change_mode(choice):
    global overs_limit, game_over, free_hit

    if choice == "T20":
        overs_limit = 20
        free_hit = False

    elif choice == "ODI":
        overs_limit = 50
        free_hit = False

    elif choice == "Test":
        overs_limit = float("inf")
        free_hit = False

    game_over = wickets >= max_wickets or balls_bowled >= overs_limit * 6

    update_display()
    toggle_buttons(not game_over)


# ------------------------------------------------
# SCORE DISPLAY
# ------------------------------------------------

score_display_frame = ctk.CTkFrame(
    root, fg_color="#1a1a1a", corner_radius=15, border_width=2, border_color="#333333"
)
score_display_frame.pack(pady=20, padx=20, fill="x")

label_score = ctk.CTkLabel(
    score_display_frame,
    text="0/0",
    font=("Helvetica", 80, "bold"),
    text_color="#2ecc71",
)
label_score.pack(pady=(20, 0))

label_overs = ctk.CTkLabel(
    score_display_frame, text="Overs: 0.0", font=("Helvetica", 32), text_color="#bdc3c7"
)
label_overs.pack(pady=(0, 5))

label_freehit = ctk.CTkLabel(
    score_display_frame, text="", font=("Helvetica", 22, "bold")
)
label_freehit.pack(pady=(0, 15))


# ------------------------------------------------
# MATCH MODE
# ------------------------------------------------

mode_menu = ctk.CTkOptionMenu(
    root, values=["T20", "ODI", "Test"], command=change_mode, width=130
)
mode_menu.pack(pady=5)


# ------------------------------------------------
# RUN BUTTONS
# ------------------------------------------------

scoring_label = ctk.CTkLabel(root, text="Runs", font=("Helvetica", 20, "bold"))
scoring_label.pack(pady=(10, 5))

scoring_frame = ctk.CTkFrame(root, fg_color="transparent")
scoring_frame.pack(pady=5, padx=20)

run_values = [0, 1, 2, 3, 4, 6]

for i, value in enumerate(run_values):

    text = "Dot" if value == 0 else f"+{value}"

    command = add_dot_ball if value == 0 else lambda v=value: add_runs(v)

    color = "#34495e" if value == 0 else "#2980b9"

    if value == 4 or value == 6:
        color = "#e67e22"

    button = ctk.CTkButton(
        scoring_frame,
        text=text,
        font=("Helvetica", 24, "bold"),
        command=command,
        width=80,
        height=60,
        fg_color=color,
        hover_color="#34495e",
    )

    button.grid(row=i // 3, column=i % 3, padx=10, pady=10)


# ------------------------------------------------
# EXTRAS
# ------------------------------------------------

extras_label = ctk.CTkLabel(root, text="Extras", font=("Helvetica", 20, "bold"))
extras_label.pack(pady=(20, 5))

extras_frame = ctk.CTkFrame(root, fg_color="transparent")
extras_frame.pack(pady=5, padx=20)

extra_buttons = [("Wide", add_wide), ("No Ball", add_no_ball), ("Wicket", add_wicket)]

for i, (text, command) in enumerate(extra_buttons):

    color = "#c0392b" if text == "Wicket" else "#f39c12"

    button = ctk.CTkButton(
        extras_frame,
        text=text,
        font=("Helvetica", 20, "bold"),
        command=command,
        width=130,
        height=60,
        fg_color=color,
        hover_color="#e74c3c" if text == "Wicket" else "#d35400",
    )

    button.grid(row=0, column=i, padx=10, pady=10)


# ------------------------------------------------
# CONTROLS
# ------------------------------------------------

controls_frame = ctk.CTkFrame(root, fg_color="transparent")
controls_frame.pack(pady=30, padx=20, fill="x")

button_undo = ctk.CTkButton(
    controls_frame,
    text="Undo",
    font=("Helvetica", 20),
    command=undo_last_action,
    width=150,
    height=50,
    fg_color="#7f8c8d",
    hover_color="#95a5a6",
)
button_undo.pack(side="left", expand=True, padx=10)

button_reset = ctk.CTkButton(
    controls_frame,
    text="Reset",
    font=("Helvetica", 20),
    command=reset_score,
    width=150,
    height=50,
    fg_color="#34495e",
    hover_color="#2c3e50",
)
button_reset.pack(side="right", expand=True, padx=10)


# ------------------------------------------------
# START APPLICATION
# ------------------------------------------------

update_display()
root.mainloop()
