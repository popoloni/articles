#!/usr/bin/env python3
"""Deterministic, fixed-geometry TikZ figures and connector clearance checks.

Coordinates are centimetres, positive y down. Each rectangle has exact drawn
bounds. Every connector is an explicit orthogonal polyline. Arrows finish at
an edge (not a centre), with at least 0.45 cm of unobstructed terminal shaft.
The design is editable here or as generated TikZ fragments in assets_tex/.
"""
from dataclasses import dataclass
from pathlib import Path
import math
import sys
ROOT = Path(__file__).resolve().parents[1]
EPS=1e-7
@dataclass
class Rect:
    x:float; y:float; w:float; h:float
    @property
    def right(self): return self.x+self.w
    @property
    def bottom(self): return self.y+self.h
    @property
    def cx(self): return self.x+self.w/2
    @property
    def cy(self): return self.y+self.h/2
    def n(self,x=None): return (self.cx if x is None else x,self.y)
    def s(self,x=None): return (self.cx if x is None else x,self.bottom)
    def wpt(self,y=None): return (self.x,self.cy if y is None else y)
    def e(self,y=None): return (self.right,self.cy if y is None else y)
    def expand(self,m): return Rect(self.x-m,self.y-m,self.w+2*m,self.h+2*m)

def coord(p): return f'({p[0]:.4f},{p[1]:.4f})'
def overlap(a,b): return min(a.right,b.right)-max(a.x,b.x)>EPS and min(a.bottom,b.bottom)-max(a.y,b.y)>EPS

def hit(p,q,r):
    """Positive-length intersection with the interior of a rectangle."""
    x,y=p; X,Y=q
    if abs(x-X)<EPS:
        return r.x+EPS<x<r.right-EPS and min(max(y,Y),r.bottom)-max(min(y,Y),r.y)>EPS
    if abs(y-Y)<EPS:
        return r.y+EPS<y<r.bottom-EPS and min(max(x,X),r.right)-max(min(x,X),r.x)>EPS
    raise ValueError(f'Non-orthogonal route {p} -> {q}')

def cross(p,q,u,v):
    """Intersection between two orthogonal segments, excluding shared endpoints."""
    pv=abs(p[0]-q[0])<EPS; uv=abs(u[0]-v[0])<EPS
    if pv==uv:
        axis=1 if pv else 0; const=1-axis
        if abs(p[const]-u[const])>EPS: return False
        return min(max(p[axis],q[axis]),max(u[axis],v[axis]))-max(min(p[axis],q[axis]),min(u[axis],v[axis]))>EPS
    if not pv: p,q,u,v=u,v,p,q
    z=(p[0],u[1]); inside=(min(p[1],q[1])-EPS<=z[1]<=max(p[1],q[1])+EPS and min(u[0],v[0])-EPS<=z[0]<=max(u[0],v[0])+EPS)
    if not inside: return False
    return not (any(math.dist(z,t)<EPS for t in (p,q)) and any(math.dist(z,t)<EPS for t in (u,v)))

