# coding: utf-8
# Parsing des données
import os
import random
import pickle
import gc
import sys
import psutil
from http import client

import time
from typing import Tuple, List, TextIO
import multiprocessing  # pour le nombre de coeurs
from threading import Thread
from multiprocessing.dummy import Pool as ThreadPool
from multiprocessing import Process

from Bio.Seq import Seq  # format des séquences en mémoire
from Bio import Entrez
from Bio.SeqIO import InsdcIO

from database import get_nc_files

if __name__ == "__main__":
    from database import generate_tree

random.seed(0)  # pour le debug
Entrez.email = "Your.Name.Here@example.org"

# listes en mémoire des NCs déjà parser
parser_NCs = []

PREFIX_PATH = "Data/"
TMP_PATH = "tmp/"


def Parse(famille: str, feature_types: List[str]) -> bool:
    """
    Fonction principale du parsing, appelé depuis interface.py
    :param famille: nom de la famille ## famille ici == Archaea, Bacteria, Eucaryota
    :param feature_types: type de données à parser
    :return: True si le parsing a réussi, False sinon
    """
    
    """
    
    ## 1 - On commence par créer un ou plusieurs threads pour la récupération des fichiers NCs.
        /!\ Les fichiers PKL dans tmp/ sont des fichiers binaires qui contiennent le chemin vers
        le fichier NC !!!
       3 - Du moment qu'on a des fichiers contenus dans le dossier tmp/ on les récupère:
            4 - On crée un dictionnaire de leurs id.
            6 - On récupère le nombre de threads de PARSING actifs
            7 - On lance le parsing de ces threads dans une boucle for
            8 - On supprime ces fichiers du dossier tmp/
       
    
    
    """
    # préallocation mémoire, nombres de coeurs cpu ou 1 threads pour 1Go de ram libre
    ParsingThreads = [ParsingThread("", "", [""])] * min(multiprocessing.cpu_count(), int(psutil.virtual_memory()[4]/(1024*1024*1024)))
    print("parsing sur " + str(len(ParsingThreads)) + " threads")
    # threads = [ParsingThread("", "",[""])] * 1
    # size_list = count_subdirectories(PREFIX_PATH + famille)

    list_tmp = os.listdir(TMP_PATH) ## Les parsing non finis sont stockés dans tmp/
    if list_tmp:  # ancien parsing pas fini
        print("Reprise du précédant parsing :")
    print("récupération de la liste des NCs...")
    
    ## 1 Dans ce if/else : si la famille qu'on parse contient des sous-dossiers, on crée alors
    ## des multi-thread, sinon c'est un seul thread
    
    if os.listdir(PREFIX_PATH + "/" + famille): # si il y a des sous-dossiers : multi-threads
        chemins = [] ## chemins vers les familles décrites en dessous
        familles = [] ## Sont les noms des sous-dossiers des grandes familles
        for dir in os.listdir(PREFIX_PATH + "/" + famille):
            chemins.append(PREFIX_PATH + "/" + famille + "/" + dir)
            familles.append(dir.lower())
        GetNCThreads = GetNCThreadPool(
            chemins, familles, feature_types, multiprocessing.cpu_count()
        )
    else: # si non single-thread
        GetNCThreads = GetNCThread(
            PREFIX_PATH + "/" + famille, famille.split("/")[-1].lower(), feature_types
        )
    ## 2 Once we have created these threads, we start/join ?
    GetNCThreads.start()
    GetNCThreads.join()
    gc.collect()
    #time.sleep(10)
    print("début du parsing...")
    
    ## 3 Du moment que les threads qu'on a créé sont encore là ou
    ## qu'il y a des fichiers dans tmp/ 
    while GetNCThreads.is_alive() or os.listdir(TMP_PATH):
        
        list_NCs = []
        
        ## 4 Du moment que la liste est vide :
        ## On récupère les noms des fichiers où le parsing s'est arrêté.
        ## Ces fichiers sont dans list_tmp stockés sous forme de fichiers PKL
        
        ## /!\ Les fichiers PKL contiennent les features???
        
        while not list_NCs:
            try:
                list_tmp = os.listdir(TMP_PATH)
                list_NCs = {
                    NC_name[0:-4]: openFilePickle(TMP_PATH + NC_name)
                    for NC_name in list_tmp
                }
            except Exception as e:
                print(e)
                
        ## 5 On enlève de la liste des list_NCs où le parsing c'est arrêté ceux qui
        ## sont complètement traîté. 
        for NC in parser_NCs:  # supprime de la liste les NCs déjà parser
            if NC in list_NCs:
                list_NCs.pop(NC)
                
        ## 6 On prend le nbre des threads actifs
        nbThreadsActif = min(
            len(ParsingThreads), len(list_NCs)
        )  # le nombre de NCs téléchargé peut être inférieur au nombre de threads
        
        ## échantillon aléatoire de NCs parmis list_NCs
        sample_NCs = random.sample(
            list_NCs.keys(), k=nbThreadsActif
        )  # échantillon aléatoire de NCs parmis list_NCs
        
        ## 7 On lance le parsing des threads pour chacun des threads sélectionnés
        
        for i in range(nbThreadsActif):
            NC_name = sample_NCs[i]
            ParsingThreads[i] = ParsingThread(
                NC_name, list_NCs[NC_name][0], list_NCs[NC_name][1]
            )
            ParsingThreads[i].start()
        
        ## 8 Une fois le parsing fini on enlève le fichier du dossier tmp et de 
        ## la list des NCs à traiter?
        
        for i in range(nbThreadsActif):
            ParsingThreads[i].join()
            parser_NCs.append(sample_NCs[i])
            list_NCs.pop(sample_NCs[i])
            os.remove(TMP_PATH + sample_NCs[i] + ".pkl")
            print("Parsing fini pour : " + sample_NCs[i])
            # gc.collect()
        ParsingThreads = [ParsingThread("", "", [""])] * min(multiprocessing.cpu_count(), int(psutil.virtual_memory()[4]/(1024*1024*1024))*2)
        gc.collect() # clean ram
    print("Parsing entièrement terminé")
    return True


