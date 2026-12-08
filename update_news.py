import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET, re, html
from pathlib import Path
from email.utils import parsedate_to_datetime
p=Path(__file__).parent
old=json.loads((p/'news.json').read_text())
def clean(s):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',s or '')).split())
for i,q in enumerate(json.loads((p/'sources.json').read_text())):
    try:
        url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:30d','hl':'fr','gl':'DZ','ceid':'DZ:fr'})
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=25) as r: root=ET.fromstring(r.read())
        items=[]
        for x in root.findall('./channel/item')[:5]:
            title=x.findtext('title',''); source=x.findtext('source',''); desc=clean(x.findtext('description',''))
            # Google News descriptions usually repeat headlines, not article summaries.
            summary=desc[:450] if desc and title.split(' - ')[0] not in desc and len(desc)>100 else ''
            items.append({'title':title,'url':x.findtext('link',''),'source':source,'date':parsedate_to_datetime(x.findtext('pubDate')).date().isoformat(),'summary':summary})
        if items: old[str(i)]=items
    except Exception as e: print(i,e)
(p/'news.json').write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
