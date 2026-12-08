"""Independent 60-digit principal-coordinate affine-recurrence checker."""
from collections import Counter
from decimal import Decimal as D,localcontext
from fractions import Fraction
import hashlib,json,math,statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
NAMES=['density-then-kernel','kernel-then-density','symmetric','euler','exact']
TOL=D('2e-10')

def rational(value):
    f=Fraction(value)
    return D(f.numerator)/D(f.denominator)
def distance(a,b):return sum((x-y)**2 for x,y in zip(a,b)).sqrt()
def check_number(actual,expected,context):
    actual=D(str(actual))
    if abs(actual-expected)>TOL*max(D(1),abs(expected)):
        raise AssertionError(dict(context=context,actual=str(actual),expected=str(expected)))
def check_vector(actual,expected,context):
    assert len(actual)==len(expected)==2
    for i,(a,b) in enumerate(zip(actual,expected)):check_number(a,b,context+f'[{i}]')

def euler_gate_by_fraction_iteration(config):
    """Independently step the rational world-coordinate vector field at ties."""
    c,s=map(Fraction,config['rotation_cos_sin'])
    a0,a1=[1/Fraction(v) for v in config['variances']]
    inverse=[[a0*c*c+a1*s*s,(a0-a1)*c*s],[(a0-a1)*c*s,a0*s*s+a1*c*c]]
    mu,x,z=[[Fraction(v) for v in config[k]] for k in ['mean','anchor','initial']]
    b=1/Fraction(config['lambda_squared']);h=Fraction(config['step'])
    for _ in range(config['steps']):
        z=[z[i]+h*(sum(inverse[i][j]*(mu[j]-z[j]) for j in range(2))+b*(x[i]-z[i])) for i in range(2)]
    squared=sum((z[i]-x[i])**2 for i in range(2))
    scale_squared=max(sum((mu[i]-x[i])**2 for i in range(2)),sum((Fraction(config['initial'][i])-x[i])**2 for i in range(2)),max(map(Fraction,config['variances'])))
    return squared<=scale_squared/Fraction(10000)

def reference(config):
    with localcontext() as ctx:
        ctx.prec=60
        c,s=map(rational,config['rotation_cos_sin'])
        def into(values):
            x,y=map(rational,values)
            return [c*x+s*y,-s*x+c*y]
        def out(values):
            x,y=values
            return [c*x-s*y,s*x+c*y]
        mu,x,z0=[into(config[k]) for k in ['mean','anchor','initial']]
        variances=list(map(rational,config['variances']))
        h=rational(config['step']);b=1/rational(config['lambda_squared']);n=config['steps']
        a=[1/v for v in variances];rates=[v+b for v in a]
        q=[(aa*m+b*xx)/rr for aa,m,xx,rr in zip(a,mu,x,rates)]
        exact=[qq+(-h*n*rr).exp()*(z-qq) for qq,rr,z in zip(q,rates,z0)]
        scale=max(distance(mu,x),distance(z0,x),max(variances).sqrt())
        true_proxy=distance(q,x)/scale
        answers=[]
        for name in NAMES:
            endpoint=[];fixed=[];radii=[]
            for axis in range(2):
                rd=(-h*a[axis]).exp();rk=(-h*b).exp();half=(-h*b/2).exp()
                if name=='density-then-kernel':r=rd*rk;offset=rk*(1-rd)*mu[axis]+(1-rk)*x[axis]
                elif name=='kernel-then-density':r=rd*rk;offset=(1-rd)*mu[axis]+rd*(1-rk)*x[axis]
                elif name=='symmetric':r=rd*rk;offset=half*(rd*(1-half)*x[axis]+(1-rd)*mu[axis])+(1-half)*x[axis]
                elif name=='euler':r=1-h*rates[axis];offset=h*(a[axis]*mu[axis]+b*x[axis])
                else:r=(-h*rates[axis]).exp();offset=(1-r)*q[axis]
                eq=offset/(1-r)
                endpoint.append(r**n*z0[axis]+offset*(1-r**n)/(1-r))
                fixed.append(eq);radii.append(abs(r))
            if name=='exact':endpoint=exact[:]
            proxy=distance(endpoint,x)/scale
            small=proxy<=D('.01')
            if name=='euler' and abs(proxy-D('.01'))<D('1e-40'):
                small=euler_gate_by_fraction_iteration(config)
            answers.append(dict(method=name,endpoint=out(endpoint),fixed_point=out(fixed),
                normalized_error=distance(endpoint,exact)/scale,
                normalized_fixed_point_bias=distance(fixed,q)/scale,
                distance_to_product_center=distance(endpoint,q)/scale,
                spectral_radius=max(radii),strictly_contractive=max(radii)<1,
                normalized_proxy=proxy,small_proxy=small,
                false_small_proxy=small and true_proxy>D('.01'),
                density_subflows=n if name in NAMES[:3] else 0,
                kernel_subflows=n*(2 if name=='symmetric' else 1) if name in NAMES[:3] else 0,
                analytic_vector_evaluations=n if name=='euler' else 0))
        difference=answers[0]['normalized_error']-answers[2]['normalized_error']
        verdict='lower' if difference>D('1e-12') else 'higher' if difference < -D('1e-12') else 'tie'
        return dict(id=config['id'],scale=scale,product_center=out(q),exact_finite_endpoint=out(exact),
                    exact_normalized_proxy=true_proxy,symmetric_error_verdict=verdict,receipts=answers)

