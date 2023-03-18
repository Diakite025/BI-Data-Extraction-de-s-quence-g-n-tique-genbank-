import pandas as pd

def create_tree(df):
    # Create a dictionary to store the arborescence structure
    tree_data = {}

    # Create a set of all unique Kingdoms in the DataFrame
    kingdoms = set(df['Kingdom'])

    # Iterate through each Kingdom in the set
    for kingdom in kingdoms:
        # Create a sub-dictionary for the Kingdom
        tree_data[kingdom] = {}

        # Filter the DataFrame for rows with the current Kingdom
        kingdom_df = df[df['Kingdom'] == kingdom]

        # Create a set of all unique Groups in the Kingdom DataFrame
        groups = set(kingdom_df['Group'])

        # Iterate through each Group in the set
        for group in groups:
            # Create a sub-dictionary for the Group under the Kingdom node
            tree_data[kingdom][group] = {}

            # Filter the Kingdom DataFrame for rows with the current Group
            group_df = kingdom_df[kingdom_df['Group'] == group]

            # Create a set of all unique SubGroups in the Group DataFrame
            subgroups = set(group_df['SubGroup'])

            # Iterate through each SubGroup in the set
            for subgroup in subgroups:
                # Create a sub-dictionary for the SubGroup under the Group node
                tree_data[kingdom][group][subgroup] = {}

    return tree_data
