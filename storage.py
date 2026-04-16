import json
import os

def load_data(file_path):
    if not os.path.exists(file_path):
        return {}
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def check_cache(query):

    return None

def save_to_cache(query, result):
    pass