"""Add room and board comparisons to the main Atom feed and sitemap without replacing other items."""
from xml.etree import ElementTree as ET
from html import escape as h
from .model import name,words,origin,sound,stamp,language,DOCS,text
import re
def attach():
    urls=[origin(k) for k in name]
    def ids(src,q):
        keys=[e.text for e in ET.fromstring(src).findall(q)]
        assert len(keys)==len(set(keys))
        return keys
    feed=DOCS/'studies.xml'
    contents=feed.read_text()
    keys=ids(contents,'{*}entry/{*}id')
    if not set(urls)<=set(keys):
        assert set(urls).isdisjoint(keys)
        row=''
        for k in words:
            w=text(k)
            address=origin(k)
            title=h(w['title'])+' | CatCasa'
            desc=h(w['intro'])
            page=sound(k).read_text()
            assert f'<title>{title}</title>' in page and desc in page
            row+=f'''<entry xml:lang="{language(k)}">
<id>{address}</id>
<title>{title}</title>
<link rel="alternate" type="text/html" href="{address}"/>
<updated>{stamp}</updated>
<published>{stamp}</published>
<summary>{desc}</summary>
</entry>
'''
        i=contents.index('<entry ')
        latest=max(stamp,ET.fromstring(contents).findtext('{*}updated'))
        changed=re.sub(r'<updated>[^<]+</updated>',f'<updated>{latest}</updated>',contents[:i],count=1)+row+contents[i:]
        assert ids(changed,'{*}entry/{*}id')==urls+keys
        feed.write_text(changed)
    sm=DOCS/'sitemap.xml'
    source=sm.read_text()
    keys=ids(source,'{*}url/{*}loc')
    if not set(urls)<=set(keys):
        assert set(keys).isdisjoint(urls)
        rows=''.join(f'<url><loc>{u}</loc></url>\n'for u in urls)
        update=source.replace('</urlset>',rows+'</urlset>')
        assert ids(update,'{*}url/{*}loc')==keys+urls
        sm.write_text(update)
    return urls
if __name__=='__main__':print(len(attach()))
