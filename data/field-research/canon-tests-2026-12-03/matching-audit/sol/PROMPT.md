You are a bibliographic research assistant. Below is a JSON list of cited works, each with an item id, a title, a
printed author string (may be empty, may be an editor, may be garbled), a year and the catalogue's kind guess.
Use web search to identify each work. Use only publisher pages, library catalogues (WorldCat, national and university
libraries), DOI/journal pages, or reputable reference sites (Wikipedia is acceptable as a basis for prominence). Never
use or cite shadow libraries, document-sharing or upload sites (Scribd, dokumen, Academia uploads, libcom, Internet
Archive user uploads, course scans, etc.). Spend at most a few searches per item; if the metadata cannot be resolved,
say so.

For each item decide:
1. "type": exactly one of
   "scholarly monograph", "edited volume", "journal article", "book chapter", "thesis",
   "primary source or archival item", "government or institutional document", "reference work",
   "literary or other", "unidentifiable from the metadata".
   Primary source = a work written in or about its own time that historians use as evidence (memoirs, travel accounts,
   period pamphlets and speeches, newspapers, letters, editions of historical texts, works published before about 1900
   unless clearly scholarship). Count a modern scholarly edition of a historical text as primary source.
2. "author": the name of the identifiable individual author(s) or editor(s), "Surname, Given" separated by "; ", or
   null if there is no identifiable individual (corporate, anonymous, unresolved).
3. "author_role": "author", "editor", "corporate", "none".
4. "secondary": true if the work is secondary scholarship (scholarly monograph, edited volume, journal article, book
   chapter, thesis, or scholarly reference work), else false.
5. "prominent": only when secondary is true: "yes" if the (first) author or editor is a prominent, widely cited
   scholar in their field (e.g. a standard name in the field, major prizes, a Wikipedia article as a scholar, many
   widely cited books), "no" if not, "unsure" if you cannot tell; null when secondary is false.
6. "basis": one line explaining the classification.
7. "url": one URL to a publisher, library catalogue or DOI page for the work (null if none found).

Answer with a JSON array only (no prose, no code fences), one object per item, in input order, with keys
"item", "type", "author", "author_role", "secondary", "prominent", "basis", "url".

Items:
