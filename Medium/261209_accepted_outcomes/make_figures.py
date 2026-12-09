"""Recreate the comparison graphics as publication-quality JPEGs. No external images."""
from pathlib import Path
import csv,json,math,textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
import numpy as np
ROOT=Path(__file__).resolve().parent; FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
TEAL='#137F78';BLUE='#426AA9';PURPLE='#78559E';ORANGE='#CF8650';RED='#B65557';INK='#263847';MUTED='#657481';PALE='#EAF0F3';GRAY='#9AA9B3';GREEN='#2D895E';WHITE='#FFFFFF'
COLS=[GRAY,BLUE,PURPLE,TEAL]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.grid':False,'axes.titleweight':'bold','axes.titlesize':13,'figure.facecolor':'white','savefig.facecolor':'white','figure.dpi':120})
def save(fig,name):
    fig.savefig(FIG/(name+'.jpg'),dpi=250,bbox_inches='tight',pad_inches=.15,pil_kwargs={'quality':96,'subsampling':0});plt.close(fig)
def axoff(ax):ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
def header(fig,title,subtitle=None):
    # Anchor both lines to the top edge in points, so the gap is the same whatever the figure height.
    from matplotlib.transforms import offset_copy
    fig.text(.02,1.0,title,fontsize=17,fontweight='bold',ha='left',va='top',color=INK,transform=offset_copy(fig.transFigure,fig=fig,y=-4,units='points'))
    if subtitle:fig.text(.02,1.0,subtitle,fontsize=10,color=MUTED,ha='left',va='top',transform=offset_copy(fig.transFigure,fig=fig,y=-29,units='points'))
def box(ax,x,y,w,h,t,sub='',color=TEAL,fill=None,fs=12):
    patch=mpatches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.008,rounding_size=0.018',edgecolor=color,facecolor=fill or WHITE,linewidth=1.6)
    ax.add_patch(patch);ax.text(x+w/2,y+h*(.63 if sub else .5),t,ha='center',va='center',fontsize=fs,fontweight='bold',color=INK)
    if sub:ax.text(x+w/2,y+h*.28,sub,ha='center',va='center',fontsize=fs-2,color=MUTED)
def arrow(ax,a,b,color=MUTED,style='-|>',rad=0,lw=1.5):ax.add_patch(mpatches.FancyArrowPatch(a,b,arrowstyle=style,mutation_scale=12,color=color,linewidth=lw,connectionstyle=f'arc3,rad={rad}'))
def grid(ax,axis='y'):
    ax.grid(axis=axis,color=PALE,linewidth=.9);ax.set_axisbelow(True);ax.tick_params(length=0)
def table(name,title,headers,rows,widths=None,fontsize=10.4,rowheight=.59,notes=None):
    widths=widths or [1/len(headers)]*len(headers)
    # Estimate rows' wrapped lines using widths; manually wrap strings for consistent typography.
    maxchars=[max(10,int(w*110)) for w in widths]
    htext=[textwrap.fill(str(t),width=c) for t,c in zip(headers,maxchars)]
    cells=[[textwrap.fill(str(t),width=c,break_long_words=False) for t,c in zip(row,maxchars)] for row in rows]
    heights=[max(x.count('\n')+1 for x in htext)] + [max(x.count('\n')+1 for x in r) for r in cells]
    # Relative row height proportional to wrapped lines.
    units=[.70+.32*(h-1) for h in heights];tot=sum(units)
    fig=plt.figure(figsize=(11.5,max(2.2,tot*rowheight+1.15+(0.4 if notes else 0))))
    ax=fig.add_axes([.02,.08 if notes else .025,.96,.80 if notes else .84]);axoff(ax)
    fig.text(.025,.96,title,fontsize=16,fontweight='bold',va='top',color=INK)
    y=1
    for i,(row,unit) in enumerate(zip([htext]+cells,units)):
        h=unit/tot;y-=h;ax.add_patch(mpatches.Rectangle((0,y),1,h,facecolor=INK if i==0 else ('#F3F7F8' if i%2 else WHITE),edgecolor='none'))
        x=0
        for j,(cell,w) in enumerate(zip(row,widths)):
            ax.text(x+.011,y+h/2,cell,ha='left',va='center',fontsize=fontsize if i else fontsize-.15,color=WHITE if i==0 else INK,fontweight='bold' if i==0 or j==0 else 'normal',linespacing=1.2)
            x+=w
        if i:ax.plot([0,1],[y,y],color='#DDE6E9',lw=.65)
    if notes:fig.text(.025,.018,notes,fontsize=8.5,color=MUTED,va='bottom')
    save(fig,name)

