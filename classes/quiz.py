import configparser
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response
from classes.commonFunction import query
import json

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

class quiz:
    def __init__(self):
        self.quizItems=None
        languageConfig=cfg.get("supportedLanguage",session["language"])
        languageConfig=json.loads(languageConfig)
        self.dbTable=languageConfig["dbTable_vocabulary"]

    def __call__(self):
        self.quizItems=query(f"SELECT * FROM {self.dbTable} ORDER BY RANDOM() LIMIT 5")
        session["quizItemIDs"]=[quizItem["translationID"] for quizItem in self.quizItems]
        session["quizItems"]=self.quizItems
        return [{"translationID":quizItem["translationID"],"nativeWord":quizItem["tl"]} for quizItem in self.quizItems]

    def checkAnswer(self,answers):
        self.quizItems=session["quizItems"]

        print(answers)
        print(self.quizItems)
        response={}
        for quizItem in self.quizItems:
            if quizItem["en_word"].lower()==answers[quizItem["translationID"]].lower():
                correct=True
            else:
                correct=False
            response[quizItem["translationID"]]={"correct":correct,"correctAnswer":quizItem["en_word"]}
        return response