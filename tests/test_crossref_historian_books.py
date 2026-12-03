"""Loader of the historian-name books layer (scripts/crossref_historian_books.py; 2026-12-02): book nodes and one name
credit each, AUTHORED or EDITED, evidence linked, person keys looked up again in the key log."""
import csv
import gzip
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import build_graph as B  # noqa: E402
import crossref_historian_books as H  # noqa: E402

COLS = ['doi', 'title', 'subtitle', 'year', 'publisher', 'type', 'isbns', 'contributors', 'person', 'role', 'class',
        'fact', 'printed', 'person_label', 'probe_key', 'alternates', 'source', 'round']


class FakeState:
    def __init__(self, lookups):
        self.lookups = lookups

    def lookup(self, name):
        return self.lookups.get(name, [])


def write(path, rows):
    with gzip.open(path, 'wt', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, COLS, restval='')
        w.writeheader()
        w.writerows(rows)


class Loader(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.books = Path(self.tmp.name) / 'b.csv.gz'
        write(self.books, [
            # L1 monograph, author credit by ORCID fact
            dict(doi='doi:10.9/h1', title='Rivers of Empire', subtitle='Water in Colonial India', year='2019', type='monograph',
                 isbns='9780000000001', contributors='author|Ann Smith|0000-0000-0000-0001', person='p-1', role='author',
                 **{'class': 'L1'}, fact='orcid:0000-0000-0000-0001', alternates='doi:10.2307/j.ctv9'),
            # L2 edited book: EDITED credit, editors printed on the node
            dict(doi='doi:10.9/h2', title='Histories', year='2021', type='edited-book',
                 contributors='editor|Dee Roe|; editor|Bo Lee|', person='p-4', role='editor', **{'class': 'L2'},
                 fact='rare name: 3 Crossref works 2016+, 0 ORCID'),
            # the probe key was merged since: the credit goes to the successor
            dict(doi='doi:10.9/h3', title='Merged', year='2020', type='book', contributors='author|Cy Ng|',
                 person='p-5', role='author', **{'class': 'L2'}, fact='rare name'),
            # the probe key was split: node added, no credit
            dict(doi='doi:10.9/h4', title='Split', year='2020', type='book', contributors='author|Ed Fox|',
                 person='p-6', role='author', **{'class': 'L1'}, fact='title words:fox'),
            # L3 (2026-12-03): OpenAlex dated-C2 confirmation, edited book, the evidence as the basis
            dict(doi='doi:10.9/h6', title='Ports', year='2022', type='edited-book', contributors='editor|Ann Smith|',
                 person='p-1', role='editor', **{'class': 'L3'},
                 fact='shared works:2 under OpenAlex author A1, e.g. W1(2015), W2(?)'),
            # an alternate DOI is already a graph node: nothing added, no credit
            dict(doi='doi:10.9/h5', title='Held', year='2020', type='book', contributors='author|Ann Smith|',
                 person='p-1', role='author', **{'class': 'L1'}, fact='title words:held', alternates='doi:10.1/old'),
        ])
        self.state = FakeState({'p-1': ['p-1'], 'p-4': ['p-4'], 'p-5': ['p-50'], 'p-6': ['p-60', 'p-61']})
        old = dict(key='doi:10.1/old', label='Held', resolution='unkeyed', anchors=['doi:10.1/old'], kind='book', lccn=None,
                   year=2020, reviewer_names=[], journal=None)
        self.works = [old]
        self.wi = {old['key']: old}
        self.unkeyed = {old['key']}
        self.types = {old['key']: 'work', **{k: 'person' for k in ('p-1', 'p-4', 'p-50', 'p-60', 'p-61')}}
        self.report = Counter()
        resolve = B.work_resolver(self.state, self.types, self.unkeyed, {})
        self.authored, self.edited = H.historian_books(self.state, self.types, self.works, self.wi, self.unkeyed, resolve,
                                                       self.report, books=self.books)

    def tearDown(self):
        self.tmp.cleanup()

    def test_nodes(self):
        h1 = self.wi['doi:10.9/h1']
        self.assertEqual((h1['kind'], h1['resolution'], h1['year'], h1['label']),
                         ('book', 'unkeyed', 2019, 'Rivers of Empire: Water in Colonial India'))
        self.assertEqual(h1['anchors'], ['doi:10.2307/j.ctv9', 'doi:10.9/h1'])
        self.assertIsNone(h1['editors_printed'])
        self.assertEqual(self.wi['doi:10.9/h2']['editors_printed'], 'Dee Roe; Bo Lee')
        self.assertNotIn('doi:10.9/h5', self.wi)
        self.assertIn('doi:10.9/h4', self.unkeyed)
        self.assertEqual(self.report['historian_name_books_rows'], 6)
        self.assertEqual(self.report['historian_name_books_nodes_added'], 5)
        self.assertEqual(self.report['historian_name_books_nodes_added_L3'], 1)
        self.assertEqual(self.report['historian_name_books_book_on_existing_node'], 1)

    def test_credits(self):
        self.assertEqual([(c['from'], c['to'], c['role']) for c in self.authored],
                         [('p-1', 'doi:10.9/h1', 'author'), ('p-50', 'doi:10.9/h3', 'author')])
        self.assertEqual([(c['from'], c['to'], c['role']) for c in self.edited],
                         [('p-4', 'doi:10.9/h2', 'editor'), ('p-1', 'doi:10.9/h6', 'editor')])
        for c in self.authored + self.edited:
            self.assertEqual(c['resolution'], 'linked')
            self.assertTrue(c['source'].startswith('historian-name-books:L'))
        self.assertEqual(self.authored[0]['basis'], 'orcid:0000-0000-0000-0001')
        self.assertEqual(self.report['historian_name_books_person_not_one_key'], 1)
        self.assertEqual(self.report['historian_name_books_person_followed_to_successor'], 1)
        self.assertEqual(self.report['historian_name_books_AUTHORED_L1'], 1)
        self.assertEqual(self.report['historian_name_books_EDITED_L2'], 1)
        self.assertEqual(self.report['historian_name_books_EDITED_L3'], 1)
        l3 = self.edited[1]
        self.assertEqual((l3['source'], l3['claim']), ('historian-name-books:L3', 'historian-name-books:L3:10.9/h6'))
        self.assertTrue(l3['basis'].startswith('shared works:2'))


class Table(unittest.TestCase):
    """The tracked table: one row per book, the three approved classes, credits on person keys, no recent-books twin, no
    refuted (book, key) pair."""

    def test_table(self):
        if not H.BOOKS.exists():
            self.skipTest('table not written')
        rows = list(H._rows(H.BOOKS))
        self.assertEqual(len({r['doi'] for r in rows}), len(rows))
        self.assertEqual({r['class'] for r in rows}, {'L1', 'L2', 'L3'})
        for r in rows:
            if r['class'] == 'L3':
                self.assertEqual(r['round'], 'historian-name-books-l3-2026-12-03')
                self.assertRegex(r['fact'], r'^(orcid|shared works|institution)')
        refuted = Path(H.ROOT / 'data/graph/crossref-historian-books-refuted.csv.gz')
        if refuted.exists():
            ref = list(H._rows(refuted))
            self.assertTrue(ref and all(r['rule'] == 'hand-check' or r['rule'].startswith('openalex:R') for r in ref))
            pairs = {(r['doi'].lower(), r['person']) for r in ref}
            for r in rows:
                for d in [r['doi']] + [a for a in (r['alternates'] or '').split(';') if a]:
                    self.assertNotIn((d.lower(), r['person']), pairs)
        self.assertEqual({r['role'] for r in rows}, {'author', 'editor'})
        self.assertTrue(all(r['person'].startswith('p-') and r['fact'] for r in rows))
        recent = Path(H.ROOT / 'data/graph/crossref-recent-books.csv.gz')
        if recent.exists():
            have = set()
            for r in H._rows(recent):
                have |= {r['doi'].lower()} | {a.lower() for a in (r['alternates'] or '').split(';') if a}
            ours = {r['doi'].lower() for r in rows} | {a.lower() for r in rows for a in (r['alternates'] or '').split(';') if a}
            self.assertFalse(ours & have)


if __name__ == '__main__':
    unittest.main()
