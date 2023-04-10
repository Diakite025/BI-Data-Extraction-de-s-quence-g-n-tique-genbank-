"""
get the path of a directory
"""
def get_path(window,event):
    item = window.tree.focus()  # retrieve a  cliqued directory
    path = window.tree.item(item)['text']
    parent = window.tree.parent(item)
    while parent != '':
        path = window.tree.item(parent)['text'] + '/' + path
        parent = window.tree.parent(parent)
    return path
