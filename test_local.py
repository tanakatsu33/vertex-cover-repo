"""Independent exhaustive checks, file-contract tests, and full-process timings."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import runpy
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
KIT = Path.home() / 'workspace/makefun/vertex-cover-kit/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd-kit'
PYTHON = shutil.which('python3.13') or sys.executable
solver = runpy.run_path(str(ROOT / 'main.py'))['minimum_cover']
rng = random.Random(83741)


def adjacency(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def brute(n, edges):
    # Enumerate independent subsets, independent of the entry's reductions.
    adj = adjacency(n, edges)
    independent = bytearray(1 << n)
    independent[0] = 1
    largest = 0
    for mask in range(1, 1 << n):
        bit = mask & -mask
        rest = mask ^ bit
        if independent[rest] and not (adj[bit.bit_length() - 1] & rest):
            independent[mask] = 1
            largest = max(largest, mask.bit_count())
    return n - largest


def encode(graphs):
    lines = [str(len(graphs))]
    for n, edges in graphs:
        lines.append(f'{n} {len(edges)}')
        lines.extend(f'{u} {v}' for u, v in edges)
    return ('\n'.join(lines) + '\n').encode()


def execute(data):
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        inp, out = base / 'input', base / 'output'
        inp.mkdir()
        out.mkdir()
        (inp / 'case.in').write_bytes(data)
        env = dict(os.environ, MAKEFUN_INPUT_DIR=str(inp), MAKEFUN_OUTPUT_DIR=str(out))
        start = time.perf_counter()
        result = subprocess.run([PYTHON, '-P', '-s', str(ROOT / 'main.py')],
                                env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=20)
        elapsed = time.perf_counter() - start
        assert result.returncode == 0, result.stderr.decode()
        assert not result.stdout, result.stdout
        return (out / 'case.out').read_bytes(), elapsed


def random_graph(n, p):
    return n, [(u, v) for u in range(n) for v in range(u) if rng.random() < p]


def regular(n, degree):
    # Start regular, then randomize via degree-preserving edge switches.
    edges = {tuple(sorted((u, (u + d) % n)))
             for u in range(n) for d in range(1, degree // 2 + 1)}
    if degree % 2:
        edges.update((u, u + n // 2) for u in range(n // 2))
    pairs = list(edges)
    for _ in range(30 * len(pairs)):
        i, j = rng.sample(range(len(pairs)), 2)
        a, b = pairs[i]
        c, d = pairs[j]
        if rng.randrange(2):
            c, d = d, c
        x, y = tuple(sorted((a, c))), tuple(sorted((b, d)))
        if len({a, b, c, d}) == 4 and x not in edges and y not in edges:
            edges.remove(pairs[i])
            edges.remove(pairs[j])
            edges.update((x, y))
            pairs[i], pairs[j] = x, y
    return n, pairs


def main():
    print('Interpreter:', PYTHON, flush=True)
    graphs, expected = [], []
    for i in range(650):
        n = rng.randint(1, 16)
        n, edges = random_graph(n, rng.choice([0, .05, .15, .3, .5, .8, 1]))
        if edges and i % 3 == 0:
            edges += [(v, u) for u, v in edges] + edges[:5]
        answer = brute(n, edges)
        assert solver(adjacency(n, edges)) == answer, (n, edges, answer)
        graphs.append((n, edges))
        expected.append(answer)
    for start in range(0, len(graphs), 64):
        output, _ = execute(encode(graphs[start:start + 64]))
        assert list(map(int, output.split())) == expected[start:start + 64]
    # All labeled graphs through five vertices, not just random graphs.
    count = 0
    for n in range(1, 6):
        pairs = list(itertools.combinations(range(n), 2))
        for bits in range(1 << len(pairs)):
            edges = [e for i, e in enumerate(pairs) if bits >> i & 1]
            assert solver(adjacency(n, edges)) == brute(n, edges)
            count += 1
    print(f'PASS: 650 random/duplicate/empty graphs; {count} exhaustive graphs', flush=True)
    fingerprints = {}
    for path in sorted((KIT / 'examples/input').glob('*.in')):
        output, elapsed = execute(path.read_bytes())
        reference = (KIT / 'examples/reference' / (path.stem + '.out')).read_bytes()
        assert output.split() == reference.split(), path.name
        fingerprints[path.name] = hashlib.sha256(output).hexdigest()
        print(f'Example {path.name}: PASS {elapsed:.4f}s', flush=True)
    complete = (40, list(itertools.combinations(range(40), 2)))
    batches = {
        'K40': [complete],
        'K40-duplicates-64': [(40, complete[1] * 2)] * 64,
        'empty-64': [(40, [])] * 64,
        'G40-p0.5-64': [random_graph(40, .5) for _ in range(64)],
        'sparse-regular-64': [regular(40, 3 + i % 7) for i in range(64)],
        'sparse-random-64': [random_graph(40, .075 + .025 * (i % 6)) for i in range(64)],
        'bipartite-64': [(40, [(u, v) for u in range(20) for v in range(20, 40)
                                 if rng.random() < .3]) for _ in range(64)],
        'cycles-64': [(40, [(u, (u + 1) % length) for u in range(length)])
                      for length in [39, 40] * 32],
    }
    for name, batch in batches.items():
        output, elapsed = execute(encode(batch))
        fingerprints[name] = hashlib.sha256(output).hexdigest()
        if name.startswith('K40'):
            assert list(map(int, output.split())) == [39] * len(batch)
        if name == 'empty-64':
            assert list(map(int, output.split())) == [0] * 64
        if name == 'cycles-64':
            assert list(map(int, output.split())) == [20] * 64
        print(f'Benchmark {name}: {elapsed:.4f}s', flush=True)
    baseline = ROOT / '.test-baseline.json'
    if baseline.exists():
        assert json.loads(baseline.read_text()) == fingerprints, 'Answers changed!'
        print('PASS: all example and benchmark answers unchanged', flush=True)
    else:
        baseline.write_text(json.dumps(fingerprints, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    main()
