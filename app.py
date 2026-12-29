import customtkinter as ctk
from ui import TranscriberUI


class App:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.root = ctk.CTk()
        self.ui = TranscriberUI(self.root)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
