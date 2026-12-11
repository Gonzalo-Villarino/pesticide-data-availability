from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
import json,hashlib,datetime
p=Path(__file__).resolve().parents[1];s=p/'01_Sources'
for d in ['02_Data','03_Tableau','04_Report','05_Code','06_Review']: (p/d).mkdir(exist_ok=True)
manifest=[]
def get(name,url):
 b=urlopen(url,timeout=60).read();(s/name).write_bytes(b);manifest.append(dict(file=name,url=url,sha256=hashlib.sha256(b).hexdigest(),retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat()));return b
params=[('lang','EN')]+[('geo',g) for g in ['CH','DE','ES','FR','IT','NL','PL']]+[('crops',c) for c in ['F1110','F1120','V4100','S0000','I4000']]+[('pesticid',c) for c in ['F','H','I']]
b=get('aei_pestuse.json','https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/aei_pestuse?'+urlencode(params));j=json.loads(b);print('Pesticide dimensions',j.get('size'),'values',len(j.get('value',{})))
for crop in ['apple','pear','carrot','strawberry','hop']:
 u='https://minoruses.eu/ajax/search_eumuda?'+urlencode({'action':'datatable_minor_major_crops','zone':'all','draw':1,'start':0,'length':500,'search[value]':crop})
 try:
  b=get('eumuda_'+crop+'.json',u);j=json.loads(b);print(crop,j.get('recordsFiltered'),str(j.get('data',[])[:1])[:800])
 except Exception as e:print(crop,str(e))
for name,u in [('eurostat_methodology.html','https://ec.europa.eu/eurostat/cache/metadata/en/aei_pestuse_esms.htm'),('eurostat_quality.html','https://ec.europa.eu/eurostat/cache/metadata/en/aei_pestuse_esqrs.htm'),('EUMUDA_User_Guide_2017.pdf','https://www.eumuda.eu/media/files/Users_guide_EUMUDA_rev_0.pdf')]:
 try:get(name,u)
 except Exception as e:print(name,e)
(s/'provenance.json').write_text(json.dumps(manifest,indent=2))
