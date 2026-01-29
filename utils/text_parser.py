import os  # Pour les variables d'environnement
from utils.schemas import UserIntent  # Le schéma de données attendu
from utils.llm_client import call_llm_with_fallback # Utilitaire de robustesse

# Instruction système qui définit le rôle de l'IA et le format de sortie
SYSTEM_PROMPT = """
Vous êtes un expert mondial de l'apprentissage. Votre tâche est d'extraire l'intention d'apprentissage à partir de n'importe quelle demande utilisateur, quel que soit le domaine.

Sur la base de l'entrée utilisateur, générez 3 requêtes de recherche hautement efficaces qui aideront à trouver les meilleures ressources sur le web.

Renvoyez exactement ce JSON :
{
  "goal": string (résumé clair),
  "duration_weeks": number,
  "level": "beginner" | "intermediate" | "advanced",
  "level_confidence": float,
  "format_preference": "video" | "article" | "mixed",
  "free_only": boolean,
  "search_queries": [string, string, string]
}

Règles de sortie :
- Sortie UNIQUE du bloc JSON.
- Pas de texte de conversation.
"""

def parse_user_input(text: str) -> UserIntent:
    """
    Analyse l'entrée utilisateur via un appel LLM sécurisé avec repli (fallback).
    """
    # Appel à l'utilitaire centralisé pour gérer les erreurs et modèles multiples
    data = call_llm_with_fallback(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=f"User Request: {text}",
        temperature=0.1
    )

    # Validation et conversion via Pydantic
    intent = UserIntent(**data)
    return intent
