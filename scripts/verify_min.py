"""最小可复现校验器：与交付正文第 4.1 节内联的源码逐字相同。

用法: python scripts/verify_min.py examples/site-002 spec/schemas
依赖: pip install jsonschema==4.26.0 PyYAML
"""
import sys, json, yaml
from pathlib import Path
from jsonschema import Draft202012Validator
F=[('site.yaml','site'),('spaces.yaml','spaces'),('roles.yaml','roles'),
   ('sop_templates.yaml','sop_templates'),('kb_scope.yaml','kb_scope'),
   ('pricing.yaml','pricing'),('brand/brand.yaml','brand'),
   ('mini_program.yaml','mini_program')]
P,S=Path(sys.argv[1]),Path(sys.argv[2])
M=('unit_price_cents','deposit_cents','service_fee_cents')
e=[];ok=0
need={r for r,_ in F}
for p in P.rglob('*'):
    if p.is_file() and (rel:=p.relative_to(P).as_posix()) not in need \
       and not rel.startswith('brand/'):
        e.append('unexpected file: '+rel)
for rel,k in F:
    d=yaml.safe_load((P/rel).read_text(encoding='utf-8'))
    s=json.loads((S/(k+'.schema.json')).read_text(encoding='utf-8'))
    b=['%s:%s %s'%(rel,'/'.join(map(str,x.absolute_path)) or '<root>',x.message)
       for x in Draft202012Validator(s).iter_errors(d)]
    if k=='pricing':
        for it in d['items']:
            for f in M:
                v=it[f]
                if isinstance(v,bool) or not isinstance(v,int):
                    b.append('%s %s expected integer'%(rel,f))
                elif v<0:
                    b.append('%s %s minimum: 0'%(rel,f))
    e+=b;ok+=0 if b else 1
    print('[%s] %s'%('ok' if not b else 'BAD',rel))
print('files=%d errors=%d'%(ok,len(e)))
sys.exit(0 if not e else 1)
