"""Known answers, corruptions, malformed inputs and full-cohort invariances."""
import copy,hashlib,json,math
from fractions import Fraction as F
from pathlib import Path
from study import evaluate,run
from check_study import check_record,check_number,D

ROOT=Path(__file__).resolve().parents[1]

def compare(a,b,name):check_number(a,D(str(b)),name)
def main():
    inputs=json.loads((ROOT/'inputs/cohort.json').read_text())
    result=json.loads((ROOT/'results/study.json').read_text())
    base=copy.deepcopy(inputs['configurations'][0])
    base.update(mean=['1','0'],anchor=['0','0'],initial=['0','0'],variances=['1','1'],rotation_cos_sin=['1','0'],lambda_squared='1',step=str(math.log(2)),steps=1)
    known=evaluate(base)
    compare(known['receipts'][0]['endpoint'][0],.25,'known baseline')
    compare(known['receipts'][2]['endpoint'][0],math.sqrt(.5)/2,'known symmetric')
    compare(known['receipts'][4]['endpoint'][0],.375,'known exact')
    coincident=copy.deepcopy(base);coincident.update(mean=['1','1'],anchor=['1','1'],initial=['2','0'],steps=4)
    r=evaluate(coincident)
    assert all(x['normalized_error']<1e-12 for x in r['receipts'][:3])
    stiff=copy.deepcopy(base);stiff.update(step='1',lambda_squared='1/100')
    r=evaluate(stiff);assert all(x['strictly_contractive'] for x in r['receipts'][:3]) and not r['receipts'][3]['strictly_contractive']
    neutral=copy.deepcopy(base);neutral.update(step='1')
    assert evaluate(neutral)['receipts'][3]['spectral_radius']==1 and not evaluate(neutral)['receipts'][3]['strictly_contractive']
    boundary=inputs['configurations'][4]
    assert evaluate(boundary)['receipts'][3]['small_proxy']
    mutations=[]
    for field in ['endpoint','fixed_point','spectral_radius','small_proxy','density_subflows','symmetric_error_verdict']:
        record=copy.deepcopy(result['records'][0])
        if field=='symmetric_error_verdict':record[field]='higher'
        elif field in ['endpoint','fixed_point']:record['receipts'][0][field][0]+=1
        elif field=='small_proxy':record['receipts'][0][field]=not record['receipts'][0][field]
        else:record['receipts'][0][field]+=1
        try:check_record(record,inputs['configurations'][0])
        except AssertionError:mutations.append(field)
        else:raise AssertionError('Undetected mutation '+field)
    malformed=[]
    for key,value in [('variances',['-1','1']),('lambda_squared','0'),('steps',0),('mean',['1','2','3']),('rotation_cos_sin',['1','1'])]:
        config=copy.deepcopy(base);config[key]=value
        try:evaluate(config)
        except ValueError:malformed.append(key)
        else:raise AssertionError('Malformed input accepted '+key)
    counts={name:0 for name in ['reverse_order','translation','rotation90','units10']}
    for config,saved in zip(reversed(inputs['configurations']),reversed(result['records'])):
        assert evaluate(config)==saved
        counts['reverse_order']+=1
    for config,saved in zip(inputs['configurations'],result['records']):
        for name in ['translation','rotation90','units10']:
            transformed=copy.deepcopy(config)
            for key in ['mean','anchor','initial']:
                x,y=map(F,config[key])
                values=[x+3,y-2] if name=='translation' else [-y,x] if name=='rotation90' else [10*x,10*y]
                transformed[key]=list(map(str,values))
            if name=='rotation90':
                c,s=map(F,config['rotation_cos_sin']);transformed['rotation_cos_sin']=[str(-s),str(c)]
            if name=='units10':
                transformed['variances']=[str(100*F(v)) for v in config['variances']]
                for key in ['lambda_squared','step']:transformed[key]=str(100*F(config[key]))
            got=evaluate(transformed)
            assert got['symmetric_error_verdict']==saved['symmetric_error_verdict'],(config['id'],name,'verdict')
            compare(got['exact_normalized_proxy'],saved['exact_normalized_proxy'],name+'/true-proxy')
            for first,second in zip(got['receipts'],saved['receipts']):
                for field in ['normalized_error','normalized_fixed_point_bias','distance_to_product_center','spectral_radius','normalized_proxy']:
                    compare(first[field],second[field],f"{config['id']}/{name}/{first['method']}/{field}")
                for field in ['strictly_contractive','small_proxy','false_small_proxy','density_subflows','kernel_subflows','analytic_vector_evaluations']:
                    assert first[field]==second[field],(config['id'],name,first['method'],field)
            counts[name]+=1
    refinement=[]
    for h,n in [('1/10',10),('1/20',20),('1/40',40)]:
        config=copy.deepcopy(base);config.update(step=h,steps=n,initial=['3/10','-1/5'],variances=['1','2'])
        record=evaluate(config);check_record(record,config)
        refinement.append(dict(step=h,steps=n,baseline_error=record['receipts'][0]['normalized_error'],symmetric_error=record['receipts'][2]['normalized_error']))
    for a,b in zip(refinement,refinement[1:]):
        assert 1.8<a['baseline_error']/b['baseline_error']<2.2
        assert 3.5<a['symmetric_error']/b['symmetric_error']<4.5
    replay=(json.dumps(run(),indent=2,allow_nan=False)+'\n').encode()
    assert replay==(ROOT/'results/study.json').read_bytes()
    report=dict(known_answers=7,mutations_rejected=mutations,malformed_rejected=malformed,
        invariances=counts,refinement=refinement,replay_byte_identical=True,replay_sha256=hashlib.sha256(replay).hexdigest())
    (ROOT/'results/controls.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
