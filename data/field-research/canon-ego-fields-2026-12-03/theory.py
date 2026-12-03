import re
import duckdb
D='/home/jic823/historiography/data/field-research/canon-ego-fields-2026-12-03'
db=duckdb.connect(D+'/shares.duckdb',read_only=True); q=lambda s,*a: db.execute(s,a).fetchall()
G='/home/jic823/historiography/build/graph'
db.execute(f"create temp table nm as select p.key,p.label,sum(art_n+th_n) n from '{G}/person.parquet' p join s on s.person=p.key group by all")
db.execute("create temp table life as select * from read_csv_auto('/home/jic823/historiography/data/person-facts/life-years.csv.gz')")
T={'born before 1900':['Karl Marx','Max Weber','%Durkheim%','%Gramsci%','Walter Benjamin','%Freud, Sigmund%','%Polanyi, Karl%','%Elias, Norbert%','Maurice Halbwachs','%Bakhtin%','%Schmitt, Carl%','%Simmel%','%Du Bois%','%Mauss%'],
 'born 1900-1934':['Michel Foucault','Pierre Bourdieu','Jürgen Habermas','Clifford Geertz','%Derrida%','Hannah Arendt','%Certeau%','%Lefebvre, Henri%','%Fanon%','%Barthes%','%Deleuze%','p-1093','Mary Douglas','%Turner, Victor%','%Sahlins%','p-821','%Goffman%','Raymond Williams','p-1319','%Wallerstein%','Charles Tilly','%Luhmann%','p-211','%Althusser%','%Lévi-Strauss%','%Glissant%','%Sen, Amartya%','%Jameson%'],
 'born 1935-1944':['Benedict Anderson','Edward Said','James C. Scott','David Harvey','%Giddens%','%Spivak%','%Agamben%','Donna Haraway','%Rancière%','%Hacking%','%Castells%','Michael Mann','%Sewell%','%Robinson, Cedric%','%Massey, Doreen%'],
 'born 1945 or later':['Bruno Latour','%Bhabha%','%Appadurai%','Theda Skocpol','Michel-Rolph Trouillot','Ann Laura Stoler','%Comaroff, Jean%','%Sedgwick%','Judith Butler','Timothy Mitchell','%Mbembe%','%Ahmed, Sara%','%Tsing, Anna%','Saidiya Hartman','%Brown, Wendy%','Piketty, Thomas','Acemoglu, D.','%Berlant%','%Puar%','p-113408','%Gilroy%','Glen Sean Coulthard','Eve Tuck','%Audra Simpson%','%Povinelli%','%Moten%','p-67','%Moore, Jason W%','%Nixon, Rob%','%Ferguson, James%','%Mahmood, Saba%','%Asad, Talal%','%Chatterjee, Partha%','%Graeber%','%Roediger%','%Crenshaw%','%Brubaker%','%Bennett, Jane%','%Barad%','%Muñoz, José%','%McKittrick%','%Lowe, Lisa%','%Byrd, Jodi%','%Moreton-Robinson%','%Tuhiwai%']}
def key(n):
    if re.fullmatch(r'p-\d+',n): return q('select key,label,n from nm where key=?',n)[0] if False else q('select key,label from nm where key=?',n)[0]
    r=q("select key,label from nm where label ilike ? order by n desc limit 1",n)
    if not r and ',' in n:
        a,b=n.strip('%').split(',',1); r=q("select key,label from nm where label ilike ? order by n desc limit 1",'%'+b.strip()+'%'+a.strip()+'%')
    return r[0] if r else None
allk=[]
for g,L in T.items():
    ks=[key(x) for x in L]; miss=[x for x,k in zip(L,ks) if not k]; ks=[k for k in ks if k]; allk+= [k[0] for k in ks]
    ph=','.join("'"+k[0]+"'" for k in ks)
    print(f'\n## {g} ({len(ks)} found; missing {miss})')
    print('  share per 10k: theses',[round(x[1],1) for x in q(f"select w,sum(th) from s where person in ({ph}) group by 1 order by 1")],'articles',[round(x[1],1) for x in q(f"select w,sum(art) from s where person in ({ph}) group by 1 order by 1")])
    print('  % citing 1+:', q(f"""select x.w, round(count(distinct item) filter(where kind='thesis')*100.0/any_value(t.nt),1), round(count(distinct item) filter(where kind='article' and panel)*100.0/any_value(t.na),1)
      from h x join (select w,count(distinct item) filter(where kind='thesis') nt,count(distinct item) filter(where kind='article' and panel) na from h group by 1) t using(w) where person in ({ph}) group by 1 order by 1"""))
    for k in ks:
        r=dict((w,(round(a,1),round(t,1))) for w,a,t in q("select w,art,th from s where person=?",k[0]))
        print('   ',k[1][:26].ljust(26),'th',[r.get(w,(0,0))[1] for w in (0,2,4)],'art',[r.get(w,(0,0))[0] for w in (0,2,4)])
ph=','.join("'"+k+"'" for k in allk)
print('\nALL THEORY: % citing 1+ (theses, panel articles):', q(f"""select x.w, round(count(distinct item) filter(where kind='thesis')*100.0/any_value(t.nt),1), round(count(distinct item) filter(where kind='article' and panel)*100.0/any_value(t.na),1)
      from h x join (select w,count(distinct item) filter(where kind='thesis') nt,count(distinct item) filter(where kind='article' and panel) na from h group by 1) t using(w) where person in ({ph}) group by 1 order by 1"""))
print('share per 10k: theses',[round(x[1],1) for x in q(f"select w,sum(th) from s where person in ({ph}) group by 1 order by 1")],'articles',[round(x[1],1) for x in q(f"select w,sum(art) from s where person in ({ph}) group by 1 order by 1")])
