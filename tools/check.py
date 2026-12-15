"""Check the assembled manuscript without accessing any of the other books."""
import csv
import json
from pathlib import Path
import re
import subprocess
import yaml
from pypdf import PdfReader
from package import contents
from formalisation import LIBRARY, SNAPSHOT, START, source_url
from sources import JOINT, joint_row, record_bytes

ROOT=Path(__file__).resolve().parents[1]
info=json.loads((ROOT/'book.json').read_text())
meta=json.loads((ROOT/'data/sources.json').read_text())
audit=json.loads((ROOT/'data/audit.json').read_text())
base=ROOT/info['slug']
reader=PdfReader(base.with_suffix('.pdf'))
md=base.with_suffix('.md').read_text()
assert info['title']==reader.metadata.title and info['author']==reader.metadata.author
assert 'volume' not in info and info['publication_type']=='working-paper'
assert info['repository']=='https://github.com/Mathematics-of-Relational-Organisation/'+info['slug']
paper,software=info['publication_doi'],info['software_doi']
assert all(re.fullmatch(r'10\.5281/zenodo\.\d+',d) for d in (paper,software))
assert paper!=software and not {paper,software}.intersection(
    m[k] for m in meta.values() for k in ('publication_doi','software_doi'))
paper_url,software_url=('https://doi.org/'+d for d in (paper,software))
readme=(ROOT/'README.md').read_text()
for link in (paper_url,software_url,info['repository']):
    assert ']('+link+')' in md and ']('+link+')' in readme,link
assert paper in reader.metadata.subject and software not in reader.metadata.subject
cff=yaml.safe_load((ROOT/'CITATION.cff').read_text())
preferred=cff['preferred-citation']
assert cff['type']=='software' and cff['doi']==software and cff['title']==info['software_title']
assert cff['abstract']==info['software_summary'] and cff['keywords']==info['software_keywords']
assert cff['repository-code']==info['repository'] and cff['authors']==preferred['authors']
assert cff['authors'][0]['orcid']=='https://orcid.org/'+info['orcid']
assert preferred['doi']==paper and preferred['title']==info['title'] and 'volume' not in preferred
assert preferred['type']=='report' and preferred['notes']=='Working paper'
assert cff['version']==preferred['version']==info['version']
assert cff['date-released']==preferred['date-published']==info['release_date']
formal=json.loads(SNAPSHOT.read_text())
proof_url='https://doi.org/'+LIBRARY['doi']
proof_repo=LIBRARY['repository']
revision=LIBRARY['tag']
proof_index=proof_repo+'/blob/'+revision+'/claims.tsv'
proof_scope=proof_repo+'/blob/'+revision+'/SCOPE.md'
proof_tree=proof_repo+'/tree/'+revision
assert re.fullmatch(r'10\.5281/zenodo\.\d+',LIBRARY['doi'])
assert re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',revision)
assert revision=='v'+LIBRARY['version']
assert re.fullmatch(r'[0-9a-f]{64}',LIBRARY['manifest_sha256'])
assert proof_url not in (paper_url,software_url)
assert LIBRARY['doi'] not in {m[k] for m in meta.values() for k in ('publication_doi','software_doi')}
reference,=cff['references']
assert reference['type']=='software' and reference['repository-code']==proof_repo
assert all(reference[k]==LIBRARY[k] for k in ('title','doi','version'))
assert reference['url']==proof_tree and reference['license']=='Apache-2.0'
assert reference['authors']==cff['authors']
assert list(formal['manuscript'])==list(START)
for key,row in formal['manuscript'].items():
    assert row['theorem']==START[key] and row['scope'] and row['line']>0
    assert f"[{key}]({source_url(row)})" in md
    assert ']('+source_url(row)+')' in readme
assert all(']('+uri+')' in readme for uri in (proof_repo,proof_tree,proof_url,proof_index,proof_scope))
assert 'have not been formally verified' not in md+readme
for record,licence in ((cff,'LICENSE'),(preferred,'LICENSE-DOCS')):
    assert record['license-url']==info['repository']+'/blob/v'+info['version']+'/'+licence
    assert (ROOT/licence).is_file()