class Organisme:
    """
    Classe représentant un organisme
    nc_names : liste des NCs
    nom : nom de l'organisme
    famille : famille de l'organisme
    prefix : dossier de l'organisme 
    """

    def __init__(self, path):
        split_path = path.split("/")

        ## L'arborescence
        self.family = split_path[0]
        self.groupe = split_path[1]
        self.sous_groupe = split_path[2]
        self.nom = split_path[3]

        self.prefix = path[0:-1] if path[-1] == "\n" else path


class ParsingThread(Thread):
    """
    Thread de parsing d'un fichier NC
    NC_name : nom du fichier NC
    orga_path : path l'organisme dans l'arborescence
    return : parsing réussi ou non
    """

    def __init__(self, NC_name: str, orga_path: str, features: List[str]):
        Thread.__init__(self)
        self.organisme = Organisme(orga_path) if orga_path != "" else 0
        self.NC_name = NC_name
        ## Features are stored in the PKL file as the [1] on a 1x2 array !!!!
        self.features = features

    def run(self):
        # Thread.run(self)
        print("Parsing " + self.NC_name + "...")
        # start = time.time()  # test de perf
        write_features(
            self.NC_name,
            self.organisme.prefix,
            self.features,
        )
        # end = time.time()
        # print(f"elapsed time : {end - start}")


class GetNCThread(Thread):
    """
    Thread de récupération des NCs
    chemin: chemin de l'organisme
    famille: famille de l'organisme
    feature_types: types de données à parser
    """

    def __init__(self, chemin: str, famille: str, feature_types: List[str]):
        Thread.__init__(self)
        self.chemin = chemin
        self.famille = famille
        self.feature_types = feature_types

    def run(self):
        get_nc_files(self.chemin, self.famille, self.feature_types)


