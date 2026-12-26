"""User-level inference; zero purchasers retained. No order-row independent tests."""
import numpy as np
from scipy import stats
SEED=20261221
BOOT=5000
ALPHA=.05
Z=stats.norm.ppf(1-ALPHA/2)

def welch(a,b):
    """a=treatment, b=control; returns difference, two-sided p and Welch CI."""
    a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
    diff=a.mean()-b.mean()
    va=a.var(ddof=1)/len(a);vb=b.var(ddof=1)/len(b)
    se=np.sqrt(va+vb)
    if se==0:return float(diff),float(diff),float(diff),1.0 if diff==0 else 0.0
    df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
    crit=stats.t.ppf(.975,df)
    return float(diff),float(diff-crit*se),float(diff+crit*se),float(2*stats.t.sf(abs(diff/se),df))

def wilson(k,n):
    p=k/n;den=1+Z**2/n
    mid=(p+Z**2/(2*n))/den
    half=Z*np.sqrt(p*(1-p)/n+Z**2/(4*n*n))/den
    return mid-half,mid+half

def conversion(a,b):
    a=np.asarray(a)>0;b=np.asarray(b)>0
    p=a.mean();q=b.mean();d=p-q
    la,ua=wilson(a.sum(),len(a));lb,ub=wilson(b.sum(),len(b))
    lo=d-np.sqrt((p-la)**2+(ub-q)**2)
    hi=d+np.sqrt((ua-p)**2+(q-lb)**2)
    pooled=(a.sum()+b.sum())/(len(a)+len(b))
    se=np.sqrt(pooled*(1-pooled)*(1/len(a)+1/len(b)))
    pv=2*stats.norm.sf(abs(d/se)) if se else (1 if d==0 else 0)
    return float(p),float(q),float(d),float(lo),float(hi),float(pv)

def ratio_delta(y_a,n_a,y_b,n_b):
    """Cluster delta-method variance using per-assigned-user numerator/denominator pairs."""
    y_a,n_a,y_b,n_b=map(lambda x:np.asarray(x,dtype=float),(y_a,n_a,y_b,n_b))
    if n_a.sum()==0 or n_b.sum()==0:return None
    ra=y_a.sum()/n_a.sum();rb=y_b.sum()/n_b.sum();d=ra-rb
    influence_a=(y_a-ra*n_a)/n_a.mean();influence_b=(y_b-rb*n_b)/n_b.mean()
    se=np.sqrt(influence_a.var(ddof=1)/len(y_a)+influence_b.var(ddof=1)/len(y_b))
    p=max(1e-300,2*stats.norm.sf(abs(d/se))) if se else (1 if d==0 else 1e-300)
    return float(ra),float(rb),float(d),float(d-Z*se),float(d+Z*se),float(p)

def boot_means(matrix,rng,reps=BOOT):
    """Within-arm empirical user bootstrap; whole user rows sampled together.
    Batched multinomial counts equivalent to sampling n users with replacement.
    """
    x=np.asarray(matrix,dtype=float);n=len(x)
    result=np.empty((reps,x.shape[1]))
    for start in range(0,reps,64):
        end=min(reps,start+64)
        weights=np.array([np.bincount(rng.integers(0,n,n),minlength=n) for _ in range(end-start)],dtype=float)
        result[start:end]=weights@x/n
    return result

def ci(x):
    x=np.asarray(x);x=x[np.isfinite(x)]
    if len(x)==0:return [None,None]
    return np.percentile(x,[2.5,97.5]).tolist()

def holm(pvals):
    p=np.asarray(pvals);order=np.argsort(p);n=len(p)
    adj=np.empty(n);adj[order]=np.minimum(1,np.maximum.accumulate((n-np.arange(n))*p[order]))
    return adj.tolist()

def rel(a,b):
    return float(100*(a/b-1)) if b!=0 else None

def smd(a,b):
    a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
    den=np.sqrt((a.var(ddof=1)+b.var(ddof=1))/2)
    return float((a.mean()-b.mean())/den) if den else 0.0 if a.mean()==b.mean() else None

def metric(name,a,b,unit,boot_a=None,boot_b=None,method="Welch user-level"):
    d,lo,hi,p=welch(a,b)
    out=dict(metric=name,unit=unit,free=float(np.mean(a)),control=float(np.mean(b)),difference=d,relative_lift_pct=rel(np.mean(a),np.mean(b)),ci95=[lo,hi],p_value=p,method=method)
    if boot_a is not None:
        out["bootstrap_ci95"]=ci(boot_a-boot_b)
        if np.all(boot_b!=0):out["bootstrap_relative_ci95"]=ci(100*(boot_a/boot_b-1))
    return out

def ratio_metric(name,ya,na,yb,nb,boot_a=None,boot_b=None):
    result=ratio_delta(ya,na,yb,nb)
    if result is None:return dict(metric=name,status="undefined: zero order denominator")
    a,b,d,lo,hi,p=result
    out=dict(metric=name,unit="INR/order",free=a,control=b,difference=d,relative_lift_pct=rel(a,b),ci95=[lo,hi],p_value=p,method="User-cluster ratio delta method; conditional order mix, p-value floored at 1e-300 for numerical underflow")
    if boot_a is not None:out["bootstrap_ci95"]=ci(boot_a-boot_b)
    return out
