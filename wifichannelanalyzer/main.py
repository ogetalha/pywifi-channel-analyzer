# main.py
from ui import WifiBleAnalyzerApp
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = WifiBleAnalyzerApp(root)
    root.mainloop()
