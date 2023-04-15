from typing import Tuple, List, TextIO

from os import sep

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

def operation_is_join(line, features_location_parts):
    
    Complement = False
    
    if features_location_parts[0].strand == 1:
        Complement = False
        line += "join("
    else:
        Complement = True
        line += "complement(join("
        
    list_OP = []
    for _ , part in enumerate(features_location_parts):
        
    # part.strand if complement or not
    # print (part, part.strand)
    
    # print(part.start, part.end)
    
        line +=  (
            str(int(part.start)) + "..." + str(int(part.end)) + ","
        )

        list_OP.append((int(part.start), int(part.end)))

        
    return Complement, line, list_OP

def operation_is_not_join(line, features_location_parts):
    Complement = False
    
    if features_location_parts[0].strand == 1:
        Complement = False
    else:
        Complement = True
        line += "complement("
        
    if Complement:
        
        for _, part in enumerate(features_location_parts):
            line +=  (
            str(int(part.start)) + "..." + str(int(part.end)) + ","
        )
        
    else:
        for _, part in enumerate(features_location_parts):
            line +=  (
                str(int(part.start)) + "..." + str(int(part.end))
            )
                                
        #seq_classique = seq[part.start:part.end].reverse_complement()
        
    return Complement, line


def adapt_line(line, Join, Complement):
    
    line = list(line)  # 'str' object does not support item assignment
                
    if line[len(line)-1] == ',':
        if Join & Complement :  
            line[-1] = ')'
            line.append(')')
        else:
            if Join | Complement:
                line[-1] = ')'
    line = ''.join(line)

    return line    



def parse_NC(NC_name : str, regions : List[str], path : str):
    
    handle = Entrez.efetch(
        db="nucleotide", rettype="gbwithparts", id=NC_name, retmode="text"
    )
    
    Join, Complement = False, False
    
    Organisme = path.split(sep)[-2]
    
    iterator = InsdcIO.GenBankIterator(handle)
    Is_Intron = False
    
    if "intron" in regions:
        Is_Intron = True
    
    Is_only_intron = False
    if regions == ["intron"]:
        Is_only_intron = True
        regions.append("cds")
    
    
    for SeqRecord in iterator:
        seq = SeqRecord.seq
        # print (seq)     
        
        Complement = False
        
        for features in SeqRecord.features:
            if not check_loc_list(
                        seq,
                        [
                            (part.start, part.end)
                            for tmp, part in enumerate(features.location.parts)
                        ],
                ):
                    continue  # feature non valide
                
            res = ""
                
            region = features.type
            
            file_name = region + '_' + Organisme + "_" + NC_name + ".txt"
            file_name_intron = "intron_" + Organisme + "_" + NC_name + ".txt"
                
            
            
            line = region + ' ' + Organisme + " " + NC_name + ": "
            reg_low = region
            reg_low = reg_low.lower()
            
            if (reg_low in regions):
                
                # operation to apply :
                # /!\ TAKE INTO CONSIDERATION NONE when it's complement - and nthg +
                operation = features.location_operator
                # print (operation) # Join or NONE 
                
                exon_file = open(path + file_name, mode="a+")
                intron_file = open(path + file_name_intron, mode="a+")
                    

                """
                if not Is_only_intron:
                    exon_file = open(path + file_name, mode="a+")
                """
                
                Introns_seq = list()
                Exons_seq = list()
                                
                if operation == "join":
                    
                    Join = True
                    Complement, line, list_Op = operation_is_join(line, features.location.parts)
                    
                    if Is_Intron :        
                        
                        line = line.split(" ")
                        line[0] = "Intron"
                        line = " ".join(line)
                        
                        line = adapt_line(line, Join, Complement)
                        
                        intron_file.write(line + "\n")
                        
                        n = len(list_Op)
                        
                        for i in range(len(list_Op)):
                            
                            if Complement == True:
                                
                                if len(list_Op) > 2 and i < len(list_Op) - 1:
                                    
                                    new_seq = seq[
                                        list_Op[n-i-1][0] + 1: list_Op[n-i-2][1] - 1
                                        ].reverse_complement()
                                    
                                    
                                    Introns_seq.append(new_seq)
                                    
                                """
                                if not Is_only_intron:
                                    new_seq = seq[
                                            list_Op[n-i-1][0]: list_Op[n-i-1][1]
                                            ].reverse_complement()
                                    
                                    Exons_seq.append(new_seq)
                                """
                                          
                            else:
                                
                                if len(list_Op) > 2 and i < len(list_Op) - 1:
                                    Introns_seq += seq[list_Op[i][1] + 1: list_Op[i + 1][0] - 1]
                                """
                                if not Is_only_intron:
                                    Exons_seq += seq[list_Op[i][0]: list_Op[i][1]]
                                """
                                    
                        if n > 2:
                            for i in range(len(list_Op)-1): # Toute la séquence
                                intron_file.write(str(Introns_seq[i]))
                                
                            intron_file.write(str(Introns_seq[i])+'\n')
                            
                            for i in range(len(list_Op)-1):
                                intron_file.write(line + " intron " + str(i+1)+'\n')
                                intron_file.write(str(Introns_seq[i])+'\n')

                            
                            
                    else:
                        
                        if region == "CDS":
                        
                            line = adapt_line(line, Join, Complement)
                            
                            exon_file.write(line + "\n")
                            
                            n = len(list_Op)
                            
                            for i in range(len(list_Op)):
                            
                                if Complement == True:
                                    
                                    new_seq = seq[
                                                list_Op[n-i-1][0]: list_Op[n-i-1][1]
                                                ].reverse_complement()
                                        
                                    Exons_seq.append(new_seq)
                                            
                                else:
                                    
                                    Exons_seq += seq[list_Op[i][0]: list_Op[i][1]]  


                            for i in range(len(list_Op)): # Toute la séquence
                                exon_file.write(str(Exons_seq[i]))
                                
                            exon_file.write(str(Exons_seq[i])+'\n')
                            
                            for i in range(len(list_Op)):
                                exon_file.write(line + " exon " + str(i+1)+'\n')
                                exon_file.write(str(Exons_seq[i])+'\n')
                        
                        else: # La région n'est pas un CDS ???
                            continue
                                    
                else: # complement only or seq classic
                    
                    Join = False
                    Complement, line = operation_is_not_join(line, features.location.parts)
                    line = adapt_line(line, Join, Complement)
                    
                    print (features.location.parts)
                        
                    exon_file.write(line + "\n")
                    
                    for _, part in enumerate(features.location.parts):
                        debut = part.start
                        fin = part.end
                        
                        print("HELLOO", debut, fin)

                        if part.strand == 1:
                            seq_classique = seq[debut:fin]
                            exon_file.write(str(seq_classique) + "\n")
                        else:
                            seq_classique = seq[debut:fin].reverse_complement()
                            exon_file.write(str(seq_classique) + "\n")
                            
    exon_file.close()
    intron_file.close()

        

parse_NC("NC_051041.1", ["cds"],"test/Homo Sapiens/")