import os, sqlite3, json, time
from pathlib import Path
DB=Path(os.getenv('DGX_WIDGET_HISTORY',str(Path.home()/'.local/state/dgx-widget/history.sqlite3')))
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10)
    c.execute('PRAGMA journal_mode=WAL')
    c.execute('CREATE TABLE IF NOT EXISTS samples (ts REAL PRIMARY KEY, payload TEXT NOT NULL)')
    return c
def save(s):
    nodes=[]
    for n in s['nodes']:
        g=(n.get('gpu') or [{}])[0]
        nodes.append(dict(hostname=n.get('hostname'),cpu=n.get('cpu',{}),memory=n.get('memory',{}).get('percent'),gpu=g.get('utilization.gpu'),power=g.get('power.draw'),temperature=g.get('temperature.gpu'),rdma=n.get('rdma',[]),disk=n.get('disk_io',[])))
    with connect() as c:
        c.execute('INSERT OR IGNORE INTO samples VALUES (?,?)',(s['timestamp'],json.dumps({'timestamp':s['timestamp'],'nodes':nodes,'performance':s['model'].get('performance')})))
        c.execute('DELETE FROM samples WHERE ts < ?',(time.time()-604800,))
def load(minutes):
    step=max(1,minutes*60//600)
    with connect() as c:
        rows=c.execute('SELECT payload FROM samples WHERE ts >= ? GROUP BY CAST(ts / ? AS INTEGER) ORDER BY ts',(time.time()-minutes*60,step)).fetchall()
    return [json.loads(r[0]) for r in rows]