assert md.startswith('# '+info['title']+'\n')
assert not re.search(r'@(?:[A-Z]+/|\d+|repository\b)|\b(?:TODO|FIXME)\b',md)
assert not re.search(r'\b(Introduction|Volume)\b',md,re.I)
assert md.count('$$')%2==0
assert all(re.search(r'^## '+str(i)+r'\. ',md,re.M) for i in range(1,17))
ids=re.findall(r'<a id="([^"]+)"></a>',md)
assert len(ids)==len(set(ids))
for link in re.findall(r'\]\(([^)]+)\)',md):
    if link.startswith('#'):assert link[1:] in ids,link
    elif not link.startswith('https:'):assert (ROOT/link).is_file(),link
for stem in re.findall(r'!\[.*?\]\(figures/([a-z]+)\.png\)',md):
    assert (ROOT/'figures'/(stem+'.pdf')).is_file()
for path in [ROOT/'README.md',*(ROOT/'manuscript').glob('*.md')]:
    for link in re.findall(r'\]\(([^)\s]+)\)',path.read_text()):
        if link.startswith('https://'):
            continue
        name,_,anchor=link.partition('#')
        dest=(path.parent/name).resolve() if name else path
        assert dest.is_relative_to(ROOT) and dest.exists(),(path.name,link)
        if anchor:
            assert '<a id="'+anchor+'"></a>' in dest.read_text(),(path.name,link)
with (ROOT/'data/locators.csv').open() as f:
    loc={(r['book'],r['number'],r['kind'],r['page'],r['title']) for r in csv.DictReader(f)}
with (ROOT/'data/reading-guide.csv').open() as f:
    guide={tuple(r[1:]) for r in list(csv.reader(f))[1:]}
assert guide<=loc and len(loc)==formal['book_entries']
assert list(meta)=='I II III IV V VI VII VIII'.split()
assert {r[0] for r in guide}=={r[0] for r in loc}==set(meta)
assert set(audit)==set(meta)|{'combined'}
for chapter,book in enumerate(meta,8):
    edition=meta[book]['version']
    assert edition==('1.0.1' if book in ('V','VI') else '1.0.0')
    ref=md.split('<a id="ref'+book+'"></a>',1)[1].strip().splitlines()[0]
    assert 'Version '+edition+'.' in ref and meta[book]['publication_doi'] in ref
    slug=meta[book]['slug']
    row=next(line for line in readme.splitlines() if line.startswith('| '+book+' |'))
    assert ']('+info['repository'].rsplit('/',1)[0]+'/'+slug+')' in row
    assert ']('+info['slug']+'.md#ch'+str(chapter)+')' in row
    assert '['+edition+'](https://doi.org/'+meta[book]['publication_doi']+')' in row
for k,a in audit.items():
    assert a['local']<=a['loaded']<=a['declarations']
joint=json.loads(JOINT.read_text())
assert JOINT.read_bytes()==record_bytes(joint)
assert audit['combined']==joint_row({k:audit[k] for k in meta},joint)
targets=reader.named_destinations
assert {k[3:] for k in targets if re.fullmatch(r'ref[A-Z0-9]+',k)}==set(meta)|{'9','10'}
links,uris=0,{}
for page_no,page in enumerate(reader.pages,1):
    for annot in page.get('/Annots',[]):
        a=annot.get_object().get('/A')
        if a['/S']=='/GoTo':
            k=a['/D']
            assert k in targets,k
            assert 0<=reader.get_destination_page_number(targets[k])<len(reader.pages)
            links+=1
        elif a['/S']=='/URI':
            uris.setdefault(a['/URI'],[]).append(page_no)
expected={paper_url:[1,81],software_url:[81],info['repository']:[81]}
expected.update({'https://doi.org/'+m['publication_doi']:[83] for m in meta.values()})
expected.update({'https://doi.org/10.1103/PhysRevA.97.012127':[84],
                 'https://doi.org/10.1016/j.acha.2005.07.001':[84]})
expected.update({proof_url:[80,84],proof_repo:[80],proof_index:[80],proof_scope:[80],proof_tree:[84]})
expected.update({source_url(row):[80] for row in formal['manuscript'].values()})
assert uris==expected and all(']('+uri+')' in md for uri in uris)
outlines={t.title:reader.get_destination_page_number(t)+1 for t in reader.outline if not isinstance(t,list)}
assert len(reader.pages)==84
a,b=[outlines['Part '+n+'. '+part['title']] for n,part in zip(['One','Two'],info['parts'])]
assert (a,b)==(6,55)
for i in range(1,17):
    target=reader.get_destination_page_number(targets['ch'+str(i)])+1
    assert (a<=target<b if i<7 else b<=target<80)
