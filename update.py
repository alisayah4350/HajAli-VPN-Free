"""Build a small subscription from explicitly public VLESS shares only."""
from statistics import median
import hashlib, base64, concurrent.futures, ipaddress, json, os, pathlib, re, socket, subprocess, tempfile, time, uuid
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
            if detailed:
                tests.extend([('https://speed.cloudflare.com/__down?bytes=250000','200'),
                              ('https://speed.cloudflare.com/__up','200')])
            for url,code in tests:
                upload=url.endswith('__up')
                extra=['-H','Content-Type: application/octet-stream','--data-binary','@-'] if upload else []
                res=subprocess.run(['curl','-q','--noproxy','','--proxy',f'socks5h://127.0.0.1:{p}','-sS','--connect-timeout','12','--max-time','22','-o',os.devnull,'-w','%{http_code} %{time_total} %{size_download} %{size_upload} local_dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect}',*extra,url],input='x'*100000 if upload else None,capture_output=True,text=True)
                if res.returncode or not res.stdout.startswith(code+' '):
                    print(f"Failed {urlsplit(url).hostname} curl {res.returncode} {res.stdout.strip()} {res.stderr.strip()[:250]}",flush=True)
                    return
                if upload and res.stdout.split()[3]!='100000':return
                if '__down' in url and res.stdout.split()[2]!='250000':return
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
def quality(rounds):
    good=[r for r in rounds if r]
    if not good:return 0
    elapsed=[sum(r) for r in good]
    stability=min(elapsed)/max(elapsed)
    latency=median((r[0]+r[1])/2 for r in good)
    down=median(2/r[2] for r in good)
    up=median(.8/r[3] for r in good)
    return (30*len(good)/len(rounds)+25*stability+20*down/(down+4)
            +15/(1+latency/.5)+10*up/(up+2))

def assess(a):
    rounds=[probe(a,True) for _ in range(3)]
    score=quality(rounds)
    # A perfect success rate is also a publication requirement.
    if all(rounds) and score>=60:
        return score,a

def identity(a):
    return hashlib.sha256(share(a,0).encode()).hexdigest()

def recent_preferences():
    path=Path('route-priority.json')
    if not path.exists():return [],set()
    data=json.loads(path.read_text())
    if not 0<=time.time()-data['observed']<=48*3600:return [],set()
    return data['order'],set(data['unreachable'])

def select(results,old,order=(),unreachable=()):
    # Each entry here has already passed every remote check this run.
    if unreachable:results=[r for r in results if identity(r[1]) not in unreachable]
    priorities={key:i for i,key in enumerate(order)}
    def key(r):
        return (priorities.get(identity(r[1]),len(order)), -r[0]) if order else (0,-r[0])

    ranked=sorted(results,key=key)
    kept=list({r[1][0]:r for r in reversed(ranked) if r[1] in old}.values())
    def available(r):
        return all(r[1][0]!=k[1][0] for k in kept)
    for r in ranked:
        if len(kept)>=7:break
        if available(r):kept.append(r)
    if len(kept)!=7:return []
    # Promote fresh field-tested entries before comparing runner-only scores.
    for r in ranked:
        if not order or key(r)[0]==len(order):break
        worst=max(kept,key=key)
        if available(r) and key(r)<key(worst):
            kept.remove(worst)
            kept.append(r)
    for _ in range(2):
        incumbents=[k for k in kept if k[1] in old and key(k)[0]==len(order)]
        if not incumbents:break
        weakest=min(incumbents,key=lambda k:k[0])
        better=next((r for r in ranked if available(r) and r[0]>=weakest[0]+3),None)
        if not better:break
        kept.remove(weakest)
        kept.append(better)
    return sorted(kept,key=key)

def preserves_routes(best,protected):
    return all(any(a==x for _,x in best) for a in protected)

def main():
    old=[decode(l) for l in base64.b64decode(Path('sub.txt').read_bytes()).decode().splitlines()]
    assert len(old)==7 and all(old) and len({a[0] for a in old})==7
    items=load()
    print('Candidates',len(items),flush=True)
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        passed=[a for a,t in zip(items,pool.map(probe,items)) if t]
        print('Screened successfully',len(passed),flush=True)
        results=[r for r in pool.map(assess,passed) if r]
        order,blocked=recent_preferences()
        protected=[a for a in old if identity(a) in order]
        missed=[a for a in protected if not any(a==x for _,x in results)]
        if missed:
            print('Retrying full qualification for',len(missed),'preferred entries',flush=True)
            results.extend(r for r in pool.map(assess,missed) if r)
    best=select(results,old,order,blocked)
    if not preserves_routes(best,protected):
        raise SystemExit('Insufficient validated replacements. Holding the previous field-tested subscription.')
    print('Repeated passes',len(results),'selected scores',[round(x[0],3) for x in best],
          'retained',sum(a in old for _,a in best),flush=True)
    if not best:
        raise SystemExit('Insufficient repeated passes. Previous files untouched.')
    rows=[share(a,i) for i,(_,a) in enumerate(best)]
    assert all(decode(line)==a for line,(_,a) in zip(rows,best))
    for name,lines in [('sub',rows),('primary',rows[:1]),('backup',rows[1:2])]:
        Path(name+'.txt').write_bytes(base64.b64encode(('\n'.join(lines)+'\n').encode()))
if __name__=='__main__':main()
