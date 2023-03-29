import tkinter as tk
from tkinter import Frame
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import Button
from tkinter import *
from event import *

import tkinter as tk


def create_request(path):
    orgnism = "[Organism] "
    term = "NC_* "

    for i in range(len(path)-1):
        term = term + "And " + path[i] + orgnism
    return term
if __name__ == '__main__':
    path=['Amphibians', 'Animals', 'Eukaryota', 'GenBank']

    print(create_request(path))

