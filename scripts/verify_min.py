"""最小可复现校验器：与交付正文第 4.1 节内联源码逐字相同（含 3 条跨文件引用校验）。

用法: python scripts/verify_min.py examples/site-002 spec/schemas
依赖: pip install jsonschema==4.26.0 PyYAML
说明: 只读本地文件，不联网、不解析外部 $ref、不写任何文件。
"""
import sys,json,yaml
from pathlib import Path
from jsonschema import Draft202012Validator as V
def check(a,b):
    F=[('site.yaml','site'),('spaces.yaml','spaces'),('roles.yaml','roles'),('sop_templates.yaml','sop_templates'),
       ('kb_scope.yaml','kb_scope'),('pricing.yaml','pricing'),('brand/brand.yaml','brand'),('mini_program.yaml','mini_program')]
    P,S=Path(a),Path(b);R=S.parent/'reference-data'
    L=lambda p:yaml.safe_load(p.read_text(encoding='utf-8'))
    M=('unit_price_cents','deposit_cents','service_fee_cents')
    e=[];ok=rf=0
    for p in P.rglob('*'):
        r=p.relative_to(P).as_posix()
        if p.is_file() and r not in [f for f,_ in F] and not r.startswith('brand/'):e.append('unexpected file: '+r)
    for rel,k in F:
        d=L(P/rel);b=['%s:%s %s'%(rel,'/'.join(map(str,x.absolute_path)) or '<root>',x.message)
          for x in V(json.loads((S/(k+'.schema.json')).read_text(encoding='utf-8'))).iter_errors(d)]
        if k=='pricing':
            for it in d['items']:
                for f in M:
                    v=it[f];b+=['pricing %s expected integer'%f] if not isinstance(v,int) or isinstance(v,bool) else (['pricing %s minimum: 0'%f] if v<0 else [])
        e+=b;ok+=not b;print('[%s] %s'%('ok' if not b else 'BAD',rel))
    sp=L(P/'spaces.yaml');ro=L(P/'roles.yaml');so=L(P/'sop_templates.yaml')
    CH=[('spaces.booking_rule_code',[o.get('booking_rule_code') for fl in sp['floors'] for ar in fl['areas'] for o in [ar,*ar.get('rooms',[])]],{r['code'] for r in L(R/'booking-rules.yaml')['rules']}),
        ('roles.permission_template',[r['permission_template'] for r in ro['roles']],set(L(R/'permissions.yaml')['permission_templates'])),
        ('sop_templates.template_code',[(t['template_code'],t['version']) for t in so['templates']],{(t['template_code'],t['version']) for t in L(R/'sop-templates.yaml')['templates']})]
    for n,vals,pool in CH:
        bad=[v for v in vals if v not in pool];rf+=not bad
        e+=[f'ref {n}={v} not found' for v in bad];print('[%s] ref %s'%('BAD' if bad else 'ok',n))
    print('files=%d refs=%d errors=%d'%(ok,rf,len(e)))
    return 0 if not e else 1
if __name__=='__main__':
    sys.exit(check(sys.argv[1],sys.argv[2]))