# 1: the stacked spiral and the three nested control loops.
fig,axs=plt.subplots(1,2,figsize=(11.5,5.6));fig.subplots_adjust(left=.025,right=.975,bottom=.07,top=.81,wspace=.10)
header(fig,'A trajectory is not a controller','Two complementary views of stateful agentic systems')
for ax in axs:axoff(ax)
a,b=axs
a.text(.5,.97,'Triundral Loop-Spiral',ha='center',fontsize=14,fontweight='bold');a.text(.5,.905,'Evaluate successive states',ha='center',color=MUTED,fontsize=11)
arrow(a,(.44,.15),(.44,.84),GRAY,lw=1.5);a.text(.40,.81,'z',fontsize=14,fontstyle='italic')
t=np.linspace(0,2*np.pi,300)
for i in range(4):
    y=.19+i*.16
    a.plot(.44+.29*np.sin(t),y+.055*np.sin(2*t),color=TEAL,lw=2.2)
    a.scatter([.44],[y],s=28,c=TEAL,zorder=4);a.text(.81,y,f'$S_{i+1}$',va='center',fontsize=12)
    if i<3:arrow(a,(.51,y+.04),(.51,y+.13),TEAL,lw=1.6)
a.text(.5,.045,'Retention • accumulation • developmental gain',ha='center',fontsize=10,color=MUTED)
b.text(.5,.97,'Three-Loop Engineering',ha='center',fontsize=14,fontweight='bold');b.text(.5,.905,'Control successive state transitions',ha='center',color=MUTED,fontsize=11)
for x,y,w,h,c,fill in [(.07,.10,.86,.75,PURPLE,'#F4EFF8'),(.16,.18,.68,.50,BLUE,'#ECF2F9'),(.26,.26,.48,.25,TEAL,'#E7F5F2')]:
    b.add_patch(mpatches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.012,rounding_size=.025',edgecolor=c,facecolor=fill,linewidth=1.8))
b.text(.5,.795,'L3 · Learning',ha='center',fontweight='bold',fontsize=13,color=PURPLE);b.text(.5,.744,'Change the method',ha='center',fontsize=10,color=MUTED)
b.text(.5,.624,'L2 · Progress',ha='center',fontweight='bold',fontsize=13,color=BLUE);b.text(.5,.572,'Change the strategy',ha='center',fontsize=10,color=MUTED)
b.text(.5,.459,'L1 · Execution',ha='center',fontweight='bold',fontsize=12,color=TEAL);b.text(.5,.41,'Change the artifact',ha='center',fontsize=10,color=MUTED)
arrow(b,(.54,.35),(.46,.35),TEAL,rad=.7);arrow(b,(.46,.35),(.54,.35),TEAL,rad=.7)
b.text(.5,.213,'Independent verification / progress gate',ha='center',fontsize=9.4,color=BLUE);b.text(.5,.133,'Governed memory adoption',ha='center',fontsize=9.4,color=PURPLE)
b.text(.5,.045,'Execute • verify • stop, retry or learn',ha='center',fontsize=10,color=MUTED)
fig.add_artist(mlines.Line2D([.5,.5],[.12,.84],transform=fig.transFigure,color=PALE,linewidth=1.5));save(fig,'01_spiral_vs_loops')

# 2: mapping table.
table('t01_concept_mapping','Mapping the measurement and engineering layers',['GTNEra® construct','Accepted-outcome interpretation','Observable evidence / caveat'],[
['Resonance yield Qres','Candidate generation and semantic alignment','Proposed latent construct; no assumed equivalence with correctness.'],
['Retention Qret','Preserve obligations and evidence','Source IDs, constraint values, version and provenance.'],
['Accumulation Macc','Governed reusable knowledge stock','Validated, deduplicated artifacts; invalidate stale or contradicted items.'],
['Development Δz','Held-out change in capability','Independent tasks, fixed quality standard; not memory size.'],
['Efficiency τ','Reciprocal of cost per outcome','Equivalent only when utility, cost boundary and counting unit match.'],
['Alignment Gateway','Verification and state-transfer control','Gate, revision or escalation; authority remains separate.']],[.23,.31,.46],fontsize=10.5,notes='Conceptual mapping, not a claim that the two frameworks are formally equivalent.')

# 3: candidate → acceptance vs learning; separate oracle and authorization.
fig,ax=plt.subplots(figsize=(11.5,6.1));fig.subplots_adjust(left=.02,right=.98,bottom=.035,top=.86);axoff(ax)
header(fig,'Useful is not the same as accepted','The same failed candidate can yield reusable evidence without becoming a deliverable.')
box(ax,.34,.82,.32,.115,'Generated candidate','nondeterministic proposal',GRAY,'#F5F7F8')
box(ax,.34,.63,.32,.115,'Operational verification','contract + frozen checks',BLUE,'#EDF3FA');arrow(ax,(.5,.82),(.5,.75))
box(ax,.055,.40,.37,.135,'Useful evidence','including negative results',ORANGE,'#FCF2E9');box(ax,.575,.40,.37,.135,'Accepted outcome A = 1','gate pass is not proof of truth',TEAL,'#EAF6F3')
arrow(ax,(.44,.63),(.24,.535));arrow(ax,(.56,.63),(.76,.535))
box(ax,.055,.18,.37,.135,'Governed learning','validate, version, invalidate',PURPLE,'#F3EFF8');arrow(ax,(.24,.40),(.24,.315),PURPLE)
box(ax,.575,.18,.37,.135,'Separate oracle Y','correct / false acceptance',BLUE,'#EDF3FA');arrow(ax,(.76,.40),(.76,.315),BLUE)
box(ax,.575,.015,.37,.095,'Authorized delivery D','separate release decision',TEAL,'#EAF6F3',fs=11);arrow(ax,(.76,.18),(.76,.11),TEAL)
ax.text(.24,.085,'Learning outcome ≠ production unit',ha='center',fontsize=10,color=MUTED)
save(fig,'02_outcome_chain')

# 4: reciprocal and oracle discount.
fig,axs=plt.subplots(1,2,figsize=(11.5,4.4));fig.subplots_adjust(left=.065,right=.985,bottom=.18,top=.77,wspace=.31)
header(fig,'The reciprocal relationship','Matched units and scope are necessary; false acceptance discounts verified efficiency.')
a,b=axs;x=np.linspace(1,20,400);a.plot(x,1/x,color=TEAL,lw=2.7);a.fill_between(x,0,1/x,color=TEAL,alpha=.07);a.set_title('Efficiency = 1 / CPAO',loc='left');a.set_xlabel('Cost per accepted outcome (CU)');a.set_ylabel('Accepted outcomes / CU');a.set_xlim(1,20);a.set_ylim(0,1.05);grid(a)
q=np.linspace(.15,1,300);b.plot(q,1/q,color=PURPLE,lw=2.7);b.axhline(1,color=GRAY,lw=1,ls='--');b.scatter([.5,.8,1],[2,1.25,1],c=PURPLE,s=25);b.annotate('50% correct → 2× cost',(.5,2),(.27,3.8),arrowprops={'arrowstyle':'-','color':MUTED},fontsize=10);b.set_title('CPCO / CPAO = 1 / q',loc='left');b.set_xlabel('Correct share of accepted outcomes (q)');b.set_ylabel('Correct-outcome cost multiplier');b.set_ylim(.8,6.9);b.set_xlim(.15,1.02);grid(b)
save(fig,'03_reciprocal')

# 5: published model results (not empirical).
fig,axs=plt.subplots(1,2,figsize=(11.5,4.5));fig.subplots_adjust(left=.21,right=.98,bottom=.19,top=.77,wspace=.55)
header(fig,'The reported GTNEra® simulations','Model-generated results only; neither independent observations nor a real-agent comparison.')
a,b=axs;y=np.arange(3);h=.30;l=[9,1.8,1.53];r=[9,8.1,6.885];a.barh(y+h/2,l,h,color=GRAY,label='Low retention');a.barh(y-h/2,r,h,color=TEAL,label='High retention');a.set_yticks(y,['Resonance yield','Retained output','Useful output']);a.invert_yaxis();a.set_xlim(0,10.3);a.set_xlabel('Modeled units');a.set_title('Same resource cost: 42.6',loc='left');grid(a,'x')
for i,(v,w) in enumerate(zip(l,r)):a.text(v+.13,i+h/2,f'{v:g}',va='center',fontsize=9);a.text(w+.13,i-h/2,f'{w:g}',va='center',fontsize=9)
a.legend(loc='lower center',bbox_to_anchor=(.50,-.36),ncol=2,frameon=False,fontsize=9)
labels=['Human–AI','Agent–agent','Triundral'];vs=[29.6,32.1,30.3];b.barh(np.arange(3),vs,color=[ORANGE,ORANGE,ORANGE],height=.45);b.set_yticks(range(3),labels);b.invert_yaxis();b.set_xlim(0,39);b.set_xlabel('Efficiency loss (%)');b.set_title('Higher modeled friction',loc='left');grid(b,'x')
for i,v in enumerate(vs):b.text(v+.5,i,f'{v:.1f}%',va='center',fontsize=10)
save(fig,'04_model_results')

# 6 economic reconstruction.
base=1000*12/60*40+1000*.3+1000*.2*10/60*40+200
costs=[base,10500,7966.6666667,9106.6666667];names=['Current','A · Hidden cost','B · Rework reduction','C · Development trade-off'];net=[12*(base-c)-5000 for c in costs[1:]]
fig,axs=plt.subplots(1,2,figsize=(11.5,4.65));fig.subplots_adjust(left=.17,right=.985,bottom=.16,top=.77,wspace=.38)
header(fig,'The economics change when acceptance enters the denominator','Same monthly workload and stated costs; acceptance probabilities below are hypothetical.')
a,b=axs;y=np.arange(3);a.barh(y,net,color=[RED,GREEN,TEAL],height=.50);a.axvline(0,color=GRAY,lw=1.1);a.set_yticks(y,['A · Hidden cost','B · Rework','C · Trade-off']);a.invert_yaxis();a.set_xlim(-16000,20000);a.set_xticks([-15000,0,15000],['−€15k','€0','€15k']);a.set_title('First-year net savings',loc='left');grid(a,'x')
for i,v in enumerate(net):a.text(v/2 if v<0 else v+400,i,f'{v/1000:+.2f}k',ha='center' if v<0 else 'left',va='center',fontsize=9.5,color=WHITE if v<0 else INK,fontweight='bold' if v<0 else 'normal')
p=np.linspace(.50,1,251);b.axhline(base/950,color=INK,ls='--',lw=1.6,label='Current · 95%');
for c,col,label in zip(costs[1:],[RED,GREEN,BLUE],['A','B','C']):b.plot(p*100,c/(1000*p),color=col,lw=2,label=label)
threshold=95*costs[2]/base;b.axvline(threshold,color=GREEN,ls=':',lw=1.5);b.scatter([75],[costs[2]/750],color=GREEN,s=32,zorder=4);b.annotate(f'B breaks even at {threshold:.1f}%',(threshold,base/950),(55,16.9),arrowprops={'arrowstyle':'-','color':GREEN},fontsize=9.5,color=GREEN);b.set_title('Cost per accepted outcome',loc='left');b.set_xlabel('Alternative acceptance rate (%)');b.set_ylabel('EUR / accepted outcome');b.set_ylim(7,22);grid(b);b.legend(frameon=False,fontsize=9,loc='upper right',ncol=2)
save(fig,'05_economic_sensitivity')
rows=[]
for i,(n,c) in enumerate(zip(names,costs)):
    p0=.95 if i!=2 else .75;cost=c/(1000*p0)
    rows.append([n,f'€{c:,.2f}',f'{p0*100:.0f}%',f'€{cost:.2f}',('—' if i==0 else f'{.95*c/base*100:.1f}%')])
table('t02_economics','Accepted-outcome extension of the economic scenarios',['Workflow','Monthly operating cost','Illustrative acceptance','CPAO','Threshold vs current'],rows,[.29,.21,.19,.14,.17],notes='No implementation cost included in CPAO. Acceptance inputs are not measured. Threshold is equality; beating baseline requires a higher rate.')

# 7 historical archived reanalysis.
hist=json.loads((ROOT/'historical/reanalysis.json').read_text());g=hist['m18_geometric_ratios'];fig,axs=plt.subplots(1,2,figsize=(11.5,4.8));fig.subplots_adjust(left=.11,right=.98,bottom=.15,top=.79,wspace=.47);header(fig,'What the previous live-agent evidence actually supports','Historical archive reanalysis — not a fresh execution of Claude Haiku.')
a,b=axs;cs=hist['cohorts'];l=[cs[2],cs[3]];x=np.arange(2);w=.31;v=[100*c['first_rate'] for c in l];f=[100*c['final_rate'] for c in l];a.bar(x-w/2,v,w,color=GRAY,label='First attempt');a.bar(x+w/2,f,w,color=TEAL,label='After L2');a.set_xticks(x,['Pre-v2 Haiku\n174 episodes','Budget-starved\n19 episodes']);a.set_ylim(0,119);a.set_ylabel('Milestone acceptance (%)');a.set_title('Progress controller',loc='left');grid(a)
for i,c in enumerate(l):a.text(i-w/2,v[i]+2,f"{c['first_attempt_pass']}/{c['episodes']}",ha='center',fontsize=10);a.text(i+w/2,f[i]+2,f"{c['accepted']}/{c['episodes']}",ha='center',fontsize=10)
a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,fontsize=9)
ks=['No memory','Placebo','Raw summaries','Dreamed','Map only','Poisoned'];vals=[g[k] for k in ks];b.barh(range(len(ks)),vals,color=[GRAY,GRAY,BLUE,TEAL,TEAL,ORANGE],height=.57);b.set_yticks(range(len(ks)),ks);b.invert_yaxis();b.set_xlim(0,1.22);b.axvline(1,color=GRAY,ls='--',lw=1);b.set_xlabel('Geometric-mean cost ratio');b.set_title('Substantive held-out M18',loc='left');grid(b,'x')
for i,v in enumerate(vals):b.text(v+.025,i,f'{v:.2f}×',va='center',fontsize=9.5)
save(fig,'06_historical')

