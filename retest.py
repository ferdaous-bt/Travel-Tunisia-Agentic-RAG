from benchmark import QUESTIONS
from agent import ask
from pathlib import Path
import json,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'mesures')/'corrections'
root.mkdir(parents=True,exist_ok=True)
for key in ['H1','Q6','Q5','Q2','Q4','Q1','Q3']:
    path=root/(key+'.json')
    if not path.exists():
        r=ask(QUESTIONS[key])
        path.write_text(json.dumps(r,ensure_ascii=False,indent=2))
        print(key,r['metrics'],r['answer'],flush=True)
