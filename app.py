import streamlit as st  # Framework pour l'interface web
from utils.text_parser import parse_user_input  # Fonction pour analyser l'intention avec l'IA
from brain.collector import collect_resources  # Orchestrateur pour la recherche de ressources
from brain.reasoning import build_learning_plan # Logique de construction du plan d'étude

# Configuration de la page Streamlit (titre, icône et mise en page)
st.set_page_config(
    page_title="Adaptive AI Learning Coach", 
    page_icon="🎓",
    layout="wide" # Passage en mode large pour mieux afficher le calendrier
)

# Application de styles CSS personnalisés pour améliorer l'esthétique
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
    }
    .res-card {
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #ddd;
        margin-bottom: 20px;
        background-color: #f9f9f9;
    }
    .week-header {
        background-color: #2E7D32;
        color: white;
        padding: 10px;
        border-radius: 5px;
        margin-top: 20px;
    }
    .task-card {
        border-left: 5px solid #4CAF50;
        padding: 10px;
        margin: 10px 0;
        background-color: white;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Affichage du titre principal
st.title("🎓 Adaptive AI Learning Coach")
st.markdown("---")

# Zone de saisie pour l'objectif d'apprentissage de l'utilisateur
user_text = st.text_area(
    "Quel est votre objectif d'apprentissage ?",
    height=150,
    placeholder="Ex: Je veux apprendre les bases de la cuisine moléculaire en partant de zéro...",
    value="Je souhaite apprendre les bases du MLOps pour automatiser mes modèles de machine learning."
)

col_phase1, col_phase2, col_phase3 = st.columns(3)

# Phase 1 : Bouton pour déclencher l'analyse de l'intention par l'IA
with col_phase1:
    if st.button("🚀 Phase 1 : Analyser mon besoin"):
        with st.spinner("L'IA définit votre parcours..."): # Indicateur de chargement
            try:
                # Appel au parser qui utilise DeepSeek R1 via OpenRouter
                intent = parse_user_input(user_text)
                # Stockage de l'intention dans la session Streamlit pour la conserver entre les interactions
                st.session_state["intent"] = intent
                st.success("Analyse terminée !")
            except Exception as e:
                st.error(f"Erreur d'analyse : {e}")

# Phase 2 : Bouton pour déclencher la recherche et la collecte de ressources
with col_phase2:
    if "intent" in st.session_state:
        if st.button("🔍 Phase 2 : Trouver des ressources"):
            with st.spinner("Recherche & Analyse en cours..."):
                try:
                    # Appel au collecteur qui utilise Tavily et Firecrawl
                    resources = collect_resources(st.session_state["intent"])
                    # Stockage des ressources trouvées en session
                    st.session_state["resources"] = resources
                    if resources:
                        st.success(f"Déniché {len(resources)} pépites !")
                    else:
                        st.warning("Aucune ressource trouvée.")
                except Exception as e:
                    st.error(f"Erreur lors de la collecte : {e}")
    else:
        st.button("🔍 Phase 2 : Trouver des ressources", disabled=True)

# Phase 3 : Bouton pour générer le plan d'étude
with col_phase3:
    if "resources" in st.session_state and st.session_state["resources"]:
        if st.button("📅 Phase 3 : Planifier mon étude"):
            try:
                # Appel à la logique de reasoning pour construire le plan
                plan = build_learning_plan(st.session_state["intent"], st.session_state["resources"])
                st.session_state["learning_plan"] = plan
                st.success("Calendrier généré !")
            except Exception as e:
                st.error(f"Erreur de planification : {e}")
    else:
        st.button("📅 Phase 3 : Planifier mon étude", disabled=True)

st.markdown("---")

# Affichage des résultats
if "intent" in st.session_state:
    intent = st.session_state["intent"]
    with st.expander("🔍 Votre Profil d'Apprentissage", expanded=False):
        tab1, tab2 = st.tabs(["Interprétation", "Données JSON"])
        with tab1:
            st.write(f"**🎯 Objectif :** {intent.goal}")
            st.write(f"**📊 Niveau :** {intent.level} (Confiance: {intent.level_confidence:.2f})")
            st.write(f"**⏳ Durée :** {intent.duration_weeks} semaines")
            st.write(f"**📂 Format :** {intent.format_preference}")
        with tab2:
            st.json(intent.model_dump())

# Affichage du Plan d'Étude (Phase 3)
if "learning_plan" in st.session_state:
    plan = st.session_state["learning_plan"]
    
    if "error" in plan:
        st.error(plan["error"])
    else:
        if plan.get("is_fallback"):
            st.warning("⚠️ **Mode Secours activé** : Les serveurs d'IA sont saturés. Votre plan a été généré par notre algorithme interne de secours.")
        else:
            st.success("🎯 Votre parcours expert est prêt !")
        
        # Affichage de la justification globale de l'IA
        with st.chat_message("assistant"):
            st.markdown(f"**Ma stratégie pédagogique :** {plan['pedagogical_justification']}")
            
        st.subheader("📅 Votre Calendrier d'Apprentissage")
        
        # Statistiques rapides
        st.info(f"📊 **Charge totale :** {plan['total_hours']}h sur {plan['duration_weeks']} semaines.")
        
        for week in plan['weeks']:
            # Titre de la semaine et Focus
            st.markdown(f"### Semaine {week['week']} : {week['focus']}")
            
            # Conseil de l'expert (AI Tip)
            st.warning(f"💡 **Conseil :** {week['expert_tip']}")
            
            # Grille de tâches/ressources
            for task in week['tasks']:
                with st.container():
                    st.markdown(f"""
                    <div class='task-card'>
                        <strong>{task['title']}</strong><br/>
                        <small>⏱️ {task['hours']}h | 🏷️ {task['type'].capitalize()} | 📊 Niveau: {task['level']}</small><br/>
                        <a href="{task['url']}" target="_blank" style="color: #4CAF50; font-weight: bold; text-decoration: none;">🔗 Accéder à la ressource</a>
                    </div>
                    """, unsafe_allow_html=True)
            st.markdown("---")

# Affichage de toutes les ressources (Phase 2)
elif "resources" in st.session_state and st.session_state["resources"]:
    st.subheader("📚 Bibliothèque de ressources validées")
    for i, res in enumerate(st.session_state["resources"]):
        with st.expander(f"{i+1}. {res['title']} (Score: {res['quality_score']:.2f})"):
            col1, col2 = st.columns([1, 2])
            with col1:
                st.write(f"📊 **Niveau :** {res['estimated_level']}")
                st.write(f"⏱️ **Durée :** {res['estimated_duration_hours']}h")
                st.write(f"🔗 [Lien]({res['url']})")
            with col2:
                st.write(f"🏷️ **Sujets :** {', '.join(res['topics'])}")
                st.markdown("---")
                st.write(res['content'][:1000] + "...")