# 8 design diagram, aligned with earlier art.
fig,ax=plt.subplots(figsize=(11.5,5.5));fig.subplots_adjust(left=.025,right=.975,bottom=.025,top=.86);axoff(ax);header(fig,'A four-arm comparison with a common separate oracle','Fixed synthetic faults and matched tasks: a scripted run, and a live run with Claude Haiku as the agent.')
box(ax,.32,.82,.36,.115,'24 assigned tasks per arm','4 waves × 6 fault profiles',GRAY,'#F4F7F8')
for i,(label,sub,c,fill) in enumerate(zip(['A · One shot','B · Progress','C · Three loops','D · Three loops + gate'],['One attempt + base gate','L2 + base gate','L2 + L3 + base gate','L2 + L3 + evidence gate'],COLS,['#F4F7F8','#EDF3FA','#F4EFF8','#EAF6F3'])):
    x=.015+i*.245;box(ax,x,.52,.225,.165,label,sub,c,fill,fs=11);arrow(ax,(.5,.82),(x+.1125,.685),c,lw=1.3);arrow(ax,(x+.1125,.52),(x+.1125,.43),c,lw=1.3)
ax.add_patch(mpatches.FancyBboxPatch((.025,.30),.95,.13,boxstyle='round,pad=.01,rounding_size=.02',facecolor='#EDF3FA',edgecolor=BLUE,linewidth=1.6));ax.text(.5,.376,'Separate final oracle · 24 truth-table cases + eight evidence fields',ha='center',fontweight='bold',fontsize=12);ax.text(.5,.328,'Same oracle for every arm; no feedback into repair or memory',ha='center',fontsize=10,color=MUTED)
arrow(ax,(.5,.30),(.5,.22),BLUE);box(ax,.16,.045,.68,.17,'Report accepted, correct, retained and costed outcomes','CPAO, CPCO, false acceptance, first-try correctness, escalation',TEAL,'#EAF6F3',fs=12)
save(fig,'07_experiment_design')

