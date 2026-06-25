import tkinter as tk

class Calculator:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Calculator")
        self.window.resizable(False, False)
        
        
        self.window.configure(bg="#060606")
        
        self.expression = ""
        self.display_var = tk.StringVar()
        self.display_var.set("0")
        
        self.create_display()
        self.create_buttons()
        
    def create_display(self):
        display = tk.Entry(
            self.window,
            textvariable=self.display_var,
            font=("Arial", 28),
            justify="right",
            bd=0,
            bg="#1C1C1E",
            fg="red",
            insertbackground="white",
            state="readonly"
        )
        display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=15, pady=20)
        
    def create_buttons(self):
        buttons = [
            ("C", 1, 0), ("±", 1, 1), ("%", 1, 2), ("÷", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("×", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("-", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("+", 4, 3),
            ("0", 5, 0, 2), (".", 5, 2), ("=", 5, 3)
        ]
        
        for button in buttons:
            text = button[0]
            row = button[1]
            col = button[2]
            colspan = button[3] if len(button) > 3 else 1
            
            if text in ["÷", "×", "-", "+", "="]:
                bg_color = "#FF9500"
                fg_color = "white"
            elif text in ["C", "±", "%"]:
                bg_color = "#696767"
                fg_color = "black"
            else:
                bg_color = "#333333"
                fg_color = "white"
                
            btn = tk.Button(
                self.window,
                text=text,
                font=("Arial", 18),
                width=5,
                height=2,
                bg=bg_color,
                fg=fg_color,
                activebackground=bg_color,
                activeforeground=fg_color,
                relief="flat",
                bd=0,
                command=lambda t=text: self.on_button_click(t)
            )
            btn.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=2, pady=2)
            
    def on_button_click(self, char):
        if char == "C":
            self.expression = ""
            self.display_var.set("0")
        elif char == "±":
            if self.expression and self.expression != "0":
                if self.expression.startswith("-"):
                    self.expression = self.expression[1:]
                else:
                    self.expression = "-" + self.expression
                self.display_var.set(self.expression)
        elif char == "%":
            try:
                result = str(float(self.expression) / 100)
                self.expression = result
                self.display_var.set(result)
            except:
                self.display_var.set("Error")
                self.expression = ""
        elif char == "=":
            try:
                expr = self.expression.replace("×", "*").replace("÷", "/")
                result = str(eval(expr))
                if result.endswith(".0"):
                    result = result[:-2]
                self.display_var.set(result)
                self.expression = result
            except:
                self.display_var.set("Error")
                self.expression = ""
        else:
            if self.expression == "0" and char not in [".", "÷", "×", "-", "+"]:
                self.expression = char
            else:
                self.expression += char
            self.display_var.set(self.expression)
            
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    calc = Calculator()
    calc.run()