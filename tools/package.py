"""Check the release manifest or package a local build of the same files."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
book = json.loads((ROOT / 'book.json').read_text())
slug = book['slug']
release = date.fromisoformat(book['release_date'])
manifest = ROOT / 'SHA256SUMS'


def contents():
    # Use the release inventory even after rebuilding. Local files stay private.
    files = {}
    for line in manifest.read_text().splitlines():
        digest, name = line.split('  ', 1)
        path = ROOT / name
        if (not re.fullmatch(r'[0-9a-f]{64}', digest) or name in files or
                name == manifest.name or path.resolve().relative_to(ROOT).as_posix() != name or
                path.is_symlink() or any(part.startswith('.') and part not in ('.gitignore', '.gitattributes')
                                         for part in Path(name).parts)):
            raise ValueError(f'Invalid manifest entry {name}')
        files[name] = path.read_bytes()
    for required in ('.gitattributes', '.gitignore', 'CITATION.cff', 'LICENSE', 'LICENSE-CODE', 'LICENSE-DOCS',
                     'README.md', 'book.json', 'data/formalisation.json', 'tools/formalisation.py',
                     slug+'.pdf', slug+'.md'):
        if required not in files:
            raise ValueError(f'Missing release file {required}')
    files[manifest.name] = ''.join(
        f'{sha256(files[name]).hexdigest()}  {name}\n' for name in sorted(files)
    ).encode()
    return files


def package(files):
    output = ROOT / 'deliverables' / (slug + '-source.zip')
    output.parent.mkdir(exist_ok=True)
    stamp = (release.year, release.month, release.day, 0, 0, 0)
    with ZipFile(output, 'w') as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(slug + '/' + name, stamp)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == len(files)
        for name, data in files.items():
            assert archive.read(slug + '/' + name) == data
    print(output.name, len(files), 'files including SHA256SUMS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='check the distributed files without rebuilding')
    args = parser.parse_args()
    files = contents()
    if args.verify:
        if files[manifest.name] != manifest.read_bytes():
            raise SystemExit('Files differ from SHA256SUMS. Check the original distribution before rebuilding.')
        print('Verified', len(files)-1, 'file digests')
    else:
        package(files)