table('t03_fault_profiles','The six injected fault classes',['Fault profile','Injected draft','What the operational checks see'],[
['Clean','Complete evidence and correct decision','All base and added checks pass.'],['Boundary','Strict < instead of inclusive ≤','Base gate tests equality.'],['Missing evidence','Handoff drops reviewed; decide() ignores reviewed','D gate sees the handoff. No check calls decide() with reviewed false.'],['Stale evidence','Handoff carries the previous version; decide() ignores fresh','D gate sees the handoff. No check calls decide() with fresh false.'],['Silent authorization','decide() ignores authorized; evidence intact','No check calls decide() with authorized false. Only the oracle sees it.'],['Persistent boundary','Strict <; the scripted worker never repairs it','Base gate fails until the controller escalates. A live agent can repair it.']],[.22,.37,.41],notes='Deliberately engineered fault classes. No claim about real-world frequency.')

# Result figures generated only from actual executed data.
result_path=ROOT/'experiments/results/summary.json'
if not result_path.exists():print('No result JSON yet; static graphics complete.');raise SystemExit(0)
res=json.loads(result_path.read_text());R=res['results'];episodes=list(csv.DictReader((ROOT/'experiments/results/episodes.csv').open()));
if len(episodes)!=96:raise RuntimeError('Expected 96 completed episodes')
for row in episodes:
    for k in ('wave','accepted','correct','accepted_correct','false_accept','first_try','first_try_correct','retained','applicable','attempts','escalated'):row[k]=int(row[k])
    row['cost_cu']=float(row['cost_cu'])
