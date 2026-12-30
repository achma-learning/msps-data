
import subprocess,re,html,json,hashlib,concurrent.futures as cf
from pathlib import Path
from urllib.parse import quote,unquote,urljoin
B="https://www.ammps.gov.ma"
O=Path("inbox/2026-12-30-ammps");O.mkdir(parents=True,exist_ok=True)
def get(u,out=None):
    u=quote(unquote(u),safe=":/?=&%")
    r=subprocess.run(["curl","-sSL","--fail","--retry","2","-m","60","-A","Mozilla/5.0",u]+(["-o",str(out)] if out else []),capture_output=True)
    if r.returncode: print("ERR",u,r.stderr.decode()[:150]); return None
    return out or r.stdout.decode("utf-8","ignore")
hrefs=lambda t,base:[urljoin(base,html.unescape(h)) for h in re.findall(r'href="([^"]+)"',t or "")]
want=["https://www.ammps.gov.ma/uploads/news/note-information-oxymetrie-pouls-spo2-neonatologie-13-mai-2026.pdf","https://www.ammps.gov.ma/uploads/news/1790600883-1765812770-9614057.jpg","https://www.ammps.gov.ma/uploads/news/AMMPS-note relative à l'octroi des carnets.pdf"]
def dl(u):
    n=re.sub(r"[^\w.\-]+","_",unquote(u.rsplit("/",1)[-1])); p=O/n
    if not get(u.replace("&","%26") if "sante.gov.ma/Pub" in u else u,p): return u,None
    return u,{"file":n,"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
with cf.ThreadPoolExecutor(4) as ex: files=dict(ex.map(dl,dict.fromkeys(want)))
(O/"manifest2.json").write_text(json.dumps({"files":files},ensure_ascii=False,indent=1))
print(len(files),"files")
sh=lambda c:subprocess.run(c,shell=True,check=True)
sh("git config user.name github-actions && git config user.email 41898282+github-actions[bot]@users.noreply.github.com && git add --sparse inbox && git commit -qm 'Inbox: three notes to health professionals from ammps.gov.ma' && git push origin HEAD:claude/project-thread-nef9jp")
