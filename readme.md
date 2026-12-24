# Fun Vocabulary
This repository is made for Technology Assisted Language Learning course's final project. The system in this repository is designed as the instrument of that research.

<p align="center">
  <img src="docs/Screenshot.jpg" alt="Main Interface of Fun Vocabulary" width="600">
  <br>
  <em>Figure 1: Main Interface of Fun Vocabulary.</em>
</p>

## Installation and Deployment
### environment
1. install python at least ver 3.9
1. open windows terminal or command prompt
1. go to the local repo directory ```cd  \directory\```
1. install venv module ```pipx install virtualenv```
1. create virtual environment in that directory ```py -m venv .venv```
1. install requirements.txt ```pip install -r requirements. txt```

### configuration file
1. make a folder for file and database storage somewhere in your computer
1. open the configuration file and change the following:
    1. dbDirectory: make a new file named ```envirolingual.db``` in the storage folder, copy the directory and put it in the config file
    1. rootFolder: path to the storage folder
    1. photoStorage: make another folder inside the storage folder named ```photos``` and write photos here
1. input your nvidia API. You can generate your API key [here](https://build.nvidia.com/explore)
1. change/add/remove supported languages if necessary

### models
#### list of used models
1. [BLIP Image Captioning Large](https://huggingface.co/Salesforce/blip-image-captioning-large)
1. Mixtral 7B instruct 1.0
#### how to put the models
1. make a new folder in the local repo directory named ```model```
1. make sub folders for each models
1. put the downloaded model inside those folders

### running the application
enter the following commands in the windows terminal or command prompt
```
cd \directory\
.venv/Scripts/activate
Flask run --host:"your_IP_address"
```

### adding supported language
1. make sure the language is supported by google translate
2. In the config file, add the supported language. You need to fill:
    1. language code (displayed in the system)
    2. language full name
    3. language code for the package (see google translate's documentation)
3. provide UI translation in the `en.json` file

## Contributing
Pull request are welcome. Please discuss in Issue if you have some suggestion.

## License
this project is licensed under Creative Common (CC-BY)
