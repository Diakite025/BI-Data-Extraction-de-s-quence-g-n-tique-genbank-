import tkinter as tk
from tkinter import filedialog, messagebox
import threading
from directory_parser import DirectoryParser


class App:
    def __init__(self, master):
        self.master = master
        master.title("Directory Parser")
        master.geometry("600x400")
        master.resizable(False, False)
        
        # Path selection button
        self.path_label = tk.Label(master, text="Select directory to parse:")
        self.path_label.pack(pady=10)
        self.path_btn = tk.Button(master, text="Browse", command=self.select_directory)
        self.path_btn.pack()

        # Parsing arguments entry
        self.args_label = tk.Label(master, text="Enter parsing arguments:")
        self.args_label.pack(pady=10)
        self.args_entry = tk.Entry(master)
        self.args_entry.pack()

        # Start/Stop buttons
        self.start_btn = tk.Button(master, text="Start Parsing", command=self.start_parsing)
        self.start_btn.pack(pady=20)
        self.stop_btn = tk.Button(master, text="Stop Parsing", command=self.stop_parsing, state="disabled")
        self.stop_btn.pack()

        # Parsing progress labels
        self.progress_label = tk.Label(master, text="Parsing Progress:")
        self.progress_label.pack(pady=10)
        self.parsed_files_label = tk.Label(master, text="Parsed Files: 0")
        self.parsed_files_label.pack()
        self.unparsed_files_label = tk.Label(master, text="Unparsed Files: 0")
        self.unparsed_files_label.pack()
        self.total_files_label = tk.Label(master, text="Total Files: 0")
        self.total_files_label.pack()
        
        # Initialize DirectoryParser
        self.parser = None
        
    def select_directory(self):
        directory_path = filedialog.askdirectory(initialdir="/")
        if directory_path:
            self.path_label.configure(text=f"Selected directory: {directory_path}")
            self.parser = DirectoryParser(directory_path, self.parse_function)
            self.update_progress_labels()

    def parse_function(self, content, parse_args):
        # TODO: Replace with actual parsing function
        pass

    def start_parsing(self):
        parse_args = self.args_entry.get()
        if not parse_args:
            messagebox.showerror("Error", "Parsing arguments cannot be empty.")
            return

        if not self.parser:
            messagebox.showerror("Error", "No directory selected.")
            return

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        threading.Thread(target=self.parser.parse, args=(parse_args,), daemon=True).start()
        self.update_progress_labels()

    def stop_parsing(self):
        self.parser.stop()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")

    def update_progress_labels(self):
        parsed_files_count = self.parser.get_parsed_files_count() if self.parser else 0
        unparsed_files_count = self.parser.get_unparsed_files_count() if self.parser else 0
        total_files_count = self.parser.get_total_files_count() if self.parser else 0

        self.parsed_files_label.configure(text=f"Parsed Files: {parsed_files_count}")
        self.unparsed_files_label.configure(text=f"Unparsed Files: {unparsed_files_count}")
        self.total_files_label.configure(text=f"Total Files: {total_files_count}")
        
        if self.parser and self.parser.is_parsing:
            self.master.after(1000, self.update_progress_labels)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()