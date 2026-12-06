import asyncio, json, os, secrets, time
import httpx
from fastapi import APIRouter, HTTPException, Request
router=APIRouter(prefix='/api/v1/spark')
MODELS={'qwen4-35b-uncensored','minimax-m2.7-uncensored'}

def auth(request):
    token=os.getenv('DGX_WIDGET_ADMIN_TOKEN','')
    if not token or not secrets.compare_digest(request.headers.get('authorization',''),'Bearer '+token):
        raise HTTPException(403,'Admin authorization required')

@router.post('/benchmark')
async def benchmark(request:Request):
    auth(request)
    body=await request.json(); model=body.get('model')
    if model not in MODELS: raise HTTPException(400,'Unknown model')
    async with httpx.AsyncClient(timeout=180,trust_env=False) as c:
        try:
            status=(await c.get('http://127.0.0.1:8090/status',timeout=5)).json()
            if status.get('busy') or status.get('active_model')!=model: raise HTTPException(409,'Select an idle model first')
            start=time.monotonic(); first=None; timings=None; usage=None
            async with c.stream('POST','http://127.0.0.1:8090/v1/chat/completions',json={'model':model,'messages':[{'role':'user','content':'Explain how computer memory works in 200 words.'}],'max_tokens':128,'temperature':0,'stream':True,'stream_options':{'include_usage':True}}) as r:
                r.raise_for_status()
                async for line in r.aiter_lines():
                    if not line.startswith('data:'): continue
                    raw=line[5:].strip()
                    if raw=='[DONE]': break
                    obj=json.loads(raw)
                    for choice in obj.get('choices',[]):
                        delta=choice.get('delta',{})
                        if first is None and (delta.get('content') or delta.get('reasoning_content')): first=time.monotonic()
                    timings=obj.get('timings') or timings; usage=obj.get('usage') or usage
            return {'model':model,'ttft_ms':round((first-start)*1000) if first else None,'elapsed_s':round(time.monotonic()-start,2),'timings':timings,'usage':usage}
        except (httpx.HTTPError,ValueError) as e: raise HTTPException(502,'Benchmark backend failed') from e

@router.post('/service-action')
async def service_action(request:Request):
    auth(request); body=await request.json()
    # Never manipulate inference/RPC or manager services outside the manager lock.
    if body.get('service')!='nvidia-dgx-telemetry.service' or body.get('action') not in ('start','stop','restart') or body.get('node') not in ('spark-eb47','spark-e85c'):
        raise HTTPException(400,'Service/action not allowed')
    args=['/usr/bin/sudo','-n','/usr/bin/systemctl',body['action'],body['service']]
    if body['node']=='spark-e85c': args=['/usr/bin/ssh','-o','BatchMode=yes','-o','ConnectTimeout=3','akra@10.10.10.2']+args
    p=await asyncio.create_subprocess_exec(*args,stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
    try: await asyncio.wait_for(p.wait(),20)
    except asyncio.TimeoutError:
        p.kill(); await p.wait(); raise HTTPException(504,'Command timed out; check status')
    if p.returncode: raise HTTPException(503,'Service command failed; check sudo permissions')
    return {'status':'ok'}
