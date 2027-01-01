import unittest
from datetime import date
from pathlib import Path
import tempfile,json
from xml.etree import ElementTree as ET
from .sitemap import fingerprint,update,LEDGER,NS,HOLD,SITE,DOCS

class PublicationDates(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root=Path(self.directory.name)
        self.path=self.root/'index.html'
        self.path.write_text('<a href="rows.csv" download>Data</a><script src="tool.js?v=2"></script>')
        (self.root/'rows.csv').write_text('city,room\n')
        (self.root/'tool.js').write_text('/* content */')
        self.ledger={'':dict(date='2026-12-19',revision='a'*40,sha256=fingerprint('',self.root)[0])}
        self.xml=f'<urlset xmlns="{NS[1:-1]}"><url><loc>{SITE}</loc></url></urlset>'
        self.day=date(2026,12,30)
    def test_dates_with_calendar(self):
        self.path.write_text('<a download href="times.ics">Calendar</a>')
        f=self.root/'times.ics'
        f.write_text('DTSTART:20270125T010000Z')
        rev,files=fingerprint('',self.root)
        self.assertEqual(files,['index.html','times.ics'])
        self.ledger['']['sha256']=rev
        self.assertIn('<lastmod>',self.run_on())
        f.write_text('DTSTART:20270126T010000Z')
        self.assertNotIn('<lastmod>',self.run_on())
    def run_on(self,data=None):
        return update(data or self.xml,self.ledger,self.root,self.day)
    def test_deployed(self):
        data=self.run_on()
        self.assertIn('<lastmod>2026-12-19</lastmod>',data)
        self.assertEqual(data,self.run_on(data))
        self.assertEqual(update(data,{},self.root,self.day),self.xml)
    def test_outdated(self):
        for name in ('index.html','rows.csv','tool.js'):
            with self.subTest(name=name):
                path=self.root/name
                saved=path.read_bytes()
                try:
                    path.write_bytes(saved+b'changed')
                    self.assertEqual(self.xml,self.run_on())
                finally:path.write_bytes(saved)
    def test_untrusted_date(self):
        for bad in ('2026-12-31','2026-1-5','2026-02-29'):
            with self.subTest(date=bad):
                self.ledger['']['date']=bad
                with self.assertRaises(ValueError):self.run_on()
    def test_url_and_layout(self):
        for data in (self.xml.replace(SITE,'https://example.org/'), self.xml.replace('</urlset>',f'<url><loc>{SITE}</loc></url></urlset>'), self.xml.replace('</url>','<extra>keep me</extra></url>')):
            with self.assertRaises(ValueError):self.run_on(data)
        for unsafe in ('/','../','index.html?x=2','%2e%2e/'):
            with self.assertRaises(ValueError):fingerprint(unsafe,self.root)
    def test_held_pages(self):
        for page in HOLD:
            self.ledger[page]=self.ledger['']
            doc=self.xml.replace(SITE,SITE+page)
            self.assertEqual(self.run_on(doc),doc)
    def test_public_output(self):
        data=(DOCS/'sitemap.xml').read_text(encoding='utf8')
        ledger=json.loads(LEDGER.read_bytes())
        self.assertEqual(data,update(data,ledger))
        locations={}
        for row in ET.fromstring(data):
            path=row.findtext(NS+'loc').removeprefix(SITE)
            self.assertNotIn(path,locations)
            locations[path]=row.findtext(NS+'lastmod')
            if path in HOLD or path not in ledger:
                self.assertIsNone(locations[path])
            elif fingerprint(path)[0]==ledger[path]['sha256']:
                self.assertEqual(locations[path],ledger[path]['date'])
            else:self.assertIsNone(locations[path])
        self.assertTrue(ledger.keys()<=locations.keys())

if __name__=='__main__':unittest.main()
