from flask import Flask, render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, g
import os
import json
import concurrent.futures
from classes.photo import photoHandler, photoClass
from classes.vocabulary import vocabulary
from classes.quiz import quiz
from classes.grammar import grammar
import configparser
import sqlite3


from werkzeug.local import LocalProxy


cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

app = Flask(__name__)
app.config['SECRET_KEY']=cfg.get("flaskAppConfig","secretKey")
app.config['SESSION_TYPE'] = 'filesystem'

with app.app_context():
    photoHandler()._initializeModel()

app.config["supportedLanguage"]=["zh","en"]
with open(f'localization\en.json', 'r',encoding="utf-8") as f:
    app.config["localization"]=json.load(f)

@app.before_request
def make_session_permanent():
    session.permanent = False

    #TODO: delete this shit
    with open(f'localization\en.json', 'r',encoding="utf-8") as f:
        app.config["localization"]=json.load(f)



@app.route("/",methods=["POST","GET"])
def home():
    g.photoHandler = photoHandler()
    if "theme" not in session:
        session["theme"]="dark"
    session["username"]="beta Tester"
    if "language" not in session:
        session["language"]="en"

    if "localization" not in app.config:
        try:
            with open(f'localization\{session["language"]}.json', 'r') as f:
                app.config["localization"]=json.load(f)
        except:
            with open(f'localization\en.json', 'r') as f:
                app.config["localization"]=json.load(f)

    return render_template("mainMenu.html")

@app.route("/getLocalization",methods=["GET"])
def getLocalization():
    return jsonify({"language":session["language"],"localization":app.config["localization"]})


@app.route('/learning/<photoID>')
def vocabularyAndGrammarLearning(photoID):
    session["learningID"]=photoID
    photo=photoClass(photoID)
    session["learning_photoDescription"]=photo.photoDescription_byModel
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
    session["language"]=selectedLanguage
    print(session["language"])
    with open(f'localization\en.json', 'r',encoding="utf-8") as f:
        app.config["localization"]=json.load(f)

    return Response(status=204)

@app.route("/learning/translate",methods=["POST"])
def translate():
    newWord=request.form["newWord"]
    newWord=newWord.lower()
    tlID=request.form["tlID"]
    print(tlID,newWord)
    g.vocabulary=vocabulary()
    if tlID=="empty":
        translatedVocabulary=g.vocabulary._translateNew(newWord)
        tlID=translatedVocabulary["translationID"]
    else:
        translatedVocabulary=g.vocabulary._modifyTranslation(tlID,newWord)
        # if newWord is None:
        #     pass
    print(translatedVocabulary)
    return jsonify({"wordTranslation":translatedVocabulary["test_tl"],"translationID":translatedVocabulary["translationID"]})

@app.route("/learning/loadVocabularies",methods=["GET"])
def loadVocabularies():
    g.vocabulary=vocabulary()
    vocabularies=g.vocabulary._load()
    return jsonify(vocabularies)

@app.route("/learning/loadGrammar",methods=["GET"])
def loadGrammar():
    g.grammar=grammar()
    g.grammar._new_load()
    return jsonify({"explanation":g.grammar.explanation})



@app.route("/quiz",methods=["POST","GET"])
def quizz():
    return render_template("quiz.html")

@app.route("/quiz/loadQuiz",methods=["POST","GET"])
def loadQuiz():
    vocabularyQuiz=quiz()
    quizItems=vocabularyQuiz()
    return jsonify(quizItems)

@app.route("/quiz/submitAnswer",methods=["POST"])
def sumbitAnswer():
    answers=request.form["answers"]
    answers=json.loads(answers)
    answers={int(key):value for key,value in answers.items()}
    vocabularyQuiz=quiz()
    response=vocabularyQuiz.checkAnswer(answers=answers)
    return jsonify(response)
    