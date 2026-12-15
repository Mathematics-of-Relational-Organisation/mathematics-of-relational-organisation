"""Check the eight source editions and reproduce their joint Lean replay."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BOOKS_DIR = ROOT.parent
JOINT = ROOT/'data/joint-replay.json'
SLUGS = """what-present-relations-determine distinctions-in-relation
native-dynamics-and-reachability records-and-prediction
persistence-formation-and-release clocks-and-the-transfer-of-records
the-organisation-of-matter composite-exchange-and-force-readings""".split()


def source_data():
    meta, results = {}, []
    for slug in SLUGS:
        path = BOOKS_DIR / slug
        book = json.loads((path/'book.json').read_text())
        key = book['volume'].split()[-1]
        meta[key] = {k: book[k] for k in ['title','subtitle','version','slug',
                                          'publication_doi','software_doi']}
        meta[key]['sha256'] = hashlib.sha256((path/(slug+'.md')).read_bytes()).hexdigest()
        meta[key]['pdf_sha256'] = hashlib.sha256((path/(slug+'.pdf')).read_bytes()).hexdigest()
        with (path/'results.csv').open() as f:
            for r in csv.DictReader(f):
                results.append([key, r.get('number',r['id']),r['kind'],r['title'],r['page'],r['section']])
    return meta, results


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def book_reports(meta):
    """Check each book's local modules and the shared sources in its audit."""
    audit, modules, configs = {}, {}, {}
    for key, m in meta.items():
        slug = m['slug']
        root = BOOKS_DIR/slug
        path = root/'proofs/verification.json'
        report = json.loads(path.read_text())
        count = report['modules_per_repository'][slug]
        audit[key] = dict(local=count, loaded=report['modules'],
                          declarations=report['logical_declarations'], toolchain=report['toolchain'],
                          verification_sha256=sha(path))
        # Dependencies precede the books that use them. Hash each source only once.
        lean = root/'lean'
        for config in ('lake-manifest.json', 'lakefile.toml', 'lean-toolchain'):
            configs[slug+'/'+config] = sha(lean/config)
        roots = json.loads((root/'book.json').read_text())['leanRoots']
        local = set()
        for folder, dirs, files in os.walk(lean):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for filename in files:
                if not filename.endswith('.lean') or filename.startswith('.'):
                    continue
                src = Path(folder)/filename
                parts = src.relative_to(lean).with_suffix('').parts
                name = '.'.join(parts[1:] if parts[0] in roots[1:] else parts)
                if name in modules:
                    raise ValueError(f'Duplicate Lean module {name}')
                local.add(name)
                modules[name] = sha(src)
        if (len(local) != count or not local.issubset(report['source_sha256'])
                or len(report['source_sha256']) != report['modules']):
            raise ValueError(f'Unexpected module inventory in Book {key}')
        for field, actual in [('source_sha256', modules), ('configuration_sha256', configs)]:
            expected = report[field]
            if any(actual.get(name) != value for name, value in expected.items()):
                raise ValueError(f'Book {key} and its audit disagree on {field}')
    return audit, modules


def joint_row(audit, record):
    """Check the packaged replay without requiring any sibling repositories."""
    if record['reports'] != {k: a['verification_sha256'] for k, a in audit.items()}:
        raise ValueError('The replay belongs to different source editions')
    if {a['toolchain'] for a in audit.values()} != {record['toolchain']}:
        raise ValueError('Inconsistent Lean toolchains')
    count = sum(a['local'] for a in audit.values())
    match = re.fullmatch(rf'REPLAY {count} modules (\d+) logical declarations (\d+) duplicate theorems',
                         record['output'])
    if not match or len(record['source_sha256']) != count:
        raise ValueError('Joint replay and module inventory disagree')
    return dict(local=count, loaded=count, declarations=int(match[1]), toolchain=record['toolchain'],
                verification_sha256=hashlib.sha256(record_bytes(record)).hexdigest())


def record_bytes(record):
    return (json.dumps(record, indent=2, sort_keys=True)+'\n').encode()