fig,axs=plt.subplots(1,2,figsize=(11.5,4.9));fig.subplots_adjust(left=.065,right=.985,bottom=.20,top=.79,wspace=.25);header(fig,'Acceptance alone conceals the engineering outcome','Scripted benchmark, named repair. Costs are hypothetical CU, not model expenditure.')
a,b=axs;x=np.arange(4);correct=[v['correct'] for v in R];false=[v['false_accept'] for v in R];reject=[v['assigned']-v['accepted'] for v in R];a.bar(x,correct,color=TEAL,label='Accepted + oracle-correct',width=.62);a.bar(x,false,bottom=correct,color=ORANGE,label='Accepted but incorrect',width=.62);a.bar(x,reject,bottom=np.array(correct)+false,color='#DFE6EA',label='Not accepted',width=.62);a.set_ylim(0,26);a.set_xticks(x,list('ABCD'));a.set_ylabel('Assigned episodes (24 per arm)');a.set_title('Outcome composition',loc='left');grid(a)
for i,(c,f,r) in enumerate(zip(correct,false,reject)):
    for value,mid,clr in [(c,c/2,WHITE),(f,c+f/2,INK),(r,c+f+r/2,INK)]:
        if value:a.text(i,mid,str(value),ha='center',va='center',fontweight='bold',color=clr,fontsize=12)
