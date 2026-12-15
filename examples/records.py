"""Recalculate worked examples and independent checks of plotted quantities.

No source-book code or external data is needed. Python 3.10+ standard library.
Use --export when intentionally refreshing the worked tables.
"""
from pathlib import Path
import argparse
import csv
from math import sin,cos,tanh,atanh,log,pi,sqrt,acos,isclose,exp,ceil,floor
from itertools import product
from collections import defaultdict,Counter

DATA=Path(__file__).resolve().parents[1]/'data'
LETTERS='abcnBCxy'
MOVES=(('a','bcn'),('bc','xy'),('x','y'),('B','bx'),('B','by'),('C','cx'),('C','cy'))
STATES=[frozenset(c for c,y in zip(LETTERS,bits) if y)
        for bits in product([False,True],repeat=8)]

def word(state):
    return ''.join(c for c in LETTERS if c in state) or '-'

def triple(state):
    a,b,c,n,B,C,x,y=(int(l in state) for l in LETTERS)
    return (b-c+B-C,a+n,2*a+b+c+2*B+2*C+x+y)

def sectors(extra):
    edges=defaultdict(set)
    moves=MOVES+(('a','nxy'),) if extra else MOVES
    for source,target in moves:
        src,dst=set(source),set(target)
        for state in STATES:
            if src<=state and not dst&state:
                other=(state-src)|dst
                assert triple(state)==triple(other)
                edges[state].add(other)
                edges[other].add(state)
    groups={}
    for state in STATES:
        if state in groups:continue
        root=word(state)
        pending=[state]
        while pending:
            node=pending.pop()
            if node in groups:continue
            groups[node]=root
            pending.extend(edges[node])
    return groups

def network():
    limited,expanded=sectors(False),sectors(True)
    labels=defaultdict(set)
    for state in STATES:labels[triple(state)].add(limited[state])
    assert len(labels)==97 and len(set(expanded.values()))==97
    assert len(set(limited.values()))==104
    assert Counter(map(len,labels.values()))=={1:90,2:7}
    assert {k for k in labels if len(labels[k])==2}=={
        (0,1,5),(1,1,3),(-1,1,3),(1,1,7),(-1,1,7),(2,1,5),(-2,1,5)}
    left,right=frozenset('aBc'),frozenset('nxyBc')
    assert limited[left]!=limited[right] and expanded[left]==expanded[right]
    assert triple(left)==triple(right)==(0,1,5)
    rows=[[word(h),*triple(h),limited[h],expanded[h]] for h in STATES]
    return ['occupied','Q','U','V','restricted_component','expanded_component'],rows

def close(a,b):
    if not isclose(a,b,abs_tol=3.e-11,rel_tol=3.e-11):
        raise AssertionError((a,b))

def csvrows(name):
    with open(DATA/(name+'.csv')) as f:return list(csv.reader(f))[1:]

def p(q):
    return .5+sqrt(3)/4*cos(2*atanh(sqrt(q)/2))

def inverse(y):
    clipped=min(p(0),max(p(1),y))
    return (2*tanh(.5*acos(min(1.,(2*clipped-1)*2/sqrt(3)))))**2

def precision():
    m=sqrt(3)/8*sin(log(3))/log(3)
    M=sqrt(3)/6*log(3)
    factor=2*M/m
    assert factor<3.615
    assert (round(p(.25),6),round(p(0),6))==(.877735,.933013)
    for j in range(10001):
        q=j/10000
        x=sqrt(q)
        derivative=sqrt(3)/8*(sin(2*atanh(x/2))/x if j else 1)/(1-q/4)
        assert m<=derivative<=M
        close(inverse(p(q)),q)
    rows=[]
    for delta in (0,.001,.005,.01):
        for e in (1,-1):
            y=p(.25)
            z=p((1+e)/8)
            low=max(0,inverse(y+delta)-inverse(z-delta))
            high=min(1,inverse(y-delta)-inverse(z+delta))
            predicted=p((1-e)/8)
            assert p(high)-1e-12<=predicted<=p(low)+1e-12
            assert max(abs(q-predicted) for q in [p(high),p(low)])<=factor*delta+1e-12
            if delta==.005:
                outward=(floor(p(high)*10000),ceil(p(low)*10000))
                assert outward=={1:(9233,9331),-1:(8727,8880)}[e]
            rows.append([e,delta,p(high),p(low),predicted,factor*delta])
    return ['pairing','input_error','p_lower','p_upper','p_exact','uniform_error_bound'],rows

