import tkinter as tk
from tkinter import Frame
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import Button
from tkinter import *
from event import *
from genbank import generate_arboresence, create_local_tree
from utility import create_request

import parsing

import os



class ResponsiveWindow:
    def __init__(self):
        # is arbooressence generated ->  isArboressence=True
        self.isArboressence = False

        # is all conditions before parsion are verified -> is_is_start = True
        self.is_start = False

        # when we click stop  -> self.interrup=True
        self.interrup=False


        self.numlog=1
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
        self.genbank=self.tree.insert("", "0", "root", text="GenBank", image=self.folder_icon)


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

        self.onButton = Button(self.buttonFrame, text="generate arborescence")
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
        self.onButton.bind("<Button-1>", self.generate_arboressenc)
        self.root.mainloop()

        #EVENT


    def get_path(self, event):

        """
        item_id = self.tree.selection()[0]
        path = []  # initialisation de la liste contenant le chemin
        while item_id:  # tant qu'on n'a pas atteint la racine du Treeview
            text = self.tree.item(item_id, "text")  # récupération du texte du noeud
            path.append(text)  # ajout du noeud à la liste du chemin
            item_id = self.tree.parent(item_id)  # passage au noeud parent
        path.reverse()  # inversion de l'ordre pour avoir le chemin complet
        self.path=path
        """
        item_id = self.tree.focus()
        item_text = self.tree.item(item_id, "text")
        children = self.tree.get_children(item_id)
        leaf_nodes = []
        for child in children:
            if not self.tree.get_children(child):
                leaf_text = self.tree.item(child, "text")
                leaf_nodes.append(leaf_text)
        self.path = leaf_nodes
    def update_checked_list(self):
        self.checked_list = [name for name, var, checkbox in self.checkbox_list if var.get()]


    def add_log_message(self,log_message):
        self.text.insert(END,"log {} :".format(self.numlog))
        self.text.insert(END, log_message);
        self.numlog=self.numlog+1



    def verrif_before_parsing(self,event):

        if(len(self.path)==0):
            self.add_log_message(" no directory selected  \n\n")

            return -1
        if(len(self.checked_list)==0):
            self.add_log_message(" no region selected \n\n")
            return -1

        self.add_log_message(" start parsing \n\n ")

        self.is_start = True

        self.onButton.config(text="Stop")


        #on créee les request pour les nc qu'on doit recupérer
        request=create_request(self.path.pop(0))

        print(self.path)
        print(self.checked_list)

        parsing.download(self.path)
        self.parse()

        self.onButton.bind("<Button-1>",self.stop_parsing)

    def generate_arboressenc(self,event):
        dic=generate_arboresence()
        
        create_local_tree(dic)
        
        self.populate_treeview(self.genbank, dic)
        self.isArboressence=True
        self.add_log_message("genbank arboressence generated\n\n")
        self.onButton.config(text="start parsing")
        self.onButton.bind("<Button-1>", self.verrif_before_parsing)



    def stop_parsing(self,event):

        self.add_log_message(" parsing stopped\n\n")
        self.is_start =True
        self.interrup=True
        self.onButton.bind("<Button-1>", self.verrif_before_parsing)
        return 0
    
    
    def parse(self):
        print(self.path)
        pass

    def populate_treeview(self,parent,dic):
            for key, value in dic.items():
                if isinstance(value, dict):
                    node_id = self.tree.insert(parent, 'end', text=key,image=self.folder_icon)
                    self.populate_treeview(node_id, value)
                else:
                    self.tree.insert(parent, 'end', text=key,image=self.folder_icon)
            self.isArboressence = True
            self.tree.pack()









if __name__ == "__main__":
    responsive_window = ResponsiveWindow()

