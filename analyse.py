"""Calcule les coûts mesurés et produit la feuille de relecture sans inventer de notes."""
import csv
import json
from pathlib import Path
from statistics import mean
from sys import argv

MODES=('classique','guides','agent')
TARGETS={
    'Q1':'70 hectares (Culture p. 31)',
    'Q2':'70 hectares et 836 (Culture p. 31 et 35)',
    'Q3':'Oasis Azur et Dar Palmeraie sous 150 DT à Tozeur',
    'Q4':'festivaldecarthage.tn',
    'Q5':'70 hectares et Les Colonnes à 110 DT',
    'Q6':'836 et Dar Bassins à 130 DT et festivaldecarthage.tn',
}
def load(folder):
    return {(q,m):json.loads((folder/f'{q}-{m}.json').read_text()) for q in TARGETS for m in MODES}

def write(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def metrics(data,mode,keys):
    calls=[data[q,mode]['metrics'] for q in keys]
    t={k:sum(r[k] for r in calls) for k in ('entrée','sortie','appels')}
    return dict(mode=mode,n=len(calls),**t,tokens=t['entrée']+t['sortie'],
                secondes_moyennes=round(mean(r['secondes'] for r in calls),2))

def export(folder):
    data=load(folder)
    for q in TARGETS:
        assert len({data[q,m]['question'] for m in MODES})==1
    write(folder/'synthese.csv',[dict(série=name,**metrics(data,m,keys))
        for name,keys in [('toutes',TARGETS),('documentaires',['Q1','Q2']),('extension',['Q3','Q4','Q5','Q6'])] for m in MODES])
    review=folder/'relecture.csv'
    if not review.exists():
        write(review,[dict(id=q,mode=m,attendu=TARGETS[q],obtenu=r['answer'],
            sources=' | '.join(i.get('url',i['source']) for i in r['sources']),
            couverture='',faits_non_etayes='',justification='') for (q,m),r in data.items()])

if __name__=='__main__':
    export(Path(argv[1] if len(argv)>1 else 'mesures'))

def corrected(folder):
    data={(q,'agent'):json.loads((folder/'corrections'/f'{q}.json').read_text()) for q in TARGETS}
    write(folder/'corrections'/'mesures.csv',[dict(id=q,**r['metrics'],réponse=r['answer'],sources=' | '.join(s.get('url',s['source']) for s in r['sources'])) for (q,m),r in data.items()])
    write(folder/'corrections'/'synthese.csv',[metrics(data,'agent',TARGETS)])

if __name__=='__main__':
    folder=Path(argv[1] if len(argv)>1 else 'mesures')
    if all((folder/'corrections'/f'{q}.json').exists() for q in TARGETS):
        corrected(folder)