txt=subprocess.check_output(['pdftotext','-layout',base.with_suffix('.pdf'),'-']).decode().strip().split('\f')
assert len(txt)==len(reader.pages)
assert txt[82].count('Version ')==len(meta)
assert re.findall(r'Version\s+([0-9.]+)\s+doi.org/(10\.5281/zenodo\.\d+)',txt[82])==[
    (m['version'], m['publication_doi']) for m in meta.values()]

# Keep the title in full throughout the published edition.
initials=''.join(word[0] for word in info['title'].split())
short_title=re.compile(r'(?<![a-z])'+re.escape(initials)+r'(?![a-z])',re.I)
for name,data in contents().items():
    assert not short_title.search(name),f'Use the full title in the filename {name}'
    if name.endswith('.png'):
        continue
    if name.endswith('.pdf'):
        pages=txt if name==base.name+'.pdf' else subprocess.check_output(
            ['pdftotext',ROOT/name,'-'],text=True).split('\f')
        text='\n'.join(pages)+str(PdfReader(ROOT/name).metadata)
    else:
        text=data.decode('utf-8')
    assert not short_title.search(text),f'Use the full title in {name}'

assert paper in txt[0] and software not in txt[0] and info['version'] in txt[0]
assert info['edition']==preferred['edition']=='Review edition'
for cover in (txt[0],md.split('\n## ',1)[0],readme.split('\n## ',1)[0]):
    assert info['edition'] in cover and not re.search(r'working\s+paper',cover,re.I)
assert all(v in txt[80] for v in (paper,software,info['repository']))
assert not re.search(r'Planned GitHub|Review manuscript|no assigned release',md+readme)
assert not any('??' in t or '\ufffd' in t for t in txt)
for key,heading,n in [('audit','Checking a result',80),
                      ('credits','Proofs, calculations and acknowledgements',81),
                      ('method','Research method',82),
                      ('refs','References',83)]:
    assert reader.get_destination_page_number(targets[key])+1==outlines[heading]==n
    assert heading+' '+str(n) in ' '.join(txt[3].split()) and heading in txt[n-1]
proof_page=' '.join(txt[79].split())
assert all(key in proof_page for key in START)
for record,number_field in ((formal,'logical_declarations'),(audit['combined'],'declarations')):
    line=f"{record.get('modules',record.get('loaded')):,} modules and {record[number_field]:,} logical declarations"
    assert line in proof_page and line in md and line in readme, line
assert f"{formal['book_entries']} numbered entries" in proof_page
assert f"{formal['selected_names']:,} distinct declarations" in readme
assert LIBRARY['doi'] in txt[79] and LIBRARY['doi'] in txt[83] and ('GitHub tag '+revision) in txt[83]

def compact(s):
    # Ignore wrapping and word hyphenation, retaining sentence punctuation.
    return re.sub(r'[\s-]+','',s)

assert '](data/joint-replay.json)' in md
credits=(ROOT/'tools/colophon.md').read_text().split('@repository')[1].strip()
assert credits in md and '#### Acknowledgements\n' in credits and '#### Authorship and use of AI\n' in credits
assert 'Grygoriy M. Zholtkevych' in credits and 'The author takes responsibility' in credits
assert compact(credits.replace('#### ', '').replace('*', '')) in compact(txt[80])

method=(ROOT/'tools/method.md').read_text().strip()
assert md.count('## Research method\n\n'+method)==1
assert compact(method) in compact(txt[81])

for i in range(8,16):
    opening=(ROOT/'manuscript'/f'{i:02}.md').read_text().split('\n\n')[1].replace('*','')
    page_index=reader.get_destination_page_number(targets['ch'+str(i)])
    assert opening.endswith(('.','?')) and compact(opening) in compact(txt[page_index]),i
for i,t in enumerate(txt[1:],2):
    assert len(t)>530 and t.strip().endswith(' '+str(i)),i
for t in txt:
    assert not re.search(r'\b(Introduction|Volume)\b',t,re.I)
assert [int(x) for p in txt for x in re.findall(r'Figure (\d+)',p)]==list(range(1,10))
dois=sum(url.startswith('https://doi.org/') for url in uris)
print(f'{len(txt)} pages, 16 chapters, 9 figures, {links} internal PDF links, {dois} distinct DOIs and {len(START)} Lean theorem links.')
print(f'{len(guide)} distinct locators checked. Both parts and all eight source editions present.')
