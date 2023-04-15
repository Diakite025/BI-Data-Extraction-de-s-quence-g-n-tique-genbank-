import time
from directory_parser import DirectoryParser
from parse import parse

# Directory to parse
directory_path = 'C:\\Users\\Mohamed\\OneDrive - etu.unistra.fr\\Bureau\SDIA\\algotithme_du_texte\\big-data-en-bioinformatique'

# Arguments to pass to parsing function
parse_args = ["NC_051041.1", ["cds"],"test/Homo Sapiens/"]



# Create parser object
parser = DirectoryParser(directory_path, parse, 5)
parser.stop()
parser.continue_parsing()



# Start parsing
start_time = time.time()
parser.parse(parse_args)



# Print parsing time
end_time = time.time()
parsing_time = end_time - start_time
print(f"Parsing completed in {parsing_time:.2f} seconds")
