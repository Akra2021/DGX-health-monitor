import asyncio
import json
import os
import sys
import time
from pathlib import Path
import httpx
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Request
import secrets
import re
from ..services import history as store
from collections import deque
history=deque(maxlen=1800)

router=APIRouter(prefix='/api/v1/spark')
PROBE=Path(__file__).parents[1]/'services'/'spark_probe.py'
cache=None
lock=asyncio.Lock()
async def node(remote=False):
    args=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=3',os.getenv('DGX_SPARK_PEER','akra@10.10.10.2'),'python3','-'] if remote else [sys.executable,str(PROBE)]
    p=None
    try:
        p=await asyncio.create_subprocess_exec(*args,stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
        out,err=await asyncio.wait_for(p.communicate(PROBE.read_bytes() if remote else None),12)
        if p.returncode: raise RuntimeError('Probe failed')
        return json.loads(out)
    except Exception as e:
        return {'hostname':'spark-e85c' if remote else 'spark-eb47','error':str(e) or type(e).__name__}
    finally:
        if p and p.returncode is None: p.kill(); await p.wait()

async def model():
    async with httpx.AsyncClient(timeout=3,trust_env=False) as c:
        async def get(url):
            try:
                r=await c.get(url); r.raise_for_status(); return r.json()
            except Exception: return None
        status,models=await asyncio.gather(get('http://127.0.0.1:8090/status'),get('http://127.0.0.1:8090/v1/models'))
        active=(status or {}).get('active_model')
        url={'qwen4-35b-uncensored':'http://127.0.0.1:8081','minimax-m2.7-uncensored':'http://10.10.10.2:8080'}.get(active)
        slots=await get(url+'/slots') if url else None
        slots=[{k:x.get(k) for k in ('id','n_ctx','is_processing','id_task','n_prompt_tokens','n_prompt_tokens_processed','n_prompt_tokens_cache')} for x in slots] if isinstance(slots,list) else None
        performance=await performance_log(active,slots)
        return {'performance':performance,'router':status,'models':(models or {}).get('data',[]),'slots':slots,'metrics':None}

async def performance_log(active,slots):
    if not active: return None
    args=['journalctl','-u','qwen4.service','-n','200','--since','10 minutes ago','--no-pager','-o','json']
    if active=='minimax-m2.7-uncensored':
        args=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=3',os.getenv('DGX_SPARK_PEER','akra@10.10.10.2'),"journalctl -u qwen.service -n 200 --since '10 minutes ago' --no-pager -o json"]
    p=None
    try:
        p=await asyncio.create_subprocess_exec(*args,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
        out,_=await asyncio.wait_for(p.communicate(),5)
        for line in reversed(out.decode(errors='replace').splitlines()):
            try:
                row=json.loads(line); msg=row.get('MESSAGE',''); m=re.search(r'task\s+(\d+).*?n_gen\s*=\s*(\d+).*?tg\s*=\s*([\d.]+).*?tg_3s\s*=\s*([\d.]+)',msg)
                if not m: continue
                task,count,avg,live=m.groups(); ts=int(row['__REALTIME_TIMESTAMP'])/1e6
                running=any(x.get('is_processing') and str(x.get('id_task'))==task for x in slots or [])
                return {'task':int(task),'generated':int(count),'average':float(avg),'live':float(live) if running and time.time()-ts<12 else None,'timestamp':ts,'model':active}
            except (ValueError,TypeError,KeyError): continue
    except Exception: pass
    finally:
        if p and p.returncode is None: p.kill(); await p.wait()
    return None

@router.get('/state')
async def state():
    global cache
    async with lock:
        if cache and time.monotonic()-cache[0]<2: return cache[1]
        a,b,m=await asyncio.gather(node(),node(True),model())
        result={'nodes':[a,b],'model':m,'timestamp':time.time()}
        cache=(time.monotonic(),result)
        history.append({"timestamp":result["timestamp"],"nodes":[{"hostname":n.get("hostname"),"cpu":n.get("cpu",{}).get("cpu")} for n in result["nodes"]]})
        await asyncio.to_thread(store.save,result)
        return result

@router.websocket('/stream')
async def stream(ws:WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json(await state()); await asyncio.sleep(2)
    except (WebSocketDisconnect,RuntimeError): pass

@router.get('/history')
async def get_history(minutes: int = 5):
    return await asyncio.to_thread(store.load,max(1,min(minutes,10080)))

@router.post('/select-model')
async def select_model(request: Request):
    token=os.getenv('DGX_WIDGET_ADMIN_TOKEN','')
    if not token or not secrets.compare_digest(request.headers.get('authorization',''),'Bearer '+token):
        raise HTTPException(403,'Admin authorization required')
    body=await request.json()
    if body.get('model') not in ('qwen4-35b-uncensored','minimax-m2.7-uncensored'):
        raise HTTPException(400,'Unknown model')
    async with httpx.AsyncClient(timeout=1200,trust_env=False) as c:
        try:
            r=await c.post('http://127.0.0.1:8090/admin/select-model',json={'model':body['model']})
            if r.status_code>=400: raise HTTPException(r.status_code,'Model manager rejected request')
            return r.json()
        except httpx.HTTPError: raise HTTPException(503,'Model manager unavailable')
