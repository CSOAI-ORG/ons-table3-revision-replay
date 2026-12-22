from pathlib import Path
import tempfile, subprocess, sys, shutil, hashlib, csv
from time import monotonic
P = Path(__file__).resolve().parent
want = (P / 'expected/table3-diff.csv').read_bytes()
items = list(csv.DictReader(want.decode().splitlines()))
if not (len(items) == 20 and sum((x['changed'] == 'true' for x in items)) == 11):
    raise ValueError('CHECK_FAILED_LINE_7')
with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp)
    for k, args, cause in [('normal', ['o.csv', 'c.csv'], None), ('reverse', ['c.csv', 'o.csv'], None), ('changed', ['bad.csv', 'c.csv'], 'UNKNOWN_INPUT_DIGEST'), ('duplicate', ['c.csv', 'c.csv'], 'DUPLICATE_EDITION'), ('missing', ['c.csv'], 'MISSING_EDITION')]:
        d = t / k
        d.mkdir()
        shutil.copy(P / 'inputs/original.csv', d / 'o.csv')
        shutil.copy(P / 'inputs/corrected.csv', d / 'c.csv')
        b = (d / 'o.csv').read_bytes()
        if not b'159463' in b:
            raise ValueError('CHECK_FAILED_LINE_15')
        (d / 'bad.csv').write_bytes(b.replace(b'159463', b'159464', 1))
        begin = monotonic()
        r = subprocess.run([sys.executable, *(['-O'] if sys.flags.optimize else []), '-I', '-B', str(P / 'replay.py'), *args], cwd=d, capture_output=True)
        f = d / 'results/table3-diff.csv'
        if cause is None:
            if not (r.returncode == 0 and f.read_bytes() == want):
                raise ValueError('CHECK_FAILED_LINE_20')
        elif not (r.returncode == 2 and r.stderr.decode().strip() == cause and (not f.exists())):
            raise ValueError('CHECK_FAILED_LINE_21')
        print(k, 'match' if cause is None else cause, 'elapsed_s', round(monotonic() - begin, 3))
        if k == 'normal':
            saved = f.read_bytes()
            repeated = subprocess.run([sys.executable, *(['-O'] if sys.flags.optimize else []), '-I', '-B', str(P / 'replay.py'), *args], cwd=d, capture_output=True)
            if repeated.returncode != 2 or repeated.stderr.decode().strip() != 'OUTPUT_EXISTS_USE_CLEAN_DIRECTORY' or f.read_bytes() != saved:
                raise ValueError('EXISTING_OUTPUT_CONTROL_FAILED')
            print('existing output held; previous bytes preserved')
print('20 cells; 11 changed; 9 unchanged; expected sha256', hashlib.sha256(want).hexdigest())
