"""Read-only Linux probe; runs locally or through SSH, no third-party packages."""
import glob
import json
import os
import socket
import subprocess
import time
from pathlib import Path

def read(p):
    try: return Path(p).read_text().strip()
    except OSError: return ''

def num(p, scale=1):
    try: return float(read(p))/scale
    except ValueError: return None

def cmd(*args):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return ''

def cpu():
    return {r[0]: list(map(int,r[1:9])) for l in read('/proc/stat').splitlines() if (r:=l.split())[0].startswith('cpu')}

def counters():
    return {p.name: {k:num(p/'statistics'/k) for k in ('rx_bytes','tx_bytes','rx_errors','tx_errors','rx_dropped','tx_dropped')} for p in Path('/sys/class/net').iterdir() if p.name!='lo'}

def rdma_sample():
    return {p: {k:num(p+'/counters/'+k) for k in ('port_rcv_data','port_xmit_data')} for p in glob.glob('/sys/class/infiniband/*/ports/*')}

def disks():
    return {r[2]: [int(x) for x in r[3:]] for line in read('/proc/diskstats').splitlines() if len(r:=line.split())>=14 and r[2].startswith('nvme') and not Path('/sys/class/block/'+r[2]+'/partition').exists()}

def rate(a,b,scale,dt):
    return (b-a)*scale/dt if a is not None and b is not None and b>=a and dt>0 else None

def pressure():
    return {r[0]: {k:float(v) for x in r[1:] for k,v in [x.split('=')]} for line in read('/proc/pressure/memory').splitlines() if (r:=line.split())}

def vmstat():
    return {k:int(v) for line in read("/proc/vmstat").splitlines() if len(parts:=line.split())==2 for k,v in [parts]}

