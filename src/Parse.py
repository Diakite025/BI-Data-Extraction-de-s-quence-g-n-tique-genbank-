from typing import Tuple, List, TextIO

from Bio.Seq import Seq  # format des séquences en mémoire
from Bio import Entrez
from Bio.SeqIO import InsdcIO

Entrez.email = "Your.Name.Here@example.org"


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


def parse_NC(NC_name : str, regions : List[str]
            #, path : str):
            ):
    
    handle = Entrez.efetch(
        db="nucleotide", rettype="gbwithparts", id=NC_name, retmode="text"
    )
    
    iterator = InsdcIO.GenBankIterator(handle)
    
    for SeqRecord in iterator:
        seq = SeqRecord.seq        
                
        for features in SeqRecord.features:
            if not check_loc_list(
                        seq,
                        [
                            (part.start, part.end)
                            for tmp, part in enumerate(features.location.parts)
                        ],
                ):
                    continue  # feature non valide
                
            region = features.type
            if (region in regions):
                # operation to apply :
                # /!\ TAKE INTO CONSIDERATION NONE when it's complement - and nthg +
                operation = features.location_operator
                print (operation)
                for id_part, part in enumerate(features.location.parts):
                    print (part)
            
        file_txt = "Output.txt"
        

parse_NC("NC_051041.1", ["gene","mRNA"])