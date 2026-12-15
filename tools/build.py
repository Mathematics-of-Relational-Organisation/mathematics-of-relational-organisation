"""Build the stand-alone reader's edition, PDF and printable source concordance."""
from pathlib import Path
from datetime import date
import csv, json, os, re, shutil, subprocess, tempfile
from hashlib import sha256
from formalisation import LIBRARY, SNAPSHOT, source_url

ROOT=Path(__file__).resolve().parents[1]
book=json.loads((ROOT/'book.json').read_text())
NAME=book['slug']
TITLE=book['title']
PARTS=[part['title'] for part in book['parts']]
version=book['version']
release=date.fromisoformat(book['release_date'])
paper=book['publication_doi']
software=book['software_doi']
repository=book['repository']
formal=json.loads(SNAPSHOT.read_text())
proof_doi=LIBRARY['doi']
proof_repo=LIBRARY['repository']
proof_scope=f"{proof_repo}/blob/{LIBRARY['tag']}/SCOPE.md"
proof_index=f"{proof_repo}/blob/{LIBRARY['tag']}/claims.tsv"
END_TITLES={'audit':'Checking a result',
            'credits':'Proofs, calculations and acknowledgements',
            'method':'Research method',
            'refs':'References'}
meta=json.loads((ROOT/'data/sources.json').read_text())
books=list(meta)
assert books=='I II III IV V VI VII VIII'.split()
with open(ROOT/'data/locators.csv') as f:
    loc={(r['book'],r['number']):r for r in csv.DictReader(f)}
# Chapter links are relative to manuscript/. The combined edition lives at the root.
src={int(p.stem):p.read_text().strip().replace('](../figures/','](figures/')
     for p in sorted((ROOT/'manuscript').glob('*.md'))}
assert set(src)==set(range(17))
titles=[src[i].splitlines()[0][3:] for i in src]
EXT={'9':('Felix A. Pollock, César Rodríguez-Rosario, Thomas Frauenheim, Mauro Paternostro and Kavan Modi',
          'Non-Markovian quantum processes: Complete framework and efficient characterization',
          'Physical Review A 97, 012127 (2018)','10.1103/PhysRevA.97.012127'),
     '10':('Radu Balan, Pete Casazza and Dan Edidin','On signal reconstruction without phase',
           'Applied and Computational Harmonic Analysis 20, 345–356 (2006)','10.1016/j.acha.2005.07.001')}
nums={key:i for i,key in enumerate(books+list(EXT),1)}
figs,uses,labels=[],[],[]
layout=(ROOT/'tools/layout.tex').read_text()
tex=[layout.replace('@edition',book['edition']).replace('@version',version).replace('@paperdoi',paper)
     .replace('@keywords',', '.join(book['keywords']))]
def records(paper_label):
    return ' · '.join([f'[{paper_label} · {paper}](https://doi.org/{paper})',
                       f'[Companion software · {software}](https://doi.org/{software})',
                       f'[GitHub]({repository})',
                       f'[Lean formalisation · {proof_doi}](https://doi.org/{proof_doi})'])
md=['# '+TITLE,'**'+book['author']+'**',f"*{book['edition']} · Version {version} · {book['date']}*",
    records('Manuscript DOI')]
add=tex.append
out=md.append
REF=r'@(?:[IV]+/\d+\.\d+[a-z]?|10|9)'
# A bold lead-in can contain an italic book title. Only matched spans
# carry markup. Passing loose text through the emphasis parser loses punctuation.
TOKEN=re.compile(r'\$[^$]+\$|\*\*.+?\*\*|\*[^*]+\*|'+REF)
def plain(s):
    return ''.join({'&':r'\&','%':r'\%','#':r'\#','_':r'\_','–':'--','’':"'",'“':'\x60\x60','”':"''",'·':r'\textperiodcentered{}'}.get(c,c) for c in s)
def ref(spec,web=False,brief=False):
    ident,_,num=spec[1:].partition('/')
    if num:
        entry=loc[ident,num]
        title=ident+', '+('' if brief else entry['kind']+' ')+num
        if not web: uses.append((current,ident,num,entry['kind'],entry['page'],entry['title']))
    else: title='['+ident+']'
    if web:
        return '['+(title if num else 'reference '+ident)+'](#ref'+ident+')'
    return r'\hyperlink{ref'+ident+'}{'+(title.replace(' '+num,'~'+num) if num else title)+'}'
