from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]/'dist'
class Check(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=set();self.headings=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='h1':self.headings+=1
  if 'id' in d:self.ids.add(d['id'])
  for k in ('src','href'):
   if k in d:self.links.append(d[k])
def dest(link,base):
 u=urlsplit(link)
 if u.scheme or u.netloc:return None
 if not u.path:return base
 t=ROOT/u.path.lstrip('/') if u.path.startswith('/') else base.parent/u.path
 if t.is_dir():t=t/'index.html'
 return t
required_routes=('privacy','terms','methodology','medical-disclaimer','ai-usage')
for route in required_routes:
 assert (ROOT/route/'index.html').is_file(), f'Missing required page: {route}'
pages=list(ROOT.rglob('index.html'))
for p in pages:
 c=Check();c.feed(p.read_text())
 assert c.headings==1, (p,c.headings)
 assert 'main' in c.ids,p
 for route in required_routes:
  assert f'/{route}/' in c.links, (p,route,'missing shared footer link')
 for link in c.links:
  target=dest(link,p)
  if target:
   assert target.exists(),(p,link,target)
   u=urlsplit(link)
   if u.fragment and target.suffix=='.html':
    other=Check();other.feed(target.read_text())
    assert u.fragment in other.ids,(p,link)
 print(f'PASS {p.relative_to(ROOT)}')
print(f'{len(pages)} pages: all internal assets, links and anchors resolve.')
