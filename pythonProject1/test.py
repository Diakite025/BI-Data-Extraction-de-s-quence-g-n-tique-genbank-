import tkinter as tk
from tkinter import Frame
from PIL import Image, ImageTk
from tkinter import ttk
from tkinter import Button
from tkinter import *
from event import *

import tkinter as tk


import tkinter as tk
from tkinter import ttk

def get_leaf_nodes(event):
    item_id = tree.focus()
    item_text = tree.item(item_id, "text")
    children = tree.get_children(item_id)
    leaf_nodes = []
    for child in children:
        if not tree.get_children(child):
            leaf_text = tree.item(child, "text")
            leaf_nodes.append(leaf_text)
    print("Leaf nodes for", item_text, ":", leaf_nodes)

root = tk.Tk()
tree = ttk.Treeview(root)
tree.insert("", "0", "root", text="Root")
tree.insert("root", "1", "child1", text="Child 1")
tree.insert("root", "2", "child2", text="Child 2")
tree.insert("child1", "3", "grandchild1", text="Grandchild 1")
tree.insert("child1", "4", "grandchild2", text="Grandchild 2")
tree.bind("<Button-1>", get_leaf_nodes)
tree.pack()

root.mainloop()




