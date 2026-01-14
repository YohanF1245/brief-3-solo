import streamlit as st

import streamlit as st

st.set_page_config(
    page_title="BRIEF 3",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Mise en place d'une d'une solution de gestion de données et d'une interface analytique polyvalente")

st.markdown("""
# Contexte du projet
Vous faite partie du département en charge du suivi des opérations de surveillance et de sauvetage, mais en tant que data engineer (vous êtes pratiquement la/les seule(s) personne technique).

Problème : Le département a subi des problèmes techniques, on vous informe qu'il faut que vous reconstituer et centraliser l'historique des données passées et que vous créez un outil capable de suivre et mettre jour cette nouvelle base. Par chance, vous retrouvez des sauvegardes des données au format csv/parquet. Mais prévoyez qu'on puisse remettre à disposition des API pour votre solution (Api datagouv).

L'objectif de projet est de récupérer les données, les centraliser dans un SGBDR et créer un outil analytique avec des fonctionnalités CRUD permettant de visualiser et interagir avec les données destiné à être utiliser par des personnes qui n'ont pas forcément de bagages techniques. Cet outil pourra donc interagir avec votre base de données en la mettant à jour (insert, update, delete).

En tant que Data Engineer junior, vous êtes responsable de :

• Récupération des données

• Nettoyage des données (si nécessaire)

• Structuration des données (schéma cohérent, types, contraintes)

• Gérer la validation des données (pandera avec validation stricte (fail-fast) ou validation souple (lazy))

• Chargement dans les BDD adaptées (SGBDR ou NoSQL)

• Analyser les données

• Visualisation des données à travers un outil/dashboard (streamlit ou power bi)

• Créer un outil/interface CRUD pour le metier (streamlit)

• Tester les fonctionnalités (tests unitaires pytest)

Documentation de toutes les opérations (choix techniques, règles de nettoyage, mapping, hypothèses)

# Modalités pédagogiques
1 projet par groupe avec 1 chef de projet par groupe à désigner

# Modalités d'évaluation
1 restitution finale en plus de la documentation sous forme de rapport
# Livrables
1 présentation, 1 repo

Les codes pythons qui permettent de :
- Récupérer les données
- Valider les données
- Charger les données
- Analyser les données
- Tester les fontions
- Lancer l'application streamlit
	
L'application streamlit :
- Une page dashboard analytique qui résume globalement la situation, d'autres pages analytiques par thématique peuvent être faite si vous pensez que cela peut apporter des informations aux métiers (Cette partie analytique peut être faite sur power bi si cela vous arrange)
- Une page ou des pages qui permettent d'intéragir avec l'historique (dans la base de donnée) :
	- Ajouter des lignes
	- Voir les tables de données
	- Modifier les cellules et/ou les lignes
		§ Supprimer des lignes
- Une page schéma permettant de voir les schéma des tables (streamlit-mermaid ou autre)
	- Diagramme ER
	- Par table spécifique
	- Détails (noms de colonnes, type, PK/FK)
Une page audit permettant de voir l'historique des transactions (à travers une table audit qui récupère les transactions : insert, update, delete)
Critères de performance
- Performance du pipeline ETL
- Qualité et cohérence des données
- Performance de la base de données
- Performance analytique
- Lisibilité, maintenabilité et documentation du code
- Pertinence des choix techniques
- Exploitabilité métier et évolutivité du projet
""")

