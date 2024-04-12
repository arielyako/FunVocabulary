import datetime
import configparser

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

def fetchToDict(cur,fetch,outputMany=False):
    container=[]
    for obj in fetch:
        d = {}
        for i, col in enumerate(cur.description):
            if isinstance(obj[i],datetime.datetime):
                d[col[0]] = obj[i].strftime("%Y-%m-%d %H:%M:%S")
            else:
                d[col[0]] = obj[i]
        container.append(d)
    if outputMany==False:
        if len(container)==1:
            container=container[0]
    return container

def showDIV(content):
    if content is not None:
        content = content.replace("\n", "<div>", 1).replace("\n", "</div><div>")
        if "\n" in content: # check if there are any newlines left
            content += "</div>" # add the closing tag only if there are newlines
        return content
    else:
        return content

def imageDataHandling(list):
    for ele in list:
        if ele["photoDirectory"]:
            ele["photoDirectory"]=f"/cmphotos/{ele['photoDirectory']}"
        else:
            ele["photoDirectory"]=configFile.visualConfig['imagePlaceholder']
