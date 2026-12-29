"""Exact tied-score metrics and bounded-memory paired month bootstrap."""
import numpy as np

NAMES=['auc','gini','ks','brier','predicted','observed','gap']

def draws(months=12,replicates=1000):
    rng=np.random.Generator(np.random.PCG64(82026))
    return np.array([np.bincount(rng.integers(0,months,months),minlength=months) for _ in range(replicates)])

def grouped(y,p,month,M):
    y=np.asarray(y,int);p=np.asarray(p,float);month=np.asarray(month,int)
    values,ix=np.unique(p,return_inverse=True)
    B=np.zeros((len(values),M));G=np.zeros_like(B)
    np.add.at(B,(ix,month),y);np.add.at(G,(ix,month),1-y)
    return B,G

def all_metrics(y,p,month,multiplicity):
    """Rows are arbitrary paired multiplicities, including the all-one point row."""
    M=multiplicity.shape[1];B,G=grouped(y,p,month,M)
    n=np.bincount(month,minlength=M).astype(float)
    b=np.bincount(month,weights=y,minlength=M)
    loss=np.bincount(month,weights=(p-y)**2,minlength=M)
    prediction=np.bincount(month,weights=p,minlength=M)
    total=multiplicity@n;bad=multiplicity@b;good=total-bad
    result=np.full((len(multiplicity),len(NAMES)),np.nan)
    nonempty=total>0
    result[nonempty,3]=(multiplicity@loss)[nonempty]/total[nonempty]
    result[nonempty,4]=(multiplicity@prediction)[nonempty]/total[nonempty]
    result[nonempty,5]=bad[nonempty]/total[nonempty]
    result[:,6]=result[:,4]-result[:,5]
    valid=(bad>0)&(good>0)
    if not valid.any():return result
    cb=np.cumsum(B,axis=0);cg=np.cumsum(G,axis=0)
    cross=B.T@(cg-.5*G)
    w=multiplicity[valid].astype(float)
    auc=np.einsum('bi,ij,bj->b',w,cross,w)/(bad[valid]*good[valid])
    result[valid,0]=auc;result[valid,1]=2*auc-1
    ids=np.flatnonzero(valid)
    # Fixed 16-replicate batches bound temporary score-by-replicate storage.
    for start in range(0,len(ids),16):
        idx=ids[start:start+16];m=multiplicity[idx].T
        diff=cb@(m/bad[idx])-cg@(m/good[idx])
        result[idx,2]=np.max(np.abs(diff),axis=0)
    return result

def point(y,p):
    r=all_metrics(np.asarray(y),np.asarray(p),np.zeros(len(y),int),np.ones((1,1),int))[0]
    return dict(zip(NAMES,r))