def inline(s,brief=False):
    def token(x):
        if x.startswith('$'):return x
        if x.startswith('**'):return r'\textbf{'+inline(x[2:-2],brief)+'}'
        if x.startswith('*'):return r'\emph{'+inline(x[1:-1],brief)+'}'
        if x.startswith('@'):return ref(x,brief=brief)
        return plain(x)
    result=[]
    end=0
    for match in TOKEN.finditer(s):
        result.extend((plain(s[end:match.start()]),token(match.group())))
        end=match.end()
    return ''.join(result)+plain(s[end:])
def makemd(s):
    text=re.sub(REF,lambda a:ref(a.group(),web=True),s)
    return re.sub(r'\n{3,}',r'\n\n',re.sub(r'\$\$(.*?)\$\$',r'\n\n$$\1$$\n\n',text,flags=re.S)).strip()
def page(key,ttl,level=0,head='',side='',accent='sea',first=False):
    if not first:add(r'\clearpage')
    add(r'\renewcommand{\accentname}{'+accent+r'}\renewcommand{\running}{'+plain(head or TITLE)+
        r'}\renewcommand{\division}{'+plain(side)+r'}')
    add(r'\pdfbookmark['+str(level)+']{'+plain(ttl)+'}{bm'+key+'}')
    add(r'\hypertarget{'+key+r'}{}\label{'+key+'}')
    labels.append(key)
def table(block):
    rows=[[x.strip() for x in row.strip('|').split('|')] for row in block.splitlines()]
    widths=[len(t) for t in rows.pop(1)]
    n=len(widths)
    if not all(len(row)==n for row in rows):raise ValueError(rows)
    if rows[0][0]=='Paired trials':widths=[20,16,17,17,16]
    if rows[0][0]=='Inputs':widths=[20,40,40]
    if rows[0][-1] in ('Source','Read','Starting result'):widths=[26,52,16]
    if rows[0][0]=='Contacts':widths=[38,12,12,12,12,14]
    if rows[0][0]=='Reason':widths=[30,23,47]
    if rows[0][0]=='Index key':widths=[19,24,57]
    if rows[0][0]=='Reading' and n==3:widths=[42,29,29]
    colspec=''.join(r'>{\raggedright\arraybackslash}p{'+str(round(w/sum(widths)-.00012,5))+r'\usable}' for w in widths)
    lines=[r'\par\begingroup\sffamily\fontsize{9.9}{12.2}\selectfont',
           r'\setlength\usable{\dimexpr\linewidth-'+str(2*(n-1))+r'\tabcolsep\relax}',
           r'\noindent\begin{tabular}{@{}'+colspec+r'@{}}\toprule']
    for i,row in enumerate(rows):
        cells=[inline(x,True) for x in row]
        if i and rows[0][0]=='Index key':
            cells[0]=r'\href{'+source_url(formal['manuscript'][row[0]])+'}{'+cells[0]+'}'
        if i==0:cells=[r'\color{\accentname}\bfseries '+x for x in cells]
        lines.append(' & '.join(cells)+r'\\'+(r'\midrule' if i==0 else (r'\addlinespace[2.8pt]' if i<len(rows)-1 else '')))
    lines.append(r'\bottomrule\end{tabular}\par\endgroup')
    return '\n'.join(lines)
def body(s):
    chunks=re.split(r'\n[ \t]*\n+',re.sub(r'\$\$(.*?)\$\$',r'\n\n$$\1$$\n\n',s,flags=re.S).strip())
    for index,raw in enumerate(chunks):
        p=raw.strip()
        if not p:continue
        if p.startswith('#### '):add(r'\subhead{'+inline(p[5:])+'}')
        elif p.startswith('$$'):
            assert p.endswith('$$')
            formula=p[2:-2].strip()
            if formula.startswith(r'\boxed{'):
                add(r'\boxeddisplay{'+formula+'}')
            else:
                add(r'\['+formula+r'\]')
        elif p.startswith('| '):add(table(p))
        elif p.startswith('> '):add(r'\closing{'+inline(p[2:])+'}')
        elif p.startswith('!['):
            caption,f=re.fullmatch(r'!\[(.+?)\]\(figures/([a-z]+)\.png\)',p).groups()
            figs.append(f)
            assert (ROOT/'figures'/(f+'.pdf')).exists()
            add(r'\plate{'+f+r'}\vspace{-3pt}\figcap{'+str(len(figs))+'}{'+inline(caption)+'}')
        else:
            assert not p.startswith('#')
            # A paragraph break before a display makes TeX insert a blank line.
            followed_by_display = index+1 < len(chunks) and chunks[index+1].lstrip().startswith('$$')
            add(inline(p)+('' if followed_by_display else r'\par'))
