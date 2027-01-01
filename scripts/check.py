"""Validate page structure, internal links, fragment anchors, and wayfinding."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.ids,self.links,self.headings=set(),[],0
        self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids,a
            self.ids.add(a['id'])
        if tag=='h1':self.headings+=1
        for key in ('href','src'):
            if key in a:self.links.append(a[key])
pages={p:Page(p) for p in root.rglob('*.html')}
for path,page in pages.items():
    assert page.headings==1 and 'main' in page.ids,path
    for url in page.links:
        u=urlsplit(url)
        if u.scheme or u.netloc:continue
        dest=root/u.path.lstrip('/') if u.path else path
        if dest.is_dir():dest=dest/'index.html'
        assert dest.is_file(),(path,url)
        if u.fragment:assert u.fragment in pages[dest].ids,(path,url)
for start,end in [('','/discover/'),('','/download/'),('discover','/security/'),('discover','/docs/#recovery'),('support','/docs/'),('support','/security/#report'),('about','/development/#roadmap'),('download','/development/#roadmap'),('experience','/discover/#experience'),('ecosystem','/discover/#ecosystem'),('development','/infrastructure/')]:
    assert end in pages[root/start/'index.html'].links,(start,end)
assert 'Nev Store' not in (root/'discover/index.html').read_text()
print(len(pages),'pages checked,',sum(len(p.links) for p in pages.values()),'references')
