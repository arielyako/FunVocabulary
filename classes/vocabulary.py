
import configparser
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response
from classes.commonFunction import query

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

class vocabulary:
    def __init__(self):
        if session["learningID"]:
            self.learningID=session["learningID"]

    def _load(self):
        return query(("select * from vocabulary where photoID=?",(self.learningID,)))

    def _translateNew(self,word):
        #translation feature
        translatedWord="[TL]"+word
        return query(("insert into vocabulary (photoID,en_word,test_tl) values(?,?,?) returning *",(self.learningID,word,translatedWord,)))