"""Freeze authored Gaussian flow configurations without evaluating methods."""
import itertools
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VARIANCES=[['1','1'],['1/10','1'],['1/100','1'],['1/100','1/10'],['1','4'],['1/10','4']]
ROTATIONS=[['1','0'],['3/5','4/5'],['5/13','12/13']]
GEOMETRIES=[
    dict(name='anchor-start',mean=['1','-1/2'],anchor=['-1','1/2'],initial=['-1','1/2']),
    dict(name='offset-start',mean=['0','0'],anchor=['1','1'],initial=['2','-1']),
    dict(name='coincident-centers',mean=['1/2','-1/4'],anchor=['1/2','-1/4'],initial=['-3/2','7/4']),
    dict(name='oblique-start',mean=['1','1/2'],anchor=['-1/2','-1'],initial=['0','0']),
]


def generate():
    configurations=[]
    for variance_id,rotation_id,geometry_id,lambda2,h,n in itertools.product(
        range(6),range(3),range(4),['1/100','1/10','1','10'],['1/1000','1/100','1/10','1'],[1,4,16,64]):
        configurations.append(dict(id=len(configurations)+1,variance_id=variance_id+1,
            rotation_id=rotation_id+1,geometry_id=geometry_id+1,variances=VARIANCES[variance_id],
            rotation_cos_sin=ROTATIONS[rotation_id],**GEOMETRIES[geometry_id],
            lambda_squared=lambda2,step=h,steps=n))
    return dict(schema='split-flow-inputs-v1',configurations=configurations,
                kernel_convention='K_h(z)=anchor+exp(-h/lambda_squared)*(z-anchor); h=-Delta_t>0',
                density_convention='Autonomous Gaussian score flow with covariance Q diag(variances) Q^T; not a time-dependent diffusion model')


if __name__=='__main__':
    target=ROOT/'inputs/cohort.json';target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(generate(),indent=2)+'\n')
    print('Wrote frozen candidate inputs without scoring policies')
