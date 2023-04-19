import os
import io

import pandas as pd
import requests
from Bio import Entrez, SeqIO

# quand je clique sur parsing :
# create request frome input
# connect to the dataBase
#
def create_request(path):
    orgnism = "[Organism] "
    term = "NC_* "

    for i in range(len(path) - 1):
        term = term + "And " + path[i] + orgnism
    return term


def search_in_database(term):
    Entrez.email = "intissar.chikri@etu.unistra.fr"
    handle = Entrez.esearch(db="nucleotide", term=term)
    record_ids = Entrez.read(handle)["IdList"]
    handle.close()
    return record_ids


def get_nc_file_name(records):
    return [r for r in records if r.id.startswith("NC")]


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

import os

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


