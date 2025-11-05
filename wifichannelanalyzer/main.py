# main.py
from ui import WifiAnalyzerApp
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = WifiAnalyzerApp(root)
    root.mainloop()
