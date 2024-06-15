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
            "zh":f"""sentence: {session["learning_photoDescription"]}
                    please explain about the tense and part-of-speech of that sentences. Make sure the explanation is very simple and understandable by elementary schooler.
                    Explain it in traditional chinese
                """
        }


        client = OpenAI(
        base_url = "https://integrate.api.nvidia.com/v1",
        api_key = cfg.get("APIs","nvidiaAPI")
        )

        completion = client.chat.completions.create(
        model="microsoft/phi-3-mini-128k-instruct",
        messages=[{"role":"user","content":prompt[session["language"]]}],
        temperature=0.5,
        top_p=1,
        max_tokens=1024,
        stream=True
        )

        output=""
        for chunk in completion:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content


        return output