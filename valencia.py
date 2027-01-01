"""Valencia later-arrival worksheet. No provider cut-offs are assumed."""
from quote_cases import DAY as STAMP,EDITED
from quote_workbook import edition,read
SLUG='valencia-affitto-maggio'
COPY=read('valencia_copy.json')
IT=COPY['it']
NOTE=dict(slug=SLUG,lang='it',place='Valencia',topic='Ingresso e spese',title=IT['title'],
          date='1 gennaio 2027',intro=IT['intro'],limit=IT['scope'],updated='2026-12-18T19:40:00Z',revised=EDITED)

def publish(page,as_json,org):
    edition(page,org,NOTE,COPY,'moving')
