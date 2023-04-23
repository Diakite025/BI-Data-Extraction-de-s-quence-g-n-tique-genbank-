import re
import tkinter as tk

from tkinter import ttk

from tkinter import *

import os
import io

import pandas as pd
import requests
from Bio import Entrez, SeqIO




from Bio import Entrez, SeqIO
from io import StringIO
from Bio.Seq import  reverse_complement


import os
def get_leaf_nodes(tree, node):
    children = tree.get_children(node)
    leaf_nodes = []

    if not children:
        parent_text = tree.item(node, "text")
        leaf_nodes.append(parent_text)


        return leaf_nodes;


    for child in children:
        if not tree.get_children(child):
            leaf_text = tree.item(child, "text")
            leaf_nodes.append(leaf_text)
        else:
            leaf_nodes += get_leaf_nodes(tree, child)

    return leaf_nodes

def generate_arboresence():
    url_overview = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/overview.txt"
    response = requests.get(url_overview)
    df_overview = pd.read_csv(io.StringIO(response.text), delimiter='\t')
    kingdom =  kingdom = sorted(df_overview["Kingdom"].value_counts().index.tolist())
    dic_kingdom = {}

    for k in kingdom:
        dic_group = {}
        group = sorted(df_overview[df_overview["Kingdom"] ==
                            k]["Group"].value_counts().index.tolist())
        for g in group:
            dic_subgroup = {}
            subgroup = sorted(df_overview[df_overview["Group"] ==
                                   g]["SubGroup"].value_counts().index.tolist())

            for s in subgroup:

                dic_organisme = {}
                sub_organisme = sorted(df_overview[df_overview["SubGroup"] ==
                                            s]["#Organism/Name"].value_counts().index.tolist())

                for o in sub_organisme:
                    dic_organisme[o] = {}

                dic_subgroup[s] = dic_organisme

            dic_group[g] = dic_subgroup
        dic_kingdom[k] = dic_group



    return dic_kingdom


def find_path(root, name):
    for dirpath, dirnames, filenames in os.walk(root):
        if name in dirnames:
            return os.path.join(dirpath, name)



def create_local_tree(tree_dict, parent_dir="Result"):
    # create the parent directory
    os.makedirs(parent_dir, exist_ok=True)

    # iterate over each folder in the dictionary
    for folder, subfolders in tree_dict.items():
        # create the folder inside the parent directory
        folder_path = os.path.join(parent_dir, folder)
        os.makedirs(folder_path, exist_ok=True)

        # if there are subfolders, call the function recursively
        if subfolders:
            create_local_tree(subfolders, parent_dir=folder_path)



