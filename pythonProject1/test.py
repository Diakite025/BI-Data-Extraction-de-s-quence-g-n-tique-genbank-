import tkinter as tk
from tkinter import ttk


class ProgressApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Application de progression")

        # Créer une barre de progression
        self.pb = ttk.Progressbar( length=200, mode='determinate')
        self.pb.pack(pady=10)

        # Créer un bouton pour démarrer la progression
        self.start_button = tk.Button(self.master, text="Démarrer", command=self.start_progress)
        self.start_button.pack(pady=10)

    def start_progress(self):
        # Démarrer la progression
        self.pb["maximum"] = 1000000
        for i in range(100000):
            self.pb.step(1)
            self.pb.update()


root = tk.Tk()
app = ProgressApp(root)
root.mainloop()
