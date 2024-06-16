from openai import OpenAI
import configparser
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response
from classes.commonFunction import query
import json

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")


class grammar:
    def __init__(self):
        if session["learningID"]:
            self.learningID=session["learningID"]

        languageConfig=cfg.get("supportedLanguage",session["language"])
        languageConfig=json.loads(languageConfig)
        self.dbTable=languageConfig["dbTable_grammar"]
        self.fullName=languageConfig["fullName"]

    def _new_load(self):
        grammarExplanation=query((f"select * from {self.dbTable} where photoID=?",(self.learningID,)))
        if len(grammarExplanation)==0:
            explanation=self._generateExplanation()
            grammarExplanation=query((f"insert into {self.dbTable} (photoID,explanation) values(?,?) returning *",(self.learningID,explanation,)))
        
        self.explanation=grammarExplanation["explanation"]

    
    def _generateExplanation(self):
        prompt={
            "en":f"""sentence: {session["learning_photoDescription"]}
                    please explain about the tense and part-of-speech of that sentences. Make sure the explanation is very simple and understandable by elementary schooler.
                """,
            "zh":f"""you are a english teacher for children who speaks traditional chinese. Teach them about part-of-speech of this sentence: " {session["learning_photoDescription"]} "

                    You should explain it using Traditional Chinese
                """
        }


        client = OpenAI(
        base_url = "https://integrate.api.nvidia.com/v1",
        api_key = cfg.get("APIs","nvidiaAPI")
        )

        completion = client.chat.completions.create(
        model="mistralai/mixtral-8x7b-instruct-v0.1",
        messages=[{"role":"user","content":prompt[session["language"]]}],
        temperature=0,
        top_p=1,
        max_tokens=1024,
        stream=True
        )

        output=""
        for chunk in completion:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content


        return output