class ResponsiveWindow:
    def __init__(self):
        # is arbooressence generated ->  isArboressence=True
        self.isArboressence = False

        # is all conditions before parsion are verified -> is_is_start = True
        self.is_start = False

        # when we click stop  -> self.interrup=True
        self.interrup = False

        self.numlog = 1
        self.root = tk.Tk()
        self.root.title("Genbank Parser")

        self.checkboxesText = ["CDS", "Centromere", "Intron", "Mobile_element", "ncRNA", "rRNA", "Tolemere", "tRNA",
                               "3'UTR", "5'UTR"]

        # retrieve selected region
        self.checked_list = []

        self.checkbox_list = []

        self.path = ""

        self.information = {}
        self.information["id_list"] = []
        self.information["especes"] = []
        self.information["path"] = []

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

        self.buttonFrame = tk.Frame(self.frame1, bg="white")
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
        self.genbank = self.tree.insert("", "0", "root", text="GenBank", image=self.folder_icon)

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
        self.pb = ttk.Progressbar(self.buttonFrame, orient='horizontal', mode='determinate')

        self.onButton.place(relx=0.5, rely=0.3, anchor=CENTER, )
        self.pb.grid(row=1, column=0, sticky="ew")

        self.frame2 = tk.Frame(self.root, bg="red")

        # desingne menu  and log frame

        self.frame2.grid_rowconfigure(0, weight=5)
        self.frame2.grid_rowconfigure(1, weight=2)
        self.frame2.grid_columnconfigure(0, weight=1)

        self.menuFrame = tk.Frame(self.frame2, bg="white")
        self.labelMenu = tk.Label(self.menuFrame, text="Menu", font=("Arial", 12))
        self.labelMenu.pack(padx=4, pady=2)

        self.labelLog = tk.Label(self.frameTreeFolder, text="folder", font=("Arial", 12), bg="red", fg="red")

        self.menuFrame.grid_rowconfigure(0, weight=1)
        self.menuFrame.grid_columnconfigure(0, weight=1)

        for i in range(5):
            if i == 0:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i], variable=var, anchor=CENTER,
                                               command=self.update_checked_list)
                self.checkbox.place(relx=0.25, rely=0.25, )
                self.checkbox_list.append((self.checkboxesText[i], var, self.checkbox))
            elif i > 0 and i < 4:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i], variable=var, anchor=CENTER,
                                               command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i], var, self.checkbox))
                self.checkbox.place(relx=0.25 + 0.125 * i, rely=0.25, )

        for i in range(5):
            if i == 0:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i + 4], variable=var,
                                               anchor=CENTER, command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i + 4], var, self.checkbox))
                self.checkbox.place(relx=0.25, rely=0.4, )
            elif i > 0 and i < 4:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i + 4], variable=var,
                                               anchor=CENTER, command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i + 4], var, self.checkbox))
                self.checkbox.place(relx=0.25 + 0.125 * i, rely=0.4, )
        for i in range(3):
            if i == 0:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i + 8], variable=var,
                                               anchor=CENTER, command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i + 8], var, self.checkbox))
                self.checkbox.place(relx=0.25, rely=0.55, )
            elif i == 1:
                var = tk.BooleanVar()
                self.checkbox = tk.Checkbutton(self.menuFrame, text=self.checkboxesText[i + 8], variable=var,
                                               anchor=CENTER, command=self.update_checked_list)
                self.checkbox_list.append((self.checkboxesText[i + 8], var, self.checkbox))
                self.checkbox.place(relx=0.25 + 0.125 * i, rely=0.55, )

        self.text = tk.Text(self.frame2, height=1, width=10)
        self.text.place(relx=0.5, rely=0.7, anchor=CENTER, )

        self.label = tk.Label(self.menuFrame, text="Choisir ici :")

        self.text = tk.Text(self.menuFrame, height=1, width=10)
        self.text.place(relx=0.5, rely=0.8, anchor=CENTER)
        self.label.place(relx=0.4, rely=0.8, anchor=CENTER, )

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
        self.frame1.grid(row=0, column=0, sticky="nsew")  # arboressence
        self.frame2.grid(row=0, column=1, sticky="nsew")

        self.tree.bind("<ButtonRelease-1>", self.get_path)
        self.onButton.bind("<Button-1>", self.generate_arboressenc)
        self.root.mainloop()

        # EVENT

    def get_path(self, event):

        node = self.tree.focus()

        self.path = get_leaf_nodes(self.tree, node)

    def update_checked_list(self):
        self.checked_list = [name for name, var, checkbox in self.checkbox_list if var.get()]

    def add_log_message(self, log_message):
        self.text.insert(END, "\nlog {} :".format(self.numlog))
        self.text.insert(END, log_message);
        self.numlog = self.numlog + 1

    def parsing(self, especesG):
        pile = especesG.copy()
        especes = especesG.copy()
        if len(self.information["especes"]) != 0:
            especes = self.information["especes"]

        for espece in especes:

            id_list = []
            nc_list = []

            # Créer le chemin vers le répertoire de l'espèce
            path_to_species_dir = find_path("Result", espece)
            if self.is_start == True and len(self.information["especes"]) != 0:
                id_list = self.information["id_list"]
            else:
                # adresse email pour se connecter à GenBank

                # Créer la chaîne de recherche
                searchterm = espece + "[Organism] AND NC_000000:NC_999999[Accession]"

                Entrez.email = "diakitemariam025@gmail.com"
                # Effectuer la recherche dans la base de données NCBI
                handle = Entrez.esearch(db="nucleotide", term=searchterm, retmax=10 ** 9)
                record = Entrez.read(handle)

                # Récupérer les identifiants des fichiers NC trouvés
                id_list = record["IdList"]

                nc_list = record["IdList"].copy()

                handle.close()
            nb_NC = 0

            # Pour chaque identifiant, récupérer les données et stocker en RAM avec StringIO

            self.add_log_message(f" ------PARSING DE L'ESPECE <<{espece}>> ------------\n\n")
            self.pb["maximum"] = len(id_list)
            print(len(id_list))
            for i, record_id in enumerate(id_list):
                if self.interrup:
                    self.add_log_message("Parsing arrêté par l'utilisateur.\n")
                    # stotre la liste des NC
                    self.information["id_list"] = nc_list
                    self.information["especes"] = pile
                    self.information["path"] = path_to_species_dir
                    self.pb.stop()
                    self.pb["value"] = 0
                    self.pb.update()
                    self.root.update()
                    return

                handle = Entrez.efetch(db="nucleotide", id=record_id, rettype="gbwithparts", retmode="text")
                record = SeqIO.read(StringIO(handle.read()), "genbank")
                handle.close()
                nb_NC += 1
                # Extraire les séquences CDS complètes de l'enregistrement et stocker dans un dictionnaire
                sequences = {}

                for feature in record.features:
                    if feature.type == "CDS":
                        if feature.location_operator == "join":
                            seq_parts = []
                            exon_num = 1
                            parts_str = ""
                            cds_seq = ""
                            for part in feature.location.parts:

                                start = part.start
                                end = part.end
                                if re.match("^[0-9]+$", str(start)) and re.match("^[0-9]+$", str(end)):
                                    parts_str += str(part.start + 1) + ".." + str(part.end) + ","
                                    strand = part.strand
                                    seq_part = str(record.seq[start:end])

                                    # Ajouter la séquence de l'exon à la liste de résultats
                                    if strand == -1:
                                        seq_part = reverse_complement(seq_part)

                                    cds_seq += seq_part
                                    seq_parts.append(seq_part)

                            if len(cds_seq) % 3 == 0 and len(cds_seq) != 0:
                                # Ajouter la séquence CDS complète à la liste de résultats
                                if feature.location.strand == -1:
                                    bounds = f"complement(join({parts_str[:-1]})) Join Complet"
                                    seq_parts = seq_parts[::-1]
                                    cds_seq = ''.join(seq_parts)
                                else:
                                    bounds = f"join({parts_str[:-1]}) Join Complet"

                                if self.interrup:
                                    self.add_log_message("Parsing arrêté par l'utilisateur.\n")
                                    # stotre la liste des NC
                                    self.information["id_list"] = nc_list
                                    self.information["especes"] = pile
                                    self.information["path"] = path_to_species_dir
                                    self.pb.stop()
                                    self.pb["value"] = 0
                                    self.pb.update()
                                    self.root.update()
                                    return

                                cds_header = f"CDS_{espece}{record.id}:{bounds}"
                                filename = f"CDS_{espece}{record.id}.txt"
                                path_to_file = os.path.join(path_to_species_dir, filename)
                                with open(path_to_file, "a") as f:
                                    f.write(f">{cds_header}\n{cds_seq}\n")

                                for seq_part in seq_parts:

                                    if self.interrup:
                                        self.add_log_message("Parsing arrêté par l'utilisateur.\n")
                                        # stotre la liste des NC
                                        self.information["id_list"] = nc_list
                                        self.information["especes"] = pile
                                        self.information["path"] = path_to_species_dir
                                        self.pb.stop()
                                        self.pb["value"] = 0
                                        self.pb.update()
                                        self.root.update()
                                        return

                                    bounds = f"join({parts_str[:-1]}) Exon{exon_num}"
                                    cds_header = f"CDS_{espece}{record.id}:{bounds}"
                                    filename = f"CDS_{espece}{record.id}.txt"
                                    path_to_file = os.path.join(path_to_species_dir, filename)
                                    with open(path_to_file, "a") as f:
                                        f.write(f">{cds_header}\n{seq_part}\n")
                                    exon_num += 1

                        else:
                            start = feature.location.start + 1
                            end = feature.location.end
                            strand = feature.location.strand
                            cds_seq = feature.extract(record).seq

                            if len(cds_seq) % 3 == 0 and start < end and start >= 1 and end <= len(record):

                                if re.match("^[0-9]+$", str(start)) and re.match("^[0-9]+$", str(end)):
                                    if strand == -1:
                                        bounds = f"complement({start}..{end})"

                                        cds_seq = reverse_complement(cds_seq)
                                    else:
                                        bounds = f"{start}..{end}"

                                    if self.interrup:
                                        self.add_log_message("Parsing arrêté par l'utilisateur.\n")
                                        # stotre la liste des NC
                                        self.information["id_list"] = nc_list
                                        self.information["especes"] = pile
                                        self.information["path"] = path_to_species_dir
                                        self.pb.stop()
                                        self.pb["value"] = 0
                                        self.pb.update()
                                        self.root.update()
                                        return

                                    sequences[bounds] = cds_seq
                                    cds_header = f"CDS_{espece}{record.id}:{bounds}"
                                    filename = f"CDS_{espece}{record.id}.txt"
                                    path_to_file = os.path.join(path_to_species_dir, filename)
                                    with open(path_to_file, "a") as f:
                                        f.write(f">{cds_header}\n{cds_seq}\n")
                self.add_log_message(f"le fichier de numéro  {record.id} est parsé\n")
                if (len(nc_list) != 0):
                    nc_list.pop(0)
                self.pb.step(1)
                self.pb.update()
                self.root.update()
            self.pb.pack_forget()
            pile.pop(0)
            self.add_log_message(f"L'espece {espece} contient {nb_NC} NC\n")
            self.root.update()

        self.add_log_message("---------------FIN PARSING-----------------")
        self.is_start = False
        self.onButton.config(text="start parsing")
        self.onButton.bind("<Button-1>", self.verrif_before_parsing)
        self.root.update()

    def verrif_before_parsing(self, event):

        if (len(self.path) == 0):
            self.add_log_message(" Pas de dossier selectioné \n\n")

            return -1
        if (len(self.checked_list) == 0):
            self.add_log_message(" Pas de région séléctionnée  \n\n")
            return -1

        self.add_log_message("-------- DEMARRAGE DU PARSING ------------  \n\n ")

        self.is_start = True

        self.onButton.config(text="Stop")
        self.root.update()

        self.onButton.bind("<Button-1>", self.stop_parsing)

        self.root.update()

        self.parsing(self.path.copy())

    def generate_arboressenc(self, event):
        dic = generate_arboresence()

        create_local_tree(dic)

        self.populate_treeview(self.genbank, dic)
        self.isArboressence = True
        self.add_log_message("--------------ARBORESENCCE  DE   GENBANK  GENEREE--------------- \n\n")
        self.onButton.config(text="start parsing")
        self.onButton.bind("<Button-1>", self.verrif_before_parsing)

    def stop_parsing(self, event):
        self.interrup = True
        self.onButton.config(text="Restart Pasring")
        self.onButton.bind("<Button-1>", self.restart_parsing)

        return 0
    def restart_parsing(self,event):
        self.interrup=False
        self.onButton.config(text="Stop")
        self.root.update()
        self.onButton.bind("<Button-1>", self.stop_parsing)
        self.parsing(self.information["especes"])

    def populate_treeview(self, parent, dic):

        for key, value in dic.items():
            if isinstance(value, dict):
                node_id = self.tree.insert(parent, 'end', text=key, image=self.folder_icon)
                self.populate_treeview(node_id, value)
            else:
                self.tree.insert(parent, 'end', text=key, image=self.folder_icon)

        self.isArboressence = True
        self.tree.pack()


if __name__ == "__main__":
    responsive_window = ResponsiveWindow()
