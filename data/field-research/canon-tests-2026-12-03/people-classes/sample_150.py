"""Draw the blind re-coding sample: 150 random people (seed 20261203) from
list.csv, shuffled, showing only key, label, graph life years and top works
(no codes, no ranks). Writes recode/sample_150_view.txt."""
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, 'list.csv'), encoding='utf-8')))
rng = random.Random(20261203)
sample = rng.sample(rows, 150)
os.makedirs(os.path.join(HERE, 'recode'), exist_ok=True)
with open(os.path.join(HERE, 'recode', 'sample_150_view.txt'), 'w', encoding='utf-8') as fh:
    for r in sample:
        b = (r['birth'] or '').split('.')[0]
        d = (r['death'] or '').split('.')[0]
        works = ' ; '.join(' '.join(r[f'work{i}'].split())[:60] for i in (1, 2, 3) if r[f'work{i}'])
        fh.write(f"{r['key']}|{r['label']}|{b}-{d}|{works}\n")
print('wrote', len(sample))
