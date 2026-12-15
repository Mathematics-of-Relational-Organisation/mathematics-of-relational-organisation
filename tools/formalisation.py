"""Check this paper's proof links against a specified release of the Lean library."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BOOK = json.loads((ROOT / 'book.json').read_text())
LIBRARY = BOOK['formalisation']
SNAPSHOT = ROOT / 'data/formalisation.json'
# Each link opens a useful theorem. The complete selection is in claims.tsv.
START = {
    '5.opening': 'Organisation.Opening.puzzle',
    '5.1': 'Organisation.ChannelClassification.classify',
    '5.2': 'Organisation.ChannelChoices.fixed_lower',
    '5.3': 'Organisation.ChannelClassification.criterion',
    '5.sensitivity': 'Organisation.ChannelSensitivity.bounded',
    '5.4': 'Organisation.ChannelClassification.repeat_test',
    '6.forecast': 'Organisation.ChannelForecast.forecast',
}


def source_url(row):
    return f"{LIBRARY['repository']}/blob/{LIBRARY['tag']}/{row['source']}#L{row['line']}"


def read_table(path, delimiter='\t'):
    with path.open(encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f, delimiter=delimiter)


def check_library(root):
    """Require the exact release files. A Git checkout and an unpacked ZIP both work."""
    if LIBRARY['tag'] != 'v' + LIBRARY['version']:
        raise ValueError('The library version and tag disagree')
    manifest = (root / 'SHA256SUMS').read_bytes()
    if sha256(manifest).hexdigest() != LIBRARY['manifest_sha256']:
        raise ValueError('Expected the Lean release identified in book.json')
    for line in manifest.decode().splitlines():
        digest, name = line.split('  ', 1)
        target = root / name
        if target.resolve() != target or sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Lean release file differs: {name}')
    report = json.loads((root / 'verification.json').read_text())
    claims = list(read_table(root / 'claims.tsv'))
    locators = {(r['book'], r['number']): (r['kind'], r['title'])
                for r in read_table(ROOT / 'data/locators.csv', ',')}
    indexed = {(r['volume'], r['number']): (r['kind'], r['title'])
               for r in claims if r['volume'] != BOOK['title']}
    manuscript = {r['number']: r for r in claims if r['volume'] == BOOK['title']}
    if indexed != locators or set(manuscript) != set(START) or len(claims) != len(locators)+len(START):
        raise ValueError('The source books and the proof index disagree')
    decls = {r['declaration']: r for r in read_table(root / 'declarations.tsv')}
    selected = set()
    for row in claims:
        refs = row['declarations'].split()
        if not refs or any(n not in decls or decls[n]['kind'] == 'partial' for n in refs):
            raise ValueError(f"Invalid proof link: {row['volume']} {row['number']}")
        selected.update(refs)
    links = {}
    for key, name in START.items():
        row = manuscript[key]
        if name not in row['declarations'].split() or decls[name]['kind'] != 'theorem':
            raise ValueError(f'Unresolved manuscript theorem for {key}')
        source = decls[name]['module'].replace('.', '/') + '.lean'
        pattern = r'^theorem\s+' + re.escape(name.split('.')[-1]) + r'\b'
        line, = (i for i, s in enumerate((root/source).read_text().splitlines(), 1) if re.match(pattern, s))
        links[key] = dict(title=row['title'], theorem=name, source=source, line=line,
                          scope=row['scope_or_open_work'])
    return dict(toolchain=report['toolchain'], modules=report['modules'],
                logical_declarations=report['logical_declarations'], selected_names=len(selected),
                book_entries=len(indexed), manuscript=links)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library', type=Path)
    parser.add_argument('--write', action='store_true', help='record the checked release for a new edition')
    args = parser.parse_args()
    summary = check_library(args.library.resolve())
    if args.write:
        SNAPSHOT.write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n')
    if summary != json.loads(SNAPSHOT.read_text()):
        raise ValueError('The published proof map differs from the checked release')
    print(f"Checked {summary['book_entries']} book entries, {len(summary['manuscript'])} manuscript links "
          f"and {summary['selected_names']} distinct declaration names.")
