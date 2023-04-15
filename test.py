import time
from directory_parser import DirectoryParser

# Directory to parse
directory_path = 'C:\\Users\\Mohamed\\OneDrive - etu.unistra.fr\\Bureau\SDIA\\algotithme_du_texte\\michel'

# Arguments to pass to parsing function
parse_args = []

# Define parsing function
def parse_function(content, parse_args):
    time.sleep(1)
    print("done")

# Create parser object
parser = DirectoryParser(directory_path, parse_function, 5)
parser.stop()
parser.continue_parsing()
parser.stop()


# Start parsing
start_time = time.time()
parser.parse(parse_args)



# Print parsing time
end_time = time.time()
parsing_time = end_time - start_time
print(f"Parsing completed in {parsing_time:.2f} seconds")
