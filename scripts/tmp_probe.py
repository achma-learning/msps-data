
import subprocess,re,concurrent.futures as cf
U="""https://drh.sante.gov.ma/ http://ensp.sante.gov.ma/ http://ensp.sante.gov.ma/CDS/memoires_ant/Pages/default.aspx http://cds.ensp.ac.ma/ http://ensp.ac.ma/ http://ispits.sante.gov.ma/ISPITS/Pages/default.aspx http://cnts.sante.gov.ma/ http://inh.sante.gov.ma/ https://inh.ma/ https://inh.ma/?page_id=103 https://inh.ma/?page_id=148 https://ammps.sante.gov.ma/ https://dmp.sante.gov.ma/ https://www.ammps.gov.ma/ http://dmp.sante.gov.ma/onmps/web/alerte https://application.sante.gov.ma/cnom/index.aspx https://www.pasteur.ma/ http://www.ramed.ma/ https://cartesanitaire.sante.gov.ma/ https://www.gst-rsk.ma/ https://gst-tta.ma/ https://gst-fm.ma/ https://gst-cs.ma/ https://gst-sm.ma/ https://gst-lsh.ma/ https://gst-ms.ma/ https://gst-oriental.ma/ http://www.cnom-medecins.ma/ https://onmd.ma/accueil https://www.chikayasante.ma/hc/fr https://vigiup.ammps.gov.ma/vigiup/ https://vigiflow-eforms.who-umc.org/ma/medicaments https://vigiflow-eforms.who-umc.org/ma/vaccin http://www.mawiidi.ma/""".split()
def f(u):
    r=subprocess.run(["curl","-sSL","-m","30","-A","Mozilla/5.0","-w","\n@@%{http_code} %{size_download} %{url_effective}",u],capture_output=True)
    o=r.stdout.decode("utf-8","ignore"); b,_,w=o.rpartition("\n@@")
    t=re.search(r"<title[^>]*>(.*?)</title>",b,re.S|re.I)
    return f"PROBE {u} => {w} | {(t.group(1).strip() if t else '')[:90]} | {r.stderr.decode()[:90].strip()}\n   "+" ".join(sorted(set(re.findall(r'href="([^"#]+)"',b)))[:60])
with cf.ThreadPoolExecutor(12) as ex:
    for x in ex.map(f,U): print(x,flush=True)
