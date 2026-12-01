"""Local, loss-aware CSV profiling; declared semantics take precedence over inference."""
import argparse
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path


def read_rows(file_path):
    with Path(file_path).open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.reader(handle, strict=True)
        header = next(reader, None)
        if not header or any(not x.strip() for x in header):
            raise ValueError('A nonempty header with named columns is required')
        if len(set(header)) != len(header):
            raise ValueError('Duplicate column names')
        rows = []
        skipped = 0
        for row in reader:
            if not row:
                skipped += 1
                continue
            if len(row) != len(header):
                raise ValueError(f'Row ending at physical line {reader.line_num}: expected {len(header)} fields, got {len(row)}')
            rows.append(dict(zip(header, row)))
    return header, rows, skipped


def _configuration(header, schema):
    schema = {} if schema is None else schema
    if not isinstance(schema, dict) or set(schema)-{'columns','key'}:
        raise ValueError('Schema must be an object with optional columns and key')
    cols = schema.get('columns', {})
    key = schema.get('key', [])
    if not isinstance(cols, dict) or set(cols)-set(header):
        raise ValueError('Schema contains unknown columns')
    if not isinstance(key, list) or any(not isinstance(x,str) for x in key) or len(set(key))!=len(key) or set(key)-set(header):
        raise ValueError('Invalid key')
    result = {}
    for name in header:
        cfg = cols.get(name, {})
        if not isinstance(cfg,dict) or set(cfg)-{'kind','missing','unit','unit_column'}:
            raise ValueError(f'Invalid schema for {name}')
        kind = cfg.get('kind','text')
        missing = cfg.get('missing',[''])
        unit = cfg.get('unit')
        if kind not in ('text','identifier','category','number') or not isinstance(missing,list) or any(not isinstance(v,str) for v in missing) or (unit is not None and not isinstance(unit,str)):
            raise ValueError(f'Invalid column contract: {name}')
        unit_column=cfg.get('unit_column')
        if 'unit_column' in cfg and (kind!='number' or not isinstance(unit_column,str) or unit_column not in header or unit_column==name or not isinstance(unit,str) or not unit.strip()):
            raise ValueError(f'Invalid unit column contract: {name}')
        result[name] = {'kind':kind,'missing':set(missing),'unit':unit,'unit_column':unit_column}
    return result,key


def _number(token):
    try:
        value=Decimal(token)
    except InvalidOperation as exc:
        raise ValueError(f'Invalid decimal token {token!r}') from exc
    if not value.is_finite():
        raise ValueError(f'Nonfinite number {token!r}')
    return Fraction(value)


def _profile(header, rows, schema, skipped=0):
    configs,key = _configuration(header,schema)
    out={'rows':len(rows),'blank_records_skipped':skipped,'column_count':len(header),'state':'PROFILED' if rows else 'HEADER_ONLY','columns':{}}
    for name in header:
        cfg=configs[name]; tokens=[r[name] for r in rows]; present=[t for t in tokens if t not in cfg['missing']]
        c=Counter(present); n=len(tokens)-len(present)
        q={'kind':cfg['kind'],'unit':cfg['unit'],'missing_tokens':sorted(cfg['missing']),'missing':n,'missing_rate':str(Fraction(n,len(rows))) if rows else None,'distinct_nonmissing':len(c),'counts':dict(c)}
        if cfg['kind']=='number':
            unit_col=cfg['unit_column']
            if unit_col is not None:
                for i,row in enumerate(rows,1):
                    if row[name] not in cfg['missing'] and (row[unit_col] in configs[unit_col]['missing'] or row[unit_col]!=cfg['unit']):
                        raise ValueError(f'Observed record {i}: incompatible or missing unit label for {name}')
                q['unit_column']=unit_col
                q['unit_label_status']='DECLARED_ROW_LABELS_MATCH' if present else 'NO_OBSERVED_VALUES'
            v=[_number(t) for t in present]
            q['numeric']={'count':len(v),'sum':str(sum(v)) if v else None,'mean':str(sum(v)/len(v)) if v else None,'min':str(min(v)) if v else None,'max':str(max(v)) if v else None}
        out['columns'][name]=q
    if key:
        tuples=[]; missing_rows=0
        for row in rows:
            if any(row[k] in configs[k]['missing'] for k in key): missing_rows+=1
            else: tuples.append(tuple(row[k] for k in key))
        out['key']={'columns':key,'missing_rows':missing_rows,'duplicates':len(tuples)-len(set(tuples)),'state':'VIOLATIONS_OBSERVED' if missing_rows or len(tuples)!=len(set(tuples)) else ('NO_ROWS' if not rows else 'NO_VIOLATIONS_OBSERVED')}
    return out


