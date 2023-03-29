# coding: utf-8
# Download avec biopython et gestion des fichiers

# biopython
import pickle
import random
import gc

from Bio import Entrez
import taxoniq

# système
from pathlib import Path
import shutil, os

# parallélisation
from multiprocessing.dummy import Pool as ThreadPool
import time

Entrez.email = "emailbidon@ncbi.nlm.nih.gov"
TMP_PATH = "tmp/"


class bcolors:
    """
    Coloration du texte
    """

    HEADER = "\033[95m"
    OKBLUE = "\033[94m"
    OKCYAN = "\033[96m"
    OKGREEN = "\033[92m"
    WARNING = "\033[93m"
    RED = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"


def generate_tree():
    """
    Fonction qui génère l'arborescence des répertoires (n'efface pas le contenu
    des répertoires existants)
    """
    # eukaryota
    data_dir = "Data/"
    eucaryota_dir = data_dir + "Eucaryota/"
    animals = eucaryota_dir + "Animals/"
    fungi = eucaryota_dir + "Fungi/"
    other = eucaryota_dir + "Other/"  # à revoir
    plants = eucaryota_dir + "Plants/Embryophyta/"
    # protists = dir_name + "Protists/"        # ???

    # sub-directories for eukaryota
    animals_list = [
        "Amphibians",
        "Birds",
        "Fishes",
        "Flatworms",
        "Insects",
        "Mammals",
        "Other Animals",
        "Reptiles",
        "Roundworms",
    ]

    fungi_list = [
        "Dikarya",
        "Basidiomycota",
        "Mixed fungal DNA libraries",
        "Fungi incertae sedis",
        "Unclassified Fungi",
    ]

    plants_list = [
        "Anthocerotophyta",
        "Bryophyta",
        "Marchantiophyta",
        "Tracheophyta",
        "unclassified Embryophyta",
    ]

    for an in animals_list:
        Path(animals + an).mkdir(parents=True, exist_ok=True)

    for fu in fungi_list:
        Path(fungi + fu).mkdir(parents=True, exist_ok=True)

    for pl in plants_list:
        Path(plants + pl).mkdir(parents=True, exist_ok=True)

    # ???
    Path(other).mkdir(parents=True, exist_ok=True)

    # bacteria
    bacteria = data_dir + "Bacteria/"

    bacteria_list = [
        "Acidobacteria/",
        "Aquificae/",
        "Bacteria incertae sedis",
        "Caldiserica Cryosericota group",
        "Coprothermobacterota",
        "Dictyoglomi",
        "Elusimicrobia",
        "FCB group",
        "Fusobacteria",
        "Nitrospirae",
        "Proteobacteria",
        "PVC group",
        "Spirochaetes",
        "Synergistetes",
        "Terrabacteria group",
        "Thermodesulfobacteria",
        "Thermotogae",
    ]

    for bact in bacteria_list:
        Path(bacteria + bact).mkdir(parents=True, exist_ok=True)

    # archaea
    archaea = data_dir + "Archaea/"
    euryarchaeota = archaea + "Euryarchaeota/"
    tack_group = archaea + "TACK group/"

    # sub-directories for archaea
    eury_list = [
        "Archaeoglobi",
        "Diaforarchaea group",
        "Methanomada group",
        "Methanopyri",
        "Stenosarchaea group",
        "Thermococci",
    ]

    tack_list = ["Candidatus Korarchaeota", "Crenarchaeota", "Thaumarchaeota"]

    for e in eury_list:
        Path(euryarchaeota + e).mkdir(parents=True, exist_ok=True)

    for t in tack_list:
        Path(tack_group + t).mkdir(parents=True, exist_ok=True)

    if not os.path.isdir("tmp"):
        os.mkdir("tmp")
    print("Arboresence générée")


def remove_tree():
    """
    Fonction à appeler pour effacer toute l'arborescence de répertoires
    (destruction de Data/)
    """
    try:
        shutil.rmtree("../Data/")
        print("Répertoire Data effacé !")
    except OSError as err:
        print("Error with %s - %s." % (err.filename, err.strerror))


def get_tax_id(species):
    """
    Retourne le taxId à partir d'un nom d'espèce. Mettre le nom de l'espèce en
    minuscule pour plus de flexibilité. Renvoie -1 si espèce introuvable
    """
    species = species.replace(" ", "+").strip()
    search = Entrez.esearch(term=species, db="taxonomy", retmode="xml")
    record = Entrez.read(search)
    search.close()
    if len(record["IdList"]) != 0:
        return record["IdList"][0]
    else:
        print("Erreur get_tax_id : Espèce introuvable")
        return -1  # controler -1 si erreur


def get_assembly_summary(id):
    """
    Retourne le résumé de la bdd assembly pour un identifiant d'espèce ou de
    famille
    """
    # print(
    #    f"\nRécupération des informations dans la base de données assembly pour l'identifiant {id}"
    # )
    while True:
        try:
            # gc.collect()
            esummary_handle = Entrez.esummary(db="assembly", id=id)
            esummary_record = Entrez.read(esummary_handle)
            return esummary_record
        except:
            print("Too Many Requests dans get_assembly_summary")
            time.sleep(random.randrange(1, 5))


