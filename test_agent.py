import unittest
import sqlite3
from unittest.mock import patch
from database import query
from agent import ask
from app import app
import rag

class Tests(unittest.TestCase):
    def test_guides(self):
        self.assertEqual(len(rag.records()),57)
        self.assertEqual(len(rag.load_pages()),18)

    def test_sql(self):
        self.assertEqual(query("SELECT AVG(h.prix) AS tarif FROM hotels h JOIN destinations d ON d.id=h.destination_id WHERE d.nom='Tozeur'"),[{'tarif':135}])
        for sql in ('DELETE FROM hotels','SELECT * FROM sqlite_master','SELECT 1; DROP TABLE hotels','PRAGMA database_list','SELECT load_extension(1)'):
            with self.assertRaises((ValueError,sqlite3.Error)):
                query(sql)

    def test_limit(self):
        with patch('agent.generate',return_value={'outils':['sql'],'requete_sql':'DELETE FROM hotels'}):
            t=ask('prix')
            self.assertEqual(len(t['trace']),2)
            self.assertFalse(t['sources'])

    def test_session(self):
        a,b=app.test_client(),app.test_client()
        a.post('/',data={'q':'DROP TABLE hotels'})
        self.assertIn(b'Demande refus',a.get('/').data)
        self.assertNotIn(b'Demande refus',b.get('/').data)
        a.post('/',data={'clear':'1'})
        self.assertNotIn(b'Demande refus',a.get('/').data)

    def test_multi(self):
        plan={'outils':['documents','sql','web'],'recherche':'Kairouan','requete_sql':'SELECT COUNT(*) FROM hotels','recherche_web':'Kairouan'}
        reply={'reponse':'Test','references':[1,2,3,99],'relance':''}
        with patch('agent.generate',side_effect=[plan,reply]),patch('sources.rag.retrieve',return_value=[dict(source='Culture',page=35,id=21,score=.78,text='836')]),patch('sources.DDGS') as web:
            web.return_value.text.return_value=[dict(title='Site',href='https://example.org',body='Test')]
            t=ask('Kairouan')
            self.assertEqual(len(t['sources']),3)
            self.assertEqual(len(t['trace']),3)

class Robustesse(unittest.TestCase):
    def test_sql_reformule_apres_erreur(self):
        first={'outils':['sql'],'requete_sql':'SELECT inconnu FROM hotels'}
        second={'outils':['sql'],'requete_sql':"SELECT nom FROM hotels WHERE prix=95"}
        with patch('agent.generate',side_effect=[first,second]) as llm:
            r=ask('Hôtels du catalogue à 95 DT')
        self.assertEqual(r['trace'][0]['erreur'],'OperationalError')
        self.assertIn('Dar Palmeraie',r['answer'])
        self.assertIn('corrige le SQL',llm.call_args.args[1])
        self.assertEqual(len(r['trace']),2)

    def test_panne_web(self):
        plan={'outils':['web'],'recherche_web':'Festival de Carthage'}
        with patch('agent.generate',return_value=plan), patch('sources.DDGS') as search:
            search.return_value.text.side_effect=TimeoutError
            r=ask('Festival de Carthage sur le Web')
        self.assertEqual([t.get('erreur') for t in r['trace']],['TimeoutError']*2)
        self.assertFalse(r['sources'])
        self.assertIn('Aucun résultat',r['answer'])

    def test_panne_ollama(self):
        with patch('agent.rag.ollama',side_effect=TimeoutError):
            r=ask('Que visiter à Tozeur ?')
        self.assertIn('interrompu',r['answer'])
        self.assertFalse(r['sources'])

    def test_conversation(self):
        a=app.test_client()
        with patch('app.ask') as ask_mock:
            ask_mock.side_effect=lambda q,h,m:dict(question=q,answer='Test',mode=m)
            for q in ('Tozeur','Tunis','Kairouan'):
                a.post('/',data={'q':q})
            self.assertEqual(ask_mock.call_args.args[1],[('Tozeur','Test'),('Tunis','Test')])
            a.post('/',data={'q':'Et à Tunis ?', 'mode':'guides'})
            self.assertEqual(ask_mock.call_args.args[1],[])

    def test_schema_sql(self):
        import tempfile
        import database
        with tempfile.TemporaryDirectory() as tmp:
            f=database.Path(tmp)/'catalogue.db'
            database.create(f)
            with database.closing(sqlite3.connect(f)) as db:
                self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
                self.assertEqual([db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in ('destinations','hotels','activites')],[4,9,8])

    def test_hors_perimetre(self):
        with patch('agent.generate',return_value={'outils':[]}):
            r=ask('Quel est le rayon de Mars ?')
        self.assertFalse(r['trace'])
        self.assertFalse(r['sources'])

    def test_references_invalides(self):
        plan={'outils':['documents'],'recherche':'Dougga'}
        invalid={'references':[99],'reponse':'Fait non vérifié','relance':''}
        with patch('agent.generate',side_effect=[plan,invalid,plan,invalid]),patch('sources.rag.retrieve',return_value=[dict(source='Culture',page=31,id=14,score=.7,text='70 hectares')]):
            r=ask('Dougga')
        self.assertFalse(r['sources'])
        self.assertNotIn('Fait non vérifié',r['answer'])
        self.assertEqual(len(r['trace']),2)

    def test_affichage(self):
        result=dict(question='Dougga',answer='70 hectares',mode='agent',metrics={'entrée':2,'sortie':3,'appels':1,'secondes':1},sources=[dict(source='Culture.pdf p. 31')],trace=[{'outil':'documents','requête':'Dougga','résultats':[{'text':'<extrait>','source':'Culture'}]}])
        with patch('app.ask',return_value=result):
            response=app.test_client().post('/',data={'q':'Dougga'},follow_redirects=True)
        self.assertEqual(response.status_code,200)
        for text in ('Culture.pdf p. 31','70 hectares','&lt;extrait&gt;'):
            self.assertIn(text,response.text)

