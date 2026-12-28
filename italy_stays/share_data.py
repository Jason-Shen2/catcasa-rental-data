"""Localized, accessible chart labels for the national comparison."""
from .build import COPY, fmt, share
import json

def material(v):
    lang=v['lang']
    return dict(folder=v['path'],country=v['country'],title=v['category'],
       rows=[dict(label=k, part=fmt(a,lang),total=fmt(b,lang),share=share(a,b,lang),width=a/b)
          for k,a,b in ((v['est'],625369,738751),(v['bed'],3275706,7687036))])

if __name__=='__main__':print(json.dumps([material(v) for v in COPY],ensure_ascii=False))