class GetNCThreadPool(Thread):
    """
    ThreadPool de récupération des NCs
    chemin: chemin de l'organisme
    famille: famille de l'organisme
    feature_types: types de données à parser
    """

    def __init__(
        self,
        chemins: List[str],
        familles: List[str],
        feature_types: List[str],
        nb_threads: int,
    ):
        Thread.__init__(self)
        if len(chemins) != len(familles):
            print("Problème dans le Pool de threads get_NC")
            return
        self.chemins = chemins
        self.familles = familles
        self.feature_types = feature_types
        self.nb_threads = nb_threads
        self.threads = [GetNCThread("", "", [""])] * nb_threads

    def run(self):
        i = 0
        while i < len(self.chemins):
            for j in range(len(self.threads)):
                if i >= len(self.chemins):
                    break
                self.threads[j] = GetNCThread(
                    self.chemins[i], self.familles[i], self.feature_types
                )
                self.threads[j].start()
                i += i + 1
            for thread in self.threads:
                if thread.is_alive():
                    thread.join()

    def join(self, **kwargs):
        for thread in self.threads:
            if thread.is_alive():
                thread.join()
        Thread.join(self, **kwargs)


def openFile(path: str, mode: str, retry=1) -> TextIO or None:
    """
    Ouvre un fichier et le retournes
    Peut réessayer plusieurs fois si le fichier n'est pas ouvrable
    :param path: chemin du fichier
    :param mode: mode d'ouverture
    :param retry: nombre de fois que l'on veut réessayer
    :return: le fichier ouvert ou None si il n'y a pas réussi à ouvrir le fichier
    """
    try:
        return open(path, mode)
    except FileNotFoundError:  # pas encore téléchargé
        print("Fichier non trouvé : " + path)
        return None
    except PermissionError:  # fichier en cours d'utilisation
        print("Permission refusée : " + path)
        if retry > 0:
            time.sleep(1)
            return openFile(path, mode, retry - 1)
        else:
            return None


def openFileText(path: str, mode="r", retry=1) -> str or None:
    """
    Ouvre un fichier texte, lit le contenu et le ferme
    :param path: chemin du fichier
    :param mode: mode d'ouverture
    :param retry: nombre de fois que l'on veut réessayer
    :return: le contenu du fichier ou None si il n'y a pas réussi à ouvrir le fichier
    """
    with openFile(path, mode, retry) as f:
        if f is None:
            return None
        return f.read()


def openFilePickle(path: str, mode="rb", retry=1) -> str or None:
    """
    Ouvre un fichier pickle, lit le contenu et le ferme
    :param path: chemin du fichier
    :param mode: mode d'ouverture
    :param retry: nombre de fois que l'on veut réessayer
    :return: le contenu du fichier ou None si il n'y a pas réussi à ouvrir le fichier
    """
    with openFile(path, mode, retry) as f:
        if f is None:
            return None
        return pickle.load(f)


Localisation = Tuple[int, int]


def check_loc_list(seq: Seq, list_loc) -> bool:
    """
    vérifie que la liste de localisation est bien formée
    :param seq: sequence
    :param list_loc: liste de localisation
    :return: True si la liste est bien formée, False sinon
    """
    for deb, fin in list_loc:
        if not (0 <= deb <= len(seq) and 0 <= fin <= len(seq) and deb < fin):
            return False
    return True


def join(seq: Seq, loc_list) -> Seq:
    """
    join des localisations dans la séquence totale
    :param seq: sequence totale
    :param loc_list: the list of localizations
    :return: the joined sequence
    """
    seq_list = []
    for loc in loc_list:
        seq_list.append(str(seq[loc[0] : loc[1]]))
    return Seq("".join(seq_list))


