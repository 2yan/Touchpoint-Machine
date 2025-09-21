# -*- coding: utf-8 -*-
"""
Created on Wed Dec 13 12:04:42 2023

@author: sfriesen
"""
import requests

def get_key(api):
    url = 'https://mv3kyrzct4.execute-api.us-west-2.amazonaws.com/auth/'
    
    creds_file = open("creds.txt", "r")
    password = creds_file.read()
    
    headers = {'Authorization': password}
    params={'key': api}
    
    data = requests.get(url, headers = headers, params = params)
    return data

def overwrite_password(data):
    new_password = data.headers['new_token']
    f = open("creds.txt", "w")
    f.write(new_password)