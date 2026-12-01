
import tkinter as tk
from tkinter import messagebox
import ast
import operator
import re

# ==============================
# SAFE MATHEMATICAL CALCULATOR
# ==============================

def safe_calculate(expression):
    """Evaluate arithmetic expressions without using eval()."""

    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Invalid operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type is ast.Pow and abs(right) > 100:
                raise ValueError("Power too large")

            result = operators[op_type](left, right)

            if abs(result) > 1e100:
                raise ValueError("Result too large")

            return result

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Invalid operator")

            return operators[op_type](evaluate(node.operand))

        raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")
    result = evaluate(tree)

    if isinstance(result, complex):
        raise ValueError("Complex numbers are not supported")

    return result


# ==============================
# MAIN WINDOW
# ==============================

root = tk.Tk()
root.title("Professional Calculator")
root.geometry("390x620")
root.minsize(340, 520)
root.configure(bg="#17191F")

BG = "#17191F"
DISPLAY_BG = "#22252E"
NUMBER_BG = "#30343F"
OPERATOR_BG = "#FF9F43"
SPECIAL_BG = "#454B59"
TEXT = "#FFFFFF"
MUTED = "#AAB0BC"

expression = ""
history = []

# ==============================
# DISPLAY
# ==============================

display_frame = tk.Frame(root, bg=DISPLAY_BG)
display_frame.pack(fill="x", padx=15, pady=(15, 10))

display = tk.Label(
    display_frame,
    text="0",
    font=("Arial", 30, "bold"),
    bg=DISPLAY_BG,
    fg=TEXT,
    anchor="e",
    padx=15,
    pady=25
)
display.pack(fill="x")

result_label = tk.Label(
    display_frame,
    text="",
    font=("Arial", 14),
    bg=DISPLAY_BG,
    fg=MUTED,
    anchor="e",
    padx=15,
    pady=5
)
result_label.pack(fill="x")


# ==============================
# HISTORY
# ==============================

history_frame = tk.Frame(root, bg=BG)
history_frame.pack(fill="x", padx=15)

history_title = tk.Label(
    history_frame,
    text="CALCULATION HISTORY",
    font=("Arial", 9, "bold"),
    bg=BG,
    fg=MUTED,
    anchor="w"
)
history_title.pack(fill="x")

history_list = tk.Listbox(
    history_frame,
    height=3,
    bg=DISPLAY_BG,
    fg=TEXT,
    font=("Arial", 10),
    borderwidth=0,
    highlightthickness=0,
    selectbackground=OPERATOR_BG
)
history_list.pack(fill="x", pady=5)


# ==============================
# DISPLAY UPDATE
# ==============================

def update_display():
    display.config(text=expression if expression else "0")

    if expression:
        try:
            preview = safe_calculate(expression)
            result_label.config(text=f"= {preview:,.10g}")
        except Exception:
            result_label.config(text="")
    else:
        result_label.config(text="")


# ==============================
# BUTTON FUNCTIONS
# ==============================

def press(value):
    global expression

    if value == "AC":
        expression = ""

    elif value == "DEL":
        expression = expression[:-1]

    elif value == "%":
        # 50% becomes 50/100
        if expression and expression[-1].isdigit():
            match = re.search(r"\d+(?:\.\d*)?$", expression)
            if match:
                expression = (
                    expression[:match.start()]
                    + "(" + match.group() + "/100)"
                )

    elif value == "=":
        calculate()
        return

    elif value == "÷":
        expression += "/"

    elif value == "×":
        expression += "*"

    else:
        expression += value

    update_display()


def calculate():
    global expression

    if not expression:
        return

    try:
        original = expression
        result = safe_calculate(expression)

        formatted = f"{result:.10g}"

        history.append(f"{original} = {formatted}")
        history_list.insert(0, history[-1])

        expression = formatted

        update_display()

    except ZeroDivisionError:
        messagebox.showerror(
            "Math Error",
            "Cannot divide by zero!"
        )

    except Exception:
        messagebox.showerror(
            "Invalid Expression",
            "Please enter a valid mathematical expression."
        )


# ==============================
# BUTTON DESIGN
# ==============================

button_frame = tk.Frame(root, bg=BG)
button_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=10
)

buttons = [
    ["AC", "DEL", "%", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["00", "0", ".", "="]
]

for row_index, row in enumerate(buttons):
    button_frame.rowconfigure(row_index, weight=1)

    for col_index, value in enumerate(row):
        button_frame.columnconfigure(col_index, weight=1)

        if value in ["÷", "×", "-", "+", "="]:
            bg_color = OPERATOR_BG

        elif value in ["AC", "DEL", "%"]:
            bg_color = SPECIAL_BG

        else:
            bg_color = NUMBER_BG

        btn = tk.Button(
            button_frame,
            text=value,
            font=("Arial", 17, "bold"),
            bg=bg_color,
            fg=TEXT,
            activebackground="#626978",
            activeforeground=TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=lambda v=value: press(v)
        )

        btn.grid(
            row=row_index,
            column=col_index,
            sticky="nsew",
            padx=4,
            pady=4
        )


# ==============================
# KEYBOARD SUPPORT
# ==============================

def keyboard_input(event):
    key = event.char

    if key in "0123456789.+-*/%()":
        press(key)

    elif event.keysym == "Return":
        calculate()

    elif event.keysym == "BackSpace":
        press("DEL")

    elif event.keysym == "Escape":
        press("AC")

    return "break"


root.bind("<Key>", keyboard_input)

# ==============================
# START APPLICATION
# ==============================

root.mainloop()
