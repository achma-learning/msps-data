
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
pages={}
def listing(path,n):
    s=[]
    for i in range(1,n+1):
        u=f"{B}/{path}"+(f"?page={i}" if i>1 else "")
        for h in hrefs(get(u),u):
            if re.search(r"/(alertes-et-rappels|notes-information-vigilances|note-information|communiques-presse)/[^?#]+$",h) and h not in s: s.append(h)
    return s
L={"notes":listing("notes-information-vigilances",1),"alertes":listing("alertes-et-rappels",5),"info":listing("note-information",15)}
def detail(u):
    t=get(u); 
    if not t: return u,None
    T=re.search(r"<title>(.*?)</title>",t,re.S); D=re.search(r"\d\d/\d\d/20\d\d",re.sub(r"<[^>]+>"," ",t[t.find("<body"):]))
    H1=re.findall(r"<h1[^>]*>(.*?)</h1>",t,re.S)
    return u,{"title":html.unescape(T.group(1)).strip() if T else "","h1":[re.sub(r"<[^>]+>|\s+"," ",x).strip() for x in H1],"date":D.group(0) if D else "","files":[h for h in dict.fromkeys(hrefs(t,u)) if re.search(r"/uploads/(news|communiques|alert|note)[^\"]*\.(pdf|docx?|jpe?g|png)$",h,re.I)]}
allu=list(dict.fromkeys(L["notes"]+L["alertes"]+L["info"]))
with cf.ThreadPoolExecutor(4) as ex: det=dict(ex.map(detail,allu))
want=[f for u in L["notes"]+L["alertes"] if det.get(u) for f in det[u]["files"]]
for src in ["pages/notifier-un-effet-indesirable","reglementation/circulaires"]:
    t=get(f"{B}/{src}"); fs=[h for h in dict.fromkeys(hrefs(t,f"{B}/{src}")) if re.search(r"/uploads/(formulaires|textes-reglementaires/circulaires)/",h)]
    L[src]=fs; want+=fs
want+=[f"{B}/uploads/lignes-directrices/"+f for f in ["ld-bpo-20102026-1792579398.pdf","ligne-directrice-surveillance-post-commercialisation-medicaments-produits-sante-1-1782143882.pdf"]]
want.append("https://www.sante.gov.ma/Publications/Bullten_pidmiologique/BEH-G&IRA__Sem51-2026.pdf")
def dl(u):
    n=re.sub(r"[^\w.\-]+","_",unquote(u.rsplit("/",1)[-1])); p=O/n
    if not get(u.replace("&","%26") if "sante.gov.ma/Pub" in u else u,p): return u,None
    return u,{"file":n,"size":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
with cf.ThreadPoolExecutor(4) as ex: files=dict(ex.map(dl,dict.fromkeys(want)))
(O/"manifest.json").write_text(json.dumps({"lists":L,"details":det,"files":files},ensure_ascii=False,indent=1))
print(len(allu),"pages",len(files),"files")
sh=lambda c:subprocess.run(c,shell=True,check=True)
sh("git config user.name github-actions && git config user.email 41898282+github-actions[bot]@users.noreply.github.com && git add --sparse inbox && git commit -qm 'Inbox: files fetched from ammps.gov.ma and sante.gov.ma' && git push origin HEAD:claude/project-thread-nef9jp")