def clock():
    rows=[]
    for n in [2,4,8,16,32,64,128]:
        v=tanh(1)/(n*tanh(1/n))
        # The labels are uniform. These exponentials are spectral weights.
        weights=[exp(4*j/n) for j in range(n)]
        close(v,sum(sqrt(w) for w in weights)**2/sum(weights)/n)
        rows.append([n,v,1-v])
    # For a biased binary prior even a constant guess can beat the uniform optimum.
    assert max(0.9,0.1)>rows[0][1]
    rows.append(['limit',tanh(1),1-tanh(1)])
    return ['N','optimal_success','error'],rows

def scalar_cost():
    # Chapter 15. Compute the entropy and slope from the eigenvalues of (I+theta X)/d.
    def response(d,theta):
        eigenvalues=[d-1]+[-1]*(d-1)
        weights=[(1+theta*x)/d for x in eigenvalues]
        close(sum(weights),1)
        cost=log(d)+sum(w*log(w) for w in weights)
        slope=sum(x*log(w) for x,w in zip(eigenvalues,weights))/d
        return cost,theta*slope-2*cost
    for d in range(3,21):
        root=(d-2)/(d-1)
        close(response(d,root)[1],0)
        assert response(d,root/2)[1]<0<response(d,(1+root)/2)[1]
    cost,_=response(3,.5)
    close(cost,log(2)/3)
    assert cost<.5**2
    print('Checked the scalar slope and cost on both sides of the sign change.')

def receivers():
    """Obtain the Chapter 16 table from the joint law in VIII, Theorem 5.1."""
    m,s=4/5,1/2
    for t,expected in [(3/4,3/5),(1/4,1/5)]:
        law={(b,l):(1+m*b*s+m*l*t+b*l*s*t)/4 for b,l in product((-1,1),repeat=2)}
        assert min(law.values())>=0
        close(sum(law.values()),1)
        first=sum(b*w for (b,l),w in law.items())
        second=sum(l*w for (b,l),w in law.items())
        close(first,2/5)
        close(second,expected)
        close(second,first*t/s)

def check_figures():
    for row in csvrows('intervention'):
        u,t,a,b=map(float,row)
        close(t,u*pi/(2*log(3)))
        if u<=0:
            close(a,b)
            close(a,.5+sqrt(3)/8*sin(t*log(5/3)))
        else:
            close(a+b,1)
            close(a-b,.5*sin(t*log(3)))
    for row in csvrows('speed'):
        q,v=map(float,row)
        close(v,4*q*(1-q)*atanh(2*q-1)**2 if 0<q<1 else 0.)
    for row in csvrows('repeat'):
        x,e,d=map(float,row)
        close(d,e*abs(sin(2*pi*x)))
    for row in csvrows('delivery'):
        x,y=map(float,row)
        close(y,((1-cos(pi*x))/2)**2)
    tables=defaultdict(dict)
    for k,i,j,v in csvrows('pairing'):tables[k][i,j]=int(v)
    for k,tab in tables.items():
        assert [sum(tab[i,j] for j in 'FHT') for i in 'FHT']==[11,13,24]
        assert [sum(tab[j,i] for j in 'FHT') for i in 'FHT']==[11,13,24]
        mass,rate,power=map(float,csvrows('rates')[int(k)-1])
        close(mass,sum(tab[j,j] for j in 'FHT'))
        close(rate,2*atanh(mass/96))
        close(power,(1-cos(rate))/2)
    assert sorted(tables['1'].values())==sorted(tables['2'].values())
    for _,_,a,q,y in csvrows('forecast'):
        close(float(q),float(a)**2)
        close(p(float(q)),float(y))
    x=s=fresh=1.
    for n,row in enumerate(csvrows('survival')):
        i,imb,a,ret,f=map(float,row)
        assert i==n
        if n:
            close(a,3/8*(1-cos(log((2+x)/(2-x)))))
            x*=1-2*a
            s*=1-a
            fresh*=1-.75*sin(log(3)/2)**2
        close(imb,x);close(s,ret);close(fresh,f)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--export',action='store_true')
    args=parser.parse_args()
    for name,fn in [('occupations',network),('accuracy',precision),('clock',clock)]:
        header,rows=fn()
        path=DATA/(name+'.csv')
        if args.export:
            with path.open('w',newline='') as f:
                out=csv.writer(f,lineterminator='\n')
                out.writerow(header)
                out.writerows(rows)
        with path.open() as f:
            data=list(csv.reader(f))
        assert data[0]==header and len(data)==len(rows)+1
        for row,actual in zip(rows,data[1:]):
            assert len(row)==len(actual)
            for x,y in zip(row,actual):
                if isinstance(x,float):close(x,float(y))
                else:assert str(x)==y
        print('Checked',name,len(rows),'rows')
    check_figures()
    scalar_cost()
    receivers()
    print('Checked figure data, transfer rates, error bound, withheld probabilities and receiver means.')

if __name__=='__main__':main()
