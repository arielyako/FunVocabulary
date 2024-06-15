from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response,current_app
# from MySQLdb._exceptions import OperationalError
from classes.commonFunction import query
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import os
from werkzeug.utils import secure_filename
import datetime
from PIL import Image
from tqdm import tqdm
import configparser

import configparser

cfg = configparser.ConfigParser()
cfg.read("configFile.cfg")

rootFolder=cfg.get('fileStorageConfig','rootFolder')
photoStorageFolder=cfg.get('fileStorageConfig','photoStorage')
modelFolder=cfg.get('fileStorageConfig','modelFolder')

class photoHandler:
    def __init__(self):
        self.photos={}
        if torch.cuda.is_available():
            self.device="cuda"
        else:
            self.device="cpu"
        self.model=None
        self.processor=None
        self.photos={}
    
    def _initializeModel(self):
        # if self.model is None and self.processor is None:
        if "img_processor" not in current_app.config or "img_model" not in current_app.config:
            current_dir = os.path.dirname(os.path.realpath(__file__))

            # Specify the path to the model
            processorPath = os.path.join(current_dir, '..', 'model', 'blip-image-captioning-large','BlipProcessor')
            modelPath = os.path.join(current_dir, '..', 'model', 'blip-image-captioning-large','BlipForConditionalGeneration')

            with tqdm(total=2, desc="Loading model", ncols=70) as pbar:
                #self.processor=BlipProcessor.from_pretrained(processorPath)
                current_app.config["img_processor"]=BlipProcessor.from_pretrained(processorPath)
                pbar.update(1)
                #self.model=BlipForConditionalGeneration.from_pretrained(modelPath).to(self.device)
                current_app.config["img_model"]=BlipForConditionalGeneration.from_pretrained(modelPath).to(self.device)
                pbar.update(1)


    def _load(self):
        # self.albumID=albumID
        try:
            #fetch photos from database
            # cur=self.mysql.connection.cursor()
            # cur.execute(f"select * from cmphoto where albumID=%s",(self.albumID,))
            # self.mysql.connection.commit()
            # photoList=cur.fetchall()
            # photoList=fetchToDict(cur,photoList,outputMany=True)
            # cur.close()
            photoList=query("select * from photo")
            if isinstance(photoList,dict):
                photoList=[photoList]
            return photoList

            # photoList=[
            #     {"photoID":1,"photoDescription_byModel":"test","photoDirectory":"https://a.storyblok.com/f/178900/768x432/2d52e564d8/3297b52649c8c633f4ce147fd9b6e0c51674384446_main.jpg/m/filters:quality(95)format(webp)"},
            #     {"photoID":2,"photoDescription_byModel":"test 2","photoDirectory":"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQMJTh0uUElVnzF-r7nhZ9UnRdHBs4ZgAdkVcSVU2HYUw&s"},
            #     ]

            #create photo objects from this
            
        except NameError as e:
            print("error: "+str(e))      
        

    def _generateDescription(self,photoFile):
        
        self._initializeModel()

        inputs = current_app.config["img_processor"](photoFile, return_tensors="pt").to(self.device)
        #inputs = self.processor(photoFile, return_tensors="pt").to(self.device)

        #generate output with model
        out = current_app.config["img_model"].generate(**inputs)
        #out = self.model.generate(**inputs)
        imageDescription=current_app.config["img_processor"].decode(out[0], skip_special_tokens=True)
        #imageDescription=self.processor(out[0], skip_special_tokens=True)

        return imageDescription
    
    def _uploadPhoto(self,photoFile):

        #uplod to file storage
        timestamp=datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        filename=f"e-{timestamp}.{photoFile.filename.split('.')[1]}"
        photoFile.save(os.path.join(rootFolder,photoStorageFolder,filename))
        
        #generte image description
        photoFileOpened=Image.open(photoFile)
        imageDescription=self._generateDescription(photoFileOpened)

        newphotoInstance=query(("insert into photo (photoDescription_byModel,photoDirectory) values(?,?) returning *",(imageDescription,"/contentResource/"+filename,)))

        return jsonify(newphotoInstance)

    

class photoClass:
    def __init__(self,photoID,photoDescription_byModel=None,photoDirectory=None):
        self.photoID=photoID
        if photoDescription_byModel and photoDirectory:
            self.photoDescription_byModel=photoDescription_byModel
            self.photoDirectory=photoDirectory
        else:
            photoInstance=query(("select * from photo where photoID=?",(photoID,)))
            self.photoDescription_byModel=photoInstance["photoDescription_byModel"]
            self.photoDirectory=photoInstance["photoDirectory"]
    
        

    # def _saveEditDescription(self,newPhotoDescription_byStudent):
    #     self.photoDescription_byStudent=newPhotoDescription_byStudent
    #     try:
    #         cur=self.mysql.connection.cursor()
    #         cur.execute(f"update cmphoto set photoDescription_byStudent=%s where photoID=%s",(self.photoDescription_byStudent,self.photoID,))
    #         self.mysql.connection.commit()
    #         # newID=cur.fetchall()
    #         # newID=fetchToDict(cur,newID,outputMany=False)
    #         cur.close()
    #         return Response(status=204)
    #     except OperationalError as e:
    #         print("error: "+str(e))
    #         return jsonify({'errorMessage':str(e)})

        #behavior: upload 1, process the caption generation 1 time