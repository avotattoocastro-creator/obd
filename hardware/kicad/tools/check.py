import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, find, unq
import design
N=parse(open(sys.argv[1]).read())[0]
nets=find(find(N,'nets')[0],'net')
got={}
for n in nets:
    name=unq(find(n,'name')[0][1]).lstrip('/')
    nodes=[(unq(find(x,'ref')[0][1]),unq(find(x,'pin')[0][1])) for x in find(n,'node')]
    got[name]=set(nodes)
comps=find(find(N,'components')[0],'comp')
print('components in netlist:',len(comps),' design (excl. flags):',len([p for p in design.parts if not p['ref'].startswith('#')]))
exp={}
for p in design.parts:
    if p['ref'].startswith('#'): continue
    for pin,net in p['pins'].items():
        if net=='NC': continue
        exp.setdefault(net,set()).add((p['ref'],pin))
bad=0
for net,nodes in exp.items():
    gn=got.get(net)
    if gn is None:
        # maybe renamed
        cands=[k for k,v in got.items() if nodes & v]
        print('MISSING NET',net,'found in',cands); bad+=1; continue
    # drop power symbols from got
    gn={x for x in gn if not x[0].startswith('#PWR')}
    if gn!=nodes:
        print('DIFF',net,'extra',gn-nodes,'missing',nodes-gn); bad+=1
for net,nodes in exp.items():
    real={x for x in nodes if not x[0].startswith('#')}
    if len(real)<2: print('SINGLE-PIN NET',net,real)
extra=[k for k in got if k not in exp and not k.startswith('unconnected') and not k.startswith('Net-')]
print('extra nets:',extra[:20])
unc=[k for k in got if k.startswith('unconnected') or k.startswith('Net-')]
print('unconnected/auto nets:',len(unc), unc[:10])
print('BAD',bad)
