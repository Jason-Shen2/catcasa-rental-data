"""Ostuni annual-rent example. All amounts are illustrative."""
from quote_cases import DAY,EDITED
from quote_workbook import edition,read
SLUG='ostuni-affitto-annuale'
COPY=read('ostuni_copy.json')
IT=dict(COPY['it'],date='1 gennaio 2027')
NOTE=dict(slug=SLUG,lang='it',place='Ostuni',topic='Canoni e deposito',title=IT['heading'],
          intro=IT['intro'],limit=IT['scope'],updated='2026-12-18T17:24:00Z',revised=EDITED)

def render(page,as_json,org):
    edition(page,org,NOTE,COPY,'annual')
