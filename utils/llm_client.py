import os
import time
import requests
from openai import OpenAI
from dotenv import load_dotenv
from utils.json_tools import extract_json_object

# Chargement automatique des clés API
load_dotenv()

# Client pour le cloud (OpenRouter)
cloud_client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# Client pour le local (Ollama - Compatible OpenAI API)
local_client = OpenAI(
    api_key="ollama", # Non requis en local
    base_url="http://localhost:11434/v1"
)

# Configuration des modèles
LOCAL_MODEL = "qwen2.5:7b-instruct" # Modèle léger et performant recommandé
DEFAULT_CLOUD_MODELS = [
    "google/gemini-2.0-flash-exp:free",
    "deepseek/deepseek-r1:free",
    "meta-llama/llama-3.3-70b-instruct:free",
    "mistralai/mistral-7b-instruct:free"
]

from utils.cache import cache_decorator

def is_ollama_running() -> bool:
    """Vérifie si le serveur Ollama est actif localement."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=1)
        return response.status_code == 200
    except:
        return False

@cache_decorator(expiry=86400) # Cache de 24h pour les réponses LLM
def call_llm_with_fallback(system_prompt: str, user_prompt: str, temperature: float = 0.3) -> dict:
    """
    Orchestre les appels LLM avec une priorité :
    1. Local (Ollama) si disponible : Gratuit, Privé, Illimité.
    2. Cloud (OpenRouter) avec replis : Robuste mais soumis aux quotas.
    """
    
    # ÉTAPE 0 : TENTATIVE LOCALE (Priorité 1)
    if is_ollama_running():
        try:
            print(f"🏠 [LLM] Utilisation de l'IA Locale (Ollama : {LOCAL_MODEL})...")
            response = local_client.chat.completions.create(
                model=LOCAL_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            raw_content = response.choices[0].message.content
            if raw_content and raw_content.strip():
                print(f"✅ [LLM] Succès via Ollama local.")
                return extract_json_object(raw_content)
        except Exception as e:
            print(f"⚠️ [LLM] Échec Ollama, bascule vers le Cloud... (Erreur: {e})")

    # ÉTAPE 1 : TENTATIVES CLOUD (Repli)
    last_error = None
    for model_name in DEFAULT_CLOUD_MODELS:
        for attempt in range(2):
            try:
                print(f"☁️ [LLM] Tentative {attempt+1} Cloud avec : {model_name}...")
                response = cloud_client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    max_tokens=4000
                )
                raw_content = response.choices[0].message.content
                if raw_content and raw_content.strip():
                    print(f"✅ [LLM] Succès via Cloud ({model_name})")
                    return extract_json_object(raw_content)
            except Exception as e:
                last_error = e
                print(f"❌ [LLM] Échec cloud {model_name} : {e}")
                time.sleep(1)

    raise ValueError(f"Tous les modèles (Locaux et Cloud) ont échoué. Dernière erreur : {last_error}")
