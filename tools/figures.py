"""Generate the original vector figures and accompanying numerical tables."""
from math import acos, atanh, cos, exp, log, pi, sin, sqrt
import csv
from pathlib import Path
import subprocess

from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parents[1]
F=ROOT/'figures'
DATA=ROOT/'data'
W=440
navy='#14334a'
teal='#006e64'
rust='#ae4929'
smoke='#476072'
grey='#dbe4e5'
sand='#fae9df'
aqua='#d9eee9'
cream='#faf8f2'
white='#ffffff'
def start(name,height=192):
    global g,H,stem
    stem=name
    H=height
    g=Canvas(str(F/(name+'.pdf')),pagesize=(W,H),invariant=True,pageCompression=1)
    g.setTitle('Mathematics of Relational Organisation | '+name.title())
    g.setAuthor('Serdar Yaman')
    g.setLineJoin(1)
    g.setLineCap(1)
def finish():
    g.showPage()
    g.save()
    subprocess.run(['pdftoppm','-png','-singlefile','-scale-to','1600',
                    F/(stem+'.pdf'),F/stem],check=True)
def rect(x,y,w,h,c):
    g.setFillColor(HexColor(c))
    g.rect(x,y,w,h,stroke=0,fill=1)
def line(x,y,u,v,c=grey,lw=.6,dash=False):
    g.setStrokeColor(HexColor(c))
    g.setLineWidth(lw)
    g.setDash([4,3] if dash else [])
    g.line(x,y,u,v)
    g.setDash([])
def dot(x,y,c,r=3,edge=white):
    g.setFillColor(HexColor(c));g.setStrokeColor(HexColor(edge))
    g.setLineWidth(1)
    g.circle(x,y,r,stroke=1,fill=1)
def text(x,y,s,c=navy,size=10,b=False,align='m'):
    g.setFillColor(HexColor(c))
    g.setFont('Helvetica-Bold' if b else 'Helvetica',size)
    {'m':g.drawCentredString,'l':g.drawString,'r':g.drawRightString}[align](x,y,str(s))
def curve(points,c=teal,width=2.2,dash=False):
    g.setLineWidth(width);g.setStrokeColor(HexColor(c))
    g.setDash([5,3.5] if dash else [])
    p=g.beginPath()
    p.moveTo(*points[0])
    for row in points[1:]:p.lineTo(*row)
    g.drawPath(p)
    g.setDash([])
def save(name,cols,rows):
    with (DATA/(name+'.csv')).open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(cols.split())
        for row in rows:
            w.writerow([format(x,'.13g') if isinstance(x,float) else x for x in row])
def grid(a,b,n=400):
    return [a+(b-a)*i/n for i in range(n+1)]
def axes(xmin,xmax,ymin,ymax,xt,yt,title,xlabel,topy=None):
    global X,Y
    lo,hi,base,top=37,422,37,topy or H-31
    X=lambda x: lo+(hi-lo)*(x-xmin)/(xmax-xmin)
    Y=lambda y: base+(top-base)*(y-ymin)/(ymax-ymin)
    for y in yt:
        line(lo,Y(y),hi,Y(y))
        text(lo-8,Y(y)-3,('%g'%y),smoke,9,align='r')
    line(lo,base,hi,base,smoke)
    for t in xt:
        val,lab=t if type(t)==tuple else (t,'%g'%t)
        line(X(val),base,X(val),base-3,smoke)
        text(X(val),base-13,lab,smoke,9)
    text(lo,H-12,title,navy,10,True,'l')
    text((lo+hi)/2,5,xlabel,smoke,10)
def legend(x,label,col,dashed=False):
    line(x,H-9,x+16,H-9,col,2.2,dashed)
    text(x+21,H-12,label,col,9.4,True,'l')
def graph(rows,i,c=teal,dashed=False):
    curve([(X(row[0]),Y(row[i])) for row in rows],c,2.2,dashed)
def opening():
    start('intervention',203)
    tstar=pi/(2*log(3))
    axes(-4,2,.14,.84,range(-4,3),[.25,.5,.75],'Probability of zero','Extent in quarter-cycles of the new motion')
    legend(215,'First pairing',teal)
    legend(310,'Second pairing',rust,True)
    rows=[]
    for x in grid(-4,2,600):
        t=x*tstar
        a=sqrt(3)/8*sin(t*log(5/3)) if x<=0 else sin(t*log(3))/4
        rows.append((x,t,.5+a,.5+a if x<=0 else .5-a))
    line(X(0),37,X(0),H-26,smoke,.8,True)
    text(X(0)-7,H-36,'Common turn',navy,9.5,True,'r')
    graph(rows[:401],2,navy)
    graph(rows[400:],2)
    graph(rows[400:],3,rust,True)
    dot(X(0),Y(.5),navy,3.6)
    for y,col,label,dy in [(.75,teal,'3 in 4',8),(.25,rust,'1 in 4',-11)]:
        dot(X(1),Y(y),col,3.7)
        text(X(1),Y(y)+dy,label,col,10,True)
    text(X(-2.35),Y(.64),'Complete shell histories agree',navy,10,True)
    finish()
    save('intervention','quarter_cycles extent p_first p_second',rows)
    assert abs(rows[500][2]-.75)<1e-12
