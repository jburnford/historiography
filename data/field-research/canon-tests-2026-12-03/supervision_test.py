"""Do students of one supervisor share reading beyond what their specialism explains? (2026-12-03)

Design, to keep the control independent of the outcome:
- each thesis's cited works are split at random into halves A and B;
- theses are grouped into reading clusters from half A only (people cited, TF-IDF, SVD, k-means);
- similarity is measured on half B only (cosine over cited works), after removing every work written or edited by the
  thesis author or any of its supervisors;
- for each thesis with a sibling (another thesis sharing a recorded supervisor, within 8 years), the sibling's
  similarity is ranked among that thesis's similarities to all same-cluster theses with no shared supervisor (within 8
  years). Percentile 0.5 = a sibling is no closer than a random same-specialism thesis.
Also: same-cluster controls at the same institution; rare works only (cited by 2-5 theses in the whole corpus);
academic cousins (theses supervised by a doctoral sibling of the supervisor). Counts only.
"""
import csv, json, sys, collections, numpy as np, scipy.sparse as sp, duckdb
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import KMeans
from sklearn.preprocessing import normalize
G='/home/jic823/historiography/build/graph'; R='/home/jic823/historiography'
K=int(sys.argv[1]) if len(sys.argv)>1 else 100; SEED=int(sys.argv[2]) if len(sys.argv)>2 else 0
db=duckdb.connect(); db.execute("SET memory_limit='4GB'"); q=lambda s: db.execute(s).fetchall()
inst={('diss-thesis:'+r['id']):(r['country'],r['institution']) for r in csv.DictReader(open(R+'/data/field-research/dissertation-citations-2026-10-11/dissertations.csv'))}
T={}
for k,y,an in q(f"select key,year,anchors from '{G}/work.parquet' where kind='thesis' and year is not null and key in (select \"from\" from '{G}/cites.parquet')"):
    i=[inst[a] for a in an if a in inst]
    if i: T[k]=(y,i[0][0],i[0][1])
sup=collections.defaultdict(set)
for p,w in q(f"select \"from\",\"to\" from '{G}/supervised.parquet'"):
    if w in T: sup[w].add(p)
own=collections.defaultdict(set)   # person -> works written or edited
for t in ('authored','linked_authored','edited','linked_edited'):
    for p,w in q(f"select \"from\",\"to\" from '{G}/{t}.parquet'"): own[p].add(w)
auth=collections.defaultdict(set)
for p,w in q(f"select \"from\",\"to\" from '{G}/authored.parquet' where \"to\" in (select key from '{G}/work.parquet' where kind='thesis')"): auth[w].add(p)
bib=collections.defaultdict(set)
for f,t in q(f"select \"from\",\"to\" from '{G}/cites.parquet' where \"from\" in (select key from '{G}/work.parquet' where kind='thesis')"):
    if f in T: bib[f].add(t)
wc=collections.Counter(w for b in bib.values() for w in b)
rs=np.random.RandomState(SEED)
ids=[t for t in T if len(bib[t])>=20]; ix={t:i for i,t in enumerate(ids)}
A={};B={}
for t in ids:
    ex=set().union(*[own[p] for p in sup[t]|auth[t]]) if (sup[t]|auth[t]) else set()
    ws=sorted(bib[t]-ex); m=rs.rand(len(ws))<0.5
    A[t]=[w for w,x in zip(ws,m) if x]; B[t]=[w for w,x in zip(ws,m) if not x]
# clusters from half A, people level
wp=collections.defaultdict(list)
for p,w in q(f"select \"from\",\"to\" from '{G}/authored.parquet'"): wp[w].append(p)
pidx={}; r=[];c=[]
for t in ids:
    for w in A[t]:
        for p in wp.get(w,()):
            r.append(ix[t]); c.append(pidx.setdefault(p,len(pidx)))
MA=sp.csr_matrix((np.ones(len(r)),(r,c)),shape=(len(ids),len(pidx))); MA.data[:]=1
keepc=np.asarray(MA.sum(0)).ravel()>=3; MA=MA[:,keepc]
Z=normalize(TruncatedSVD(120,random_state=SEED).fit_transform(normalize(TfidfTransformer(sublinear_tf=True).fit_transform(MA))))
lab=KMeans(K,n_init=3,random_state=SEED).fit(Z).labels_
def mat(rare):
    widx={}; r=[];c=[]
    for t in ids:
        for w in B[t]:
            if wc[w]<2 or (rare and wc[w]>5): continue
            r.append(ix[t]); c.append(widx.setdefault(w,len(widx)))
    M=sp.csr_matrix((np.ones(len(r)),(r,c)),shape=(len(ids),len(widx))); M.data[:]=1; return M
