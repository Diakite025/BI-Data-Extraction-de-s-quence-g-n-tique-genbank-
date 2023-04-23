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




