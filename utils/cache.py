import os
import json
import hashlib
import time
from typing import Any, Optional

CACHE_DIR = ".cache"
DEFAULT_EXPIRY = 86400 * 7 # 1 semaine par défaut

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

def get_cache_key(query: str, params: Any = None) -> str:
    """Génère une clé unique pour le cache."""
    data = f"{query}_{json.dumps(params, sort_keys=True)}"
    return hashlib.md5(data.encode()).hexdigest()

def get_cached_result(key: str) -> Optional[Any]:
    """Récupère un résultat du cache s'il est valide."""
    file_path = os.path.join(CACHE_DIR, f"{key}.json")
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if time.time() < data.get("expiry", 0):
                    return data.get("value")
        except:
            pass
    return None

def set_cache_result(key: str, value: Any, expiry: int = DEFAULT_EXPIRY):
    """Enregistre un résultat dans le cache."""
    file_path = os.path.join(CACHE_DIR, f"{key}.json")
    data = {
        "value": value,
        "expiry": time.time() + expiry,
        "timestamp": time.time()
    }
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"⚠️ [Cache] Erreur d'écriture : {e}")

def cache_decorator(expiry: int = DEFAULT_EXPIRY):
    """Décorateur pour cacher les fonctions facilement."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            key = get_cache_key(func.__name__, {"args": args, "kwargs": kwargs})
            cached = get_cached_result(key)
            if cached is not None:
                print(f"📦 [Cache] Hit pour {func.__name__}")
                return cached
            
            result = func(*args, **kwargs)
            set_cache_result(key, result, expiry)
            return result
        return wrapper
    return decorator
