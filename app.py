import secrets
from collections import OrderedDict
from flask import Flask, session, request, render_template, redirect
from agent import ask
from flask import abort, send_from_directory, Response
from functools import lru_cache
from loader import DATA, PAGES
import pymupdf

app=Flask(__name__)
app.secret_key=secrets.token_bytes(32)
app.config.update(MAX_CONTENT_LENGTH=8192,SESSION_COOKIE_SAMESITE='Strict')
sessions=OrderedDict()

@app.get('/guides/<name>.pdf')
def guide(name):
    if name not in PAGES:
        abort(404)
    return send_from_directory(DATA,name+'.pdf')

@lru_cache(maxsize=3)
def cover_bytes(name):
    with pymupdf.open(DATA/(name+'.pdf')) as pdf:
        return pdf[0].get_pixmap(dpi=42).tobytes('jpeg',jpg_quality=90)

@app.get('/guides/<name>.jpg')
def cover(name):
    if name not in PAGES or not (DATA/(name+'.pdf')).is_file():
        abort(404)
    return Response(cover_bytes(name),mimetype='image/jpeg')

@app.route('/', methods=['GET','POST'])
def home():
    sid=session.setdefault('id',secrets.token_hex(20))
    turns=sessions.setdefault(sid,[])
    sessions.move_to_end(sid)
    if len(sessions)>50:
        sessions.popitem(last=False)
    if request.method=='POST':
        if 'clear' in request.form:
            turns.clear()
        else:
            q=request.form.get('q','').strip()
            mode=request.form.get('mode','agent')
            if q and mode in ('classique','guides','agent'):
                history=[(t['question'],t['answer']) for t in turns if t['mode']==mode]
                turns.append(ask(q,history,mode))
                del turns[:-12]
        return redirect('/')
    return render_template('home.html', turns=turns[::-1])

if __name__=='__main__':
    app.run(host='127.0.0.1',port=8766,threaded=False)