PALETTE={'neutral':('pale','linegray','ink'),'blue':('sky','blue','ink'),'green':('mint','green','ink'),'gold':('sand','gold','ink'),'red':('rose','red','ink'),'owner':('ink','ink','white'),'whitegold':('white','gold','ink'),'whiteblue':('white','blue','ink'),'whitegreen':('white','green','ink'),'whitered':('white','red','ink')}
class Figure:
    def __init__(self,key,title):
        self.key=key; self.title=title; self.rects={}; self.labels={}; self.lines=[]; self.edges=[]; self.decor=[]; self.title_line=rf'\node[head] at (0.25,0.25) {{{title}}};'
    def box(self,name,x,y,w,h,body,kind='neutral',font=r'\small'):
        r=Rect(x,y,w,h); self.rects[name]=r; fill,stroke,fg=PALETTE[kind]
        self.lines.append(rf'\draw[rounded corners=3pt, line width=.85pt,draw={stroke},fill={fill}] {coord((x,y))} rectangle {coord((r.right,r.bottom))};')
        self.lines.append(rf'\node[align=center,text={fg},font={font},text width={w-.32:.3f}cm,inner sep=0pt] at {coord((r.cx,r.cy))} {{{body}}};')
        return r
    def label(self,name,x,y,w,h,body,color='muted',font=r'\footnotesize',align='center'):
        r=Rect(x,y,w,h); self.labels[name]=r
        self.lines.append(rf'\node[align={align},text={color},font={font},text width={w:.3f}cm,inner sep=0pt] at {coord((r.cx,r.cy))} {{{body}}};')
    def note(self,y,body):
        self.label('note',.25,y,15.0,.62,body,align='left')
    def edge(self,name,points,color='muted',dashed=False,arrow=True,src=None,dst=None):
        pts=[tuple(p) for p in points]; assert len(pts)>=2
        for p,q in zip(pts,pts[1:]): assert math.dist(p,q)>.001, (self.key,name,'zero segment')
        self.edges.append((name,pts,src,dst,arrow))
        style=f'draw={color},line width=.95pt,line cap=round,line join=round,rounded corners=0pt'
        if dashed: style+=',dash pattern=on 3pt off 2pt'
        if arrow: style+=',-{Latex[length=2.3mm,width=1.65mm]}'
        self.lines.append(r'\draw['+style+'] '+' -- '.join(map(coord,pts))+';')
    def check(self):
        obs={**self.rects,**self.labels}; items=list(obs.items())
        for i,(name,r) in enumerate(items):
            for k,s in items[i+1:]: assert not overlap(r,s),(self.key,'box/label overlap',name,k)
        segments=[]
        for name,pts,src,dst,arrow in self.edges:
            if arrow: assert math.dist(pts[-2],pts[-1])>=.45-EPS,(self.key,name,'short terminal segment',pts[-2:])
            for i,(p,q) in enumerate(zip(pts,pts[1:])):
                for key,r in obs.items():
                    assert not hit(p,q,r),(self.key,name,'interior intersection',key,p,q)
                    # Enforce .10 cm clearance from all unrelated objects.
                    if key not in (src,dst): assert not hit(p,q,r.expand(.10)),(self.key,name,'insufficient clearance',key,p,q)
                for other,u,v in segments:
                    if name!=other: assert not cross(p,q,u,v),(self.key,'connector crossing',name,other,p,q,u,v)
                segments.append((name,p,q))
        print(f'PASS {self.key}: {len(self.rects)} boxes, {len(self.labels)} label regions, {len(self.edges)} connectors, {len(segments)} segments; no unintended overlaps or crossings.')
    def write(self):
        self.check(); p=ROOT/'assets_tex'/f'{self.key}.tex'
        generated='% Generated by source/design_figures.py; editable TikZ.\n'+r'\begin{tikzpicture}[x=1cm,y=-1cm]'+'\n'+self.title_line+'\n'+'\n'.join(self.decor+self.lines)+'\n'+r'\end{tikzpicture}'+'\n'
        if '--check' in sys.argv:
            assert p.read_text()==generated,(self.key,'TikZ source differs from the checked geometry; regenerate or update the design specification')
        else:
            p.write_text(generated)

# 1. A four-stage spine; rejection branches and the feedback return use separate rows.
f=Figure('fig01_decision','Decision at each consequential transition')
p=f.box('proposal',.35,1.35,3.05,1.62,r'\textbf{Proposed action}\\intent, target,\\expected effects','blue')
g=f.box('gate',4.35,1.35,3.05,1.62,r'\textbf{1. Eligible?}\\authority, budgets,\\containment')
e=f.box('evidence',8.35,1.35,3.05,1.62,r'\textbf{2. Evidence OK?}\\candidate, oracle,\\uncertainty','green')
r=f.box('rank',12.35,1.35,3.05,1.62,r'\textbf{3. Rank routes}\\value, full cost,\\residual loss','green')
d=f.box('deny',4.35,4.0,3.05,1.45,r'\textbf{Deny / defer}\\or request authority','red')
q=f.box('probe',8.35,4.0,3.05,1.45,r'\textbf{Probe / escalate}\\or reduce scope','gold')
a=f.box('execute',12.35,4.0,3.05,1.45,r'\textbf{Execute step}\\contain effects;\\log outcome','blue')
f.edge('propose',[p.e(),g.wpt()],src='proposal',dst='gate')
f.edge('eligible',[g.e(),e.wpt()],'green',src='gate',dst='evidence')
f.edge('sufficient',[e.e(),r.wpt()],'green',src='evidence',dst='rank')
f.edge('denied',[g.s(),d.n()],'red',src='gate',dst='deny')
f.edge('probe',[e.s(),q.n()],'gold',src='evidence',dst='probe')
f.edge('chosen',[r.s(),a.n()],'green',src='rank',dst='execute')
f.edge('next transition',[a.s(),(a.cx,6.30),(p.cx,6.30),p.s()],'blue',src='execute',dst='proposal')
f.label('yes1',7.46,1.58,.82,.35,'yes','green');f.label('yes2',11.46,1.58,.82,.35,'yes','green')
f.label('no1',6.03,3.25,.78,.35,'no','red');f.label('no2',10.03,3.25,.78,.35,'no','gold')
f.label('feedback',5.0,5.85,5.5,.30,'Next consequential transition','blue')
f.note(6.76,r'Evidence can justify a new proposal; it cannot grant an excluded permission.')
f.write()

