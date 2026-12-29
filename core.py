
import json, re, os, hashlib
from pathlib import Path
def jsonc(path):
    s=Path(path).read_text(encoding="utf-8-sig")
    # Match strings before comments so URLs and quoted comment markers survive.
    s=re.sub(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/',lambda m:m.group(0) if m.group(0).startswith('"') else ' ',s)
    s=re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])',lambda m:m.group(0) if m.group(0).startswith('"') else '',s)
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("Duplicate JSON key: "+k)
            d[k]=v
        return d
    return json.loads(s,object_pairs_hook=unique)
def write_new(path, data):
    if path:
        p=Path(path)
        # Exclusive creation; no silent overwrites.
        with p.open('x',encoding='utf-8',newline='\n') as f:
            if isinstance(data,str): f.write(data)
            else: json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n')
        return str(p)
    return None
def digest(path,algorithm='sha256'):
    h=hashlib.new(algorithm)
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def replace_prefix(value,old,new):
    if not isinstance(value,str) or not old: return value
    # Compare Windows paths case-insensitively and only at directory boundaries.
    windows=bool(re.match(r'^[A-Za-z]:|^\\\\',old))
    a=value.replace('\\','/') if windows else value
    b=old.replace('\\','/').rstrip('/') if windows else old.rstrip('/')
    if not b: raise ValueError('Old prefix must not be a filesystem root')
    aa,bb=(a.casefold(),b.casefold()) if windows else (a,b)
    if aa==bb or aa.startswith(bb+'/'):
        suffix=a[len(b):].lstrip('/')
        sep='\\' if '\\' in new else '/'
        return new.rstrip('/\\')+(sep+suffix.replace('/',sep) if suffix else '')
    return value

def run(tasks,launch=None):
    t=jsonc(tasks);l=jsonc(launch) if launch else {}
    issues=[]; labels=set(); inputs=set()
    for x in t.get('tasks',[]):
        label=x.get('label')
        if not label:issues.append({'type':'missing_task_label'})
        elif label in labels:issues.append({'type':'duplicate_task','name':label})
        else:labels.add(label)
    def check(data,where):
        known=set()
        for x in data.get('inputs',[]):
            i=x.get('id')
            if not i or i in known:issues.append({'type':'missing_or_duplicate_input','name':i,'file':where})
            if i:known.add(i)
        def walk(v):
            if isinstance(v,str):
                for i in re.findall(r'\$\{input:([^}]+)\}',v):
                    if i not in known:issues.append({'type':'undefined_input','name':i,'file':where})
            elif isinstance(v,dict):
                for y in v.values():walk(y)
            elif isinstance(v,list):
                for y in v:walk(y)
        walk(data)
    check(t,'tasks');check(l,'launch')
    for x in t.get('tasks',[]):
        deps=x.get('dependsOn',[]);deps=[deps] if isinstance(deps,str) else deps
        for y in deps:
            if isinstance(y,str) and '${' not in y and y not in labels:issues.append({'type':'unknown_dependency','name':y})
    for x in l.get('configurations',[]):
        for k in ('preLaunchTask','postDebugTask'):
            v=x.get(k)
            if isinstance(v,str) and v and '${' not in v and v not in labels:issues.append({'type':'unknown_'+k,'name':v})
    return {'ok':not issues,'task_count':len(labels),'findings':issues}
