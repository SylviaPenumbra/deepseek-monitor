import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def main():
    root = ctk.CTk()
    root.withdraw()

    from tray_app import TrayApp
    app = TrayApp(root)
    app.start()


if __name__ == "__main__":
    main()