################ ne pas modifier cette fonction ################

SIZE_LIST = 100


def get_nc_files(chemin: str, term: str, feature_types):
    """
    Génère les fichiers fasta pour une famille donnée et les place dans "parser/"
    Paramètres:
        - chemin vers la famille
        - nom de la famille à récupérer
        - nombre d'espèces max à chercher
    Skip les fichiers non parsés mais téléchargés
    retourne un dictionnaire : (NC_name) -> (path de l'organisme)
    """
    fasta_list = {}

    # print("\n=========== Recherche des identifiants ===========\n")
    record = None
    while True:
        try:
            # gc.collect()
            handle = Entrez.esearch(db="assembly", term=term, retmax=SIZE_LIST)
            record = Entrez.read(handle)
            break
        except:
            print("Too Many Requests dans get_nc_files")
            time.sleep(random.randrange(1, 5))
    ids = record["IdList"]
    # print(
    #    f"\n{len(ids)} identifiants trouvés pour {bcolors.OKBLUE}{term}{bcolors.ENDC} :\n{ids}"
    # )
    name_list = []
    for id in ids:
        summary = get_assembly_summary(id)
        if summary == -1:
            return 1

        taxid = summary["DocumentSummarySet"]["DocumentSummary"][0]["Taxid"]
        try:
            name = taxoniq.Taxon(taxid).scientific_name.lower()
            if name not in name_list:
                # print(f"\n ----------- {name} -----------")
                name_list.append(name)
                nc_list = taxoniq.Taxon(taxid).refseq_representative_genome_accessions
                # name = name.replace(" ", "_")
                p = chemin + "/" + name + "/"

                # nc_cpt = 1  # à utiliser pour faire un pourcentage de progression

                # print(f"{bcolors.OKBLUE}{len(nc_list)} génomes trouvés{bcolors.ENDC}")

                for nc in nc_list:
                    nc_str = str(nc)
                    nc_str = nc_str[19:]
                    nc_str = nc_str[:-2]

                    if nc_str.startswith("NC"):
                        fasta_list[nc_str] = (p, feature_types)
                        # fasta_list[nc_str] = name
                        # print(
                        #     f"{bcolors.WARNING}{nc_str}.fasta en cours d'écriture{bcolors.ENDC}"
                        # )
                        # open(parser + nc_str + ".fasta", "w").write(
                        #     p + "\n\n" + str(nc.get_from_s3().read())
                        # )
                        # fasta_list.append([nc_str, nc, p])
                        # print(
                        #     f"{bcolors.OKGREEN}{nc_str}.fasta OK{bcolors.ENDC}"
                        # )

                        if not os.path.isdir(p):
                            try:
                                if not os.path.isdir(p):
                                    os.makedirs(p)
                                print(f"{p} créé")
                            except Exception as e:
                                print("erreur" + str(e))
                                continue
                        if nc_str + ".pkl" not in os.listdir(TMP_PATH):
                            f = open(TMP_PATH + nc_str + ".pkl", "wb")
                            pickle.dump(fasta_list[nc_str], f, protocol=4)
                            f.close()
        except Exception as e:
            # print(f"{bcolors.OKCYAN}Pas de données ({e}){bcolors.ENDC}")
            continue

    print(f"\nnombre de fichiers NCs : {len(fasta_list)}")

    print("\n=========== Recherche terminée pour " + term + " ===========\n")

    return fasta_list


def download_nc(nc_file):
    """
    Télécharge un fichier fasta
    Paramètres : un tableau [[identifiant],[taxon object],[path d'enregistrement]]
    Pas de retour
    """
    try:
        print(f"{bcolors.WARNING}{nc_file[0]}.fasta en cours d'écriture{bcolors.ENDC}")
        open("parser/" + nc_file[0] + ".fasta", "w").write(
            f"{nc_file[2]}\n\n{str(nc_file[1].get_from_s3().read())}"
        )
        print(f"{bcolors.OKGREEN}{nc_file[0]}.fasta OK{bcolors.ENDC}")
    except Exception as err:
        print(f"error in download_nc({nc_file}){err}")


if __name__ == "__main__":
    ###################### attention à mettre un path correct ! ######################""
    generate_tree()

    start = time.time()  # test de perf

    nc_list = get_nc_files(
        # "Data/Eucaryota/Animals/Birds/", "birds"
        "../Data/Eucaryota/Animals/Other Animals/",
        "other animals",
        100,
    )  # à remplir avec la valeur récupérée dans l'interface

    pool = ThreadPool(10)
    pool.map(download_nc, nc_list)
    pool.close()
    pool.join()

    end = time.time()

    print(f"elapsed time : {end - start}")
    print("\nTéléchargement terminé\n")

    # pour other animals : 72 sec sans parallélisation 29 sec avec :)