def profile_csv(file_path, schema=None):
    header,rows,skipped=read_rows(file_path)
    return _profile(header,rows,schema,skipped)


def summarize_csv(file_path, schema=None):
    """Keep the original path -> text interface; default is a lexical profile."""
    x=profile_csv(file_path,schema)
    lines=[f"Rows: {x['rows']} | Columns: {x['column_count']}",f"State: {x['state']}; blank records skipped: {x['blank_records_skipped']}",'Raw lexical profile; declared missing tokens only. No completeness or meaning claim.']
    for name,q in x['columns'].items():
        lines.append(f"{name}: {q['kind']}, {q['distinct_nonmissing']} distinct nonmissing, {q['missing']} missing")
        if q['kind']=='category': lines.append('  Top counts: '+repr(Counter(q['counts']).most_common(10)))
        if 'numeric' in q: lines.append('  Numeric (exact rational values): '+json.dumps(q['numeric'])+f"; unit={q['unit']!r}")
        if 'unit_label_status' in q: lines.append(f"  Unit-label check ({q['unit_column']}): {q['unit_label_status']}; declared labels only.")
    if 'key' in x:lines.append('Key: '+json.dumps(x['key']))
    return '\n'.join(lines)


def make_charts(file_path, schema, outdir, columns):
    """Explicitly selected declared measures/categories only, no ID plots."""
    header, rows, skipped=read_rows(file_path); profile=_profile(header,rows,schema,skipped)
    if not columns or len(set(columns))!=len(columns): raise ValueError('Choose distinct chart columns')
    for col in columns:
        if col not in profile['columns'] or profile['columns'][col]['kind'] not in ('number','category'):
            raise ValueError(f'Chart requires declared number or category: {col}')
    target=Path(outdir); target.mkdir(parents=True,exist_ok=True)
    paths=[target/f'chart_{i+1:02d}.png' for i in range(len(columns))]
    if any(p.exists() for p in paths): raise ValueError('Chart output already exists; choose a new directory')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name,path in zip(columns,paths):
        q=profile['columns'][name]; fig,ax=plt.subplots(figsize=(7,4))
        try:
            if q['kind']=='number':
                v=[float(_number(token)) for token,n in q['counts'].items() for _ in range(n)]
                if v: ax.hist(v,bins=min(20,max(1,len(v))))
                else: ax.text(.5,.5,'No observed values',transform=ax.transAxes,ha='center')
                ax.set_xlabel(q['unit'] or 'Unit not declared')
            else:
                pairs=Counter(q['counts']).most_common(10)
                if pairs: ax.barh([t for t,_ in pairs],[n for _,n in pairs]);ax.invert_yaxis()
                else: ax.text(.5,.5,'No observed values',transform=ax.transAxes,ha='center')
                ax.set_xlabel('Count (top 10 categories)')
            ax.set_title(f"{name} | missing {q['missing']} of {profile['rows']}")
            fig.tight_layout()
            with path.open('xb') as handle:fig.savefig(handle,format='png',dpi=130)
        finally:plt.close(fig)
    return [str(p) for p in paths]


def _unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError(f'Duplicate schema field: {k}')
        out[k]=v
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file_path',nargs='?',default=str(Path(__file__).parent/'resources/sample.csv'))
    p.add_argument('--schema');p.add_argument('--json',action='store_true');p.add_argument('--chart',action='append',default=[]);p.add_argument('--outdir')
    args=p.parse_args()
    try:
        schema=json.loads(Path(args.schema).read_text(encoding='utf-8'),object_pairs_hook=_unique_pairs) if args.schema else None
        if args.chart and (not args.outdir or args.json): raise ValueError('--chart requires --outdir and text output')
        if args.json: print(json.dumps(profile_csv(args.file_path,schema),ensure_ascii=False,indent=2))
        else:
            print(summarize_csv(args.file_path,schema))
            if args.chart: print('Charts: '+', '.join(make_charts(args.file_path,schema,args.outdir,args.chart)))
    except (ValueError,OSError,UnicodeError,csv.Error,OverflowError,ImportError) as exc: p.exit(2,f'CSV profile failed: {exc}\n')
if __name__=='__main__':main()
