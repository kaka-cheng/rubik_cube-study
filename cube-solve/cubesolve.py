import tkinter as tk
from tkinter import messagebox
from collections import Counter

from magiccube import Cube
from magiccube import BasicSolver

# --------------------------------------------------
# 設定
# --------------------------------------------------

FACE_ORDER = ["U", "L", "F", "R", "B", "D"]

# 你的魔術方塊中心顏色
CENTERS = {
    "U": "R",  # Red
    "L": "G",  # Green
    "F": "Y",  # Yellow
    "R": "B",  # Blue
    "B": "W",  # White
    "D": "O",  # Orange
}

COLOR_MAP = {
    "R": "red",
    "G": "green",
    "B": "blue",
    "W": "white",
    "Y": "yellow",
    "O": "orange",
}

FACE_POS = {
    "U": (0, 3),

    "L": (4, 0),
    "F": (4, 4),
    "R": (4, 8),
    "B": (4, 12),

    "D": (8, 3),
}

# 調整此數值可以控制 U 與中間展開圖之間的垂直間距（整數，>=0）
GRID_GAP = 1
# 如果中間（L/F/R/B）那一列要再往下拉，可以調整此值
MIDDLE_GAP = 1

# --------------------------------------------------
# 初始化
# --------------------------------------------------

faces = {}
buttons = {}

for face in FACE_ORDER:
    faces[face] = [""] * 9

current_color = "R"

# --------------------------------------------------
# GUI
# --------------------------------------------------

root = tk.Tk()
root.title("Rubik Cube Solver")
root.geometry("1200x900")

title = tk.Label(
    root,
    text="Rubik Cube Solver",
    font=("Arial", 18, "bold")
)
title.pack(pady=10)

# --------------------------------------------------
# 顏色選擇區
# --------------------------------------------------

color_frame = tk.Frame(root)
color_frame.pack()

selected_label = tk.Label(
    color_frame,
    text="Current Color : R",
    font=("Arial", 12, "bold")
)

selected_label.pack(pady=5)

def select_color(color):
    global current_color

    current_color = color

    selected_label.config(
        text=f"Current Color : {color}"
    )

palette = tk.Frame(color_frame)
palette.pack()

for color in ["R", "G", "B", "W", "Y", "O"]:

    btn = tk.Button(
        palette,
        text=color,
        bg=COLOR_MAP[color],
        width=6,
        command=lambda c=color:
        select_color(c)
    )

    btn.pack(
        side=tk.LEFT,
        padx=5
    )

# --------------------------------------------------
# 展開圖
# --------------------------------------------------

grid_frame = tk.Frame(root)
grid_frame.pack(pady=20)

def update_counter():

    all_colors = []

    for face in FACE_ORDER:
        all_colors.extend(
            faces[face]
        )

    cnt = Counter(all_colors)

    msg = ""

    for c in ["R","G","B","W","Y","O"]:

        msg += (
            f"{c}:{cnt[c]}   "
        )

    counter_label.config(
        text=msg
    )

def click_cell(face, idx):

    if idx == 4:
        return

    faces[face][idx] = current_color

    buttons[(face, idx)].config(
        bg=COLOR_MAP[current_color],
        text=current_color
    )

    update_counter()

for face in FACE_ORDER:

    row0, col0 = FACE_POS[face]

    # Compute base_row with configurable gaps:
    # - `GRID_GAP` shifts the top face down when `row0 == 0` (prevents negative rows)
    # - `MIDDLE_GAP` shifts the middle row of faces (L/F/R/B) down to increase spacing
    base_row = row0

    if row0 == 0:
        base_row += GRID_GAP

    if row0 >= 4:
        base_row += MIDDLE_GAP

    label = tk.Label(
        grid_frame,
        text=face,
        font=("Arial", 12, "bold")
    )

    label.grid(
        row=base_row-1,
        column=col0+1
    )

    for r in range(3):

        for c in range(3):

            idx = r * 3 + c

            if idx == 4:

                center_color = CENTERS[face]

                faces[face][idx] = center_color

                btn = tk.Button(
                    grid_frame,
                    text=center_color,
                    width=4,
                    height=2,
                    bg=COLOR_MAP[center_color],
                    state="disabled"
                )

            else:

                btn = tk.Button(
                    grid_frame,
                    text="",
                    width=4,
                    height=2,
                    command=lambda f=face, i=idx:
                    click_cell(f, i)
                )

            btn.grid(
                row=base_row+r,
                column=col0+c,
                padx=1,
                pady=1
            )

            buttons[(face, idx)] = btn

# --------------------------------------------------
# 顏色統計
# --------------------------------------------------

counter_label = tk.Label(
    root,
    text="",
    font=("Consolas", 12)
)

counter_label.pack()

# --------------------------------------------------
# 功能按鈕
# --------------------------------------------------

button_frame = tk.Frame(root)
button_frame.pack(pady=10)

def clear_all():

    for face in FACE_ORDER:

        for idx in range(9):

            if idx == 4:
                continue

            faces[face][idx] = ""

            buttons[(face, idx)].config(
                bg="SystemButtonFace",
                text=""
            )

    update_counter()

def solve_cube():

    try:

        cube_image = ""

        for face in FACE_ORDER:

            for color in faces[face]:

                if color == "":

                    messagebox.showerror(
                        "Error",
                        f"{face} face has empty cell"
                    )

                    return

                cube_image += color

        cnt = Counter(cube_image)

        for c in ["R","G","B","W","Y","O"]:

            if cnt[c] != 9:

                messagebox.showerror(
                    "Error",
                    f"Color {c} count={cnt[c]} (must be 9)"
                )

                return

        cube = Cube(3)

        cube.set(cube_image)

        solver = BasicSolver(cube)

        solution = solver.solve()

        result.delete(
            "1.0",
            tk.END
        )

        result.insert(
            tk.END,
            f"Total Steps : {len(solution)}\n\n"
        )

        with open(
            "solution.txt",
            "w",
            encoding="utf-8"
        ) as f:

            for idx, step in enumerate(
                solution,
                start=1
            ):

                line = (
                    f"{idx:03d}. {step}\n"
                )

                result.insert(
                    tk.END,
                    line
                )

                f.write(line)

        messagebox.showinfo(
            "Done",
            "Saved to solution.txt"
        )

    except Exception as e:

        messagebox.showerror(
            "Solver Error",
            str(e)
        )

clear_btn = tk.Button(
    button_frame,
    text="Clear",
    width=15,
    command=clear_all
)

clear_btn.pack(
    side=tk.LEFT,
    padx=10
)

solve_btn = tk.Button(
    button_frame,
    text="Solve",
    width=15,
    command=solve_cube
)

solve_btn.pack(
    side=tk.LEFT,
    padx=10
)

# --------------------------------------------------
# 結果區
# --------------------------------------------------

result = tk.Text(
    root,
    width=70,
    height=20
)

result.pack(
    pady=10
)

update_counter()

root.mainloop()
