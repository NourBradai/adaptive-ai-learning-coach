# brain/normalizer.py

import re # Pour le nettoyage du texte et le comptage des mots via expressions régulières
from collections import Counter # Pour compter l'occurrence des mots (sujets)
from typing import Dict, List, Tuple # Pour le typage des fonctions


# -----------------------------
# Configuration globale
# -----------------------------

READING_SPEED_WPM = 200  # Vitesse de lecture moyenne estimée (mots par minute)
MIN_WORDS = 100         # Seuil minimum de mots pour une analyse fiable


# -----------------------------
# Utilitaires de base
# -----------------------------

def _word_count(text: str) -> int:
    """Compte le nombre de mots dans un texte."""
    return len(re.findall(r"\b\w+\b", text))


def _sentence_count(text: str) -> int:
    """Compte le nombre de phrases (en se basant sur la ponctuation finale)."""
    return max(1, len(re.findall(r"[.!?]", text)))


def _lexical_diversity(text: str) -> float:
    """Calcule le ratio mots uniques / total pour mesurer la richesse du vocabulaire."""
    words = re.findall(r"\b\w+\b", text.lower())
    if not words:
        return 0.0
    return len(set(words)) / len(words)


def _extract_topics(text: str, max_topics: int = 6) -> List[str]:
    """Extrait les mots les plus fréquents (de plus de 3 lettres) comme sujets probables."""
    words = re.findall(r"\b[a-zA-Z][a-zA-Z\-]{3,}\b", text.lower())
    freq = Counter(words)
    return [w for w, _ in freq.most_common(max_topics)]


# -----------------------------
# 1. Détection du type
# -----------------------------

def estimate_type(url: str, content: str) -> Tuple[str, float]:
    """Détermine si la ressource est une vidéo ou un article basé sur l'URL et le texte."""
    url_lower = url.lower()

    # Si l'URL contient des traces de YouTube
    if any(x in url_lower for x in ["youtube.com", "youtu.be", "watch?v"]):
        return "video", 0.95

    # Si le texte est long, on suppose que c'est un article
    if _word_count(content) > 300:
        return "article", 0.85

    return "article", 0.6


# -----------------------------
# 2. Estimation de durée
# -----------------------------

def _extract_video_duration_from_text(text: str) -> float:
    """
    Tente de trouver des motifs de durée (ex: 10:20, 1:45:00) dans le texte
    pour estimer la durée d'une vidéo si Firecrawl a chopé les métadonnées.
    """
    # Cherche HH:MM:SS ou MM:SS
    matches = re.findall(r"(\d{1,2}:)?(\d{1,2}:\d{2})", text)
    if matches:
        # On prend la durée la plus longue trouvée (souvent la durée totale)
        durations = []
        for m in matches:
            parts = (m[0] + m[1]).split(":")
            if len(parts) == 3: # HH:MM:SS
                durations.append(int(parts[0]) + int(parts[1])/60 + int(parts[2])/3600)
            elif len(parts) == 2: # MM:SS
                durations.append(int(parts[0])/60 + int(parts[1])/3600)
        return max(durations) if durations else 0.5
    return 0.5

def estimate_duration(url: str, content: str) -> Tuple[float, float]:
    """Estime le temps nécessaire pour consommer la ressource (en heures)."""
    url_lower = url.lower()
    
    # Cas spécifique YouTube : on cherche dans le titre et le contenu
    if any(x in url_lower for x in ["youtube.com", "youtu.be"]):
        # On essaie d'extraire des chiffres de durée
        duration = _extract_video_duration_from_text(content)
        return round(duration, 2), 0.6

    words = _word_count(content)
    if words < MIN_WORDS:
        return 0.2, 0.4

    minutes = words / READING_SPEED_WPM
    hours = round(minutes / 60, 2)
    confidence = 0.9 if words > 800 else 0.7
    return max(hours, 0.1), confidence


# -----------------------------
# 3. Estimation du niveau (clé)
# -----------------------------

def estimate_level(content: str) -> Tuple[str, float]:
    """
    Analyse la complexité du texte pour voter pour un niveau (beginner, intermediate, advanced).
    Utilise un système de 'signaux' pour la décision finale.
    """
    words = _word_count(content)
    sentences = _sentence_count(content)
    lex_div = _lexical_diversity(content)

    signals = []

    # Signal A — Longueur / densité du contenu
    if words < 600:
        signals.append("beginner")
    elif words < 1800:
        signals.append("intermediate")
    else:
        signals.append("advanced")

    # Signal B — Complexité syntaxique (longueur moyenne des phrases)
    avg_sentence_length = words / sentences
    if avg_sentence_length < 15:
        signals.append("beginner")
    elif avg_sentence_length < 22:
        signals.append("intermediate")
    else:
        signals.append("advanced")

    # Signal C — Diversité lexicale (richesse du vocabulaire)
    if lex_div < 0.35:
        signals.append("beginner")
    elif lex_div < 0.5:
        signals.append("intermediate")
    else:
        signals.append("advanced")

    # Calcul du niveau majoritaire (le plus fréquent parmi les signaux)
    counts = Counter(signals)
    level, votes = counts.most_common(1)[0]
    confidence = votes / len(signals)

    return level, round(confidence, 2)


# -----------------------------
# 4. Score pédagogique global
# -----------------------------

def compute_quality_score(
    raw_score: float,
    duration_conf: float,
    level_conf: float
) -> float:
    """Calcule un score final pondéré entre la pertinence brute et la confiance de l'analyse."""
    score = (
        0.6 * raw_score +      # 60% importance au score de recherche (Tavily)
        0.2 * duration_conf +  # 20% importance à la fiabilité de la durée
        0.2 * level_conf       # 20% importance à la fiabilité du niveau
    )
    return round(min(score, 1.0), 2)


# -----------------------------
# 5. Fonction publique principale
# -----------------------------

def normalize_resource(resource: Dict) -> Dict:
    """
    Point d'entrée principal : prend une ressource brute et renvoie une version enrichie.
    """
    content = resource.get("content", "") or ""
    url = resource.get("url", "")
    title = resource.get("title", "Untitled")
    raw_score = resource.get("search_score", 0.5)

    # Déclenchement de toutes les estimations
    r_type, type_conf = estimate_type(url, content)
    duration, duration_conf = estimate_duration(url, content)
    level, level_conf = estimate_level(content)
    topics = _extract_topics(content)

    # Calcul du score final de qualité
    quality_score = compute_quality_score(
        raw_score=raw_score,
        duration_conf=duration_conf,
        level_conf=level_conf
    )

    # Retourne le dictionnaire enrichi utilisé par l'application
    return {
        "title": title,
        "url": url,
        "content": content,  # Inclusion du contenu pour l'affichage final

        "type": r_type,
        "type_confidence": type_conf,

        "estimated_level": level,
        "level_confidence": level_conf,

        "estimated_duration_hours": duration,
        "duration_confidence": duration_conf,

        "topics": topics,

        "raw_score": raw_score,
        "quality_score": quality_score
    }