year=np.array([T[t][0] for t in ids]); ins=np.array([T[t][2] for t in ids]); ctry=np.array([T[t][1] for t in ids])
advisor=collections.defaultdict(set)
for a,s in q(f"select \"from\",\"to\" from '{G}/advised.parquet'"): advisor[s].add(a)
gp={t:set().union(*[advisor[p] for p in sup[t]]) if sup[t] else set() for t in ids}
out={'K':K,'seed':SEED,'theses':len(ids),'with_supervisor':sum(1 for t in ids if sup[t])}
for name,rare in (('all works',False),('rare works (cited by 2-5 theses)',True)):
    M=mat(rare); n=np.sqrt(np.asarray(M.sum(1)).ravel()); n[n==0]=1
    pct=[];pct_i=[];sib_s=[];ctl_s=[];ctli_s=[];share=[];cshare=[];cous=[];pcous=[];by=collections.defaultdict(list)
    for k in range(K):
        m=np.where(lab==k)[0]
        if len(m)<10: continue
        S=(M[m]@M[m].T).toarray()/np.outer(n[m],n[m])
        for a,i in enumerate(m):
            t=ids[i]
            if not sup[t]: continue
            near=np.abs(year[m]-year[i])<=8; near[a]=False
            sh=np.array([bool(sup[t]&sup[ids[j]]) for j in m])
            sib=np.where(near&sh)[0]; ctl=np.where(near&~sh)[0]
            if len(sib)==0 or len(ctl)<5: 
                cz=np.where(near&~sh&np.array([bool(gp[t]&gp[ids[j]]) and not (sup[t]&sup[ids[j]]) for j in m]))[0]
            else:
                s=S[a,sib].mean(); cs=S[a,ctl]
                pct.append((cs<s).mean()+0.5*(cs==s).mean()); sib_s.append(s); ctl_s.append(cs.mean())
                share.append((S[a,sib]>0).mean()); cshare.append((cs>0).mean()); by[ctry[i]].append(pct[-1])
                ci=ctl[ins[m][ctl]==ins[i]]
                if len(ci)>=3: pct_i.append((S[a,ci]<s).mean()+0.5*(S[a,ci]==s).mean()); ctli_s.append((s,S[a,ci].mean()))
                cz=np.where(near&~sh&np.array([bool(gp[t]&gp[ids[j]]) for j in m]))[0]
            if len(cz) and len(ctl)>=5:
                s=S[a,cz].mean(); cs=S[a,np.setdiff1d(ctl,cz)]
                if len(cs)>=5: pcous.append((cs<s).mean()+0.5*(cs==s).mean()); cous.append((s,cs.mean()))
    o={'theses_tested':len(pct),'mean_percentile_of_sibling_among_same_cluster':round(float(np.mean(pct)),3),'share_of_theses_where_sibling_above_median':round(float(np.mean(np.array(pct)>0.5)),3),
       'mean_similarity_sibling':round(float(np.mean(sib_s)),4),'mean_similarity_same_cluster_control':round(float(np.mean(ctl_s)),4),'ratio':round(float(np.mean(sib_s)/np.mean(ctl_s)),2),
       'pairs_sharing_any_work_sibling':round(float(np.mean(share)),3),'pairs_sharing_any_work_control':round(float(np.mean(cshare)),3),
       'same_institution_control':{'theses':len(pct_i),'mean_percentile':round(float(np.mean(pct_i)),3),'ratio':round(float(np.mean([a for a,_ in ctli_s])/np.mean([b for _,b in ctli_s])),2)} if pct_i else None,
       'cousins':{'theses':len(pcous),'mean_percentile':round(float(np.mean(pcous)),3),'ratio':round(float(np.mean([a for a,_ in cous])/max(np.mean([b for _,b in cous]),1e-9)),2)} if pcous else None,
       'by_country':{c:(len(v),round(float(np.mean(v)),3)) for c,v in sorted(by.items()) if len(v)>=30}}
    out[name]=o
# no-cluster baseline for comparison with the 3.9x figure: sibling vs same-institution, different supervisor, any cluster
M=mat(False); n=np.sqrt(np.asarray(M.sum(1)).ravel()); n[n==0]=1; a_=[];b_=[]
byi=collections.defaultdict(list)
for i,t in enumerate(ids): byi[ins[i]].append(i)
for i,t in enumerate(ids):
    if not sup[t]: continue
    peers=[j for j in byi[ins[i]] if j!=i and abs(year[j]-year[i])<=8]
    sib=[j for j in peers if sup[t]&sup[ids[j]]]; oth=[j for j in peers if sup[ids[j]] and not (sup[t]&sup[ids[j]])]
    if sib and len(oth)>=3:
        v=M[i]; a_.append(np.mean([(v@M[j].T)[0,0]/(n[i]*n[j]) for j in sib])); oj=rs.choice(oth,min(20,len(oth)),replace=False); b_.append(np.mean([(v@M[j].T)[0,0]/(n[i]*n[j]) for j in oj]))
out['unmatched_same_institution']={'theses':len(a_),'ratio':round(float(np.mean(a_)/np.mean(b_)),2),'sibling_higher':round(float(np.mean(np.array(a_)>np.array(b_))),3)}
print(json.dumps(out,indent=1))
json.dump(out,open(__file__.rsplit('/',1)[0]+f'/supervision-K{K}-seed{SEED}.json','w'),indent=1)
