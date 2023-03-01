from Bio import Entrez, SeqIO

# Configure Entrez with your email address (required by NCBI)
Entrez.email = "intissar.chikri@etu.unistra.fr"

# Define the output directory
output_dir = "output/"
terms="NC_* AND Eukaryota[Organism] AND Animals[Organism] AND Mammals[Organism]"

# Use Entrez to search for GenBank records starting with "NC"
handle = Entrez.esearch(db="nucleotide", term=terms)
record_ids = Entrez.read(handle)["IdList"]
handle.close()


# Use Entrez to fetch the records from GenBank
handle = Entrez.efetch(db="nucleotide", id=record_ids, rettype="gbwithparts", retmode="text")
records = SeqIO.parse(handle, "genbank")

# Loop over the records and do something with them (e.g. print their sequences)
for record in records:
    # Check if the accession number starts with "NC"
    if record.id.startswith("NC"):
        output_file = output_dir + record.id + ".gb"
        with open(output_file, "w") as output_handle:
            SeqIO.write(record, output_handle, "genbank")

# Close the Entrez handle
handle.close()
