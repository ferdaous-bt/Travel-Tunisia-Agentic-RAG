"""Expérience complémentaire hors benchmark sur la récupération multi-sujets."""
import json
import sys
from pathlib import Path
from benchmark import QUESTIONS
from rag import retrieve

def measure(folder):
    whole=QUESTIONS['Q2']
    parts=whole[:-1].split(" et en quelle année ")
    queries=[whole,parts[0]+" ?","En quelle année "+parts[1]+" ?"]
    rows=[]
    for q in queries:
        rows.append(dict(question=q,top4=[dict(id=c['id'],page=c['page'],source=c['source'],score=round(c['score'],4)) for c in retrieve(q)]))
    print(rows)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'decomposition.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))

def followup(folder):
    from agent import ask
    prompts={
        'web_url':'Recherche sur le Web et donne uniquement l’adresse URL du site officiel du Festival international de Carthage.',
        'histoire':'Selon le guide Culture, quand la Grande Mosquée de Kairouan a-t-elle été reconstruite ?',
    }
    for k,q in prompts.items():
        f=folder/(k+'.json')
        if not f.exists():
            r=ask(q,revised=False)
            f.write_text(json.dumps(r,ensure_ascii=False,indent=2))
            print(k,r['answer'],flush=True)

if __name__=='__main__':
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'mesures')
    measure(folder)
    followup(folder)
