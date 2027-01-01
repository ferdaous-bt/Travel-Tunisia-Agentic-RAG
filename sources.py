from langchain.tools import tool
from ddgs import DDGS
from datetime import date
from urllib.parse import urlparse
import rag
from database import query

@tool
def documents(question: str):
    """Recherche les quatre passages des guides tunisiens les plus proches."""
    return [{'source':f"{c['source']}.pdf p. {c['page']} · extrait {c['id']}",
             'score':round(c['score'],3),'text':c['text']} for c in rag.retrieve(question)]

@tool
def sql(question: str):
    """Exécute un SELECT sur le catalogue touristique fictif."""
    rows=query(question)
    return [{'source':'Catalogue fictif · tourisme.db · DT','text': ' ; '.join(', '.join(f'{key} : {value}' for key,value in row.items()) for row in rows)}] if rows else []

@tool
def web(question: str):
    """Retourne des extraits publics avec leurs liens et la date de consultation."""
    results=DDGS(timeout=10).text(question, region='fr-fr', max_results=4)
    return [{'source':str(date.today())+' · '+r['title'][:120], 'url':r['href'],
             'text':r['body'][:500]} for r in results if urlparse(r.get('href','')).scheme in
            ('http','https') and r.get('body') and r.get('title')]

TOOLS={t.name:t for t in (documents,sql,web)}