def replay(names, checker, toolchain):
    """Run the published checker on the eight built libraries, without importing a ninth."""
    roots = [BOOKS_DIR/slug/'lean' for slug in SLUGS]
    paths = [p/'.lake/build/lib/lean' for p in roots]
    if any(not path.is_dir() for path in paths):
        raise ValueError('Build the eight Lean libraries before running make source-replay')
    # Book II carries the pinned Mathlib environment used throughout the series.
    paths.extend(sorted((roots[1]/'.lake/packages').glob('*/.lake/build/lib/lean')))
    env = dict(os.environ, LEAN_PATH=os.pathsep.join(map(str, paths)))
    version = subprocess.check_output(['lean', '--version'], cwd=roots[-1], env=env, text=True)
    if not version.startswith('Lean (version ' + toolchain.split(':v')[-1] + ','):
        raise ValueError(f'Expected {toolchain}, found {version.strip()}')
    return subprocess.check_output(['lean', '--run', checker, *sorted(names)],
                                   cwd=roots[-1], env=env, text=True).strip()


def audit_data(meta, *, run=False, record=False):
    audit, modules = book_reports(meta)
    checker = BOOKS_DIR/SLUGS[-1]/'tools/Replay.lean'
    joint = dict(toolchain=audit['I']['toolchain'], checker_sha256=sha(checker),
                 reports={k: a['verification_sha256'] for k, a in audit.items()},
                 source_sha256=modules)
    if not record:
        joint['output'] = json.loads(JOINT.read_text())['output']
        if JOINT.read_bytes() != record_bytes(joint):
            raise ValueError('The recorded replay differs from the eight books or their checker')
    if run or record:
        joint['output'] = replay(modules, checker, joint['toolchain'])
        print(joint['output'])
    combined = joint_row(audit, joint)
    if record:
        JOINT.write_bytes(record_bytes(joint))
    elif run and JOINT.read_bytes() != record_bytes(joint):
        raise ValueError('The Lean replay did not reproduce the recorded result')
    audit['combined'] = combined
    return audit


def compare_edition(run=False):
    meta, results = source_data()
    if meta != json.loads((ROOT/'data/sources.json').read_text()):
        raise ValueError('Source editions differ from data/sources.json')
    if audit_data(meta, run=run) != json.loads((ROOT/'data/audit.json').read_text()):
        raise ValueError('Verification reports differ from data/audit.json')
    with open(ROOT/'data/locators.csv') as f:
        if list(csv.reader(f))[1:] != results:
            raise ValueError('Source results differ from data/locators.csv')
    with open(ROOT/'data/reading-guide.csv') as f:
        entries = {(x['book'], x['kind'], x['number'], int(x['source_page'])) for x in csv.DictReader(f)}
    for key, m in meta.items():
        pdf = BOOKS_DIR/m['slug']/(m['slug']+'.pdf')
        pages = subprocess.check_output(['pdftotext','-layout',pdf,'-']).decode().split('\f')
        for book, kind, number, page in entries:
            heading = rf'\b{re.escape(kind)}\s+{re.escape(number)}\s*\('
            if key == book and not re.search(heading, pages[page-1]):
                raise ValueError(f'Book {book}, page {page} lacks {kind} {number}')
    print('Checked source hashes, audit summaries and',len(entries),'printed result locations.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='check the eight source editions')
    mode.add_argument('--replay', action='store_true', help='also repeat the joint kernel replay')
    mode.add_argument('--record-replay', action='store_true', help='replay and regenerate the snapshot')
    parser.add_argument('--books-dir', type=Path, default=BOOKS_DIR,
                        help='directory containing the eight cited software releases')
    args = parser.parse_args()
    BOOKS_DIR = args.books_dir.resolve()
    if args.check or args.replay:
        compare_edition(run=args.replay)
        raise SystemExit(0)
    meta, results = source_data()
    audit = audit_data(meta, record=args.record_replay)
    (ROOT/'data/sources.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'data/audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    with (ROOT/'data/locators.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['book','number','kind','title','page','section'])
        out.writerows(results)
    print(len(results),'printed source entries')
