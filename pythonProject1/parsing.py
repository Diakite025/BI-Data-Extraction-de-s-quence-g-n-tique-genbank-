from Bio import Entrez, SeqIO
from io import StringIO
from Bio.Seq import complement,Seq



from Bio.Seq import reverse_complement

import os


def download(especes):
    for espece in especes:
        # Créer le chemin vers le répertoire de l'espèce
        path_to_species_dir = find_path("Result", espece)

        # Vérifier si le répertoire de l'espèce est vide
        if os.path.exists(path_to_species_dir) and os.path.isdir(path_to_species_dir) and os.listdir(path_to_species_dir):
            print(f"Le répertoire {path_to_species_dir} pour l'espèce {espece} contient déjà des fichiers, on passe à l'espèce suivante.\n")
            continue

        # adresse email pour se connecter à GenBank
        Entrez.email = "diakitemariam025@gmail.com"

        # Créer la chaîne de recherche
        searchterm = espece + "[Organism] AND (NC_*[Accession])"

        # Effectuer la recherche dans la base de données NCBI
        handle = Entrez.esearch(db="nucleotide", term=searchterm, retmax=10 ** 9)
        record = Entrez.read(handle)

        # Récupérer les identifiants des fichiers NC trouvés
        id_list = record["IdList"]
        handle.close()

        # Pour chaque identifiant, récupérer les données et stocker en RAM avec StringIO
        records = []
        for i, record_id in enumerate(id_list):
            handle = Entrez.efetch(db="nucleotide", id=record_id, rettype="gbwithparts", retmode="text")
            record = SeqIO.read(StringIO(handle.read()), "genbank")
            handle.close()
            # Extraire les séquences CDS complètes de l'enregistrement et stocker dans un dictionnaire
            sequences = extract_cds_sequences(record)
            # Écrire les séquences CDS dans un fichier texte dans le répertoire de l'espèce correspondante
            for cds_name, cds_seq in sequences.items():
                cds_header = f"CDS_{espece}{record.id}:{cds_name}"
                filename = f"CDS_{espece}{record.id}.txt"
                path_to_file = os.path.join(path_to_species_dir, filename)
                with open(path_to_file, "a") as f:
                    f.write(f">{cds_header}\n{cds_seq}\n")
            print(f"{record.id}\n")
        print(f"{len(records)}\n")

    print("FINNNNNNNNNN")




def extract_cds_sequences(record):
    sequences = {}
    for feature in record.features:
        if feature.type == "CDS":
            if feature.location_operator == "join":
                parts_str = ",".join([str(part.start+1) + ".." + str(part.end) for part in feature.location.parts])
                cds_seq = feature.extract(record).seq
                if len(cds_seq) % 3 == 0:
                    if feature.location.strand == -1:
                        bounds = f"complement(join({parts_str}))"
                        cds_seq = cds_seq.reverse_complement()
                    else:
                        bounds = f"join({parts_str})"
                    sequences[bounds] = cds_seq
            else:
                start = feature.location.start + 1
                end = feature.location.end
                strand = feature.location.strand
                cds_seq = feature.extract(record).seq
                if len(cds_seq) % 3 == 0:
                    if strand == -1:
                        bounds = f"complement({start}..{end})"
                        cds_seq = cds_seq.reverse_complement()
                    else:
                        bounds = f"{start}..{end}"
                    sequences[bounds] = cds_seq
    return sequences


def extract_complete_cds(record):
    sequences = {}
    for feature in record.features:
        if feature.type == "CDS":
            if feature.location_operator == "join":
                seq_parts = []
                parts_str = ""
                prev_end = 0
                for part in feature.location.parts:
                    parts_str += str(part.start + 1) + ".." + str(part.end) + ","
                    start = part.start+1
                    end = part.end
                    strand = part.strand
                    seq_part = record.seq[start:end]
                    if start >= prev_end and start >= 1:
                      if strand == -1:
                        seq_part = seq_part.complement()
                      prev_end = end
                      #print("previous-end",prev_end)
                    seq_parts.append(seq_part)
                cds_seq = Seq("")
                #print(seq_parts)
                #print(len(seq_parts))
                for seq_part in seq_parts:
                    cds_seq += seq_part
                if(len(cds_seq) %3==0):
                  if strand==-1:
                     bounds= f"complement(join({parts_str[:-1]}))"
                  bounds=f"join({parts_str[:-1]}))"
                  sequences[bounds] = cds_seq
            else:
                start = feature.location.start+ 1
                end = feature.location.end
                strand = feature.location.strand
                cds_seq=feature.extract(record).seq
                if all(c in 'ATGC' for c in cds_seq) and len(cds_seq)%3==0:
                    #print(start,end,strand)
                    if strand == -1:
                        if start < end and start >= 1 and end <= len(cds_seq):
                            cds_seq = complement(cds_seq[start:end])
                    else:
                        if start < end and start >= 1 and end <= len(cds_seq) and len(cds_seq)%3==0:
                            cds_seq =cds_seq[start:end]
                        #print(sequence)
                        # Ajouter la séquence CDS complète à la liste de résultats
                        if strand == -1:
                            bounds = f"complement({start}" + str("..") + f"{end})"
                        else:
                            bounds = f"{start}..{end}"
                        sequences[bounds] = cds_seq
    return sequences


import os

def find_path(root, name):
    for dirpath, dirnames, filenames in os.walk(root):
        if name in dirnames:
            return os.path.join(dirpath, name)

path = find_path('Result', 'Fishes')
print(path)

esp=['Fishes','Birds','Insects']
record=download(esp)