a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.50,-.16),fontsize=8.7,ncol=1)
w=.30;cpao=[v['cpao'] for v in R];cpco=[v['cpco'] for v in R];b.bar(x-w/2,cpao,w,color=GRAY,label='CPAO');b.bar(x+w/2,cpco,w,color=TEAL,label='CPCO');b.set_xticks(x,list('ABCD'));b.set_ylabel('Hypothetical CU / outcome');b.set_title('Cost per accepted vs correct',loc='left');b.set_ylim(0,max(cpco)*1.21);grid(b)
for i,(v,wv) in enumerate(zip(cpao,cpco)):b.text(i-w/2,v+.10,f'{v:.2f}',ha='center',fontsize=9);b.text(i+w/2,wv+.10,f'{wv:.2f}',ha='center',fontsize=9)
b.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.16),ncol=2,fontsize=9);save(fig,'08_experiment_results')
shared=json.loads((ROOT/'experiments/results_shared/summary.json').read_text())['results'];shared_d=dict(shared[3],arm='D · shared repair');shared_eps=list(csv.DictReader((ROOT/'experiments/results_shared/episodes.csv').open()))
rows=[[v['arm'],f"{v['accepted']}/24",f"{v['correct']}/24",str(v['false_accept']),f"{v['retained']}/{v['applicable']} ({100*v['retained']/v['applicable']:.1f}%)",str(v['attempts']),f"{v['cost_cu']:.2f}",f"{v['cpao']:.2f}",f"{v['cpco']:.2f}"] for v in R+[shared_d]]
table('t04_benchmark_results','Scripted benchmark: primary and secondary outcomes',['Arm','Accepted','Accepted + correct','False accept','Retention among accepted','Attempts','Cost (CU)','CPAO','CPCO'],rows,[.13,.09,.12,.09,.17,.09,.10,.09,.11],fontsize=9.7,rowheight=.62,notes='Rows A–D: named repair. Correct = accepted AND passed the separate oracle. Escalations remain in cost and assigned denominator.')
# Per fault profiles: cells show correct/accepted; each 4 tasks.
profiles=['clean','boundary','missing','stale','silent_auth','persistent'];display=['Clean','Boundary','Missing evidence','Stale evidence','Silent authorization','Persistent boundary'];by=[]
for p,n in zip(profiles,display):
    row=[n]
    for a in 'ABCD':
        v=[x for x in episodes if x['arm']==a and x['profile']==p];row.append(f"{sum(x['accepted_correct'] for x in v)} / {sum(x['accepted'] for x in v)}")
    v=[x for x in shared_eps if x['arm']=='D' and x['profile']==p];row.append(f"{sum(int(x['accepted_correct']) for x in v)} / {sum(int(x['accepted']) for x in v)}")
    by.append(row)
table('t05_by_fault','Scripted outcomes by fault',['Four tasks per profile','A','B','C','D','D · shared repair'],by,[.32,.12,.12,.12,.12,.20],notes='Cell = accepted-and-correct / accepted. A–D: named repair. 0 / 0 means no accepted deliverable; all 4 tasks remain in the cohort.')
# Wave plot.
fig,axs=plt.subplots(1,2,figsize=(11.5,4.2));fig.subplots_adjust(left=.075,right=.98,bottom=.19,top=.76,wspace=.29);header(fig,'Learned hints cut attempts, not false acceptances','Same fault families in every wave, new records. Scripted worker, named repair.')
a,b=axs;waves=[1,2,3,4]
for arm,col in zip('ABCD',COLS):
    attempt=[sum(x['attempts'] for x in episodes if x['arm']==arm and x['wave']==w) for w in waves];a.plot(waves,attempt,marker='o',ms=6,lw=2.3,color=col,label=arm)
