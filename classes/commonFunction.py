import datetime
import configparser

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

import sqlite3

def query(query):
    db = sqlite3.connect(cfg.get("databaseConfiguration","dbDirectory"))
    cur=db.cursor()
    if isinstance(query,tuple):
        queryText=query[0]
        queryValues=query[1]
        response=cur.execute(queryText,queryValues)
    else:
        response=cur.execute(query)

    response=response.fetchall()
    container=[]
    for row in response:
        d={}
        for idx,columnName in enumerate(cur.description):
            if isinstance(row[idx],datetime.datetime):
                d[columnName[0]] = row[idx].strftime("%Y-%m-%d %H:%M:%S")
            else:
                d[columnName[0]]=row[idx]
        container.append(d)
    
    db.commit()
    db.close()

    if len(container)==1:
        container=container[0]
    return container
    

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
