"""Check: is cohesion an artefact of pooling theses (long bibliographies) with articles? Recompute it for named people
inside theses only and inside parsed articles only (each against its own random baseline), 2015-2019."""
import duckdb, numpy as np, scipy.sparse as sp, collections
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.preprocessing import normalize
db=duckdb.connect('/home/jic823/historiography/data/field-research/canon-ego-fields-2026-12-03/shares.duckdb',read_only=True)
G='/home/jic823/historiography/build/graph'
NAMES=['Michel Foucault','E. P. Thompson','Dipesh Chakrabarty','Moyn, Samuel','Sven Beckert','Saidiya Hartman','Patrick Wolfe','William Cronon','George Chauncey','William M. Reddy','Hinton, Elizabeth','Walter Johnson','Barbara H. Rosenwein','Robert C. Allen']
keys={n:db.execute(f"select p.key from '{G}/person.parquet' p join s on s.person=p.key where label=? group by 1 order by sum(th_n+art_n) desc limit 1",[n]).fetchone()[0] for n in NAMES}
for kind,cond in (('theses',"kind='thesis'"),('parsed articles',"kind='article' and js")):
    h=db.execute(f"select item,person from h where w=3 and {cond}").fetchall()
    ic=collections.Counter(i for i,_ in h); pc=collections.Counter(p for _,p in h)
    items=[i for i,n in ic.items() if n>=5]; ii={i:k for k,i in enumerate(items)}; people=[p for p,n in pc.items() if n>=3]; pi={p:k for k,p in enumerate(people)}
    r=[];c=[]
    for i,p in h:
        if i in ii and p in pi: r.append(ii[i]); c.append(pi[p])
    M=sp.csr_matrix((np.ones(len(r)),(r,c)),shape=(len(items),len(people))); M.data[:]=1
    X=normalize(TfidfTransformer(sublinear_tf=True).fit_transform(M)).tocsr(); Mc=M.tocsc(); Xc=X.tocsc()
    rs=np.random.RandomState(0); idx=rs.choice(len(items),min(3000,len(items)),replace=False); s=np.asarray(X[idx].sum(0)).ravel(); m=len(idx); base=(s@s-m)/(m*(m-1))
    out=[]
    for n,k in keys.items():
        if k not in pi or Mc[:,pi[k]].nnz<12: out.append(f'{n}: -'); continue
        t=pi[k]; rows=Mc[:,t].indices; nn=len(rows); s=np.asarray(X[rows].sum(0)).ravel(); xt=Xc[:,t].toarray().ravel()[rows]; s[t]=0; n2=1-xt**2
        out.append(f'{n}: {((s@s-n2.sum())/(nn*(nn-1))/n2.mean()/base):.1f} (n {nn})')
    print(kind, len(items), '|', ' ; '.join(out))
