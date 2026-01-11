import tkinter as tk
import threading
import pygame

# ---------------- SOUND INIT ---------------- #
pygame.mixer.init()

def play_bg_music():
    pygame.mixer.music.load("sounds/flash_quiz_loop.mp3")
    pygame.mixer.music.play(-1)

def stop_bg_music():
    pygame.mixer.music.stop()

def play_beep():
    pygame.mixer.Sound("sounds/beep.wav").play()

# ---------------- QUESTIONS ---------------- #
questions = [
    ("Which data type is immutable in Python?",
     ["List", "Dictionary", "Set", "Tuple"], "Tuple"),
    ("Which keyword is used to inherit a class in Java?",
     ["implements", "extends", "inherits", "super"], "extends"),
    ("Which SQL clause is used to filter records?",
     ["WHERE", "GROUP BY", "ORDER BY", "HAVING"], "WHERE"),
    ("Which Excel feature summarizes data dynamically?",
     ["Chart", "Pivot Table", "Filter", "Conditional Formatting"], "Pivot Table"),
    ("Which language is used for calculations in Power BI?",
     ["SQL", "Python", "DAX", "M"], "DAX"),
    ("Which Tableau chart is best for showing hierarchy?",
     ["Bar Chart", "Tree Map", "Line Chart", "Scatter Plot"], "Tree Map"),
    ("Which Python library is widely used for web scraping?",
     ["NumPy", "Pandas", "BeautifulSoup", "Matplotlib"], "BeautifulSoup"),
    ("Which schema has a central fact table?",
     ["Snowflake", "Galaxy", "Star", "Flat"], "Star"),
    ("Which is an example of Artificial Intelligence?",
     ["Calculator", "Chatbot", "Spreadsheet", "Text Editor"], "Chatbot"),
    ("Which type of learning uses labeled data?",
     ["Unsupervised", "Reinforcement", "Supervised", "Deep Learning"], "Supervised"),
    ("Primary responsibility of a Data Analyst is?",
     ["Build ML models", "Analyze & visualize data",
      "Create pipelines", "Deploy AI"], "Analyze & visualize data"),
    ("Which step comes first in data science lifecycle?",
     ["Modeling", "Deployment", "Data Collection", "Evaluation"], "Data Collection"),
    ("Primary responsibility of a Data Engineer?",
     ["Reporting", "Visualization",
      "Data pipeline building", "Model tuning"], "Data pipeline building"),
    ("Which SQL join returns matching records from both tables?",
     ["LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "INNER JOIN"], "INNER JOIN"),
    ("Which Python library is widely used for Machine Learning?",
     ["Flask", "Tkinter", "Scikit-learn", "BeautifulSoup"], "Scikit-learn")
]

# ---------------- VARIABLES ---------------- #
TIME_LIMIT = 15
current_time = 1
timer_running = False
music_stopped = False
timer_job = None

q_index = 0
score = 0
MARKS = 10

selected_answer = None
lifeline_5050 = True
lifeline_skip = True

# ---------------- TIMER HELPERS ---------------- #
def ring_color():
    if current_time <= 8:
        return "#2ecc71"
    elif current_time <= 12:
        return "#f39c12"
    else:
        return "#e74c3c"

def text_color():
    return "black" if current_time <= 12 else "white"

def draw_timer():
    timer_canvas.delete("progress_arc")
    extent = (current_time / TIME_LIMIT) * 360
    timer_canvas.create_arc(
        10, 10, 210, 210,
        start=90,
        extent=-extent,
        style="arc",
        outline=ring_color(),
        width=14,
        tags="progress_arc"
    )
    timer_canvas.itemconfig(time_text, text=str(current_time), fill=text_color())

# ---------------- TIMER LOGIC ---------------- #
def update_timer():
    global current_time, timer_running, music_stopped, timer_job
    if not timer_running:
        return

    draw_timer()

    if current_time == 13 and not music_stopped:
        stop_bg_music()
        music_stopped = True

    if current_time >= 13:
        threading.Thread(target=play_beep).start()

    if current_time == TIME_LIMIT:
        timer_running = False
        move_next()
        return

    current_time += 1
    timer_job = root.after(1500, update_timer)

def start_timer():
    global current_time, timer_running, music_stopped, timer_job
    if timer_job:
        root.after_cancel(timer_job)
        timer_job = None

    current_time = 1
    timer_running = True
    music_stopped = False
    play_bg_music()
    draw_timer()
    update_timer()

def stop_timer():
    global timer_running, timer_job
    timer_running = False
    if timer_job:
        root.after_cancel(timer_job)
        timer_job = None

# ---------------- FINAL RESULT SCREEN ---------------- #
def show_final_result():
    result = tk.Toplevel(root)
    result.title("Quiz Result")
    result.geometry("700x500")
    result.config(bg="#0b1c2d")
    result.resizable(False, False)

    total = len(questions) * MARKS

    if score == total:
        msg = "🎉 Congratulations!\nYou scored full marks!"
        color = "#2ecc71"
    elif score >= 100:
        msg = "👏 Keep it up!\nGreat performance"
        color = "#f1c40f"
    else:
        msg = "💪 Keep working!\nYou can do better"
        color = "#e67e22"

    canvas = tk.Canvas(result, width=300, height=300,
                       bg="#0b1c2d", highlightthickness=0)
    canvas.pack(pady=30)

    canvas.create_oval(20, 20, 280, 280,
                       outline="#f1c40f", width=6)

    canvas.create_text(150, 120,
                       text="SCORE",
                       fill="white",
                       font=("Arial", 22, "bold"))

    canvas.create_text(150, 180,
                       text=f"{score} / {total}",
                       fill="#f1c40f",
                       font=("Arial", 40, "bold"))

    tk.Label(result, text=msg, fg=color, bg="#0b1c2d",
             font=("Arial", 22, "bold"),
             justify="center").pack(pady=20)

    tk.Button(result, text="Exit", width=14, height=2,
              font=("Arial", 12, "bold"),
              command=root.destroy).pack(pady=10)

# ---------------- QUIZ LOGIC ---------------- #
def load_question():
    global selected_answer
    selected_answer = None

    if q_index < len(questions):
        q, opts, _ = questions[q_index]
        question_label.config(
            text=f"Question {q_index+1} / {len(questions)}\n\n{q}"
        )

        for i in range(4):
            option_buttons[i].config(
                text=opts[i],
                bg="#f2f2f2",
                fg="#333333",
                state="normal"
            )
        start_timer()
    else:
        stop_bg_music()
        show_final_result()

def select_option(i):
    global selected_answer
    selected_answer = option_buttons[i].cget("text")

    for b in option_buttons:
        if b["state"] == "normal":
            b.config(bg="#f2f2f2", fg="#333333")

    option_buttons[i].config(bg="#4CAF50", fg="white")

def next_question():
    global score
    stop_timer()

    if selected_answer is None:
        start_timer()
        return

    correct = questions[q_index][2]

    for b in option_buttons:
        if b.cget("text") == correct:
            b.config(bg="#4CAF50", fg="white")
        elif b.cget("text") == selected_answer:
            b.config(bg="#e57373", fg="white")
        b.config(state="disabled")

    if selected_answer == correct:
        score += MARKS
        score_canvas.itemconfig(score_text, text=str(score))

    root.after(1000, move_next)

def move_next():
    global q_index
    q_index += 1
    load_question()

def use_5050():
    global lifeline_5050
    if lifeline_5050:
        correct = questions[q_index][2]
        removed = 0
        for b in option_buttons:
            if b.cget("text") != correct and removed < 2:
                b.config(state="disabled", text="")
                removed += 1
        lifeline_5050 = False
        btn_5050.config(state="disabled")

def skip_question():
    global lifeline_skip
    if lifeline_skip:
        stop_timer()
        for b in option_buttons:
            b.config(state="disabled")
        lifeline_skip = False
        btn_skip.config(state="disabled")
        root.after(600, move_next)

# ---------------- GUI ---------------- #
root = tk.Tk()
root.title("🎮 Technical Quiz")
root.geometry("1000x820")
root.config(bg="#0b1c2d")

score_canvas = tk.Canvas(root, width=180, height=180,
                         bg="#0b1c2d", highlightthickness=0)
score_canvas.pack(pady=15)

score_canvas.create_oval(10, 10, 170, 170,
                         fill="#1c2833",
                         outline="#f1c40f", width=4)
score_canvas.create_text(90, 55, text="Score",
                         fill="white", font=("Arial", 16, "bold"))
score_text = score_canvas.create_text(90, 110,
                                      text="0",
                                      fill="#f1c40f",
                                      font=("Arial", 36, "bold"))

question_label = tk.Label(root, font=("Arial", 15, "bold"),
                          fg="white", bg="#0b1c2d",
                          wraplength=750)
question_label.pack(pady=10)

options_frame = tk.Frame(root, bg="#0b1c2d")
options_frame.pack()

option_buttons = []
for i in range(4):
    btn = tk.Button(options_frame, width=32, height=2,
                    font=("Arial", 13),
                    bg="#f2f2f2", fg="#333333",
                    command=lambda i=i: select_option(i))
    btn.grid(row=i//2, column=i%2, padx=18, pady=10)
    option_buttons.append(btn)

helpline_frame = tk.Frame(root, bg="#0b1c2d")
helpline_frame.pack(pady=15)

btn_5050 = tk.Button(helpline_frame, text="50-50",
                     width=14, height=2,
                     font=("Arial", 12, "bold"),
                     command=use_5050)
btn_5050.pack(side="left", padx=12)

btn_skip = tk.Button(helpline_frame, text="Skip",
                     width=14, height=2,
                     font=("Arial", 12, "bold"),
                     command=skip_question)
btn_skip.pack(side="left", padx=12)

btn_next = tk.Button(helpline_frame, text="Next ▶",
                     width=14, height=2,
                     font=("Arial", 12, "bold"),
                     command=next_question)
btn_next.pack(side="left", padx=12)

timer_canvas = tk.Canvas(root, width=220, height=220,
                         bg="#0b1c2d", highlightthickness=0)
timer_canvas.pack(anchor="e", padx=40, pady=10)

timer_canvas.create_oval(30, 30, 190, 190,
                         fill="#87CEEB", outline="#87CEEB")
timer_canvas.create_oval(10, 10, 210, 210,
                         outline="#444", width=14)

time_text = timer_canvas.create_text(110, 110,
                                     text="1",
                                     font=("Arial", 44, "bold"),
                                     fill="black")

load_question()
root.mainloop()