def collect():
    va=vmstat()
    a=cpu(); n=counters(); ra=rdma_sample(); da=disks(); start=time.monotonic(); time.sleep(.25); vb=vmstat(); b=cpu(); m=counters(); rb=rdma_sample(); db=disks(); dt=time.monotonic()-start
    loads={}
    for k,v in b.items():
        if k not in a: continue
        d=[x-y for x,y in zip(v,a[k])]; total=sum(d)
        loads[k]=round(100*(total-d[3]-d[4])/total,1) if total>0 else None
    mem={l.split(':')[0]:int(l.split()[1]) for l in read('/proc/meminfo').splitlines() if len(l.split())>=2}
    total=mem['MemTotal']; avail=mem['MemAvailable']
    sensors=[{'name':read(p+'/type'),'value':num(p+'/temp',1000)} for p in glob.glob('/sys/class/thermal/thermal_zone*')]
    for p in glob.glob('/sys/class/hwmon/hwmon*'):
        for f in glob.glob(p+'/temp*_input')+glob.glob(p+'/fan*_input'):
            sensors.append({'name':read(p+'/name')+' '+(read(f.replace('_input','_label')) or Path(f).stem),'value':num(f,1000 if '/temp' in f else 1),'unit':'°C' if '/temp' in f else 'RPM'})
    fields='name,pstate,utilization.gpu,utilization.memory,temperature.gpu,temperature.gpu.tlimit,power.draw,module.power.draw.average,clocks.current.graphics,clocks.current.sm,clocks.current.memory,clocks_event_reasons.sw_power_cap,clocks_event_reasons.hw_thermal_slowdown,clocks_event_reasons.sw_thermal_slowdown,clocks_event_reasons.hw_power_brake_slowdown'
    import csv
    gpu=[]
    for row in csv.reader(cmd('nvidia-smi','--query-gpu='+fields,'--format=csv,noheader,nounits').splitlines()):
        if len(row)!=len(fields.split(',')): continue
        def val(s):
            try:return float(s)
            except ValueError:return None if s.strip() in ('[N/A]','N/A','[Not Supported]') else s.strip()
        gpu.append(dict(zip(fields.split(','),[row[0].strip()]+[val(x) for x in row[1:]])))
    network=[]
    for k,v in m.items():
        p=Path('/sys/class/net')/k
        network.append({'name':k,'state':read(p/'operstate'),'speed_mbps':num(p/'speed') if (num(p/'speed') or 0)>0 else None,'rx_gbps':max(0,(v['rx_bytes']-n[k]['rx_bytes'])*8/dt/1e9) if k in n and v['rx_bytes'] is not None and n[k]['rx_bytes'] is not None else None,'tx_gbps':max(0,(v['tx_bytes']-n[k]['tx_bytes'])*8/dt/1e9) if k in n and v['tx_bytes'] is not None and n[k]['tx_bytes'] is not None else None,**v})
    rdma=[]
    for p in glob.glob('/sys/class/infiniband/*/ports/*'):
        rdma.append({'name':p.split('/')[-3]+'/'+p.split('/')[-1],'state':read(p+'/state'),'rate':read(p+'/rate'),'link_layer':read(p+'/link_layer'),'counters':{Path(f).name:num(f) for f in glob.glob(p+'/counters/*')}})
    for r in rdma:
        p=next((p for p in rb if p.split('/')[-3]+'/'+p.split('/')[-1]==r['name']),None)
        for direction,key in [('rx','port_rcv_data'),('tx','port_xmit_data')]:
            r[direction+'_gbps']=rate(ra.get(p,{}).get(key),rb.get(p,{}).get(key),32/1e9,dt)
    io=[{'name':k,'read_mbps':rate(da[k][2],v[2],512/1e6,dt),'write_mbps':rate(da[k][6],v[6],512/1e6,dt),'read_iops':rate(da[k][0],v[0],1,dt),'write_iops':rate(da[k][4],v[4],1,dt)} for k,v in db.items() if k in da]
    vm=dict(line.split() for line in read('/proc/vmstat').splitlines() if len(line.split())==2)
    extra={'swap_in_mbps':rate(va.get('pswpin'),vb.get('pswpin'),os.sysconf('SC_PAGE_SIZE')/1e6,dt),'swap_out_mbps':rate(va.get('pswpout'),vb.get('pswpout'),os.sysconf('SC_PAGE_SIZE')/1e6,dt),'swap_total':mem.get('SwapTotal',0)/1048576,'swap_used':(mem.get('SwapTotal',0)-mem.get('SwapFree',0))/1048576,'pressure':pressure(),'oom_kill':int(vm['oom_kill']) if 'oom_kill' in vm else None}
    frequencies={Path(p).parts[-3]:num(p,1000) for p in glob.glob('/sys/devices/system/cpu/cpu[0-9]*/cpufreq/scaling_cur_freq')}
    disk=os.statvfs('/'); size=disk.f_blocks*disk.f_frsize; free=disk.f_bavail*disk.f_frsize
    services={s:cmd('systemctl','is-active',s) or 'unknown' for s in (('qwen4.service','dgx-rpc.service','model-manager.service','dgx-api.service','nvidia-dgx-telemetry.service') if socket.gethostname()=='spark-eb47' else ('qwen.service','dgx-rpc.service','nvidia-dgx-telemetry.service'))}
    services['open-webui']=cmd('docker','inspect','--format','{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}','open-webui') or 'unknown'
    return {'hostname':socket.gethostname(),'timestamp':time.time(),'cpu':loads,'frequencies':frequencies,'memory_extra':extra,'disk_io':io,'memory':{'total':total/1048576,'available':avail/1048576,'used':(total-avail)/1048576,'percent':100*(total-avail)/total},'gpu':gpu,'sensors':sensors,'network':network,'rdma':rdma,'storage':{'total':size/1e9,'available':free/1e9},'services':services,'uptime':num_uptime()}

def num_uptime():
    return float(read('/proc/uptime').split()[0])

if __name__=='__main__': print(json.dumps(collect(),allow_nan=False))
