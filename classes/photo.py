from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response
# from MySQLdb._exceptions import OperationalError
from classes.commonFunction import fetchToDict, imageDataHandling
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
    def __init__(self,mysql=None):
        self.mysql=mysql
        self.photos={}
        if torch.cuda.is_available():
            self.device="cuda"
        else:
            self.device="cpu"
        self.model=None
        self.processor=None
        self.photos={}
    
    def _initializeModel(self):
        if self.model is None and self.processor is None:
            current_dir = os.path.dirname(os.path.realpath(__file__))

            # Specify the path to the model
            processorPath = os.path.join(current_dir, '..', 'model', 'blip-image-captioning-large','BlipProcessor')
            modelPath = os.path.join(current_dir, '..', 'model', 'blip-image-captioning-large','BlipForConditionalGeneration')

            with tqdm(total=2, desc="Loading model", ncols=70) as pbar:
                self.processor=BlipProcessor.from_pretrained(processorPath)
                pbar.update(1)
                self.model=BlipForConditionalGeneration.from_pretrained(modelPath).to(self.device)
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

            photoList=[
                {"photoID":1,"photoDescription_byModel":"test","photoDirectory":"https://a.storyblok.com/f/178900/768x432/2d52e564d8/3297b52649c8c633f4ce147fd9b6e0c51674384446_main.jpg/m/filters:quality(95)format(webp)"},
                {"photoID":2,"photoDescription_byModel":"test 2","photoDirectory":"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQMJTh0uUElVnzF-r7nhZ9UnRdHBs4ZgAdkVcSVU2HYUw&s"},
                ]

            #create photo objects from this
            
            for photo in photoList:
                self.photos[photo['photoID']]=photoClass(photo['photoID'],photo['photoDescription_byModel'],photo['photoDirectory'])
            
        except NameError as e:
            print("error: "+str(e))      
        

    def _generateDescription(self,photoFile):
        if self.processor is None or self.model is None:
            print("initializing")
            self._initializeModel()

        inputs = self.processor(photoFile, return_tensors="pt").to(self.device)

        #generate output with model
        out = self.model.generate(**inputs)
        imageDescription=self.processor.decode(out[0], skip_special_tokens=True)

        return imageDescription
    
    def _uploadPhoto(self,photoFile):

        #uplod to file storage
        timestamp=datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        filename=f"e-{timestamp}.{photoFile.filename.split('.')[1]}"
        photoFile.save(os.path.join(rootFolder,photoStorageFolder,filename))
        
        #generte image description
        photoFileOpened=Image.open(photoFile)
        imageDescription=self._generateDescription(photoFileOpened)

        #save to database
        # cur=self.mysql.connection.cursor()
        # cur.execute(f"insert into cmphoto (albumID,photoDescription_byModel,photoDirectory,cover) values (%s,%s,%s,%s)",(self.albumID,imageDescription,filename,cover))
        # self.mysql.connection.commit()
        # cur.close()

        #get the new ID
        # cur=self.mysql.connection.cursor()
        # cur.execute(f"select photoID from cmphoto where albumID=%s order by photoID desc limit 1",(self.albumID,))
        # self.mysql.connection.commit()
        # newID=cur.fetchall()
        # newID=fetchToDict(cur,newID,outputMany=False)
        # cur.close()
        # newID=newID['photoID']

        #make new photo object
        newID=list(self.photos.keys())[-1]+1
        self.photos[newID]=photoClass(photoID=newID,photoDescription_byModel=imageDescription,photoDirectory="/contentResource/"+filename)

        # status=True
        # return jsonify({'uploadStatus':status})
        return jsonify(self.photos[newID].__dict__)

    def _deletePhoto(self,photoID):
        #delete in mysql first
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"delete from cmphoto where photoID=%s",(photoID,))
            self.mysql.connection.commit()
            cur.close()

            #delete the photo from fileStorage
            os.remove(os.path.join(rootFolder,photoStorageFolder,self.photos[photoID].photoDirectory))
            
            #update the photo objects
            self.photos.pop(photoID,None)
            self._updateStatus()

            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))

    def _unloadModel(self):
        self.processor=None
        self.model=None
    

class photoClass:
    def __init__(self,photoID,photoDescription_byModel,photoDirectory):
        self.photoID=photoID
        self.photoDescription_byModel=photoDescription_byModel
        self.photoDirectory=photoDirectory
    
        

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