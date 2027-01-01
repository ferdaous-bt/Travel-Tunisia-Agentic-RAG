# Tunisia Explorer · Agentic RAG

Prototype local en français. Le projet classique reste indépendant. L'agent réutilise ses 18 pages, ses 57 passages et sa recherche vectorielle. Le catalogue de démonstration contient quatre destinations, neuf hôtels et huit activités. Les offres et tarifs sont fictifs.

## Installation sur Mac avec Python 3.13

Depuis ce dossier, télécharger les [trois guides](data/sources.md) dans data sous les noms Culture.pdf, Sahara.pdf et Rando.pdf si absents. Ouvrir Ollama, puis lancer dans un terminal :

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama pull gemma3:4b
ollama pull nomic-embed-text
python rag.py
python -m unittest -v
python app.py
```

La commande `python rag.py` reconstruit index.sqlite. Le fichier tourisme.db est fourni. Pour le reconstruire dans un dossier sans cette base, exécuter `python database.py` (schema.sql puis seed.sql).

Accès local sur http://127.0.0.1:8766. Dans l'environnement déjà installé, utiliser directement `.venv/bin/python app.py`. La recherche externe DDGS nécessite Internet. Les mots clés quittent le poste. Ne pas saisir de données privées.

## Fonctionnement

LangGraph orchestre plan → recherche → vérification → fin ou nouvelle tentative (deux tours maximum). Gemma 3 via Ollama produit un plan structuré. Les outils LangChain de sources.py exécutent les recherches. En mode guides, les sources sont limitées aux PDF. Une question portant exclusivement sur le catalogue impose SQL. Les lignes SQL seules sont affichées directement afin de préserver les valeurs. Les résultats mixtes sont synthétisés par Gemma. La vérification des identifiants ne garantit pas l'exactitude de la réponse.

SQLite ouvre tourisme.db en lecture seule avec liste de tables et fonctions autorisées et plafond de 25 lignes. Les extraits Web ne remplacent pas la lecture des pages. Flask garde douze échanges par session en mémoire, les deux derniers du même mode sont transmis au planificateur. Application locale uniquement.

## Exemples à essayer

- Quelle superficie couvre le site de Dougga ?
- Quels hôtels du catalogue à Tozeur coûtent moins de 150 DT ?
- Et à Tunis ?
- Quel est le site officiel du festival de Carthage ? Recherche sur le Web.
- En quelle année la Grande Mosquée de Kairouan a-t-elle été reconstruite et quels sont les hôtels du catalogue dans cette ville ?
- Donne une spécialité de Tunis selon les guides, un hôtel du catalogue à Tunis et le site officiel du festival de Carthage sur le Web.


## Reproduire les expériences

Utiliser un dossier neuf pour chaque campagne. Les commandes suivantes s'exécutent depuis la racine du projet, avec Ollama démarré et une connexion Internet pour DDGS. Éviter de faire tourner d'autres modèles en parallèle. Un essai complet peut durer plusieurs dizaines de minutes.

```sh
python -m unittest -v
python benchmark.py essais_local
python analyse.py essais_local
python diagnostic.py essais_local
```

Les dix-huit tests automatisés contrôlent notamment le schéma, les autorisations, le traitement des erreurs et les sessions. Certains simulent une panne ou une sortie de modèle, comme indiqué dans test_agent.py.

Le benchmark exécute réellement les six mêmes questions dans trois modes en alternant l'ordre, puis cinq contrôles complémentaires. La question de mémoire M1 reprend le contexte de Q3. Le script reprend une campagne interrompue sans remplacer les JSON déjà enregistrés. Choisir un autre dossier pour rejouer toutes les questions. Le diagnostic supplémentaire interroge les passages séparément et teste une formulation Web plus explicite et une question historique.

Les données du rapport sont conservées dans mesures/. Les compteurs Ollama portent sur le modèle génératif, hors embeddings. Les secondes incluent l'accès aux outils. Le mode classique réemploie le prompt et le retriever du projet initial avec les mêmes paramètres de génération que les deux autres modes. Les sources Web et les durées peuvent varier entre exécutions.

analyse.py produit synthese.csv et prépare relecture.csv. Pour chaque nouvelle campagne, comparer manuellement chaque sortie à la cible, puis renseigner la couverture (Complète, Partielle ou Nulle), la présence d'affirmations sans preuve et la justification. Une abstention peut être prudente sans répondre à la demande. La feuille du rapport contient déjà cette annotation.

Les versions effectivement installées lors des tests sont listées dans versions.txt. Les chemins de fichiers et les noms de modèles sont locaux. Les données financières du catalogue sont fictives. Les journaux du benchmark utilisent uniquement les questions publiques prédéfinies.

## Versions comparées et contrôles après correction

La campagne dans mesures/ documente le comportement initial de l'agent. benchmark.py et diagnostic.py fixent `revised=False` pour le reproduire. L'application utilise par défaut les contrôles révisés de safeguards.py. La séparation des questions composées, la simplification du schéma fourni au planificateur et la présentation séparée des preuves ont été ajoutées après analyse des premiers échecs.

```sh
python retest.py essais_local
python analyse.py essais_local
```

Cette commande conserve sous corrections/ une nouvelle mesure par question avec les contrôles actifs. Les sorties H1, Q2 et Q5 proviennent de la première révision. Les expériences Q4 et Q6 ont ensuite été rejouées après ajustement du classement des domaines et de la projection SQL. Les résultats intermédiaires sont dans premiere_revision/. L'identification d'un domaine par les mots du nom reste une heuristique, sans garantie de statut officiel. La projection est corrigée uniquement pour la forme simple avec les alias h et d. Les résultats issus des corrections ne constituent pas un jeu de validation indépendant.