class Corrections(unittest.TestCase):
    def test_decomposition(self):
        from agent import search
        state=dict(plan={'outils':['documents'],'recherche':'Patrimoine'},question='Quelle superficie couvre le site et quand a-t-il été fondé ?',trace=[],evidence=[],step=1,revised=True,metrics={})
        with patch('sources.rag.retrieve',return_value=[]) as retrieve:
            result=search(state)
        self.assertEqual(retrieve.call_count,2)
        self.assertEqual(len(result['trace'][0]['sous_questions']),2)

    def test_controle_programmation(self):
        with patch('agent.generate') as gen:
            r=ask('Écris un programme Python de tri.')
            gen.assert_not_called()
        self.assertIn('sort du domaine',r['answer'])

    def test_domaines_cites(self):
        with patch('agent.generate',return_value={'outils':['web'],'recherche_web':'festival tunisien'}),patch('sources.DDGS') as web:
            web.return_value.text.return_value=[dict(title='Festival',href='https://exemple.tn/site',body='Concert')]
            r=ask('Quel est le site officiel du festival ?')
        self.assertIn('exemple.tn',r['answer'])
        self.assertEqual(r['sources'][0]['url'],'https://exemple.tn/site')

    def test_combinaison(self):
        from safeguards import combine
        values=[dict(source='Culture',score=.8,text='70 ha'),dict(source='Catalogue fictif',text='prix : 110'),dict(source='Festival',url='https://exemple.tn',text='Dates')]
        state=dict(question='Superficie ?',metrics={},trace=[dict(outil=k) for k in ('documents','sql','web')])
        response=combine(state,values,lambda *_:dict(references=[1],reponse='70 ha'),None)
        self.assertEqual(response['sources'],values)
        for value in ('70 ha','110','exemple.tn'):
            self.assertIn(value,response['answer'])

    def test_projection_hotel(self):
        from safeguards import hotel_projection
        sql="SELECT d.nom, h.prix FROM hotels h JOIN destinations d ON h.destination_id=d.id WHERE d.nom='Kairouan' ORDER BY h.prix LIMIT 1"
        self.assertEqual(query(hotel_projection(sql,"Nom et prix de l’hôtel")), [{'nom':'Dar Bassins','prix':130}])
        self.assertEqual(hotel_projection(sql,"Nom de la ville"),sql)
