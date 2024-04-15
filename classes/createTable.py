import configparser

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")
import sqlite3

db = sqlite3.connect(cfg.get("databaseConfiguration","dbDirectory"))
cur=db.cursor()
query="alter table photo rename column photoDescrition_byModel to photoDescription_byModel"
cur.execute(query)
cur.close()