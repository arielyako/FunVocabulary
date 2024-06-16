from openai import OpenAI
import configparser
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response
from classes.commonFunction import query
import json
from deep_translator import GoogleTranslator

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")


class vocabulary:
    def __init__(self):
        if session["learningID"]:
            self.learningID=session["learningID"]

        languageConfig=cfg.get("supportedLanguage",session["language"])
        languageConfig=json.loads(languageConfig)
        self.dbTable=languageConfig["dbTable_vocabulary"]
        self.fullName=languageConfig["fullName"]

    def _load(self):
        return query((f"select * from {self.dbTable} where photoID=?",(self.learningID,)))
    
    def _translate_memory(self,word):
        
        languageMapper={"en":"en","zh":"zh-TW"}
        translated = GoogleTranslator(source='en', target=languageMapper[session["language"]]).translate(word)
        return translated

    def _translate_transformer(self,word):
        
        if session["language"]=="en":
            translatedWord="[TL]"+word
        else:
            #TODO:
            #make a function to translate given word and return translated word
            #temporary variable for testing
            translationKey=self.fullName+" translation"
            jsonFormat={"english word":word, translationKey:""}
            jsonFormat=json.dumps(jsonFormat)
            prompt=f"""
                sentence context: {session["learning_photoDescription"]}

                give translation of certain word based on that context by completing this json:

                {jsonFormat}
            """

            print(prompt)

            client = OpenAI(
            base_url = "https://integrate.api.nvidia.com/v1",
            api_key = cfg.get("APIs","nvidiaAPI")
            )

            completion = client.chat.completions.create(
            model="microsoft/phi-3-mini-128k-instruct",
            messages=[{"role":"user","content":prompt}],
            temperature=0.1,
            top_p=1,
            max_tokens=512,
            stream=True
            )

            output=""
            for chunk in completion:
                if chunk.choices[0].delta.content is not None:
                    output+=chunk.choices[0].delta.content
            print(output)
            start = output.find('{')
            end = output.rfind('}') + 1

            # Extract the JSON string
            json_string = output[start:end]
            translation=json.loads(json_string)
            translatedWord=translation[translationKey]

        return translatedWord

    def _translateNew(self,word):
        #translation feature
        translationFunction=self._translate_memory
        translatedWord=translationFunction(word)
        return query((f"insert into {self.dbTable} (photoID,en_word,tl) values(?,?,?) returning *",(self.learningID,word,translatedWord,)))
    
    def _modifyTranslation(self,tlID,word):
        translationFunction=self._translate_memory
        translatedWord=translationFunction(word)
        return query((f"update {self.dbTable} set en_word=?,tl=? where photoID=? and translationID=? returning *",(word,translatedWord,self.learningID,tlID)))