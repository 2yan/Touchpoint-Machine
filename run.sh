#!/bin/bash

cd /path/to/touchpoints

source activate.sh

git pull

pip install -r requirements.txt 

python main.py
