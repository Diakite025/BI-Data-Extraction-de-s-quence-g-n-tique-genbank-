import tkinter as tk
from tkinter import Frame
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import Button
from tkinter import *
from event import *

class ResponsiveWindow:
    def __init__(self):

        self.is_running = False

        self.interrup=False

        self.root = tk.Tk()
        self.root.title("Responsive Window")

        self.checkboxesText = ["CDS", "Centromere", "Intron", "Mobile_element", "ncRNA", "rRNA", "Tolemere", "tRNA",
                               "3'UTR", "5'UTR"]

        # retrieve selected region
        self.checked_list = []

        self.checkbox_list = []

        self.path=""

        self.text = tk.Text(font=("Arial", 12))


        screen_width = self.root.winfo_screenwidth()  # largeur l'écran en pixels
        screen_height = self.root.winfo_screenheight()  # hauteur de  l'écran en pixels

        # Set the window size to be a fraction of the screen size
        window_width = int(screen_width * 0.86)
        window_height = int(screen_height * 0.85)
        self.root.geometry(f"{window_width}x{window_height}")  # taille de la fenêtre

        self.frame1 = tk.Frame(self.root, bg="green")  # arborescence

        # segmentation de mon application
        self.frame1.grid_rowconfigure(0, weight=2)
        self.frame1.grid_rowconfigure(1, weight=1)
        self.frame1.grid_columnconfigure(0, weight=1)

        self.buttonFrame = tk.Frame(self.frame1,bg="white")
        self.frameTreeFolder = tk.Frame(self.frame1)

        # designe frameTreeFolde
        self.buttonFrame.grid_rowconfigure(1, weight=1)
        self.buttonFrame.grid_columnconfigure(0, weight=1)
        self.s = ttk.Style()
        self.s.configure('Treeview', rowheight=50)

        self.labelLog = tk.Label(self.frameTreeFolder, text="Fichier", font=("Arial", 15))
        self.labelLog.pack(padx=4, pady=2)

        self.tree = ttk.Treeview(self.frameTreeFolder)
        self.tree.pack(side="left", fill="both", expand=True)
        self.folder_icon = tk.PhotoImage(file="folder.png")

        # Créer la racine de l'arborescence
        self.tree.insert("", "0", "root", text="GenBank", image=self.folder_icon)

        # Créer les dossiers sous la racine
        self.tree.insert("root", "1", "Eukaryota", text="Eukaryota", image=self.folder_icon)

        # Créer les sous-dossiers sous d Eukaryota
        self.tree.insert("Eukaryota", "2", "Animals", text="Animals", image=self.folder_icon)
        self.tree.insert("Eukaryota", "3", "Fungi", text="Fungi", image=self.folder_icon)
        self.tree.insert("Eukaryota", "4", "Other", text="Other", image=self.folder_icon)
        self.tree.insert("Eukaryota", "5", "Plants", text="Plants", image=self.folder_icon)
        self.tree.insert("Eukaryota", "6", "Protists", text=" Protists", image=self.folder_icon)

        # Créer les sous-dossiers sous d'Animals
        self.tree.insert("Animals", "7", "Amphibians", text="Amphibians", image=self.folder_icon)
        self.tree.insert("Animals", "8", "Birds", text="Birds", image=self.folder_icon)
        self.tree.insert("Animals", "9", "Fishes", text="Fishes", image=self.folder_icon)
        self.tree.insert("Animals", "10", "Flatworms", text="Flatworms", image=self.folder_icon)
        self.tree.insert("Animals", "11", "Insects", text="Insects", image=self.folder_icon)
        self.tree.insert("Animals", "12", "Mammals", text="Mammals", image=self.folder_icon)
        self.tree.insert("Animals", "10", "Other_Animals", text="Other_Animals", image=self.folder_icon)
        self.tree.insert("Animals", "11", "Reptiles", text="Reptiles", image=self.folder_icon)
        self.tree.insert("Animals", "12", "Roundworms", text="Roundworms", image=self.folder_icon)

        # Créer les sous-dossiers sous de Fungi

        self.tree.insert("Fungi", "13", "Ascomycetes", text="Ascomycetes", image=self.folder_icon)
        self.tree.insert("Fungi", "14", "Basidiomycetes", text="Basidiomycetes", image=self.folder_icon)
        self.tree.insert("Fungi", "15", "Other_Fungi", text="Other_Fungi", image=self.folder_icon)

        # Créer les sous-dossiers sous de Other

        self.tree.insert("Other", "16","other", text="other", image=self.folder_icon)

        # Créer les sous-dossiers sous de Plants

        self.tree.insert("Plants", "17", "Green_Algae", text="Green_Algae", image=self.folder_icon)
        self.tree.insert("Plants", "18", "Land Plants", text="Land Plants", image=self.folder_icon)
        self.tree.insert("Plants", "19", "Other_Plants", text="Other_Plants", image=self.folder_icon)

        # Créer les sous-dossiers sous de

        self.tree.insert("Protists", "20", "Apicomplexans", text="Apicomplexans", image=self.folder_icon)
        self.tree.insert("Protists", "21", "Kinetoplasts", text="Kinetoplasts", image=self.folder_icon)
        self.tree.insert("Protists", "22", "Other_Protists", text="Other_Protists", image=self.folder_icon)

        # designe scrollbar
        self.scroll = tk.Scrollbar(self.frameTreeFolder, orient="vertical", command=self.tree.yview)
        self.scroll.pack(side='right', fill='y')

        self.tree.configure(yscrollcommand=self.scroll.set)

        self.buttonFrame.grid(row=1, column=0, sticky="nsew")
        self.frameTreeFolder.grid(row=0, column=0,
                             sticky="nsew", )  # arboressence

        # bouton et scrollbar horizontale

        self.buttonFrame.grid_rowconfigure(0, weight=1)
        self.buttonFrame.grid_columnconfigure(0, weight=1)

        self.onButton = Button(self.buttonFrame, text="Parsing")
        self.pb = ttk.Progressbar(self.buttonFrame, orient='horizontal', mode='indeterminate')

        self.onButton.place(relx=0.5, rely=0.3, anchor=CENTER,)
        self.pb.grid(row=1, column=0, sticky="ew")

        self.frame2 = tk.Frame(self.root, bg="red")

        # desingne menu  and log frame

        self.frame2.grid_rowconfigure(0, weight=5)
        self.frame2.grid_rowconfigure(1, weight=2)
        self.frame2.grid_columnconfigure(0, weight=1)

        self.menuFrame = tk.Frame(self.frame2,bg="white")
        self.labelMenu = tk.Label(self.menuFrame, text="Menu", font=("Arial", 12) )
        self.labelMenu.pack(padx=4, pady=2)

        self.labelLog = tk.Label(self.frameTreeFolder, text="folder", font=("Arial", 12),bg="red",fg="red")

        self.menuFrame.grid_rowconfigure(0, weight=1)
        self.menuFrame.grid_columnconfigure(0, weight=1)

        for i in range(5):
            if i ==0:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i],variable=var,anchor=CENTER,command=self.update_checked_list)
                self.checkbox.place(relx= 0.25,rely=0.25, )
                self.checkbox_list.append((self.checkboxesText[i], var, self.checkbox))
            elif i>0 and i<4:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i],variable=var, anchor=CENTER,command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i], var, self.checkbox))
                self.checkbox.place(relx=0.25+0.125*i, rely=0.25,)

        for i in range(5):
                if i == 0:
                    var = tk.BooleanVar()
                    self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i+4],variable=var, anchor=CENTER,command=self.update_checked_list)
                    self.checkbox_list.append((self.checkboxesText[i+4], var, self.checkbox))
                    self.checkbox.place(relx=0.25, rely=0.4, )
                elif i > 0 and i < 4:
                    var = tk.BooleanVar()
                    self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i+4],variable=var, anchor=CENTER,command=self.update_checked_list)
                    self.checkbox_list.append((self.checkboxesText[i+4], var, self.checkbox))
                    self.checkbox.place(relx=0.25 + 0.125 * i, rely=0.4, )
        for i in range(3):
                if i == 0:
                    var = tk.BooleanVar()
                    self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i+8],variable=var,anchor=CENTER,command=self.update_checked_list)
                    self.checkbox_list.append((self.checkboxesText[i+8], var, self.checkbox))
                    self.checkbox.place(relx=0.25, rely=0.55, )
                elif i==1:
                    var = tk.BooleanVar()
                    self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i+8],variable=var, anchor=CENTER,command=self.update_checked_list)
                    self.checkbox_list.append((self.checkboxesText[i+8], var, self.checkbox))
                    self.checkbox.place(relx=0.25 + 0.125 * i, rely=0.55, )


        self.text = tk.Text(self.frame2, height=1, width=10)
        self.text.place(relx=0.5, rely=0.7, anchor=CENTER, )

        self.label = tk.Label(self.menuFrame, text="Choisir ici :")

        self.text = tk.Text(self.menuFrame, height=1, width=10)
        self.text.place(relx=0.5, rely=0.8, anchor=CENTER )
        self.label.place(relx=0.4, rely=0.8, anchor=CENTER,)

        # log

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=3)
        self.root.grid_columnconfigure(1, weight=2)

        self.logFrame = tk.Frame(self.frame2)

        # bouton et scrollbar horizontale #F8F8FF"

        # log
        self.labelLog = tk.Label(self.logFrame, text="Log", font=("Arial", 12))
        self.labelLog.pack(pady=10)
        self.text = tk.Text(self.logFrame, font=("Arial", 12))
        self.text.pack(fill="both", expand="True")
        self.menuFrame.grid(row=0, column=0, sticky="nsew")
        self.logFrame.grid(row=1, column=0, sticky="nsew")
        self.frame1.grid(row=0, column=0,sticky="nsew")  # arboressence
        self.frame2.grid(row=0, column=1, sticky="nsew")

        self.tree.bind("<ButtonRelease-1>", self.get_path)
        self.onButton.bind("<Button-1>", self.verrif_before_parsing)
        self.root.mainloop()

        #EVENT


    def get_path(self, event):

        leaf = ["Amphibians","Birds", "Fishes", "Flatworms", "Insects", "Mammals", "Other_Animals", "Reptiles", "Roundworms","Ascomycetes","Basidiomycetes","Other_Fungi","other","Green_Algae","Land Plants","Other_Plants","Apicomplexans","Kinetoplasts","Other_Protists"]

        item = self.tree.focus()  # retrieve a  cliqued directory
        path = self.tree.item(item)['text']
        list_noeud = []

        if path in leaf:
            list_noeud.append(path)
            parent = self.tree.parent(item)
            while parent != '':
                path = list_noeud.append(self.tree.item(parent)['text'] )
                parent = self.tree.parent(parent)
            print(list_noeud)
            self.path=path

        self.path=""

    def update_checked_list(self):
        self.checked_list = [name for name, var, checkbox in self.checkbox_list if var.get()]
        print(self.checked_list)

    def add_log_message(self,log_message):
        self.text.insert(END, log_message);


    def verrif_before_parsing(self,event):
        #verrif si nous avons la bonne repertoire
        if(self.path==""):
            self.add_log_message("no directory selected !!!!!!!!! \n\n")

            return -1
        if(len(self.checked_list)==0):
            self.add_log_message("no region selected !!!!!!!!\n\n")
            return -1
        self.add_log_message("..........start parsing .....\n\n ")

        self.onButton.config(text="Stop")

        self.is_running = True



        self.onButton.bind("<Button-1>",self.stop_parsing)


    def stop_parsing(self,event):

        self.add_log_message("..........parsing stoped ..... \n\n")

        self.is_running = False

        self.interrup=True

        self.onButton.bind("<Button-1>", self.verrif_before_parsing)

        return 0
    def parse(self):
        pass








if __name__ == "__main__":
    responsive_window = ResponsiveWindow()
