from fileinput import filename
from ftplib import FTP
from turtle import end_fill
import urllib 
import os
import os.path
from os import path
import pandas as pd
import tkinter as tk
from pathlib import Path
import sys
import shutil
import urllib.request as request
import logging
from contextlib import closing
from Bio.SeqFeature import SeqFeature, FeatureLocation
import ftplib

def create_tree(df):
    df = df.reset_index()
    df = df.dropna()
    print("Création de l'arborescence en cours")
    for index in df.index:
        prefix = "Results/{}/{}/{}/{}/".format(df["Kingdom"][index], df["Group"][index], df["SubGroup"][index], df["#Organism/Name"][index])
        try:
            Path(prefix).mkdir(parents=True, exist_ok=True)
        except:
            continue

def get_dataframe_genome(filename):
    url = 'https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/'+filename
    file = urllib.request.urlopen(url)
    col_lst = ["#Organism/Name", "Kingdom", "Group", "SubGroup"]
    df = pd.read_csv(file, sep="\t", usecols=col_lst)
    return df

def get_dataframe_kingdom(lst_dataframe, kingdom):
    '''
    Retourne le dataframe correspondant au kingdom
    '''
    for dataframe in lst_dataframe:
        if dataframe['Kingdom'].iloc[0] == kingdom:
            return dataframe

def regroup_organism_by_kingdom(df, kingdom_name):
    '''
    Regroupe les organismes par groupe principal (kingdom)

    Parameters:
        filename (str): Nom du fichier dans lequel on extrait les organismes
        kingdom_lst (list): Liste contenant les noms des différents kingdom

    Returns:
        Liste de DataFrame où chaque DataFrame correspond à un kingdom
    '''
    
    #url = 'https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/'+filename
    #file = urllib.request.urlopen(url)
    #col_lst = ["#Organism/Name", "Kingdom", "Group", "SubGroup"]
    #df = pd.read_csv(file, sep="\t", usecols=col_lst)
    #df = get_dataframe_genome(filename)
    #create_tree(df)
    #result = [df.loc[df['Kingdom'] == kingdom_name] for kingdom_name in kingdom_lst]
    result = df.loc[(df['Kingdom'] == kingdom_name)]
    #print("Regroupement terminé\n")
    return result

def get_organism_from_group(df, kingdom, group):
    '''
    Renvoie les organismes pour un groupe donné

    Parameters:
        filename (str): Nom du fichier dans lequel on extrait les organismes
        kingdom (str): Nom du groupe principal
        group (str): Nom d'un sous répertoire à kingdom

    Returns:
        DataFrame contenant les organismes pour un group donné
    '''
    #url = 'https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/'+filename
    #file = urllib.request.urlopen(url)
    #col_lst = ["#Organism/Name", "Kingdom", "Group", "SubGroup"]
    #df = pd.read_csv(file, sep="\t", usecols=col_lst)
    #df = get_dataframe_genome(filename)
    #create_tree(df)
    result = df.loc[(df['Kingdom'] == kingdom) & (df['Group'] == group)]
    #print("Regroupement terminé\n")
    return result

def get_organism_from_subgroup(df, kingdom, group, subgroup):
    '''
    Renvoie les organismes pour un sousgroup donné

    Parameters:
        filename (str): Nom du fichier dans lequel on extrait les organismes
        kingdom (str): Nom du groupe principal
        group (str): Nom d'un sous répertoire à kingdom
        subgroup (str): Nom d'un sous répertoire à group

    Returns:
        DataFrame contenant les organismes pour un sousgroup donné
    '''

    #path = 'GENOME_REPORTS/'+filename
    #url = 'https://ftp.ncbi.nlm.nih.gov/genomes/GENOME_REPORTS/'+filename
    #file = urllib.request.urlopen(url)
    #col_lst = ["#Organism/Name", "Kingdom", "Group", "SubGroup"]
    #df = pd.read_csv(file, sep="\t", usecols=col_lst)
    #df = get_dataframe_genome(filename)
    #create_tree(df)
    result = df.loc[(df['Kingdom'] == kingdom) & (df['Group'] == group) & (df['SubGroup'] == subgroup)]
    #print("Regroupement terminé\n")
    return result

def get_organism_from_field(df, kingdom, group, subgroup, organism):
    result = df.loc[(df['Kingdom'] == kingdom) & (df['Group'] == group) & (df['SubGroup'] == subgroup) & (df['#Organism/Name'] == organism)]
    return result

def search_nc_by_organism(kingdom, organism_name, df_log):
    '''
    Renvoie tous les NC correspondant à un organisme

    Parameters:
        kingdom (str): Nom du groupe principal
        organism_name (str): Nom de l'organisme à traiter
    
    Returns:
        Liste des NC pour un organisme donné
    '''
    path = 'GENOME_REPORTS/IDS/'+kingdom+".ids"
    df = pd.read_csv(path, sep="\t", header=None)
    df.columns = ["1", "NC", "3", "4", "5", "Organism", "7"]
    df_tmp = df[df['NC'].str.contains('NC_')]
    nc_organism = df_tmp[["NC", "Organism"]]
    result = nc_organism[[organism_name in organism for organism in nc_organism['Organism']]]["NC"]
    #result = nc_organism.loc[nc_organism["Organism"].str.contains(organism_name, regex=False), "NC"]
    #result = nc_organism.loc[nc_organism["Organism"].str.contains(organism_name), "NC"]
    df_result = result.to_frame()

    #df_result[~df_result.apply(tuple,1).isin(df_log.apply(tuple,1))]
    res = pd.concat([df_result, df_log]).drop_duplicates(keep=False)
    #res = res.reset_index(drop=True)
    #df_gpby = res.groupby(list(res.columns))
    #idx = [x[0] for x in df_gpby.groups.values() if len(x) == 1]
    #res.reindex(idx)
    return res['NC'].values.tolist()
