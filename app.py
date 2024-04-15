from flask import Flask, render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, g
import os
import json
import concurrent.futures
from classes.photo import photoHandler
import configparser
import sqlite3


from werkzeug.local import LocalProxy


cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

app = Flask(__name__)
app.config['SECRET_KEY']=cfg.get("flaskAppConfig","secretKey")
app.config['SESSION_TYPE'] = 'filesystem'

@app.before_request
def make_session_permanent():
    session.permanent = False

@app.route("/",methods=["POST","GET"])
def home():
    g.photoHandler = photoHandler()
    session["theme"]="dark"
    session["username"]="beta Tester"
    return render_template("mainMenu.html")

@app.route('/learning/<photoID>')
def vocabularyAndGrammarLearning(photoID):
    session["learningID"]=photoID
    return "hello "+photoID

@app.route('/contentResource/<filename>')
def retreiveImage(filename):
    return send_from_directory(os.path.join(cfg.get('fileStorageConfig','rootFolder'),cfg.get('fileStorageConfig','photoStorage')), filename)

@app.route("/toggleTheme",methods=["POST"])
def toggleTheme():
    currentTheme=request.form["currentTheme"]
    if currentTheme=="light":
        session["theme"]="dark"
    else:
        session["theme"]="light"
    return session["theme"]

@app.route("/action/loadPhoto",methods=["GET"])
def loadPhoto():
    g.photoHandler = photoHandler()
    photos=g.photoHandler._load()
    return jsonify({"photos":photos})

@app.route("/action/uploadPhoto",methods=["POST","GET"])
def uploadPhoto():
    g.photoHandler = photoHandler()
    if request.method=="POST":
        if 'photoFile' not in request.files:
            return redirect(request.url)
        photoFile= request.files['photoFile']

        return g.photoHandler._uploadPhoto(photoFile)
    
@app.route("/testing",methods=["POST","GET"])
def testing():
    pass
    