# 2. Shared-risk bus terminates at the failure row, never behind it.
f=Figure('fig02_risk_anatomy','Risk belongs to the workflow, not just the model')
xs=[.35,4.35,8.35,12.35]; names=['worker','candidate','verifier','owner']; kinds=['blue','neutral','green','gold']
main=[r'\textbf{Worker}\\proposes a change',r'\textbf{Candidate}\\identified artifact',r'\textbf{Verifier}\\checks claims',r'\textbf{Decision owner}\\accept or release']
fails=[r'Wrong action\\or scope drift',r'Stale artifact\\or side effects',r'Blind oracle\\or false verdict',r'Invalid approval\\or excess authority']
a=[]; b=[]
for i in range(4):
    a.append(f.box(names[i],xs[i],1.3,3.05,1.45,main[i],kinds[i])); b.append(f.box('failure'+str(i),xs[i],3.82,3.05,1.45,fails[i],'red'))
s=f.box('shared',.35,6.5,15.05,1.4,r'\textbf{Shared dependencies:} specification, context, memory, credentials and tooling\\A common error can invalidate several controls at once.','gold')
for i in range(3): f.edge('workflow'+str(i),[a[i].e(),a[i+1].wpt()],src=names[i],dst=names[i+1])
for i in range(4):
    f.edge('failure'+str(i),[a[i].s(),b[i].n()],'red',True,src=names[i],dst='failure'+str(i))
    f.edge('shared'+str(i),[s.n(b[i].cx),b[i].s()],'gold',True,src='shared',dst='failure'+str(i))
f.note(8.15,'Contain effects; test each control; retain provenance; account for correlated failures.')
f.write()

# 3. Same numbers, truthful logarithmic x and linear y scales; leaders avoid labels.
f=Figure('fig03_frontier','A higher expected value does not override a risk limit')
x0=1.65; x1=15.4; y0=1.45; y1=7.0
X=lambda p:x0+5.25*math.log10(p/.01)
Y=lambda v:y1-(v-880)*(y1-y0)/65
limit=X(.1)
f.decor.extend([rf'\fill[mint] {coord((x0,y0))} rectangle {coord((limit,y1))};',rf'\fill[rose] {coord((limit,y0))} rectangle {coord((x1,y1))};'])
for v in [880,900,920,940]:
    y=Y(v); f.decor.append(rf'\draw[linegray!65,line width=.35pt] {coord((x0,y))} -- {coord((x1,y))};'); f.decor.append(rf'\node[font=\footnotesize,anchor=east,inner sep=1pt] at {coord((x0-.12,y))} {{{v}}};')
for p,t in [(.01,'0.01'),(.1,'0.1'),(1,'1'),(2,'2')]:
    x=X(p); f.decor.append(rf'\draw[muted] {coord((x,y1))} -- {coord((x,y1+.12))};');f.decor.append(rf'\node[font=\footnotesize,anchor=north] at {coord((x,y1+.16))} {{{t}\%}};')
