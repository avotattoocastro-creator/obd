import re
def parse(s):
    tok = re.compile(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()"]+')
    stack=[[]]
    for m in tok.finditer(s):
        t=m.group(0)
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0]
def dump(x, ind=0):
    if isinstance(x,list):
        if all(not isinstance(e,list) for e in x):
            return '('+' '.join(x)+')'
        out='('+' '.join(e for e in x if not isinstance(e,list) and x.index(e)==0) 
        parts=[]
        head=[]
        for e in x:
            parts.append(dump(e,ind+1) if isinstance(e,list) else e)
        return '('+' '.join(parts)+')'
    return x
def find(x,name):
    return [e for e in x if isinstance(e,list) and e and e[0]==name]
def unq(s): return s[1:-1] if s.startswith('"') else s