def complement(seq: Seq, loc: Localisation or None) -> Seq:
    """
    complement d'une localisation dans la sequence totale
    :param seq: sequence totale
    :param loc: localisation
    :return: sequence complementaire
    """
    if loc is None:
        return seq.reverse_complement()
    else:
        return seq[loc[0] : loc[1]].reverse_complement()


def write_features(NC: str, path: str, liste_regions: List[str]):
    """
    Ecrit dans un fichier les features d'un NC
    :param NC: nom du NC
    :param path: chemin du fichier
    :param liste_regions: liste des features à parser
    """
    # path=path.split("/")[0:-3]
    time.sleep(random.random())  # prévention Too Many Request
    try:
        if not os.path.isdir(path):
            os.makedirs(path)
    except:
        pass
    Nom_esp = path.split("/")[-2] ## Nom de l'espèce == avant dernière dans le path
    bool_intron = "intron" in liste_regions ## booleen si "intron" est dans liste_regions
    Pas_element = False
    handle = None
    while True:
        try:
            # gc.collect()
            handle = Entrez.efetch(
                db="nucleotide", rettype="gbwithparts", id=NC, retmode="text"
            )
            break
        except:
            print("Too Many Requests dans write_features")
            time.sleep(random.randrange(1, 5))
    iterator = InsdcIO.GenBankIterator(handle)
    # print(dir(iterator))
    Exons = []
    fin_intron = 0
    debut_intron = 0
    str_name = ""
    for r in liste_regions:
        str_name_file = f"{r}_{Nom_esp}_{NC}"
        name = path + str_name_file + ".txt"
        # print(name)
        # print("name = " + name)
        if os.path.isfile(name):
            liste_regions.remove(r)
            # print("remove " + r)
    i = 0
    try:
        for fasta in iterator:
            seq = fasta.seq
            # print(type(seq.))
            # exit(0)
            # print(seq)
            # print(fasta.description)
            i = i + 1
            print(NC + " : téléchargé")
            for feature in fasta.features:
                if not check_loc_list(
                        seq,
                        [
                            (part.start, part.end)
                            for tmp, part in enumerate(feature.location.parts)
                        ],
                ):
                    continue  # feature non valide
                Exons = []
                Introns = []
                region = feature.type
                str_name = str(region) + "_" + Nom_esp + "_" + str(NC)
                str_name_file = f"{str_name[0: len(str_name)]}.txt"
                Complement = False

                if region in liste_regions:

                    # print(feature.location.parts)
                    # if not os.path.isfile(str_name):
                    file = open(path + str_name_file, mode="a+")

                    if bool_intron:
                        str_name_intron = (
                                path
                                + "intron"
                                + str_name_file[len(region): len(str_name_file)]
                        )
                        file_intron = open(str_name_intron, mode="a+")
                    operation = feature.location_operator
                    if operation == "join":

                        str_join = str_name + ":join("
                        str_complement = str_name + ":complement(join("

                        for idx, part in enumerate(feature.location.parts):

                            debut = part.start
                            fin = part.end
                            if debut == fin:
                                pas_element = True

                            if part.strand == 1:
                                Complement = False
                                # print(Complement)
                                str_join += (
                                        str(int(part.start)) + "..." + str(int(part.end)) + ","
                                )

                            else:
                                Complement = True

                                str_complement += (
                                        str(int(part.start)) + "..." + str(int(part.end)) + ","
                                )

                            Exons.append((int(part.start), int(part.end)))

                        str_join = str_join[0: len(str_join) - 1]
                        str_join += ")"
                        str_complement = str_complement[0: len(str_complement) - 1]
                        str_complement += ")"
                        if Complement == True:
                            if bool_intron and len(Exons) >= 2:
                                file_intron.write(str_complement + "\n")
                            file.write(str_complement + "\n")
                        else:
                            if bool_intron and len(Exons) > 2:
                                file_intron.write(str_join + "\n")
                            file.write(str_join + "\n")

                        seq_exon = ""
                        seq_intron = ""
                        for indx in range(len(Exons)):
                            if Complement == True:
                                if bool_intron and len(Exons) > 2 and indx < len(Exons) - 1:
                                    seq_intron += seq[
                                                  Exons[indx][1] + 1: Exons[indx + 1][0] - 1
                                                  ].reverse_complement()
                                seq_exon += seq[
                                            Exons[indx][0]: Exons[indx][1]
                                            ].reverse_complement()
                            else:
                                if bool_intron and len(Exons) > 2 and indx < len(Exons) - 1:
                                    # print(
                                    #    str(Exons[indx][1] + 1)
                                    #    + ".."
                                    #    + str(Exons[indx + 1][0] - 1)
                                    # )
                                    seq_intron += seq[
                                                  Exons[indx][1] + 1: Exons[indx + 1][0] - 1
                                                  ]
                                seq_exon += seq[Exons[indx][0]: Exons[indx][1]]

                        file.write(str(seq_exon) + "\n")
                        if bool_intron and len(Exons) > 2:
                            file_intron.write(str(seq_intron) + "\n")
                        str1 = ""
                        if Complement == True:
                            Exons = Exons[::-1]
                            for indx in range(len(Exons)):
                                if bool_intron and indx < len(Exons) - 1:
                                    str2 = (
                                            "intron"
                                            + str_complement[len(region): len(str_complement)]
                                    )
                                    if len(Exons) == 2:
                                        str2 += "\n"
                                    else:
                                        str2 += " Intron " + str(indx + 1) + "\n"
                                    str2 += (
                                            seq[
                                            Exons[indx][1] + 1: Exons[indx + 1][0] - 1
                                            ].reverse_complement()
                                            + "\n"
                                    )

                                    file_intron.write(str(str2))

                                str1 = str_complement
                                str1 += " EXON " + str(indx + 1) + "\n"
                                str1 += seq[
                                        Exons[indx][0]: Exons[indx][1]
                                        ].reverse_complement()
                                file.write(str(str1) + "\n")

                        else:
                            for indx in range(len(Exons)):
                                if bool_intron and indx < len(Exons) - 1:
                                    str2 = "intron" + str_join[len(region): len(str_join)]
                                    if len(Exons) == 2:
                                        str2 += "\n"
                                    else:
                                        str2 += " Intron " + str(indx + 1) + "\n"
                                    str2 += (
                                            seq[Exons[indx][1] + 1: Exons[indx + 1][0] - 1]
                                            + "\n"
                                    )
                                    file_intron.write(str(str2))
                                str1 = str_join
                                str1 += " EXON " + str(indx + 1) + "\n"
                                str1 += seq[Exons[indx][0]: Exons[indx][1]] + "\n"
                                file.write(str(str1))

                    else:
                        for idx, part in enumerate(feature.location.parts):
                            debut = part.start
                            fin = part.end

                            if part.strand == 1:
                                str_classique = (
                                        str_name + str(debut) + "..." + str(fin) + " "
                                )
                                seq_classique = seq[debut:fin]
                                file.write(str_classique + "\n" + str(seq_classique) + "\n")
                            else:
                                str_classique = (
                                        str_name
                                        + "complement("
                                        + str(debut)
                                        + "..."
                                        + str(fin)
                                        + ") "
                                )
                                seq_classique = seq[debut:fin].reverse_complement()
                                file.write(str_classique + "\n" + str(seq_classique) + "\n")
                    file.close()
                    if bool_intron:
                        file_intron.close()
    except client.IncompleteRead:
        print("fichier fasta incomplet")
        del fasta
        del iterator
        del handle
        write_features(NC, path, liste_regions)


if __name__ == "__main__":
    generate_tree()
    start = time.time()  # test de perf

    # Parse("Eucaryota/Animals/Other Animals", ["tRNA", "CDS"])
    Parse("Eucaryota", ["CDS"])

    end = time.time()
    print(f"elapsed time : {end - start}")