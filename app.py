from flask import Flask, render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response
import os
import json
import concurrent.futures
from classes.photo import photoHandler
import configparser

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

app = Flask(__name__)
app.config['SECRET_KEY']=cfg.get("flaskAppConfig","secretKey")
pHandler=photoHandler()

@app.route("/",methods=["POST","GET"])
def home():
    session["theme"]="dark"
    session["photos"]={}
    

    pHandler._load()
    session["photos"]["test"]="testttt"
    session["username"]="beta Tester"
    print(session["photos"])
    print(pHandler.photos[1].photoID)
    return render_template("mainMenu.html",photos=pHandler.photos)

@app.route('/photo/<photoID>')
def vocabularyAndGrammarLearning(photoID):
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



@app.route("/action/uploadPhoto",methods=["POST","GET"])
def uploadPhoto():
    # pHandler=photoHandler()
    if request.method=="POST":
        if 'photoFile' not in request.files:
            return redirect(request.url)
        photoFile= request.files['photoFile']

        return pHandler._uploadPhoto(photoFile)