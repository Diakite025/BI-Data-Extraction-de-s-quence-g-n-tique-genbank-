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
    kingdom = df_overview["Kingdom"].value_counts().index.tolist()
    dic_kingdom = {}
    i = 0
    for k in kingdom:
        dic_group = {}
        group = df_overview[df_overview["Kingdom"] ==
                            k]["Group"].value_counts().index.tolist()
        for g in group:
            dic_subgroup = {}
            subgroup = df_overview[df_overview["Group"] ==
                                   g]["SubGroup"].value_counts().index.tolist()
            for s in subgroup:
                dic_subgroup[s] = {}
            dic_group[g] = dic_subgroup
        dic_kingdom[k] = dic_group
    return dic_kingdom

import os

def create_local_tree(tree_dict):
    # create the main "Result" folder
    os.makedirs("Result", exist_ok=True)

    # iterate over each folder in the dictionary
    for folder, subfolders in tree_dict.items():
        # create the main folder inside "Result"
        os.makedirs(os.path.join("Result", folder), exist_ok=True)

        # create the subfolders inside the main folder
        for subfolder in subfolders:
            os.makedirs(os.path.join("Result", folder, subfolder), exist_ok=True)
