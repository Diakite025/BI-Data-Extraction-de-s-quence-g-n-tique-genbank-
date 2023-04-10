def create_request(path):
    orgnism = "[Organism] "
    term = "NC_* "

    for i in range(len(path) - 1):
        term = term + "And " + path[i] + orgnism
    return term


def get_leaf_nodes(tree, node):
    children = tree.get_children(node)
    leaf_nodes = []

    if not children:
        parent_text = tree.item(node, "text")
        leaf_nodes.append(parent_text)


        return leaf_nodes;


    for child in children:
        if not tree.get_children(child):
            leaf_text = tree.item(child, "text")
            leaf_nodes.append(leaf_text)
        else:
            leaf_nodes += get_leaf_nodes(tree, child)

    return leaf_nodes