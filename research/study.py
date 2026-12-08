"""Authored affine-flow study, implemented in world-coordinate matrices."""
from collections import Counter
from fractions import Fraction
import hashlib,json,math,statistics
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
METHODS=['density-then-kernel','kernel-then-density','symmetric','euler','exact']
I=[[1.,0.],[0.,1.]]
def number(s):return float(Fraction(s))
def add(a,b):return [x+y for x,y in zip(a,b)]
def subtract(a,b):return [x-y for x,y in zip(a,b)]
def multiply(a,b):return [[sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
def vector(a,x):return [sum(a[i][j]*x[j] for j in range(2)) for i in range(2)]
def norm(x):return math.hypot(*x)
def eigenmatrix(values,c,s):
    u,v=values
    return [[u*c*c+v*s*s,(u-v)*c*s],[(u-v)*c*s,u*s*s+v*c*c]]
def centered(matrix,center):return matrix,subtract(center,vector(matrix,center))
def compose(after,before):
    a,b=after;c,d=before
    return multiply(a,c),add(vector(a,d),b)
def apply(flow,z):return add(vector(flow[0],z),flow[1])
def fixed_point(flow):
    a,b=flow;m=[[I[i][j]-a[i][j] for j in range(2)] for i in range(2)]
    det=m[0][0]*m[1][1]-m[0][1]*m[1][0]
    return [(b[0]*m[1][1]-m[0][1]*b[1])/det,(m[0][0]*b[1]-b[0]*m[1][0])/det]

def exact_euler_small_proxy(config):
    """Resolve the Euler threshold using rational inputs and integer powers."""
    c,s=map(Fraction,config['rotation_cos_sin'])
    def into(values):
        x,y=map(Fraction,values)
        return [c*x+s*y,-s*x+c*y]
    mu,x,z0=[into(config[k]) for k in ['mean','anchor','initial']]
    a=[1/Fraction(v) for v in config['variances']]
    b=1/Fraction(config['lambda_squared']);h=Fraction(config['step']);n=config['steps']
    endpoint=[]
    for aa,m,xx,z in zip(a,mu,x,z0):
        r=1-h*(aa+b);offset=h*(aa*m+b*xx)
        endpoint.append(r**n*z+offset*(1-r**n)/(1-r))
    scale_squared=max(sum((m-xx)**2 for m,xx in zip(mu,x)),
                      sum((z-xx)**2 for z,xx in zip(z0,x)),max(map(Fraction,config['variances'])))
    return sum((z-xx)**2 for z,xx in zip(endpoint,x))*10000<=scale_squared


def validate(config):
    for key in ['mean','anchor','initial','variances','rotation_cos_sin']:
        if len(config[key])!=2:raise ValueError('Every vector must have two entries')
        if not all(math.isfinite(number(x)) for x in config[key]):raise ValueError('Finite rational entries required')
    if any(number(x)<=0 for x in config['variances']) or number(config['lambda_squared'])<=0 or number(config['step'])<=0:raise ValueError('Positive variances, bandwidth squared and step required')
    if type(config['steps']) is not int or config['steps']<1:raise ValueError('Positive integer step count required')
    c,s=map(Fraction,config['rotation_cos_sin'])
    if c*c+s*s!=1:raise ValueError('Exact rational unit rotation required')


def evaluate(config):
    validate(config)
    mu,x,z0=([number(v) for v in config[k]] for k in ['mean','anchor','initial'])
    v=[number(y) for y in config['variances']];c,s=map(number,config['rotation_cos_sin'])
    h=number(config['step']);b=1/number(config['lambda_squared']);n=config['steps'];a=[1/y for y in v]
    inv=eigenmatrix(a,c,s);rate=[y+b for y in a]
    q=vector(eigenmatrix([1/y for y in rate],c,s),add(vector(inv,mu),[b*y for y in x]))
    reference=add(q,vector(eigenmatrix([math.exp(-h*n*y) for y in rate],c,s),subtract(z0,q)))
    scale=max(norm(subtract(mu,x)),norm(subtract(z0,x)),math.sqrt(max(v)))
    density=centered(eigenmatrix([math.exp(-h*y) for y in a],c,s),mu)
    kernel=centered([[math.exp(-h*b),0.],[0.,math.exp(-h*b)]],x)
    half=centered([[math.exp(-h*b/2),0.],[0.,math.exp(-h*b/2)]],x)
    euler=(eigenmatrix([1-h*y for y in rate],c,s),[h*y for y in add(vector(inv,mu),[b*y for y in x])])
    exact=centered(eigenmatrix([math.exp(-h*y) for y in rate],c,s),q)
    flows=[compose(kernel,density),compose(density,kernel),compose(half,compose(density,half)),euler,exact]
    true_proxy=norm(subtract(q,x))/scale
    receipts=[]
    for method,flow in zip(METHODS,flows):
        z=z0[:]
        for _ in range(n):z=apply(flow,z)
        if method=='exact':z=reference[:]
        fixed=fixed_point(flow)
        radius=max(abs(1-h*y) for y in rate) if method=='euler' else max(math.exp(-h*y) for y in rate)
        if method=='euler':
            exact_radius=max(abs(1-Fraction(config['step'])*(1/Fraction(vv)+1/Fraction(config['lambda_squared']))) for vv in config['variances'])
            contractive=exact_radius<1
        else:contractive=True
        error=norm(subtract(z,reference))/scale
        proxy=norm(subtract(z,x))/scale
        small_proxy=exact_euler_small_proxy(config) if method=='euler' else proxy<=.01
        receipt=dict(method=method,endpoint=z,normalized_error=error,fixed_point=fixed,
                     normalized_fixed_point_bias=norm(subtract(fixed,q))/scale,
                     distance_to_product_center=norm(subtract(z,q))/scale,
                     spectral_radius=radius,strictly_contractive=contractive,
                     normalized_proxy=proxy,small_proxy=small_proxy,
                     false_small_proxy=small_proxy and true_proxy>.01,
                     density_subflows=n if method in METHODS[:3] else 0,
                     kernel_subflows=n*(2 if method=='symmetric' else 1) if method in METHODS[:3] else 0,
                     analytic_vector_evaluations=n if method=='euler' else 0)
        assert all(math.isfinite(w) for w in z+fixed+[error,proxy,radius])
        receipts.append(receipt)
    difference=receipts[0]['normalized_error']-receipts[2]['normalized_error']
    verdict='lower' if difference>1e-12 else 'higher' if difference < -1e-12 else 'tie'
    return dict(id=config['id'],scale=scale,product_center=q,exact_finite_endpoint=reference,
                exact_normalized_proxy=true_proxy,symmetric_error_verdict=verdict,receipts=receipts)


def summarize(records):
    counts=Counter(r['symmetric_error_verdict'] for r in records)
    by_method={}
    for method in METHODS:
        receipts=[next(x for x in r['receipts'] if x['method']==method) for r in records]
        errors=sorted(x['normalized_error'] for x in receipts)
        by_method[method]=dict(contexts=len(receipts),median_error=statistics.median(errors),
            p95_error=errors[math.ceil(.95*len(errors))-1],maximum_error=max(errors),
            maximum_fixed_point_bias=max(x['normalized_fixed_point_bias'] for x in receipts),
            noncontractive=sum(not x['strictly_contractive'] for x in receipts),
            small_proxy=sum(x['small_proxy'] for x in receipts),false_small_proxy=sum(x['false_small_proxy'] for x in receipts))
    return dict(contexts=len(records),method_receipts=len(records)*len(METHODS),
                symmetric_vs_baseline={k:counts[k] for k in ['lower','tie','higher']},methods=by_method)


def run():
    seal=json.loads((ROOT/'inputs/seal.json').read_text())
    for p,digest in seal['files'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==digest,p
    inputs=json.loads((ROOT/'inputs/cohort.json').read_text())
    records=[evaluate(config) for config in inputs['configurations']]
    return dict(schema='split-flow-results-v1',seal=seal,methods=METHODS,summary=summarize(records),records=records)


if __name__=='__main__':
    result=run();out=ROOT/'results/study.json';out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(result['summary'],indent=2))
