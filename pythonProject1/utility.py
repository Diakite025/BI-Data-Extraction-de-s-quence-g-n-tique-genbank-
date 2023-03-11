def create_request(path):
    orgnism = "[Organism] "
    term = "NC_* "

    for i in range(len(path) - 1):
        term = term + "And " + path[i] + orgnism
    return term

