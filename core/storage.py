import json
import os

CACHE_FILE = 'data/cache.json'


def load_data(file_path):
    if not os.path.exists(file_path):
        return {}
    with open(file_path, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def check_cache(query):
    q = query.lower().strip()
    cache = load_data(CACHE_FILE)
    return cache.get(q)


def save_to_cache(query, result):
    q = query.lower().strip()
    cache = load_data(CACHE_FILE)
    cache[q] = result

    # Автоматически создаем папку data, если её ещё нет
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)

    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=4)