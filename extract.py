from html.parser import HTMLParser
from pathlib import Path
import csv, hashlib, json, re
P = Path('.')
roots = {'original': '07133294d54adf3d100a25433633bf02edb06f2efb135c163f0233b8ea07b959', 'corrected': 'c65e95e09eab51165abe43ca7ae55124de669b9c2058c75a5bb09ac94afeeda3'}
H = lambda b: hashlib.sha256(b).hexdigest()
names = ['gross_million_gbp', 'alignment_million_gbp', 'gross_ex_alignment_million_gbp', 'reported_growth_percent']

class Reader(HTMLParser):

    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = None
        self.row = None
        self.buf = None
        self.part = None

    def handle_starttag(self, k, a):
        if k == 'table':
            self.table = {'caption': '', 'rows': []}
        if self.table is None:
            return
        if k == 'tr':
            self.row = []
        if k in ('td', 'th', 'caption'):
            self.part = k
            self.buf = []

    def handle_endtag(self, k):
        if self.table is None:
            return
        if k == self.part:
            t = ' '.join(''.join(self.buf).replace('−', '-').split())
            if k == 'caption':
                self.table['caption'] = t
            elif self.row is not None:
                self.row.append(t)
            self.buf = None
            self.part = None
        if k == 'tr' and self.row is not None:
            self.table['rows'].append(self.row)
            self.row = None
        if k == 'table':
            self.tables.append(self.table)
            self.table = None

    def handle_data(self, s):
        if self.buf is not None:
            self.buf.append(s)
url = 'https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/gdpfirstquarterlyestimateuk/januarytomarch2026'
out = {}
if (P / 'inputs').exists() or (P / 'source-pins.json').exists():
    raise ValueError('USE_FRESH_EXTRACTION_DIRECTORY')
if any(H((P / (k + '.html')).read_bytes()) != digest for k, digest in roots.items()):
    raise ValueError('EXACT_SOURCE_DIGEST_REQUIRED')
(P / 'captured.txt').read_text()
(P / 'inputs').mkdir(exist_ok=False)
for k, sha in roots.items():
    b = (P / (k + '.html')).read_bytes()
    if not H(b) == sha:
        raise ValueError('CHECK_FAILED_LINE_30')
    if k == 'corrected':
        if not (b'22 May 2026 15:25' in b and b'Total GDP and any other breakdowns' in b):
            raise ValueError('CHECK_FAILED_LINE_31')
    h = Reader()
    h.feed(b.decode())
    found = [t for t in h.tables if t['caption'].startswith('Table 3: Gross operating surplus of corporations')]
    if not len(found) == 1:
        raise ValueError('CHECK_FAILED_LINE_33')
    table = found[0]
    if not 'Quarter-on-quarter growth' in table['rows'][1]:
        raise ValueError('CHECK_FAILED_LINE_34')
    rows = [r for r in table['rows'] if r and re.fullmatch('Q[1-4] 20[0-9]{2}', r[0])]
    if not (len(rows) == 5 and all((len(r) == 5 for r in rows))):
        raise ValueError('CHECK_FAILED_LINE_36')
    f = P / 'inputs' / (k + '.csv')
    with f.open('w', newline='') as w:
        o = csv.writer(w, lineterminator='\n')
        o.writerow(['quarter', 'metric', 'value'])
        for r in rows:
            for n, v in zip(names, r[1:]):
                o.writerow([r[0], n, v])
    out[k] = {'publisher_url': url + ('/previous/v1' if k == 'original' else ''), 'source_html_sha256': sha, 'extract_sha256': H(f.read_bytes()), 'release_date': '2026-05-14', 'revision_notice_display': None if k == 'original' else '2026-05-22 15:25 (ONS display; timezone not inferred)', 'table': 'Table 3', 'captured_utc': (P / 'captured.txt').read_text().strip()}
(P / 'source-pins.json').write_text(json.dumps(out, sort_keys=True, indent=2) + '\n')
