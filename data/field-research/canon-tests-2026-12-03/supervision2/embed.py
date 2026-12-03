"""Title embeddings (local MiniLM cache only, no download) for English-language thesis titles (2026-12-03).
usage: embed.py <prep.pkl> <work_dir>  -> work_dir/emb.npy (rows in pairs.py thesis order; zeros if not English)"""
import sys, os
os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['TRANSFORMERS_OFFLINE'] = '1'
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import load, lang_of
d = load(sys.argv[1]); T, bib = d['T'], d['bib']
ids = sorted(t for t in T if len(bib.get(t, ())) >= 20)
titles = [T[t]['title'] for t in ids]; del d
lang = np.array([lang_of(s) for s in titles]); en = np.where(lang == 'en')[0]
import torch; torch.set_num_threads(4)
from sentence_transformers import SentenceTransformer
m = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device='cpu')
E = np.zeros((len(ids), 384), np.float32)
E[en] = m.encode([titles[i] for i in en], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
np.save(sys.argv[2] + '/emb.npy', E); print('embedded', len(en), 'of', len(ids))
