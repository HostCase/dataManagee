import tkinter as tk
from ui import LoginWindow, ArchiveUI

def run_app():
    login_root = tk.Tk()

    def on_login_success():
        login_root.destroy()
        app_root = tk.Tk()
        ArchiveUI(app_root)
        app_root.mainloop()

    LoginWindow(login_root, on_login_success)
    login_root.mainloop()

if __name__ == "__main__":
    run_app()