f.decor.extend([rf'\draw[ink,line width=.8pt] {coord((x0,y0))} -- {coord((x0,y1))} -- {coord((x1,y1))};',rf'\draw[red,dashed,line width=.9pt] {coord((limit,y0))} -- {coord((limit,y1))};',rf'\node[font=\footnotesize,rotate=90] at {coord((.45,(y0+y1)/2))} {{Expected net value (USD)}};',rf'\node[font=\footnotesize] at {coord(((x0+x1)/2,7.77))} {{Conservative harm probability (log scale)}};'])
f.label('within',1.95,1.02,3.95,.36,r'\textbf{Within harm limit}','green',align='left')
f.label('outside',11.1,6.26,4.0,.36,r'\textbf{Outside limit: ineligible}','red')
f.label('limit',7.2,1.02,2.4,.36,r'Ceiling: 0.1\%','red',align='left')
# Callout boxes placed away from the limit, axis and dots.
h=f.box('human',2.0,4.8,2.9,1.08,r'\textbf{Human review}\\USD 889','whiteblue',r'\footnotesize')
p=f.box('probe',2.0,2.32,3.42,1.12,r'\textbf{Probe, then release*}\\USD 927','whitegreen',r'\footnotesize')
d=f.box('direct',10.6,3.85,4.12,1.12,r'\textbf{Direct release}\\USD 935: ineligible','whitered',r'\footnotesize')
hp=(X(.05),Y(889)); pp=(X(.09),Y(927)); dp=(X(1.2),Y(935))
f.edge('human leader',[h.e(),(5.10,h.cy),(5.10,hp[1]),hp],'blue',arrow=False,src='human')
f.edge('probe leader',[p.e(),(5.76,p.cy),(5.76,pp[1]),pp],'green',arrow=False,src='probe')
f.edge('direct leader',[dp,d.n(dp[0])],'red',arrow=False,dst='direct')
for point,color in [(hp,'blue'),(pp,'green'),(dp,'red')]: f.lines.append(rf'\fill[{color}] {coord(point)} circle[radius=2.6pt];')
f.note(8.15,'*Conditional on passing checks. All values are illustrative assumptions, not measured risk.')
f.write()

# 4. Every feedback route has a dedicated external lane. No nested box crossings.
f=Figure('fig04_loops','One risk envelope, three decision horizons')
o=f.box('policy',1.25,1.1,13.9,1.08,r'\textbf{Accountable owner: intent, authority, harm limits, budgets and release rights}','owner')
a=f.box('l1',1.25,2.95,3.7,1.65,r'\textbf{L1 Execution}\\authorized action;\\candidate and trace','blue')
b=f.box('l2',6.35,2.95,3.7,1.65,r'\textbf{L2 Progress}\\verify evidence; probe;\\decide next action','green')
c=f.box('l3',11.45,2.95,3.7,1.65,r'\textbf{L3 Learning}\\propose and evaluate\\scoped reuse','gold')
r=f.box('retry',1.25,5.95,3.7,1.48,r'\textbf{Retry / adapt}\\next authorized action','green')
s=f.box('stop',6.35,5.95,3.7,1.48,r'\textbf{Stop / deny / escalate}\\restore or compensate','red')
p=f.box('promote',11.45,5.95,3.7,1.48,r'\textbf{Governed promotion}\\versioned, scoped memory','whitegold')
u=f.box('future',11.45,8.35,3.7,1.4,r'\textbf{Future eligible tasks}\\approved memory only','whitegold')
for x,k in [(a,'l1'),(b,'l2'),(c,'l3')]: f.edge('owner_'+k,[o.s(x.cx),x.n()],src='policy',dst=k)
f.edge('result',[a.e(),b.wpt()],'blue',src='l1',dst='l2'); f.edge('accepted traces',[b.e(),c.wpt()],'gold',src='l2',dst='l3')
f.label('result label',5.04,3.23,1.2,.35,'result','blue');f.label('learn label',10.13,3.23,1.23,.35,'learn','gold')
f.edge('retry',[b.s(7.05),(7.05,5.20),(r.cx,5.20),r.n()],'green',src='l2',dst='retry')
f.edge('stop',[b.s(8.95),(8.95,s.y)],'red',src='l2',dst='stop')
f.edge('promotion',[c.s(),p.n()],'gold',src='l3',dst='promote')
f.edge('future',[p.s(),u.n()],'gold',src='promote',dst='future')
f.edge('retry return',[r.wpt(),(.66,r.cy),(.66,4.16),a.wpt(4.16)],'green',src='retry',dst='l1')
f.edge('learning return',[u.wpt(),(.14,u.cy),(.14,3.42),a.wpt(3.42)],'gold',True,src='future',dst='l1')
f.label('retry label',3.65,4.76,2.9,.30,'continue if eligible','green')
f.label('reuse label',3.0,8.49,6.6,.30,'Reuse under the same risk envelope','gold')
f.note(10.03,r'L3 cannot raise its own authority or weaken protected checks. Rejected learning retains the current policy.')
f.write()