def relay():
    start('relay',178)
    abc=sqrt(35/3*256/21*15/7)
    def prob(x):
        u,v=cos(x),sin(x)
        return (640*v*(1-u*u)*(1+4*u*u)/(63*abc))**2
    t=acos(sqrt(5/8))
    rows=[(x,prob(x)) for x in sorted(grid(0,pi)+[t,pi-t])]
    axes(0,pi,0,1,[0,.5,1,1.5,2,2.5,3],[0,.25,.5,.75,1],'Last-site occupation','Extent from launch')
    graph(rows,1,navy)
    line(X(t),Y(7/32),X(pi-t),Y(7/32),smoke,.7,True)
    for x,m,col in [(t,1,teal),(pi-t,-1,rust)]:
        j=m*5*sqrt(15)/16
        assert abs(prob(x)-7/32)<1e-12 and abs((prob(x+1e-6)-prob(x-1e-6))*5e5-j)<1e-7
        line(X(x-.14),Y(7/32-j*.14),X(x+.14),Y(7/32+j*.14),col,2.1)
        dot(X(x),Y(7/32),col,3.6)
        text(X(x)-m*20,Y(.42),'Rising' if m==1 else 'Falling',col,10,True)
    text(X(pi/2),Y(.25)+1,'7 / 32',navy,10,True)
    finish()
    save('relay','extent last_occupation',rows)
def speed():
    start('speed',164)
    def v(p):return p*(1-p)*log(p/(1-p))**2 if 0<p<1 else 0.
    x0=.9167782798004823
    axes(0,1,0,.5,[0,.2,.4,.6,.8,1],[0,.1,.2,.3,.4,.5],'Squared native speed','Weight of the positive sign')
    rows=[(x,v(x)) for x in sorted(grid(0,1,1000)+[x0,1-x0])]
    graph(rows,1)
    for x in [x0,1-x0]:
        dot(X(x),Y(v(x)),rust,3.6)
    text(X(.5),Y(.43),'Maximum 0.43923',rust,10,True)
    text(X(.5),Y(.11),'Balance',navy,9.5,True)
    finish()
    save('speed','p speed_squared',rows)
def survival():
    start('survival',174)
    rows=[(0,1.,0.,1.,1.)]
    x,s=1.,1.
    q=.75*sin(atanh(.5))**2
    for i in range(1,41):
        a=.75*sin(atanh(x/2))**2
        x*=1-2*a
        s*=1-a
        rows.append((i,x,a,s,(1-q)**i))
    axes(0,40,0,1,range(0,41,5),[0,.25,.5,.75,1],'Survival probability','Completed contacts')
    legend(171,'Returning shell',teal)
    legend(302,'Fresh receivers',rust,True)
    for i,col in [(3,teal),(4,rust)]:
        graph(rows,i,col,i==4)
        for row in rows[5::5]:dot(X(row[0]),Y(row[i]),col,2.7)
    assert abs(rows[1][3]-rows[1][4])<1e-12
    finish()
    save('survival','round imbalance exit_hazard_returning survival_returning survival_fresh',rows)
def tables():
    start('tables',149)
    def arrow(x,y,u,v,col=smoke):
        line(x,y,u,v,col,1.1)
        line(u-4,v+3,u,v,col,1.1);line(u-4,v-3,u,v,col,1.1)
    for lo,name,rot,fill,c in [(81,'First table','Forward rotation',aqua,teal),(33,'Second table','Reverse rotation',sand,rust)]:
        rect(4,lo,87,31,fill)
        text(47,lo+12,name,c,10,True)
        arrow(91,lo+15,116,lo+15)
        arrow(210,lo+15,235,lo+15)
        rect(237,lo,103,31,fill)
        text(288,lo+12,rot,c,10,True)
        line(340,lo+15,352,lo+15)
    rect(118,33,92,79,navy)
    text(164,86,'Use the',white,10)
    text(164,72,'difference to',white,10)
    text(164,58,'set one rate',white,10,True)
    line(352,48,352,96,smoke,1)
    arrow(352,72,370,72)
    rect(372,48,65,49,navy)
    text(404,76,'Add the',white,10)
    text(404,62,'outputs',white,10,True)
    for x,k in [(47,'Input'),(164,'Shared mean'),(288,'Exchange'),(404,'Reading')]:
        text(x,129,k,smoke,10,True)
    text(220,9,'Keep both updated tables for the next step.',navy,10,True)
    finish()