def section(i):
    global current
    current=i
    items=re.split(r'(?m)^###? (.+)\n',src[i])
    part=0 if i<7 else 1
    accent='sea' if i<7 else 'clay'
    if i in (1,7):
        lab='Part '+('One' if i==1 else 'Two')
        add(r'\clearpage\pdfbookmark[0]{'+lab+'. '+PARTS[part]+'}{part'+str(part)+'}')
        out('## '+lab+' · '+PARTS[part])
    for j in range(1,len(items),2):
        k=j//2
        ttl=items[j].strip()
        key='ch'+str(i)+('s'+str(k) if k else '')
        if i==0:
            page('question',ttl,first=True,side='The study')
            add(r'\kicker{THE STUDY}\bigtitle{'+ttl+'}')
            out('## '+ttl)
        else:
            page(key,(str(i)+'. ' if not k else '')+ttl,2 if k else 1,
                 (titles[i] if k else TITLE),PARTS[part],accent)
            if k:
                add(r'\kicker{CHAPTER '+str(i)+r'}\topic{'+plain(ttl)+'}')
                out('### '+ttl)
            else:
                pre=('PART ONE' if i<7 else 'PART TWO')
                add(r'\kicker{'+pre+r'\quad / \quad CHAPTER '+str(i)+r'}\bigtitle{'+plain(ttl)+'}')
                out('<a id="'+key+'"></a>\n\n## '+str(i)+'. '+ttl)
        body(items[j+1])
        out(makemd(items[j+1].strip()))
def contents():
    page('findings','The main findings',side='The study')
    add(r'\kicker{THE STUDY}\bigtitle{The main findings}')
    out('## The main findings')
    findings=(ROOT/'tools/findings.md').read_text().strip()
    body(findings)
    out(findings)
    page('toc','Contents',side='Navigation')
    add(r'\bigtitle{Contents}\begingroup\setlength\parskip{4.6pt}\fontsize{11.2}{14}\selectfont')
    out('## Contents')
    for key,txt in [('question','The question'),('findings','The main findings'),('sources','The eight source books')]:
        add(r'\tocrow{'+key+'}{}{'+txt+'}')
    for k,lo,hi in [(0,1,7),(1,7,17)]:
        if k:add(r'\renewcommand{\accentname}{clay}')
        label='Part '+('One' if not k else 'Two')+'  ·  '+PARTS[k]
        add(r'\vspace{4pt}\subhead{'+plain(label)+'}')
        out('**'+label+'**')
        lines=[]
        for i in range(lo,hi):
            add(r'\tocrow{ch'+str(i)+'}{'+str(i)+'}{'+titles[i]+'}')
            lines.append(str(i)+'. ['+titles[i]+'](#ch'+str(i)+')')
        out('\n'.join(lines))
    add(r'\vspace{6pt}')
    for key,title in END_TITLES.items():
        add(r'\tocrow{'+key+'}{}{'+title+'}')
    add(r'\endgroup')
    out(' · '.join(f'[{title}](#{key})' for key,title in END_TITLES.items()))
    page('sources','The eight source books',side='Reading key')
    add(r'\bigtitle{The eight source books}')
    out('## The eight source books')
    text='Each book develops one question. The Roman numerals below identify the sources. In the text a locator such as III, Theorem 5.2 refers to a result in that book. The guide chapters offer a short route back to the argument.'
    add(inline(text)+r'\par')
    out(text)
    guide=['When does the present settle a return or a prediction?',
           'What is the reference for a test, a comparison or a counter?',
           'How does a chosen act move a state, and which targets can it reach?',
           'What can a fixed instrument read, approximate and write?',
           'Which readings, sectors and groups survive a change?',
           'How can a clock, a delayed delivery or a handover be recognised?',
           'What identifies a group through exclusion and conversion?',
           'Which marks, rates and clock readings share a common exchange?']
    for i,b in enumerate(books):
        name=meta[b]['title']
        add(r'\vspace{2.4pt}{\sffamily\bfseries\hyperlink{ref'+b+'}{'+b+r'\quad '+name+
            r' \,['+str(i+1)+r']}\hfill\hyperlink{ch'+str(i+8)+r'}{\small Ch. '+str(i+8)+r'}\par}\vspace{-4pt}'+guide[i]+r'\par')
        out('**['+b+' · '+name+'](#ref'+b+')** ['+str(i+1)+']<br>\n'+guide[i]+' [Guide chapter](#ch'+str(i+8)+')')
