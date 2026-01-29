import os  # Pour les variables d'environnement
from dotenv import load_dotenv  # Pour charger le .env
from firecrawl import FirecrawlApp  # SDK officiel Firecrawl

# -------------------------------------------------
# Configuration initiale
# -------------------------------------------------
load_dotenv()

from utils.cache import cache_decorator

# Instanciation de l'application Firecrawl avec la clé API
app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

@cache_decorator(expiry=86400 * 30) # Cache de 30 jours pour le contenu scrapé (peu de chances de changer vite)
def scrape_url_with_firecrawl(url: str):
    """
    Utilise Firecrawl pour convertir une URL en contenu Markdown propre.
    Cette fonction est optimisée pour être compatible avec plusieurs versions du SDK.
    """
    try:
        print(f"🌐 [Firecrawl] Scraping en cours : {url}...")
        
        # 1. Tentative d'accès dynamique selon la structure du SDK installé
        scrape_result = None
        
        # Test des différentes méthodes possibles selon les versions (v1, v2, etc.)
        if hasattr(app, 'scrape_url'):
            scrape_result = app.scrape_url(url)
        elif hasattr(app, 'v1') and hasattr(app.v1, 'scrape_url'):
            scrape_result = app.v1.scrape_url(url)
        elif hasattr(app, 'scrape'):
            scrape_result = app.scrape(url)
        elif hasattr(app, 'crawl'): 
            # On ignore le crawl complet pour une seule URL ici
            pass
            
        # 2. Extraction du contenu textuel selon le format de retour
        if not scrape_result:
            return ""
            
        # Si le résultat est un dictionnaire
        if isinstance(scrape_result, dict):
            return scrape_result.get("markdown") or scrape_result.get("content", "")
        
        # Si le résultat est un objet avec l'attribut .markdown (standard v2)
        if hasattr(scrape_result, 'markdown'):
            return scrape_result.markdown or ""
        
        # En dernier recours : conversion brute en chaîne de caractères
        return str(scrape_result)

    except Exception as e:
        print(f"❌ [Firecrawl] Échec du scraping pour {url} : {e}")
        # Aide au débogage : liste les méthodes disponibles sur l'objet app
        print(f"🔍 [DEBUG] Méthodes App dispos : {[m for m in dir(app) if not m.startswith('_')]}")
        return ""

def fetch_firecrawl_resources(query: str, limit: int = 5):
    """
    Fonction de compatibilité (Legacy).
    Récupère des liens via Tavily puis les scrape un par un.
    """
    from brain.searcher_tavily import search_tavily
    results = search_tavily(query, limit)
    
    resources = []
    for res in results:
        content = scrape_url_with_firecrawl(res['url'])
        if content:
            resources.append({
                "title": res['title'],
                "url": res['url'],
                "source": "firecrawl",
                "content": content,
                "content_length": len(content)
            })
    return resources
