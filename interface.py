import tkinter as tk
from tkinter import Frame
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import Button
from tkinter import *


def init_windows():
    root = tk.Tk()
    root.title("Responsive Window")
    return root


def creat_menu():
    return 0

def creat_log():
    return 0

def  creat_clavier():
    return 0


def make_inderface(root):
    return  0

if __name__ == "__main__":

    root=init_windows()
    screen_width = root.winfo_screenwidth()  # largeur l'écran en pixels
    screen_height = root.winfo_screenheight()  # hauteur de  l'écran en pixels

    # Set the window size to be a fraction of the screen size
    window_width = int(screen_width * 0.86)
    window_height = int(screen_height * 0.85)
    root.geometry(f"{window_width}x{window_height}")  # taille de la fenêtre

    #segmentation de mon application
    frame1 = tk.Frame(root,bg="green") # arborecence

    # designe arboresence et button start
    frame1.grid_rowconfigure(0, weight=5)
    frame1.grid_rowconfigure(1, weight=1)
    frame1.grid_columnconfigure(0, weight=1)

    buttonFrame = tk.Frame(frame1, bg="#98AFC7")
    frameTreeFolder = tk.Frame(frame1)

    #designe frameTreeFolde

    buttonFrame.grid_rowconfigure(1, weight=1)
    buttonFrame.grid_columnconfigure(0, weight=1)
    s = ttk.Style()
    s.configure('Treeview', rowheight=50)

    # s.configure('Treeview', bg="#0E86D4")
    labelLog = tk.Label(frameTreeFolder, text="Arborescence", font=("Arial", 12), bg='#0E86D4')
    labelLog.pack(padx=4, pady=2)

    tree = ttk.Treeview(frameTreeFolder)
    tree.pack(side="left", fill="both", expand=True)
    folder_icon = tk.PhotoImage(file="folder.png")

    # Créer la racine de l'arborescence
    tree.insert("", "0", "root", text="Ubuntu", image=folder_icon)

    # Créer les dossiers sous la racine
    tree.insert("root", "1", "home", text="home", image=folder_icon)
    tree.insert("root", "2", "usr", text="usr", image=folder_icon)
    tree.insert("root", "3", "var", text="var", image=folder_icon)

    # Créer les sous-dossiers sous home
    tree.insert("home", "4", "user1", text="user1", image=folder_icon)
    tree.insert("home", "5", "user2", text="user2", image=folder_icon)

    # Créer les sous-dossiers sous usr
    tree.insert("usr", "6", "bin", text="bin", image=folder_icon)
    tree.insert("usr", "7", "lib", text="lib", image=folder_icon)

    # Créer les sous-dossiers sous var
    tree.insert("var", "8", "log", text="log", image=folder_icon)
    tree.insert("var", "9", "run", text="run", image=folder_icon)
    tree.insert("root", "10", "mnt", text="mnt", image=folder_icon)
    tree.insert("root", "11", "opt", text="opt", image=folder_icon)
    tree.insert("root", "12", "srv", text="srv", image=folder_icon)
    tree.insert("root", "13", "tmp", text="tmp", image=folder_icon)
    tree.insert("root", "14", "boot", text="boot", image=folder_icon)
    tree.insert("root", "15", "dev", text="dev", image=folder_icon)
    tree.insert("root", "16", "etc", text="etc", image=folder_icon)
    tree.insert("root", "17", "media", text="media", image=folder_icon)
    tree.insert("root", "18", "proc", text="proc", image=folder_icon)
    tree.insert("root", "19", "sbin", text="sbin", image=folder_icon)
    tree.insert("root", "20", "sys", text="sys", image=folder_icon)

    # Ajouter des sous-répertoires sous mnt
    tree.insert("mnt", "21", "cdrom", text="cdrom", image=folder_icon)
    tree.insert("mnt", "22", "floppy", text="floppy", image=folder_icon)

    # Ajouter des sous-répertoires sous opt
    tree.insert("opt", "23", "apps", text="apps", image=folder_icon)
    tree.insert("opt", "24", "games", text="games", image=folder_icon)

    # Ajouter des sous-répertoires sous srv
    tree.insert("srv", "25", "ftp", text="ftp", image=folder_icon)
    tree.insert("srv", "26", "http", text="http", image=folder_icon)

    # Ajouter des sous-répertoires sous tmp
    tree.insert("tmp", "27", "cache", text="cache", image=folder_icon)
    tree.insert("tmp", "28", "work", text="work", image=folder_icon)

    # designe scrollbar
    scroll = tk.Scrollbar(frameTreeFolder, orient="vertical", command=tree.yview)
    scroll.pack(side='right', fill='y')

    tree.configure(yscrollcommand=scroll.set)

    buttonFrame.grid(row=1, column=0, sticky="nsew")
    frameTreeFolder.grid(row=0, column=0, sticky="nsew",)  # arboressence

    # bouton et scrollbar horizontale


    buttonFrame.grid_rowconfigure(0, weight=1)
    buttonFrame.grid_columnconfigure(0, weight=1)

    onButton = Button(buttonFrame, text="get arborescence")
    pb = ttk.Progressbar(buttonFrame, orient='horizontal', mode='indeterminate')

    onButton.place(relx=0.5, rely=0.3, anchor=CENTER)
    pb.grid(row=1, column=0, sticky="ew")

    frame2 = tk.Frame(root,bg="#0E86D4")



    # desingne menu  and log frame


    frame2.grid_rowconfigure(0, weight=10)
    frame2.grid_rowconfigure(1, weight=1)
    frame2.grid_columnconfigure(0, weight=1)

    menuFrame = tk.Frame(frame2,bg="#98AFC7")
    labelMenu = tk.Label(menuFrame, text="Menu", font=("Arial", 12), )
    labelMenu.pack(padx=4, pady=2)

    # designe mesnu labelLog = tk.Label(frameTreeFolder, text="folder", font=("Arial", 12), bg='#0E86D4')

    menuFrame.grid_rowconfigure(0, weight=1)
    menuFrame.grid_columnconfigure(0, weight=1)

    checkboxesText = ["CDS", "Centromere", "intron", "mobile_element", "ncRNA", "rRNA", "tolemere", "tRNA", "3'UTR",
                      "5'UTR"]
    for i in range(10):
        checkbox = tk.Checkbutton(menuFrame, text=checkboxesText[i])
        checkbox.place(relx=(0.09 * (i + 1)), rely=0.5, anchor=CENTER, )

    text = tk.Text(frame2, height=1, width=10)
    text.place(relx=0.5, rely=0.7, anchor=CENTER, )

    label = tk.Label(menuFrame, text="user chooice :")

    text = tk.Text(menuFrame, height=1, width=10)
    text.place(relx=0.5, rely=0.7, anchor=CENTER, )
    label.place(relx=0.4, rely=0.7, anchor=CENTER)

    # log

    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=3)
    root.grid_columnconfigure(1, weight=2)

    logFrame = tk.Frame(frame2,)  # bouton et scrollbar horizontale #F8F8FF"

    # log
    labelLog = tk.Label(logFrame, text="Log", font=("Arial", 12))
    labelLog.pack(pady=10)
    text = tk.Text(logFrame, font=("Arial", 12), bg="#003060")
    text.pack(fill="both",expand="True")

    menuFrame.grid(row=0, column=0, sticky="nsew")
    logFrame.grid(row=1, column=0, sticky="nsew", )
    frame1.grid(row=0, column=0, sticky="nsew",) # arboressence
    frame2.grid(row=0, column=1, sticky="nsew")
    root.mainloop()