def check_record(actual,config):
    expected=reference(config)
    assert actual['id']==expected['id']==config['id']
    for field in ['scale','exact_normalized_proxy']:check_number(actual[field],expected[field],f"{config['id']}/{field}")
    for field in ['product_center','exact_finite_endpoint']:check_vector(actual[field],expected[field],f"{config['id']}/{field}")
    assert actual['symmetric_error_verdict']==expected['symmetric_error_verdict'],config['id']
    assert len(actual['receipts'])==5
    for got,want in zip(actual['receipts'],expected['receipts']):
        assert got['method']==want['method']
        for field,value in want.items():
            name=f"{config['id']}/{got['method']}/{field}"
            if isinstance(value,list):check_vector(got[field],value,name)
            elif isinstance(value,D):check_number(got[field],value,name)
            else:assert got[field]==value,name
    return expected

def independent_summary(records):
    counts=Counter(x['symmetric_error_verdict'] for x in records)
    methods={}
    for i,name in enumerate(NAMES):
        values=[r['receipts'][i] for r in records]
        errors=sorted(x['normalized_error'] for x in values)
        methods[name]=dict(contexts=len(values),median_error=statistics.median(errors),
            p95_error=errors[math.ceil(.95*len(errors))-1],maximum_error=max(errors),
            maximum_fixed_point_bias=max(x['normalized_fixed_point_bias'] for x in values),
            noncontractive=sum(not x['strictly_contractive'] for x in values),
            small_proxy=sum(x['small_proxy'] for x in values),false_small_proxy=sum(x['false_small_proxy'] for x in values))
    return dict(contexts=len(records),method_receipts=5*len(records),
                symmetric_vs_baseline={k:counts[k] for k in ['lower','tie','higher']},methods=methods)

def main():
    inputs=json.loads((ROOT/'inputs/cohort.json').read_text())
    raw=(ROOT/'results/study.json').read_bytes();result=json.loads(raw)
    assert len(inputs['configurations'])==len(result['records'])==4608
    checked=[]
    for got,config in zip(result['records'],inputs['configurations']):checked.append(check_record(got,config))
    summary=independent_summary(checked)
    assert summary['contexts']==result['summary']['contexts'] and summary['method_receipts']==result['summary']['method_receipts']
    assert summary['symmetric_vs_baseline']==result['summary']['symmetric_vs_baseline']
    for method,fields in summary['methods'].items():
        for field,value in fields.items():
            got=result['summary']['methods'][method][field]
            if isinstance(value,D):check_number(got,value,'summary/'+method+'/'+field)
            else:assert got==value,(method,field,got,value)
    report=dict(contexts_checked=len(checked),method_receipts_checked=5*len(checked),
        precision_digits=60,implementation='Independent closed-form scalar affine recurrences in principal coordinates; evaluator uses world matrices and iteration',
        study_file_sha256=hashlib.sha256(raw).hexdigest(),all_numeric_fields_and_decisions_checked=True)
    (ROOT/'results/independent-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
