import requests
import os

url_eukaryotes = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/eukaryotes.txt"
url_plasmids = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/plasmids.txt"
url_viruses = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/viruses.txt"
url_prokaryotes = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/prokaryotes.txt"

url_overview = "https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/overview.txt"

responses = [requests.get(url_eukaryotes), requests.get(url_plasmids), requests.get(url_viruses), requests.get(url_prokaryotes), requests.get(url_overview)]

directory = "./data"
if not os.path.exists(directory):
    os.makedirs(directory)

for response in responses:
    with open(os.path.join(directory, response.url.split("/")[-1]), "wb") as f:
        f.write(response.content)
        
