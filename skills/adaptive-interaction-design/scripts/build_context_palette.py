"""Build an offline standalone companion for the V2.8 workbench; no external I/O except supplied files."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-case',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    demo=json.loads((ROOT/'references/context-palette-example.json').read_text());source=json.loads(a.source_case.read_text());data=json.dumps({'demo':demo,'source':source['model'],'pairs':{'demo':[['source_changed','language_changed'],['language_changed','source_changed']],'source':source['ordered_pairs']}},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    t=(ROOT/'assets/context-palette-template.html').read_text();c=(ROOT/'assets/context-palette.js').read_text();assert t.count('__CONTEXT_DATA__')==t.count('__CONTEXT_CORE__')==1 and '</script' not in c.lower()
    a.output.write_text(t.replace('__CONTEXT_DATA__',data).replace('__CONTEXT_CORE__',c),encoding='utf-8')
    print('Generated offline contextual palette (two explicitly separate models)')
if __name__=='__main__':main()
