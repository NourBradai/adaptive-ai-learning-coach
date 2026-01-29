import json  # Pour le parsing JSON standard
import re    # Pour les expressions régulières (nettoyage du texte)

def extract_json_object(text: str) -> dict:
    """
    Extrait de manière robuste le premier objet JSON d'une réponse LLM.
    Gère les blocs de réflexion DeepSeek <think>, le texte environnant et les balises markdown.
    """
    if not text:
        raise ValueError("Réponse LLM vide")

    # 1. Suppression agressive des blocs de réflexion (<think>...</think>)
    # DOTALL permet à '.' de correspondre aussi aux nouvelles lignes
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = re.sub(r"<think>.*", "", text, flags=re.DOTALL) # Gère le cas où la balise n'est pas fermée
    
    # 2. Nettoyage des espaces inutiles
    text = text.strip()
    
    # 3. Repérage du premier '{' et du dernier '}' pour isoler le bloc JSON
    start = text.find("{")
    end = text.rfind("}")
    
    if start == -1 or end == -1 or end < start:
        # Aucun objet JSON trouvé
        raise ValueError(f"Aucun objet JSON trouvé dans la réponse. Extrait : {text[:500]}")

    # Extraction du candidat JSON
    candidate = text[start:end+1]

    # 4. Tentative de parsing du bloc isolé
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # 5. Ultime secours : recherche par fenêtre glissante si le contenu n'est pas équilibré
        for i in range(start, end):
            sub_end = text.rfind("}", i, end + 1)
            if sub_end == -1: break
            try:
                return json.loads(text[i:sub_end+1])
            except json.JSONDecodeError:
                continue
        
        raise ValueError("Des accolades ont été trouvées mais le contenu n'est pas un JSON valide")