# 5. Two fail branches terminate on distinct ports of the quarantine box.
f=Figure('fig05_learning','Admissible memory is not necessarily effective memory')
o=f.box('obs',.35,1.3,3.05,1.58,r'\textbf{Evidence}\\past task traces','gold')
c=f.box('candidate',4.35,1.3,3.05,1.58,r'\textbf{Candidate rule}\\or memory update','gold')
t=f.box('truth',8.35,1.3,3.05,1.58,r'\textbf{Admissibility}\\scope, spec, provenance','green')
e=f.box('effect',12.35,1.3,3.05,1.58,r'\textbf{Effectiveness}\\fresh tasks, A/A noise','green')
q=f.box('reject',8.35,4.35,3.05,1.4,r'\textbf{Quarantine}\\or reject;\\retain evidence','red')
p=f.box('promote',12.35,4.35,3.05,1.4,r'\textbf{Promotion}\\owner, version,\\expiry','gold')
w=f.box('watch',4.35,6.65,3.05,1.52,r'\textbf{Monitor reuse}\\benefit, drift, regressions','blue')
r=f.box('revoke',.35,6.65,3.05,1.52,r'\textbf{Revoke / revert}\\if reuse regresses','red')
f.edge('observe',[o.e(),c.wpt()],'gold',src='obs',dst='candidate')
f.edge('propose',[c.e(),t.wpt()],'gold',src='candidate',dst='truth')
f.edge('admissible',[t.e(),e.wpt()],'green',src='truth',dst='effect')
f.edge('inadmissible',[t.s(9.05),q.n(9.05)],'red',src='truth',dst='reject')
f.edge('ineffective',[e.s(12.85),(12.85,3.55),(10.67,3.55),q.n(10.67)],'red',src='effect',dst='reject')
f.edge('effective',[e.s(14.55),p.n(14.55)],'green',src='effect',dst='promote')
f.edge('monitor',[p.s(),(p.cx,w.cy),w.e()],'gold',src='promote',dst='watch')
f.edge('revoke',[w.wpt(),r.e()],'red',src='watch',dst='revoke')
f.edge('new evidence',[w.n(),c.s()],'gold',True,src='watch',dst='candidate')
f.label('admission pass',11.44,1.52,.83,.34,'pass','green')
f.label('admission fail',9.20,3.30,.72,.34,'fail','red')
f.label('effect fail',11.00,3.05,1.25,.34,'fail','red')
f.label('effect pass',14.75,3.35,.65,.34,'pass','green')
f.label('new evidence label',6.00,4.18,1.8,.62,r'new\\evidence','gold',align='left')
f.label('reuse label',9.05,6.98,2.8,.3,'evaluate in use','gold')
f.note(8.49,'The spec and acceptance criteria remain protected. Shared memory may correlate failures across runs.')
f.write()

# 6. Wide input/output bars give each experimental arm its own straight connector.
f=Figure('fig06_experiment','Test the policy, not only the agent')
s=f.box('seed',.35,1.18,15.05,1.28,r'\textbf{Frozen starting states, spec, oracle and action permissions}\\Block by task risk and complexity; assign comparable runs')
q=f.box('faults',.35,3.12,15.05,1.48,r'\textbf{Clean controls and separate fault campaigns}\\Ambiguous feedback, blind oracle, poisoned memory, duplicates,\\revoked permission, absent reviewer','red')
a=f.box('A',.35,5.44,4.35,1.48,r'\textbf{A: Fixed bounded loop}\\fixed retry policy','blue')
b=f.box('B',5.70,5.44,4.35,1.48,r'\textbf{B: Adaptive progress}\\probe, retry, escalate','green')
c=f.box('C',11.05,5.44,4.35,1.48,r'\textbf{C: B + learning}\\governed reuse','gold')
t=f.box('truth',.35,7.78,15.05,1.42,r'\textbf{Independent reference assessment}\\Actual state and effects; false acceptance/rejection; denied actions vs abstention','green')
r=f.box('report',.35,9.96,15.05,1.26,r'\textbf{Report the entire cohort}\\Quality, cost, human delay, risk, containment and uncertainty; retain failures')
f.edge('campaign',[s.s(),q.n()],src='seed',dst='faults')
for k,v in [('A',a),('B',b),('C',c)]:
    f.edge('assign'+k,[q.s(v.cx),v.n()],src='faults',dst=k)
    f.edge('assess'+k,[v.s(),t.n(v.cx)],src=k,dst='truth')
f.edge('report',[t.s(),r.n()],src='truth',dst='report')
f.note(11.48,'A/A repeats calibrate noise. Authority and memory interventions are isolated in separate comparisons.')
f.write()
