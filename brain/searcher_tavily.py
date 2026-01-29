import os  # Pour accéder aux variables d'environnement
from tavily import TavilyClient  # SDK officiel de Tavily
from dotenv import load_dotenv  # Pour charger le fichier .env

# Chargement des variables d'environnement (clé API)
load_dotenv()

from utils.cache import cache_decorator

# Initialisation du client Tavily avec la clé API stockée dans .env
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@cache_decorator(expiry=86400 * 3) # Cache de 3 jours pour les recherches
def search_tavily(query: str, limit: int = 5):
    """
    Exécute une recherche via l'API Tavily pour obtenir des URLs de haute qualité.
    Tavily est optimisé pour les agents LLM et le RAG (Retrieval-Augmented Generation).
    """
    print(f"🔍 [Tavily] Recherche en cours : '{query}'")
    try:
        # Configuration de la recherche :
        # - search_depth="advanced" : Permet des résultats plus profonds et académiques/éducatifs.
        response = tavily.search(
            query=query, 
            search_depth="advanced", 
            max_results=limit
        )
        
        results = []
        # Extraction des informations pertinentes de chaque résultat
        for result in response.get('results', []):
            results.append({
                "title": result.get("title", "Sans titre"), # Titre de la page
                "url": result.get("url"),                    # URL directe
                "snippet": result.get("content", ""),        # Extrait du texte trouvé par Tavily
                "score": result.get("score", 0)               # Score de pertinence (0.0 à 1.0)
            })
            
        print(f"📦 [Tavily] {len(results)} URLs de haute qualité trouvées")
        return results
    except Exception as e:
        # En cas d'erreur API, on affiche l'erreur et on renvoie une liste vide
        print(f"❌ [Tavily] Échec de la recherche : {e}")
        return []