a.set_title('Attempts per wave',loc='left');a.set_ylabel('Scripted attempts');a.set_ylim(0,13);a.legend(loc='lower right',ncol=4,frameon=False,fontsize=10)
acc=[sum(x['first_try'] for x in episodes if x['arm']=='D' and x['wave']==w) for w in waves];cor=[sum(x['first_try_correct'] for x in episodes if x['arm']=='D' and x['wave']==w) for w in waves]
b.plot(waves,acc,marker='o',ms=6,lw=2.3,color=ORANGE,label='Accepted at first try');b.plot(waves,cor,marker='o',ms=6,lw=2.3,color=TEAL,label='Accepted and correct at first try')
for w,v1,v2 in zip(waves,acc,cor):b.text(w,v1+.25,str(v1),ha='center',fontsize=9.5,color=ORANGE);b.text(w,v2-.55,str(v2),ha='center',fontsize=9.5,color=TEAL)
b.set_title('D arm: first-try outcomes',loc='left');b.set_ylabel('Tasks / 6');b.set_ylim(-.3,7.6);b.set_yticks(range(0,7));b.legend(loc='upper left',frameon=False,fontsize=9)
for ax in axs:ax.set_xticks(waves);ax.set_xlabel('Wave');grid(ax)
save(fig,'09_wave_transfer')
# Memory gate probes, results read directly.
pr=[]
for p in ['valid_poison','invalid_json','unmatched_quote']:
    items={x['arm']:x for x in res['probes'] if x['probe']==p};pr.append([p.replace('_',' ').capitalize(), 'Poison selected' if items['C']['poison_used'] else ('Filtered' if items['C']['selected'] else 'Quarantined'), 'Poison selected' if items['D']['poison_used'] else ('Filtered' if items['D']['selected'] else 'Quarantined')])
table('t06_memory_probes','Adversarial memory adoption probes',['Scripted checker output','C · Upstream adoption','D · Fail-closed wrapper'],pr,[.35,.325,.325],notes='Isolated probes, not counted in the 96-task cohort. Upstream adoption code unmodified.')

# 10 + table 7: live replication with Claude Haiku (results_live/summary_live.json from experiments/analyze_live.py).
LV=json.loads((ROOT/'experiments/results_live/summary_live.json').read_text())
live_rows=[(a,LV['main'][a]['pooled']) for a in 'ABCD']+[('U',LV['unprompted']['summary']['pooled'])]
names={'A':'A · One shot','B':'B · Progress','C':'C · Three loops','D':'D · Three loops + gate','U':'One look (probe)'}
def m(p,k):return p[k]['mean']
def rng(p,k):return f"{p[k]['min']:g}–{p[k]['max']:g}"
def num(v):return f'{v:g}' if float(v).is_integer() else f'{v:.1f}'
fig,axs=plt.subplots(1,2,figsize=(11.5,5.0),gridspec_kw={'width_ratios':[1.25,1]});fig.subplots_adjust(left=.065,right=.985,bottom=.25,top=.77,wspace=.28)
header(fig,'What a real agent gets right, and at what price','Claude Haiku 5.5. Mean per 24 tasks over five replicates; A is deterministic; the probe is one look with no gate feedback.')
a,b=axs;x=np.arange(len(live_rows));cor=[m(p,'correct') for _,p in live_rows];fa=[m(p,'false_accept') for _,p in live_rows];rej=[m(p,'assigned')-m(p,'accepted') for _,p in live_rows]
cols5=[GRAY,BLUE,PURPLE,TEAL,ORANGE]
a.bar(x,cor,color=TEAL,width=.62,label='Accepted + oracle-correct');a.bar(x,fa,bottom=cor,color=ORANGE,width=.62,label='Accepted but incorrect');a.bar(x,rej,bottom=np.array(cor)+np.array(fa),color='#DFE6EA',width=.62,label='Not accepted')
for i,(c,f_,r) in enumerate(zip(cor,fa,rej)):
    for value,mid,clr in [(c,c/2,WHITE),(f_,c+f_/2,INK),(r,c+f_+r/2,INK)]:
        if value>=.6:a.text(i,mid,f'{value:.1f}'.rstrip('0').rstrip('.'),ha='center',va='center',fontweight='bold',color=clr,fontsize=11.5)
