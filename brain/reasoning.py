import json
import time
from typing import Dict, List
from utils.schemas import LearningPlan, Task, LearningWeek
from utils.llm_client import call_llm_with_fallback

# Instruction système : Définit le rôle de l'Architecte Pédagogique
SYSTEM_PROMPT = """
Vous êtes un Architecte Pédagogique Senior. Votre mission est d'organiser des ressources web brutes en un parcours d'apprentissage cohérent.

Règles de conception du plan :
1. **Séquençage Thématique** : Alignez le contenu avec le titre de la semaine. Si une semaine est "Pratique", elle DOIT contenir des projets, labs ou exercices. Si elle est "Fondations", elle doit contenir des concepts.
2. **Calcul Strict** : La valeur "total_hours" d'une semaine doit être la SOMME EXACTE des heures des tâches de cette semaine.
3. **Respect du Budget** : Ne dépassez pas le budget hebdomadaire (souvent 5-10h). Si une ressource est trop longue (ex: vidéo de 11h), étalez-la sur plusieurs semaines ou prévenez l'apprenant dans l'expert_tip.
4. **Langue** : Tout le texte explicatif doit être en français.

Vous ne devez renvoyer que l'objet JSON pur, sans texte décoratif.
"""

def build_learning_plan_heuristic(intent, normalized_resources: List[Dict]) -> Dict:
    """
    Algorithme de secours (sans IA) au cas où les APIs sont saturées.
    Structure les ressources par score de qualité et niveau.
    """
    # Tri simple : Qualité décroissante
    sorted_res = sorted(normalized_resources, key=lambda x: x.get('quality_score', 0), reverse=True)
    
    weeks = []
    idx = 0
    budget_per_week = 8.0 # Budget fixe de secours
    
    for w in range(1, intent.duration_weeks + 1):
        week_tasks = []
        week_hours = 0.0
        
        while idx < len(sorted_res) and week_hours < budget_per_week:
            r = sorted_res[idx]
            idx += 1
            
            hours = float(r.get("estimated_duration_hours", 1.0))
            week_tasks.append({
                "title": r.get("title", "Ressource"),
                "url": r.get("url"),
                "type": r.get("type", "article"),
                "hours": hours,
                "level": str(r.get("estimated_level", intent.level))
            })
            week_hours += hours
            
        weeks.append({
            "week": w,
            "focus": "Apprentissage progressif (Mode Secours)",
            "expert_tip": "L'IA de planification est temporairement indisponible. Voici une sélection basée sur la qualité des ressources.",
            "total_hours": round(week_hours, 2),
            "tasks": week_tasks
        })
        
    return {
        "goal": intent.goal,
        "user_level": intent.level,
        "duration_weeks": intent.duration_weeks,
        "total_hours": round(sum(w["total_hours"] for w in weeks), 2),
        "pedagogical_justification": "Ce plan a été généré automatiquement par le moteur de secours suite à une saturation des serveurs IA.",
        "weeks": weeks,
        "is_fallback": True
    }

def build_learning_plan(intent, normalized_resources: List[Dict]) -> Dict:
    """
    Utilise l'IA pour orchestrer les ressources.
    """
    # Préparation d'une version compacte des ressources pour optimiser le contexte LLM
    compact_resources = []
    for r in normalized_resources:
        compact_resources.append({
            "id_pédagogique": r["url"][:15], # Identifiant court
            "title": r.get("title", "Sans titre"),
            "url": r.get("url"),
            "type": r.get("type", "article"),
            "hours": r.get("estimated_duration_hours", 0.5),
            "level": r.get("estimated_level", "beginner"),
            "is_practical": any(x in (r.get("title", "") + str(r.get("topics", ""))).lower() for x in ["project", "pratique", "exercice", "hands-on", "implementation"]),
            "summary": (r.get("content", "")[:400] + "...") if r.get("content") else "Pas de résumé"
        })

    user_goal = intent.goal
    user_level = intent.level
    duration = intent.duration_weeks
    # Calcul d'un budget indicatif
    suggested_weekly_budget = 8.0 if duration <= 2 else 5.0

    # Construction du prompt utilisateur avec les données collectées
    user_prompt = f"""
    Créez un plan d'apprentissage de {duration} semaines pour l'objectif : "{user_goal}" (Niveau: {user_level}).
    BUDGET CIBLE : ~{suggested_weekly_budget}h par semaine.
    
    VOICI LES RESSOURCES (Lisez bien 'is_practical' et 'hours') :
    {json.dumps(compact_resources, indent=2, ensure_ascii=False)}

    INSTRUCTIONS SPÉCIALES :
    - Si une ressource dépasse 6h, elle peut être la SEULE tâche de la semaine.
    - Assurez-vous que les semaines "Pratique" utilisent des ressources où 'is_practical' est true.
    - Le JSON doit être valide et complet.

    Format JSON :
    {{
      "goal": "{user_goal}",
      "user_level": "{user_level}",
      "duration_weeks": {duration},
      "total_hours": float (total du cours),
      "pedagogical_justification": "...",
      "weeks": [
        {{
          "week": 1,
          "focus": "Théorie / Pratique / Avancé",
          "expert_tip": "...",
          "total_hours": float (somme des tasks),
          "tasks": [
             {{ "title": "...", "url": "...", "type": "...", "hours": float, "level": "..." }}
          ]
        }}
      ]
    }}
    """

    try:
        # Appel à l'utilitaire centralisé avec fallback
        data = call_llm_with_fallback(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.3
        )
        
        # Validation Pydantic
        plan = LearningPlan(**data)
        result = plan.model_dump()
        result["is_fallback"] = False
        return result

    except Exception as e:
        print(f"⚠️ [Reasoning] Échec critique des modèles LLM. Passage au mode Secours (Heuristique).")
        return build_learning_plan_heuristic(intent, normalized_resources)
