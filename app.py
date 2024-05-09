from flask import Flask, render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, g
import os
import json
import concurrent.futures
from classes.photo import photoHandler, photoClass
from classes.vocabulary import vocabulary
import configparser
import sqlite3


from werkzeug.local import LocalProxy


cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

app = Flask(__name__)
app.config['SECRET_KEY']=cfg.get("flaskAppConfig","secretKey")
app.config['SESSION_TYPE'] = 'filesystem'

photoHandler()._initializeModel()

@app.before_request
def make_session_permanent():
    session.permanent = False

@app.route("/",methods=["POST","GET"])
def home():
    g.photoHandler = photoHandler()
    if "theme" not in session:
        session["theme"]="dark"
    session["username"]="beta Tester"
    if "language" not in session:
        session["language"]={"zh":"selected","jp":"","id":""}
    return render_template("mainMenu.html")

@app.route('/learning/<photoID>')
def vocabularyAndGrammarLearning(photoID):
    session["learningID"]=photoID
    photo=photoClass(photoID)
    return render_template("learning.html",photo=photo)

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

@app.route("/languageToggle",methods=["POST"])
def languageToggle():
    selectedLanguage=request.form["selectedLanguage"]
    session["language"]={k: ("selected" if k == selectedLanguage else "") for k, v in session["language"].items()}
    return Response(status=204)

@app.route("/learning/translate",methods=["POST"])
def translate():
    newWord=request.form["newWord"]
    tlID=request.form["tlID"]
    g.vocabulary=vocabulary()
    if tlID=="empty":
        translatedVocabulary=g.vocabulary._translateNew(newWord)
        tlID=translatedVocabulary["translationID"]
    else:
        translatedVocabulary=g.vocabulary._modifyTranslation(tlID,newWord)
        if newWord is None:
            pass
    return jsonify({"wordTranslation":translatedVocabulary["test_tl"],"translationID":translatedVocabulary["translationID"]})

@app.route("/learning/loadVocabularies",methods=["GET"])
def loadVocabularies():
    g.vocabulary=vocabulary()
    vocabularies=g.vocabulary._load()
    return jsonify(vocabularies)
    