def endpage(key):
    title=END_TITLES[key]
    page(key,title,side='References' if key=='refs' else 'Research record')
    command=r'\topic' if key=='credits' else r'\bigtitle'
    add(command+'{'+title+'}')
    out('<a id="'+key+'"></a>\n\n## '+title)
def endmatter():
    global current
    current='Proof guide'
    endpage('audit')
    original=json.loads((ROOT/'data/audit.json').read_text())['combined']
    intro=f"""The Lean 4 library covers the eight books and this paper. Its index links {formal['book_entries']} numbered entries in the books and seven passages here to formal statements. Each key below opens one theorem. Consult the full selection in the index for its hypotheses and supporting results."""
    body(intro)
    out(intro)
    entries=[
        ('5.opening','The two trials','Two preparations with identical free histories give $3/4$ and $1/4$ after the same intervention.'),
        ('5.1','Theorem 1','The unordered pair of tables determines all future shell readings and conversely.'),
        ('5.2','Theorem 2','For a known marginal of rank $k$ and exact calibrated probes, the sharp counts are $2k^2-1$ fixed and $k^2$ adaptive.'),
        ('5.3','Corollary 3','For a matched sign mean, replacement preserves all continuations exactly when the difference table equals the sign mean times the shell state.'),
        ('5.sensitivity','One contact','A bound on the extent limits the effect of a replacement error after a common control.'),
        ('5.4','Theorem 4','With an independent start, a repeat tests replacement by comparing complete shell states.'),
        ('6.forecast','The fourth reading','For four calibrated tests on a common preparation, three probabilities determine the fourth.')]
    assert [key for key,_,_ in entries]==list(formal['manuscript'])
    rows=['| Index key | Passage | What to check |','|---|---|---|']
    rows.extend(f'| {key} | {label} | {detail} |' for key,label,detail in entries)
    body('\n'.join(rows))
    for i,(key,_,_) in enumerate(entries,2):
        link=source_url(formal['manuscript'][key])
        rows[i]=rows[i].replace(key,f'[{key}]({link})',1)
    out('\n'.join(rows))
    add(r'{\sffamily\small\href{https://doi.org/'+proof_doi+'}{Lean 4 library '+LIBRARY['version']+
        r'\enspace '+proof_doi+r'}\hfill\href{'+proof_repo+r'}{GitHub}\quad\href{'+proof_index+
        r'}{Claim index}\quad\href{'+proof_scope+r'}{Scope notes}\par}')
    out(f"[Lean formalisation {LIBRARY['version']}](https://doi.org/{proof_doi}) · [GitHub]({proof_repo}) · [Index of claims]({proof_index}) · [Scope notes]({proof_scope})")
    msg=f"""#### Following a proof

Compare @VIII/1.3 with Theorem 4 in Chapter 5. Start with the independent preparation in the repeat test. Drop that assumption and a correlated preparation can pass every repeat while another allowed probe distinguishes it. The entry 5.4 includes both arguments.

The kernel replay checked {formal['modules']:,} modules and {formal['logical_declarations']:,} logical declarations, including generated helpers. An index entry can refer to a definition, an example or one step in a proof. Read the statement before applying it to a new preparation.

The original joint replay checked {original['loaded']} modules and {original['declarations']:,} logical declarations from the eight books alone. The numerical companion preserves that earlier record separately."""
    body(msg)
    out(makemd(msg).replace('that earlier record','[that earlier record](data/joint-replay.json)'))
    endpage('credits')
    audit=(ROOT/'tools/colophon.md').read_text().strip()
    checks,credits=audit.split('\n\n@repository\n\n')
    body(checks)
    out(checks)
    add(r'{\sffamily\fontsize{9.2}{12}\selectfont '
        r'\textbf{Working paper}\enspace\href{https://doi.org/'+paper+'}{doi.org/'+paper+r'}\hfill '
        r'\textbf{Python}\enspace\href{https://doi.org/'+software+'}{doi.org/'+software+r'}'
        r'\par\nobreak\vspace{-3pt}\noindent\url{'+repository+r'}\par}')
    out(records('Working paper'))
    body(credits)
    out(credits)
    endpage('method')
    method=(ROOT/'tools/method.md').read_text().strip()
    body(method)
    out(method)
    endpage('refs')
    add(r'\subhead{The eight books}\begingroup\fontsize{10.6}{13.4}\selectfont\setlength\parskip{6pt}')
    intro='All eight books are by Serdar Yaman. The DOIs below identify the cited editions of the working papers. Each book has a separate software record.'
    add(inline(intro)+r'\par')
    out(intro)
    for k,n in nums.items():
        if k=='9':
            add(r'\endgroup')
            page('related','Related work',1,side='References')
            add(r'\topic{Related work}\subhead{Interventions and phase retrieval}')
            out('### Related work')
        if k in EXT:
            who,name,info,doi=EXT[k]
            title=who
            ext='*'+name+'*. '+info+'.'
        else:
            m=meta[k]
            title=k+'   '+m['title']
            doi=m['publication_doi']
            ext='*'+m['subtitle']+'*.'
        edition='' if k in EXT else 'Version '+meta[k]['version']
        link=r'\href{https://doi.org/'+doi+r'}{\sffamily\small doi.org/'+doi+'}'
        if edition:
            link=r'{\sffamily\small '+edition+r'}\quad '+link
        add(r'\source{'+k+'}{'+str(n)+'}{'+plain(title)+'}{'+inline(ext)+r'\newline '+link+'}')
        if edition:
            ext+=' '+edition+'.'
        out('<a id="ref'+k+'"></a>\n\n['+str(n)+'] **'+title+'**. '+ext+' [doi.org/'+doi+'](https://doi.org/'+doi+')')
    add(r'\subhead{Formal proofs}')
    out('### Formal proofs')
    citation=book['author']+'. '+LIBRARY['title']+'. Version '+LIBRARY['version']+'.'
    revision=LIBRARY['tag']
    link=proof_repo+'/tree/'+revision
    add(inline(citation)+r'\par{\sffamily\small\href{https://doi.org/'+proof_doi+r'}{doi.org/'+proof_doi+
        r'}\quad\href{'+link+'}{GitHub tag '+revision+r'}\par}')
    out(f'{citation} [doi.org/{proof_doi}](https://doi.org/{proof_doi}) · [GitHub tag {revision}]({link})')
    add(r'\vfill{\sffamily\small\color{muted}\copyright\ '+str(release.year)+' '+book['author']+
        r'\hfill Working paper '+version+r'\enspace / \enspace '+book['date']+r'\par}')
    out(f"© {release.year} {book['author']}. Working paper {version}, {book['date']}. See [licence terms](LICENSING.md).")
    add(r'\end{document}')
