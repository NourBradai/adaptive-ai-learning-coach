# brain/collector.py

from brain.searcher_tavily import search_tavily
from brain.data_source_firecrawl import scrape_url_with_firecrawl
from utils.normalizer import normalize_resource

# Liste noire des domaines souvent payants ou "freemium" trompeurs
BLOCKED_DOMAINS = [
    "coursera.org", "udemy.com", "edx.org", "linkedin.com/learning", 
    "pluralsight.com", "skillshare.com", "udacity.com", "futurelearn.com"
]

# Mots-clés indiquant un contenu payant ou un essai limité
PAID_KEYWORDS = [
    "price", "buy now", "subscription", "enroll for $", "free trial", 
    "7-day trial", "credit card required", "essai gratuit", "abonnement",
    "pricing plan", "start your trial"
]

def is_paid_content(text: str) -> bool:
    """Détecte si le texte contient des indices de contenu payant."""
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in PAID_KEYWORDS)

def collect_resources(intent):
    """
    Orchestrateur Expert : Recherche, Scrape et Filtre les ressources.
    """
    all_resources = []
    seen_urls = set()

    for query in intent.search_queries:
        if intent.free_only:
            query_lower = query.lower()
            if not any(term in query_lower for term in ["free", "gratuit", "open source"]):
                query = f"{query} free tutorial"
        
        search_results = search_tavily(query, limit=5 if intent.free_only else 3)
        
        for item in search_results:
            url = item.get('url', '')
            
            # 1. Filtrage par Domaine (Liste Noire)
            if intent.free_only and any(domain in url.lower() for domain in BLOCKED_DOMAINS):
                print(f"🚫 [Collector] Domaine bloqué (Payant) : {url}")
                continue

            # 2. Pré-filtrage par Snippet (Tavily)
            if intent.free_only and is_paid_content(item['title'] + " " + item.get('snippet', '')):
                print(f"🚫 [Collector] Snippet filtré (Payant/Trial) : {item['title']}")
                continue

            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            
            # Étape 2 : Extraction du contenu profond via Firecrawl
            content = scrape_url_with_firecrawl(url)
            final_content = content or item.get('snippet', '')
            
            if final_content:
                # 3. Filtrage profond sur le contenu scrapé (Plus précis pour les essais gratuits)
                if intent.free_only and is_paid_content(final_content[:2000]): # On check les 2000 premiers caractères
                    print(f"🚫 [Collector] Contenu scrapé filtré (Payant déguisé) : {url}")
                    continue

                # Étape 3 : Normalisation et enrichissement
                raw_data = {
                    "title": item['title'],
                    "url": url,
                    "content": final_content,
                    "search_score": item['score']
                }
                
                enriched_res = normalize_resource(raw_data)
                enriched_res["source"] = "Tavily + Firecrawl" if content else "Tavily (Snippet)"
                enriched_res["scraped"] = bool(content)
                
                all_resources.append(enriched_res)

    all_resources.sort(key=lambda x: x.get('quality_score', 0), reverse=True)
    print(f"🎯 [Collector] Terminé. {len(all_resources)} ressources 100% gratuites validées.")
    return all_resources
