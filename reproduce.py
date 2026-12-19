"""Offline reproduction entry point. Run with ordinary Python, with assertions enabled."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
STAGES = [
    ('replication', ['reproduce.py']),
    ('extension', ['study.py', 'verify.py']),
    ('nasa_pilot', ['sample.py', 'analyze.py', 'robustness.py', 'contrast.py --score', 'verify.py']),
    ('review', ['grouped.py', 'figure.py']),
]

def verify_archive():
    files = []
    for row in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        sha, name = row.split('  ', 1)
        p = Path(name)
        if p.is_absolute() or '..' in p.parts or p in files:
            raise ValueError(name)
        if hashlib.sha256((ROOT/p).read_bytes()).hexdigest() != sha:
            raise SystemExit(f'Archive file changed: {p}. Start from an unmodified extraction.')
        files.append(p)
    print(f'Verified {len(files)} checksums.', flush=True)
    return files

def rows(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))

def same(a, b):
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-12)
    except ValueError:
        return False

def compare(work, files):
    checked = 0
    plots = 0
    for p in files:
        if not set(p.parts).intersection({'results', 'figures'}):
            continue
        a, b = ROOT/p, work/p
        if p.suffix == '.pdf':
            assert b.read_bytes().startswith(b'%PDF-') and b.stat().st_size > 4000, p
            plots += 1
        elif p.suffix == '.csv':
            l, r = rows(a), rows(b)
            assert len(l) == len(r), p
            for i, (x, y) in enumerate(zip(l, r), 1):
                assert len(x) == len(y) and all(same(m,n) for m,n in zip(x,y)), (p, i)
            checked += 1
        elif p.suffix == '.json':
            assert json.loads(a.read_text()) == json.loads(b.read_text()), p
            checked += 1
        else:
            raise ValueError(p)
    assert plots == 4
    print(f'All {checked} result tables and diagnostics match. Generated {plots} PDF figures.')

def run(work, files):
    # Only copy documented inputs and code. No saved tables or figures are read by analysis.
    for p in files:
        if set(p.parts).intersection({'results','figures'}):
            (work/p).parent.mkdir(parents=True, exist_ok=True)
            continue
        (work/p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/p, work/p)
    shutil.copyfile(ROOT/'SHA256SUMS.txt', work/'SHA256SUMS.txt')
    env = dict(os.environ, MPLBACKEND='Agg', PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    for folder, steps in STAGES:
        for cmd in steps:
            print(f'\n[{folder}] {cmd}', flush=True)
            subprocess.run([sys.executable, *cmd.split()], cwd=work/folder, check=True, env=env)
    subprocess.run([sys.executable, 'checks.py'], cwd=work, check=True, env=env)
    compare(work, files)
    print('PASS. Public results reproduced from supplied inputs and grouped human data.')

def main():
    if not __debug__:
        sys.exit('Please use Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, help='keep the working copy in a new directory')
    parser.add_argument('--verify-only', action='store_true', help='check the archive without analysis')
    args = parser.parse_args()
    files = verify_archive()
    if args.verify_only:
        return
    if args.out:
        folder = args.out.resolve()
        folder.mkdir(parents=True, exist_ok=False)
        run(folder, files)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp), files)

if __name__ == '__main__':
    main()
