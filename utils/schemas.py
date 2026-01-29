from pydantic import BaseModel  # Utilitaire pour la validation de données par type
from typing import Literal, List # Pour définir des types de choix fixes et des listes

class UserIntent(BaseModel):
    """
    Modèle de données définissant la structure attendue du profil d'apprentissage.
    Chaque champ est automatiquement validé par Pydantic lors de l'instanciation.
    """
    goal: str  # L'objectif d'apprentissage reformulé par l'IA
    duration_weeks: int # La durée estimée du cours en semaines
    level: Literal["beginner", "intermediate", "advanced"] # Niveau cible parmi 3 choix fixes
    level_confidence: float # Score de confiance de l'IA sur le niveau (0.0 à 1.0)
    format_preference: Literal["video", "article", "mixed"] # Préférence de format de contenu
    free_only: bool # Indicateur si l'utilisateur veut uniquement du gratuit
    search_queries: List[str] # Les 3 requêtes de recherche stratégiques générées par l'IA

class Task(BaseModel):
    title: str
    url: str
    type: str
    hours: float
    level: str

class LearningWeek(BaseModel):
    week: int
    focus: str
    expert_tip: str
    tasks: List[Task]
    total_hours: float

class LearningPlan(BaseModel):
    goal: str
    user_level: str
    duration_weeks: int
    total_hours: float
    weeks: List[LearningWeek]
    pedagogical_justification: str
