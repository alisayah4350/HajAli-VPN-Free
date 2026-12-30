"""Build a small subscription from explicitly public VLESS shares only."""
from statistics import median
import base64, concurrent.futures, ipaddress, json, os, pathlib, re, socket, subprocess, tempfile, time, uuid
from urllib.parse import urlsplit,parse_qsl,urlencode,quote
from urllib.request import urlopen
from pathlib import Path
ROOT='https://raw.githubusercontent.com/morpheusadam/v2ray-config/main/subs/bundles/'
XR=os.environ.get('XRAY','xray')
def decode(line):
    u=urlsplit(line.strip())
    q=dict(parse_qsl(u.query))
    host=str(ipaddress.IPv4Address(u.hostname))
    if not ipaddress.ip_address(host).is_global or u.scheme!='vless' or u.password is not None or not u.port: return
    uid=str(uuid.UUID(u.username))
    if q.get('security')!='reality' or q.get('type','tcp') not in ('tcp','raw'):return
    if q.get('flow','') not in ('','xtls-rprx-vision') or q.get('encryption','none')!='none':return
    sni=q['sni'].lower()
    if not re.fullmatch(r'[a-z0-9.-]{3,200}',sni) or not re.fullmatch('[a-zA-Z0-9_-]{43}',q['pbk']): return
    sid=q.get('sid','')
    if not re.fullmatch('(?:[a-fA-F0-9]{2}){0,8}',sid):return
    opts=dict(security='reality',type='tcp',encryption='none',sni=sni,pbk=q['pbk'],sid=sid,fp='chrome')
    if q.get('flow'):opts['flow']=q['flow']
    return host,u.port,uid,opts
def load():
    items={}
    for name in ['verified-iran','top','verified-lite']:
        try:
            with urlopen(ROOT+name+'.txt',timeout=30) as r: b=r.read(500000)
            if b'://' not in b:b=base64.b64decode(b+b'===')
            for line in b.decode().splitlines():
                try:
                    a=decode(line)
                    if a:items.setdefault(a[0],a)
                except (ValueError,TypeError,KeyError,AttributeError):pass
        except Exception as e:print(name,type(e).__name__)
    candidates=list(items.values())[:48]
    if Path('sub.txt').exists():
        for line in base64.b64decode(Path('sub.txt').read_bytes()).decode().splitlines():
            old=decode(line)
            if old and old not in candidates:candidates.append(old)
    return candidates
def probe(a, detailed=False):
    host,port,uid,q=a
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        p=sock.getsockname()[1]
    user=dict(id=uid,encryption='none',flow=q.get('flow',''))
    stream=dict(network='tcp',security='reality',realitySettings=dict(serverName=q['sni'],publicKey=q['pbk'],shortId=q['sid'],fingerprint='chrome'))
    config=dict(inbounds=[dict(listen='127.0.0.1',port=p,protocol='socks',settings=dict(auth='noauth'))],outbounds=[dict(protocol='vless',settings=dict(address=host,port=port,**user),streamSettings=stream)])
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'test.json'
        path.write_text(json.dumps(config))
        log=open(Path(d)/'xray.log','wb')
        proc=subprocess.Popen([XR,'run','-c',str(path)],stdout=log,stderr=subprocess.STDOUT,env={k:v for k,v in os.environ.items() if k in ['PATH','SystemRoot','SYSTEMROOT','TEMP','TMP','HOME']})
        try:
            deadline=time.monotonic()+6
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    print('Xray exited',proc.returncode)
                    return
                try:
                    with socket.create_connection(('127.0.0.1',p),timeout=.5) as ready:
                        ready.sendall(bytes([5,1,0]))
                        if ready.recv(2)==bytes([5,0]):break
                except OSError:
                    if time.monotonic()>deadline:
                        print('Xray startup timeout')
                        return
                    time.sleep(.1)
            else:
                print('SOCKS handshake timeout')
                return
            times=[]
            tests=[('https://www.gstatic.com/generate_204','204'),('https://www.cloudflare.com/cdn-cgi/trace','200')]
            if detailed:tests.append(('https://speed.cloudflare.com/__down?bytes=250000','200'))
            for url,code in tests:
                res=subprocess.run(['curl','-q','--noproxy','','--proxy',f'socks5h://127.0.0.1:{p}','-sS','--connect-timeout','12','--max-time','22','-o',os.devnull,'-w','%{http_code} %{time_total} %{size_download} dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect}',url],capture_output=True,text=True)
                if res.returncode or not res.stdout.startswith(code+' '):
                    print(f"Failed {urlsplit(url).hostname} curl {res.returncode} {res.stdout.strip()} {res.stderr.strip()[:250]}",flush=True)
                    return
                if url==tests[-1][0] and detailed and res.stdout.split()[2]!="250000":return
                times.append(float(res.stdout.split()[1]))
            return times
        finally:
            proc.terminate()
            try:proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            log.close()
            lines=(Path(d)/'xray.log').read_text(errors='replace').splitlines()
            for line in [l for l in lines if re.search('error|failed|warning|timeout|invalid',l,re.I) and 'core: Xray' not in l]:
                for secret in (uid,q['pbk'],host,q['sni']):
                    line=line.replace(secret,'[redacted]')
                print('Xray:',line[:1500],flush=True)
def share(a,i):
    host,port,uid,q=a
    return f'vless://{uid}@{host}:{port}?'+urlencode(q)+'#'+quote('Primary' if i==0 else f'Backup-{i:02}')
def assess(a):
    rounds=[]
    for _ in range(3):
        t=probe(a,True)
        if not t:return
        rounds.append(t)
    latency=[sum(t[:2]) for t in rounds]
    download=[t[2] for t in rounds]
    # Penalize slow tails as well as median transfer and request time.
    score=median(latency)+median(download)+0.25*(max(latency)+max(download))
    return score,a

def select(results):
    chosen=[]
    seen=set()
    for score,a in sorted(results,key=lambda x:x[0]):
        if a[0] in seen:continue
        seen.add(a[0])
        chosen.append((score,a))
        if len(chosen)==7:return chosen
    return []

def main():
    items=load()
    print('Candidates',len(items),flush=True)
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        passed=[a for a,t in zip(items,pool.map(probe,items)) if t]
        print('Screened successfully',len(passed),flush=True)
        results=[r for r in pool.map(assess,passed) if r]
    best=select(results)
    print('Repeated passes',len(results),'selected scores',[round(x[0],3) for x in best],flush=True)
    if not best:
        raise SystemExit('Insufficient repeated passes. Previous files untouched.')
    rows=[share(a,i) for i,(_,a) in enumerate(best)]
    assert all(decode(line)==a for line,(_,a) in zip(rows,best))
    for name,lines in [('sub',rows),('primary',rows[:1]),('backup',rows[1:2])]:
        Path(name+'.txt').write_bytes(base64.b64encode(('\n'.join(lines)+'\n').encode())+b'\n')
if __name__=='__main__':main()
