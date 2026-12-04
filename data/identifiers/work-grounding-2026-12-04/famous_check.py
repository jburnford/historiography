"""Step 5c: completeness of clusters for the 20 famous works listed in famous-works-blind.txt (chosen before results).
For each: every thesis-cited key credited to the author whose title matches the work in any language we could think of,
and the clusters those keys fell into. Usage: python3 famous_check.py <N>"""
import csv, sys, re, collections
N = int(sys.argv[1]); SUF = '' if N == 300 else f'-{N}'
F = [('Foucault', r'surveiller et punir|discipline and punish|vigiar e punir|vigilar y castigar|überwachen und strafen|sorvegliare e punire'),
     ('Foucault', r'volont[eé] de savoir|histoire de la sexualit|history of sexuality|hist[oó]ria da sexualidade|historia de la sexualidad|sexualit[äa]t und wahrheit'),
     ('Anderson', r'imagined communities|comunidades imaginadas|comunit[aà] immaginate|imaginaire national|erfindung der nation'),
     ('Thompson', r'making of the english working class|forma[cç][aã]o da classe oper[aá]ria|formation de la classe ouvri|formaci[oó]n de la clase obrera'),
     ('Said', r'^orientalism|orientalismo|orientalisme'),
     ('Bourdieu', r'^la distinction|^distinction|a distin[cç][aã]o|la distinci[oó]n|die feinen unterschiede'),
     ('Braudel', r'm[eé]diterran[eé]e et le monde|the mediterranean and the mediterranean world|o mediterr[aâ]neo e o mundo|el mediterr[aá]neo y el mundo'),
     ('Habermas', r'strukturwandel|structural transformation of the public|mudan[cç]a estrutural|espace public|historia y cr[ií]tica de la opini'),
     ('Bloch', r"apologie pour l'histoire|historian's craft|apologia da hist|m[eé]tier d'historien|oficio de historiador|introducci[oó]n a la historia"),
     ('Geertz', r'interpretation of cultures|interpreta[cç][aã]o das culturas|interpretaci[oó]n de las culturas'),
     ('Scott', r'weapons of the weak|armas dos fracos|armas de los d[eé]biles'),
     ('Butler', r'gender trouble|problemas de g[eê]nero|trouble dans le genre|el g[eé]nero en disputa|unbehagen der geschlechter'),
     ('Chakrabarty', r'provincializing europe|provincialiser l|provincializar'),
     ('Ginzburg', r'formaggio e i vermi|cheese and the worms|o queijo e os vermes|le fromage et les vers|el queso y los gusanos|der k[äa]se und die w[üu]rmer'),
     ('Le Goff', r'storia e memoria|hist[oó]ria e mem[oó]ria|histoire et m[eé]moire|history and memory'),
     ('Certeau', r"invention du quotidien|practice of everyday life|inven[cç][aã]o do cotidiano|invenci[oó]n de lo cotidiano"),
     ('Elias', r'prozess der zivilisation|proze(ss|ß) der zivilisation|civilizing process|processo civilizador|processus de civilisation|civilisation des m[oœ]eurs|dynamique de l.occident|proceso de la civilizaci'),
     ('Hobsbawm', r'age of extremes|era dos extremos|historia del siglo xx|[aâ]ge des extr[eê]mes'),
     ('Fanon', r'damn[eé]s de la terre|wretched of the earth|condenados da terra|condenados de la tierra'),
     ('Arendt', r'origins of totalitarianism|origens do totalitarismo|origenes del totalitarismo|or[ií]genes del totalitarismo|elemente und ur|origines du totalitarisme')]
mem = list(csv.DictReader(open(f'cluster-members{SUF}.csv')))
cl = {r['cluster_id']: r for r in csv.DictReader(open(f'work-clusters{SUF}.csv'))}
pr = {r['person']: r['person_label'] for r in csv.DictReader(open(f'person-reach{SUF}.csv'))}
out = []
for sur, rx in F:
    pk = {p for p, l in pr.items() if sur.lower() in l.lower()}
    hits = [m for m in mem if set(m['credited_to'].split('|')) & pk and re.search(rx, m['label'], re.I)]
    cls = collections.Counter(m['cluster_id'] for m in hits)
    main = cls.most_common(1)[0][0] if cls else ''
    outside = [m for m in hits if m['cluster_id'] != main]
    theses_main = cl[main]['theses_all_members'] if main else 0
    out.append(dict(author=sur, pattern=rx[:60], keys_found=len(hits), clusters=len(cls), main_cluster=main,
                    wikidata_work=cl[main]['wikidata_work'] if main else '', main_cluster_theses=theses_main,
                    keys_outside_main='; '.join(f"{m['key']} {m['label'][:40]} ({m['theses']})" for m in outside)[:500],
                    complete='yes' if hits and not outside else ('no' if hits else 'not found')))
with open(f'famous-works-check{SUF}.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o['author'], o['keys_found'], o['clusters'], o['wikidata_work'], o['main_cluster_theses'], o['complete'], o['keys_outside_main'][:200])