def build():
    os.chdir(ROOT)
    section(0)
    contents()
    for i in range(1,17):section(i)
    endmatter()
    assert len(figs)==len(set(figs))
    (ROOT/(NAME+'.md')).write_text('\n\n'.join(md)+'\n')
    with open(ROOT/'data/reading-guide.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['chapter','book','number','kind','source_page','source_result'])
        w.writerows(dict.fromkeys(uses))
    with tempfile.TemporaryDirectory(prefix='mro-book-') as d:
        path=Path(d)
        file=path/(NAME+'.tex')
        # Base the trailer ID on the book, independently of the build directory.
        document='\n'.join(tex)+'\n'
        digest=sha256(document.encode())
        for stem in ['front']+figs:
            digest.update((ROOT/'figures'/(stem+'.pdf')).read_bytes())
        ident=digest.hexdigest()[:32].upper()
        file.write_text(r'\pdftrailerid{<'+ident+'> <'+ident+'>}\n'+document)
        for _ in range(2):
            result=subprocess.run(['pdflatex','-halt-on-error','-interaction=nonstopmode','-output-directory='+d,file],
                         env={**os.environ,'SOURCE_DATE_EPOCH':str((release-date(1970,1,1)).days*86400)},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            if result.returncode:raise RuntimeError(result.stdout.decode(errors='replace')[-2000:])
        if os.environ.get('MRO_LOG'):
            for ext in ('.tex','.log','.aux'):shutil.copy(file.with_suffix(ext),os.environ['MRO_LOG'])
        warnings=[x for x in file.with_suffix('.log').read_text(errors='replace').splitlines()
                  if 'Overfull' in x or 'undefined' in x or 'multiply defined' in x or 'Warning:' in x]
        if warnings:print('\n'.join(warnings[:35]))
        pages={k:int(v) for k,v in re.findall(r'\\newlabel\{([^{}]+)\}\{\{.*?\}\{(\d+)\}',file.with_suffix('.aux').read_text())}
        issues=[]
        for i,k in enumerate(labels):
            if pages[k]!=i+2:issues.append((k,pages[k],i+2))
        if issues:print('Check page starts',issues[:5])
        shutil.copy(file.with_suffix('.pdf'),ROOT/(NAME+'.pdf'))
        print(len(labels)+1,'designed pages,',len(figs),'figures,',len(set(row[1:3] for row in uses)),'source results')
        if issues or warnings:raise SystemExit('Inspect typesetting before distribution.')
if __name__=='__main__':build()