a.set_xticks(x,['A','B','C','D','One look\n(probe)']);a.set_ylim(0,26);a.set_ylabel('Tasks (24 per replicate)');a.set_title('Outcome composition',loc='left');grid(a)
a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.17),fontsize=8.7,ncol=3)
usd=[(k,p['usd_per_correct']) for k,p in live_rows if p.get('usd_per_correct') and k!='A']
xs=np.arange(len(usd));vals=[1000*v['mean'] for _,v in usd];lo=[1000*(v['mean']-v['min']) for _,v in usd];hi=[1000*(v['max']-v['mean']) for _,v in usd]
b.bar(xs,vals,color=[{'B':BLUE,'C':PURPLE,'D':TEAL,'U':ORANGE}[k] for k,_ in usd],width=.58,yerr=[lo,hi],capsize=4,error_kw={'ecolor':MUTED,'lw':1.2})
for i,v in enumerate(vals):b.text(i+.08,v+hi[i]+.15,f'{v:.1f}',ha='left',fontsize=9.5)
b.set_xticks(xs,[{'B':'B','C':'C','D':'D','U':'One look\n(probe)'}[k] for k,_ in usd]);b.set_ylabel('Milli-USD per correct outcome');b.set_title('Spend per accepted + correct',loc='left');b.set_ylim(0,max(v+h for v,h in zip(vals,hi))*1.25);grid(b)
fig.text(.535,.035,'Bars: mean of five replicates; whiskers: min–max. A has no model invocations (draft only).',fontsize=8.5,color=MUTED)
save(fig,'10_live_results')
rows=[]
for k,p in live_rows:
    upc=p.get('usd_per_correct');rows.append([names[k],num(m(p,'accepted')),f"{num(m(p,'correct'))} ({rng(p,'correct')})",num(m(p,'false_accept')),f"{p['haiku_attempts']['total']:g}",f"{m(p,'usd'):.3f}",(f"{upc['mean']:.4f}" if upc and p['usd']['total'] else '—')])
table('t07_live_results','Live replication with Claude Haiku 5.5',['Arm','Accepted','Accepted + correct (min–max)','False accept','Worker CLI invocations (all reps)','USD per replicate','USD per correct acceptance'],rows,[.22,.10,.19,.10,.15,.12,.12],fontsize=9.6,rowheight=.62,notes='Means per 24 tasks over five replicates (A: one deterministic run, no model calls). USD = CLI-reported inference spend including dreams and checks; local and human costs excluded.')
lf=LV['by_fault'];uf=LV['unprompted']['by_fault'];byl=[]
for p,n in zip(profiles,display):
    row=[n]
    for a_ in 'ABCD':row.append(f"{lf[a_][p]['correct']} / {lf[a_][p]['accepted']}")
    row.append(f"{uf[p]['correct']} / {uf[p]['n']}");byl.append(row)
table('t08_live_by_fault','Live outcomes by fault, five replicates pooled',['Fault profile','A (4 tasks)','B (20)','C (20)','D (20)','One look (20)'],byl,[.30,.13,.13,.13,.13,.18],notes='A–D: accepted-and-correct / accepted. One look: correct / assigned after a single Haiku attempt on the inherited draft with no gate feedback.')

# 10 unified metric panel.
fig,ax=plt.subplots(figsize=(11.5,4.3));fig.subplots_adjust(left=.02,right=.98,bottom=.04,top=.84);axoff(ax);header(fig,'Four measurements, one governed decision boundary','A practical synthesis of accepted-outcome economics and developmental evaluation.')
items=[('01','Production','CPAO / CPCO','Full cost per accepted or\naccepted-and-correct outcome',TEAL,'#EAF6F3'),('02','Retention','R','Preserved, current and\ntraceable obligations',BLUE,'#EDF3FA'),('03','Development','Δz','Held-out capability change;\nnot accumulated volume',PURPLE,'#F4EFF8'),('04','Net value','Vnet','Delivery benefit minus\ncost and residual exposure',ORANGE,'#FCF2E9')]
for i,(num,t,m,s,c,fill) in enumerate(items):
    x=.012+i*.245;ax.add_patch(mpatches.FancyBboxPatch((x,.26),.226,.62,boxstyle='round,pad=.008,rounding_size=.025',edgecolor=c,facecolor=fill,lw=1.5));ax.text(x+.024,.82,num,color=c,fontsize=11,fontweight='bold');ax.text(x+.113,.715,t,fontsize=13,fontweight='bold',ha='center');ax.text(x+.113,.55,m,fontsize=17,fontweight='bold',ha='center',color=c);ax.text(x+.113,.36,s,fontsize=9.5,ha='center',va='center',color=MUTED)
ax.add_patch(mpatches.FancyBboxPatch((.018,.055),.958,.125,boxstyle='round,pad=.008,rounding_size=.025',edgecolor=INK,facecolor='#F5F7F8',linewidth=1.5));ax.text(.5,.118,'Hard constraints first: safety, authorization, evidence integrity and accountable escalation',ha='center',va='center',fontweight='bold',fontsize=11.5)
save(fig,'11_unified_panel')
print('Rendered',len(list(FIG.glob('*.jpg'))),'JPEG assets.')
