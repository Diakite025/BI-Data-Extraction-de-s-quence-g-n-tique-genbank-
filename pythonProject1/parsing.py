from Bio import Entrez, SeqIO
from io import StringIO

from Bio.Seq import reverse_complement


def download(espece):
    # Spécifier votre adresse email pour vous connecter à GenBank
    Entrez.email = "matylayesouare@gmail.com"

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
        sequences = extract_complete_cds(record)
        # Ajouter le dictionnaire des séquences CDS à la liste des enregistrements
        records.append(sequences)

        # Écrire les séquences CDS dans un fichier texte
        for cds_name, cds_seq in sequences.items():
            cds_header = f"CDS_{espece}{record.id}:{cds_name}"
            filename = f"CDS_{espece}{record.id}.txt"
            with open(filename, "a") as f:
                f.write(f">{cds_header}\n{cds_seq}\n")
        print( f"{record.id}\n")
    print(f"{len(records)}\n")

def extract_complete_cds(record):
    sequences = {}
    for feature in record.features:
        if feature.type == "CDS":
            qualifiers = feature.qualifiers
            if 'translation' in qualifiers:
                # Vérifier l'orientation de la séquence
                if feature.location.strand == -1:
                    # Si la séquence est sur le brin complémentaire, la prendre en complément inverse
                    sequence = reverse_complement(feature.extract(record).seq)
                else:
                    # Sinon, prendre la séquence telle quelle
                    sequence = feature.extract(record).seq
                # Vérifier que la séquence ne contient que des nucléotides valides
                if all(c in 'ATGC' for c in sequence):
                    # Vérifier que la séquence a une longueur multiple de 3
                    if len(sequence) % 3 == 0:
                        # Obtenir l'identifiant du CDS à partir des qualifieurs
                        locus_tag = qualifiers.get("locus_tag", None)
                        if locus_tag is None:
                            locus_tag = qualifiers.get("gene", None)
                        if locus_tag is None:
                            locus_tag = feature.type + "_" + str(feature.location.start)
                        # Extraire la séquence CDS à partir du qualifieur bounds
                        bounds = qualifiers.get('bounds', [None])[0]
                        if bounds:
                            # Si le qualifieur bounds contient l'opérateur join()
                            if "join" in bounds:
                                # Extraire les différentes parties de la séquence
                                bounds = bounds.replace("join(", "").replace(")", "")
                                parts = bounds.split(",")
                                subseqs = []
                                for part in parts:
                                    # Extraire les bornes de chaque partie
                                    start, end = part.split("..")
                                    if start.isdigit() and end.isdigit():
                                        start, end = int(start), int(end)
                                        # Extraire la sous-séquence correspondante
                                        if start <= end and start >= 1 and end <= len(sequence):
                                            subseqs.append(sequence[start-1:end])
                                # Concaténer les sous-séquences pour obtenir la séquence CDS complète
                                sequence = "".join(subseqs)
                            # Si le qualifieur bounds contient l'opérateur complement
                            elif "complement(" in bounds:
                                # Extraire les bornes de la séquence
                                bounds = bounds.replace("complement(", "").replace(")", "")
                                start, end = bounds.split("..")
                                if start.isdigit() and end.isdigit():
                                    start, end = int(start), int(end)
                                    # Extraire la sous-séquence correspondante
                                    if start <= end and start >= 1 and end <= len(sequence):
                                        sequence = reverse_complement(sequence[start - 1:end])
                            # Si le qualifieur bounds contient l'opérateur complement(join())
                            elif "complement(join(" in bounds:
                                # Extraire les différentes parties de la séquence
                                bounds = bounds.replace("complement(join(", "").replace("))", "")
                                parts = bounds.split(",")
                                subseqs = []
                                for part in parts:
                                    # Extraire les bornes de chaque partie
                                    start, end = part.split("..")
                                    if start.isdigit() and end.isdigit():
                                        start, end = int(start), int(end)
                                        # Extraire la sous-séquence correspondante
                                        if start <= end and start >= 1 and end <= len(sequence):
                                            subseqs.append(reverse_complement(sequence[start-1:end]))
                                # Concaténer les sous-séquences pour obtenir la séquence CDS complète
                                sequence = "".join(subseqs)
                            else:
                                # Extraire la séquence CDS à partir des bornes
                                start, end = bounds.split('..')
                                if start.isdigit() and end.isdigit():
                                    start, end = int(start), int(end)
                                    # Extraire la sous-séquence correspondante
                                    if start <= end and start >= 1 and end <= len(sequence):
                                        sequence = sequence[start-1:end]
                    # Ajouter la séquence CDS complète à la liste de résultats
                    sequences[locus_tag[0]] = sequence
    return sequences


record=download("Escherichia coli")