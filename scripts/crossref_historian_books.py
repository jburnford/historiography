"""Loader for the historian-name books layer (2026-12-02): Crossref books of 2016-2026 the graph lacked, found because a
printed author / editor bears the name of exactly one person key with historian evidence. Linked layer only, never the
key log. Same pattern as scripts/crossref_recent_books.py; build_graph passes in its own structures.

Table (written by scripts/crossref_historian_books_table.py; round folder data/identifiers/historian-name-books-2026-12-02):
- data/graph/crossref-historian-books.csv.gz  one row per book: `doi:` node key, title, subtitle, year, publisher, type,
  ISBNs, printed authors / editors, the credited person key and its role (author / editor), class (L1 / L2 / L3), the
  supporting fact, the printed name, alternates

Classes (owner's approval of 2026-12-02, data/identifiers/historian-books-probe-2026-12-02):
  L1  unique full-name match to one historian-role key + a strong fact (the key's ORCID on the record, one of its
      institutions in the printed affiliation, or a rare title word shared with its earlier titles)
  L2  unique full-name match, the name rare in Crossref (<= 10 works of 2016+, <= 1 ORCID); the key not resting on an
      old history PhD alone
  L3  (approved 2026-12-03, data/identifiers/historian-name-books-l3-2026-12-03) unique full-name match without a fact
      in the probe, confirmed by OpenAlex under the stricter dated-C2 rule (the key's ORCID, an ORCID on the key's works,
      a shared OpenAlex author id with a key work of the 15 years before the book, or a matching institution); basis =
      that evidence
Refuted (book, key) pairs (data/graph/crossref-historian-books-refuted.csv.gz) are left out by the table builder; the
loader does not read that table.

What the loader does
1. Each book: if its DOI or an alternate DOI already resolves to a work node (keyed since, or made by another layer),
   nothing is added and no credit is given (report `historian_name_books_book_on_existing_node`); else an unkeyed `doi:`
   work node, kind book, with title (+ subtitle), year, ISBNs, the alternates as anchors, editors_printed for edited books.
2. One credit per book, only on a node this layer adds: AUTHORED (role author) or EDITED (role editor), evidence linked,
   state linked, source historian-name-books:<class>, basis = the supporting fact. The person key is looked up again in
   the key log here (merges followed); a key that no longer resolves to exactly one person key gives no credit.

In scripts/build_graph.py:
    from crossref_historian_books import historian_books      # with the other imports
    hnb_authored, hnb_edited = historian_books(state, types, works, wi, unkeyed, resolve, report)
        # right after the recent_books call
and after `linked['EDITED'] += rbk_edited`:
    linked['AUTHORED'] += hnb_authored
    linked['EDITED'] += hnb_edited
"""
import csv
import gzip
import os
from pathlib import Path

from crossref_recent_books import _tracked, contributors

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / 'data/graph/crossref-historian-books.csv.gz'
SOURCE = 'historian-name-books'
TAG = 'historian_name_books'


def _rows(path):
    with gzip.open(path, 'rt', newline='', encoding='utf-8') as fh:
        yield from csv.DictReader(fh)


def historian_books(state, types, works, wi, unkeyed, resolve, report, books=BOOKS, tag=TAG):
    """Add the book nodes and their name credits. Mutates works / wi / unkeyed / types in place; returns
    (AUTHORED rows, EDITED rows), evidence linked, for build_graph to merge."""
    if os.environ.get('BUILD_PASS5_OFF') or not books.exists():
        return [], []
    _tracked([books])
    authored, edited, seen = [], [], set()
    for r in _rows(books):
        report[f'{tag}_rows'] += 1
        key = r['doi']
        alts = [a for a in (r['alternates'] or '').split(';') if a]
        if next((n for x in [key] + alts if (n := resolve(x)) and n in wi), None) or key in wi:
            report[f'{tag}_book_on_existing_node'] += 1
            continue
        title = r['title'] + (f": {r['subtitle']}" if r['subtitle'] else '')
        eds = [n for role, n, _ in contributors(r['contributors']) if role == 'editor']
        w = dict(key=key, label=title or None, resolution='unkeyed', anchors=sorted([key] + alts), kind='book', lccn=None,
                 year=int(r['year']) if (r['year'] or '').isdigit() else None, reviewer_names=[], journal=None,
                 isbn=r['isbns'] or None, editors_printed='; '.join(eds) if eds and r['type'] == 'edited-book' else None)
        works.append(w)
        wi[key] = w
        unkeyed.add(key)
        types[key] = 'work'
        report[f'{tag}_nodes_added'] += 1
        report[f"{tag}_nodes_added_{r['class']}"] += 1
        ks = [k for k in state.lookup(r['person']) if types.get(k) == 'person']
        if len(ks) != 1:
            report[f'{tag}_person_not_one_key'] += 1
            continue
        if ks[0] != r['person']:
            report[f'{tag}_person_followed_to_successor'] += 1
        role = 'editor' if r['role'] == 'editor' else 'author'
        if (ks[0], key, role) in seen:
            continue
        seen.add((ks[0], key, role))
        row = {'from': ks[0], 'to': key, 'claim': f"{SOURCE}:{r['class']}:{key[4:]}", 'resolution': 'linked',
               'source': f"{SOURCE}:{r['class']}", 'state': 'linked', 'role': role, 'basis': r['fact'] or None}
        (edited if role == 'editor' else authored).append(row)
        report[f"{tag}_{'EDITED' if role == 'editor' else 'AUTHORED'}_{r['class']}"] += 1
    return authored, edited
