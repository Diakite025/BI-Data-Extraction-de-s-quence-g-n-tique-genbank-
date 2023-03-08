from Bio import Entrez

# spécifiez votre adresse email pour éviter les limites d'accès de l'API
Entrez.email = "votre_adresse_email@exemple.com"

# requête pour récupérer tous les identifiants NC de la base de données GenBank
handle = Entrez.esearch(db="nucleotide", term="NC", retmax=10000000)
record = Entrez.read(handle)
id_list = record["IdList"]
handle.close()

# afficher le nombre d'identifiants récupérés
print("Nombre d'identifiants NC : ", len(id_list))
