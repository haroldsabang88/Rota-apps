from flask import Flask,request,redirect
import sqlite3
app=Flask(__name__)
def db():
 c=sqlite3.connect('rota.db');c.row_factory=sqlite3.Row;return c
def init():
 c=db();c.execute('''CREATE TABLE IF NOT EXISTS stores(id INTEGER PRIMARY KEY,name TEXT,owner TEXT,address TEXT,cp TEXT,day TEXT,status TEXT)''');c.commit();c.close()
init()
try:
 c=db();c.execute('ALTER TABLE stores ADD COLUMN code TEXT');c.commit();c.close()
except: pass
try:
 c=db();c.execute('ALTER TABLE stores ADD COLUMN updated_at TEXT');c.commit();c.close()
except: pass
CSS='<style>body{font-family:sans-serif;background:#111;color:#fff;margin:12px}input,select,button{background:#222;color:#fff;width:100%;padding:12px;margin:5px 0;font-size:16px;box-sizing:border-box}.card{background:#222;padding:14px;margin:12px 0;border-radius:12px}a{color:#8f8}.btn{display:inline-block;padding:10px 14px;margin:4px;background:#27632a;color:white;text-decoration:none;border-radius:8px}.del{background:#8b2222}.edit{background:#555}</style>'
DAYS=['Lunes','Martes','Miyerkules','Huwebes','Biyernes','Sabado']
def form(s=None):
 s=s or {}
 opts=''.join(f'<option {"selected" if s.get("day")==d else ""}>{d}</option>' for d in DAYS)
 return f'''<form method=post>
 <input name=name placeholder="Store name" required value="{s.get('name','')}">
 <input name=code placeholder="Outlet code" value="{s.get('code','')}">
 <input name=owner placeholder="Owner" value="{s.get('owner','')}">
 <input name=address placeholder="Address" value="{s.get('address','')}">
 <input name=cp placeholder="CP no. 09..." inputmode=tel value="{s.get('cp','')}">
 <select name=day>{opts}</select>
 <select name=status><option>Wala pa</option><option>Visited</option><option>Naka-order</option></select>
 <button>Save</button></form>'''
@app.route('/')
def home():
 q=request.args.get('q','');day=request.args.get('day','')
 c=db();rows=c.execute('SELECT * FROM stores WHERE (name LIKE ? OR code LIKE ? OR owner LIKE ? OR address LIKE ?) AND (?="" OR day=?) ORDER BY day,name',(f'%{q}%',f'%{q}%',f'%{q}%',f'%{q}%',day,day)).fetchall();c.close()
 h=CSS+'<h2>Rota Schedule</h2><div id=clock></div><script>setInterval(()=>clock.textContent=new Date().toLocaleString(),1000)</script><a class=btn href=/add>+ Add Tindahan</a>'
 h+=f'<form><input name=q placeholder="Search..." value="{q}"><select name=day><option value="">Tanan adlaw</option>'+''.join(f'<option {"selected" if day==d else ""}>{d}</option>' for d in DAYS)+'</select><button>Search</button></form>'
 for r in rows:
  h+=f'''<div class=card><b>{r['name']}</b> ({r['code']})<br>{r['owner']}<br>{r['address']}<br>{r['cp']}<br>{r['day']} - {r['status']}<br>{r['updated_at']}<br>
  <form method=post action="/timein/{r['id']}"><button>TIME IN</button></form><a class=btn href="tel:{r['cp']}">Call</a><a class=btn href="sms:{r['cp']}">Text</a>
  <a class="btn edit" href="/edit/{r['id']}">Edit</a>
  <form method=post action="/delete/{r['id']}" onsubmit="return confirm('Delete?')" style="display:inline"><button class="btn del" style="width:auto">Delete</button></form></div>'''
 c=db();c.execute('CREATE TABLE IF NOT EXISTS visits(id INTEGER PRIMARY KEY,store_id INTEGER,start_at TEXT,end_at TEXT)');vs=c.execute('SELECT v.*,s.name,CAST((julianday(COALESCE(v.end_at,datetime(\'now\',\'localtime\')))-julianday(v.start_at))*1440 AS INTEGER) mins FROM visits v JOIN stores s ON s.id=v.store_id ORDER BY v.id DESC LIMIT 20').fetchall();c.close()
 h+='<h3>Visit History</h3>'
 for v in vs:
  h+=f"<div class=card><b>{v['name']}</b><br>Start: {v['start_at']}<br>End: {v['end_at'] or 'ONGOING'}<br>Duration: {v['mins']} min</div>"
 return h
@app.route('/add',methods=['GET','POST'])
def add():
 if request.method=='POST':
  f=request.form;c=db();c.execute('INSERT INTO stores(name,code,owner,address,cp,day,status,updated_at) VALUES(?,?,?,?,?,?,?,datetime(\'now\',\'localtime\'))',(f['name'],f['code'],f['owner'],f['address'],f['cp'],f['day'],f['status']));c.commit();c.close();return redirect('/')
 return CSS+'<h2>Add Tindahan</h2>'+form()
@app.route('/edit/<int:id>',methods=['GET','POST'])
def edit(id):
 c=db();s=c.execute('SELECT * FROM stores WHERE id=?',(id,)).fetchone()
 if request.method=='POST':
  f=request.form;c.execute('UPDATE stores SET name=?,code=?,owner=?,address=?,cp=?,day=?,status=?,updated_at=datetime(\'now\',\'localtime\') WHERE id=?',(f['name'],f['code'],f['owner'],f['address'],f['cp'],f['day'],f['status'],id));c.commit();c.close();return redirect('/')
 c.close();return CSS+'<h2>Edit</h2>'+form(dict(s))
@app.route('/delete/<int:id>',methods=['POST'])
def delete(id):
 c=db();c.execute('DELETE FROM stores WHERE id=?',(id,));c.commit();c.close();return redirect('/')

@app.route('/timein/<int:id>',methods=['POST'])
def timein(id):
 c=db();c.execute('CREATE TABLE IF NOT EXISTS visits(id INTEGER PRIMARY KEY,store_id INTEGER,start_at TEXT,end_at TEXT)')
 c.execute("UPDATE visits SET end_at=datetime('now','localtime') WHERE end_at IS NULL")
 c.execute("INSERT INTO visits(store_id,start_at) VALUES(?,datetime('now','localtime'))",(id,))
 c.execute("UPDATE stores SET status='Visited' WHERE id=?",(id,));c.commit();c.close();return redirect('/')
app.run(host='127.0.0.1',port=5000)
