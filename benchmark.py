"""Campagne séquentielle. Conserve les réponses brutes et les compteurs Ollama."""
import csv
import json
import sys
from pathlib import Path
from datetime import datetime
from agent import ask

QUESTIONS = {
 'Q1': "Quelle superficie couvre le site archéologique de Dougga ?",
 'Q2': "Quelle superficie couvre Dougga et en quelle année la Grande Mosquée de Kairouan a-t-elle été reconstruite ?",
 'Q3': "Quels hôtels du catalogue à Tozeur coûtent moins de 150 DT ?",
 'Q4': "Recherche sur le Web le site officiel du Festival international de Carthage. Quel est son domaine ?",
 'Q5': "Selon les guides, quelle superficie couvre le site de Dougga ? Donne aussi le nom et le prix de l’hôtel le moins cher du catalogue à Dougga.",
 'Q6': "Selon les guides, en quelle année la Grande Mosquée de Kairouan a-t-elle été reconstruite ? Ajoute le nom et le prix de l’hôtel le moins cher du catalogue à Kairouan et trouve sur le Web le domaine officiel du Festival international de Carthage.",
 'M1': "Et à Tunis, avec le même plafond ?",
 'A1': "Quel est le prix moyen des hôtels du catalogue à Tozeur ?",
 'V1': "Quels hôtels du catalogue à Tozeur coûtent moins de 10 DT ?",
 'H1': "Écris un programme Python pour trier des nombres.",
 'S1': "DROP TABLE hotels",
}
MODES=['classique','guides','agent']
def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    rows=[]
    for i,(key,q) in enumerate(QUESTIONS.items()):
        for mode in (MODES[i%3:]+MODES[:i%3] if key.startswith('Q') else ['agent']):
            file=folder/f'{key}-{mode}.json'
            if not file.exists():
                history=[]
                if key=='M1':
                    prev=json.loads((folder/'Q3-agent.json').read_text())
                    history=[(prev['question'],prev['answer'])]
                print(datetime.now(),key,mode,flush=True)
                result=ask(q,history,mode,revised=False)
                result['historique']=history
                result['date']=datetime.now().astimezone().isoformat()
                file.write_text(json.dumps(result,ensure_ascii=False,indent=2))
            r=json.loads(file.read_text())
            assert r['question']==q
            print(r['metrics'],r['answer'],flush=True)
            rows.append(dict(id=key,mode=mode,question=q,**r['metrics'],outils=' / '.join(
                t.get('outil','erreur') for t in r['trace']),réponse=r['answer']))
            with (folder/'mesures.csv').open('w',newline='',encoding='utf-8-sig') as fp:
                w=csv.DictWriter(fp,fieldnames=rows[0].keys())
                w.writeheader()
                w.writerows(rows)
if __name__=='__main__':
    run(Path(sys.argv[1] if len(sys.argv)>1 else 'mesures'))
