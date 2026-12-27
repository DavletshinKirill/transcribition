import tkinter as tk
from ui import TranscriberUI

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.ui = TranscriberUI(self.root)

    def run(self):
        self.root.mainloop()