def repeat():
    start('repeat',167)
    axes(0,1,0,.36,[0,.25,.5,.75,1],[0,.1,.2,.3],'Trace distance','Fraction of one exchange cycle')
    legend(167,'Residual',teal)
    legend(270,'After the repeat',rust,True)
    rows=[]
    for x in grid(0,1):
        w=abs(sin(2*pi*x))
        e=.75*sqrt(3)/4*w
        rows.append([x,e,e*w])
    graph(rows,1)
    graph(rows,2,rust,True)
    finish();save('repeat','cycle_fraction residual repeat_distance',rows)
def delivery():
    start('delivery',164)
    axes(0,2,0,1,[0,.5,1,1.5,2],[0,.25,.5,.75,1],'Receipt probability','Extent divided by delivery extent')
    rows=[(x,sin(pi*x/2)**4) for x in grid(0,2)]
    graph(rows,1)
    for x in [.5,1,1.5]:
        dot(X(x),Y(sin(pi*x/2)**4),rust,3.3)
    text(X(.44),Y(.48),'One quarter',rust,10,True)
    text(X(1.65),Y(.48),'On the return',rust,10,True)
    finish();save('delivery','extent_over_T receipt_probability',rows)
def sectors():
    start('sectors',146)
    rect(2,91,122,40,navy)
    text(63,115,'256',white,14,True);text(63,100,'arrangements',white,10)
    rect(153,91,120,40,navy)
    text(213,115,'97',white,14,True);text(213,100,'conserved triples',white,10)
    rect(305,91,132,40,teal)
    text(371,115,'104',white,14,True);text(371,100,'restricted sectors',white,10)
    for x in [124,273]:
        line(x,110,x+26,110,smoke,1.3);text(x+23,106,'>',smoke,13,True)
    for i in range(7):
        x=166+i*15.5
        dot(x,64,rust,3.9)
        line(x,60,x-3.4,35,smoke)
        line(x,60,x+3.4,35,smoke)
        for off in [-3.4,3.4]:dot(x+off,34,teal,3.4)
    text(142,61,'7 blocked triples',rust,10,True,'r')
    text(142,30,'14 sectors',teal,10,True,'r')
    text(293,60,'90 stay together',navy,10,True,'l')
    text(293,30,'90 + 14 = 104',teal,11,True,'l')
    finish()
    save('sectors','group triples sectors_restricted sectors_expanded',[('unsplit',90,90,90),('split',7,14,7)])
def pairing():
    start('pairing',159)
    rows=[]
    for ix,table in enumerate([[[2,8,1],[8,2,3],[1,3,20]],[[8,2,1],[2,8,3],[1,3,20]]]):
        x=31+ix*222
        text(x+72,145,['First pairing','Second pairing'][ix],navy,11,True)
        for i,k in enumerate('FHT'):
            text(x+18+i*36,127,k,smoke,9.6,True)
            text(x-10,106-i*27,k,smoke,9.6,True)
            for j,n in enumerate(table[i]):
                rect(x+j*36,96-i*27,34,25,teal if i==j else '#eef3f3')
                text(x+j*36+17,105-i*27,n,white if i==j else navy,11.5,i==j)
                rows.append((ix+1,k,'FHT'[j],n))
            text(x+128,105-i*27,sum(table[i]),smoke,10)
        r=sum(table[k][k] for k in range(3))
        text(x+55,16,'Matched     '+str(r)+' / 48',teal,10.5,True)
    line(212,16,212,144)
    finish()
    save('pairing','table row column weight_out_of_48',rows)
    rates=[log(5/3),log(11/5)]
    save('rates','matched_out_of_48 angular_rate transferred_fraction',[(r,v,sin(v/2)**2) for r,v in zip([24,36],rates)])
def cover():
    start('front',224)
    rect(0,0,W,H,navy)
    for i in range(-7,8):
        c=teal if i else '#67d9c6'
        for side in [1,-1]:
            color=('#377075' if side==1 else '#82594c') if i else ('#82e1c8' if side==1 else '#ffab80')
            points=[]
            for u in grid(-2.2,2.55):
                v=(sqrt(3)/2*sin(u*pi*log(5/3)/(2*log(3))) if u<0 else side*sin(u*pi/2))
                points.append(((u+2.2)*W/4.75,112+65*v+i*5.1))
            curve(points,color,.53 if i else 2.6)
    for x,y,c in [(2.2,112,white),(3.2,177,'#82e1c8'),(3.2,47,'#ffab80')]:
        dot(x*W/4.75,y,c,4,navy)
    finish()
def forecast():
    def p(q):return (1+sqrt(3)/2*cos(2*atanh(sqrt(q)/2)))/2
    rows=[]
    for sign in (1,-1):
        a,b=.5,sign*.5
        for label,value in [('A',a),('B',b),('half_sum',(a+b)/2),('half_difference',(a-b)/2)]:
            rows.append((sign,label,value,value**2,p(value**2)))
    save('forecast','pairing setting signed_reading square probability',rows)
    print('calculated readings',p(.25),p(0))
if __name__=='__main__':
    F.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    for fn in (opening,relay,speed,survival,tables,repeat,delivery,sectors,pairing,cover,forecast):
        fn()
