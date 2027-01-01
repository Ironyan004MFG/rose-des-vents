import sys,json,os,time
sys.path.insert(0,'/home/claude/rose-des-vents/tools')
import rdv_admin as R
M=0xffffffff
def imul(a,b): return (a*b)&M
def cyrb128(s):
    h1,h2,h3,h4=1779033703,3144134277,1013904242,2773480762
    for ch in s:
        k=ord(ch)
        h1=h2^imul(h1^k,597399067);h2=h3^imul(h2^k,2869860233);h3=h4^imul(h3^k,951274213);h4=h1^imul(h4^k,2716044179)
    h1=imul(h3^(h1>>18),597399067);h2=imul(h4^(h2>>22),2869860233);h3=imul(h1^(h3>>17),951274213);h4=imul(h2^(h4>>19),2716044179)
    h1^=(h2^h3^h4);h2^=h1;h3^=h1;h4^=h1
    return ''.join('%08x'%(v&M) for v in (h1,h2,h3,h4))
MIN=1500
def out(v,found):
    if isinstance(v,str):
        if len(v)>=MIN and v.startswith('data:image'):
            h=cyrb128(v);found[h]=v;return 'rdvimg:'+h
        return v
    if isinstance(v,list): return [out(x,found) for x in v]
    if isinstance(v,dict): return {k:out(x,found) for k,x in v.items()}
    return v
if __name__=='__main__' and sys.argv[1]=='selftest':
    print(cyrb128(sys.argv[2]))

COLLS=['pnj','aventuriers','compendium','monstres','formesImg','vitrine','nouvelles','mini','atelier','jetons','feuilles']
def list_raw(t,c):
    out=[];tokp=''
    while True:
        r=R.http('GET',R.BASE+'/'+c+'?pageSize=300'+('&pageToken='+tokp if tokp else ''),None,t)
        out+=r.get('documents',[]);tokp=r.get('nextPageToken')
        if not tokp: return out
def walk(v,found):
    """v = valeur typée Firestore ; renvoie (nouvelle valeur, changé?)"""
    if 'stringValue' in v:
        s=v['stringValue']
        if len(s)>=MIN and s.startswith('data:image'):
            h=cyrb128(s);found[h]=s;return {'stringValue':'rdvimg:'+h},True
        return v,False
    if 'mapValue' in v:
        F=v['mapValue'].get('fields',{});ch=False;G={}
        for k,x in F.items():
            y,c=walk(x,found);G[k]=y;ch=ch or c
        return ({'mapValue':{'fields':G}} if ch else v),ch
    if 'arrayValue' in v:
        A=v['arrayValue'].get('values',[]);ch=False;B=[]
        for x in A:
            y,c=walk(x,found);B.append(y);ch=ch or c
        return ({'arrayValue':{'values':B}} if ch else v),ch
    return v,False
import re
def fp(k): return k if re.match(r'^[A-Za-z_][A-Za-z0-9_]*$',k) else '`'+k.replace('`','\\`')+'`'
def run(mode,only=None):
    t=R.login();stamp=time.strftime('%m%d_%H%M')
    colls=[only] if only and '/' not in only else COLLS
    allfound={};plans=[]
    for c in colls:
        docs=list_raw(t,c)
        if only and '/' in only: docs=[d for d in docs if d['name'].endswith('/'+only)]
        if mode=='run': json.dump(docs,open(f'/home/claude/prof/bak_imgmig_{c}_{stamp}.json','w'))
        for d in docs:
            found={};newf={};ch=[]
            for k,v in d.get('fields',{}).items():
                y,c2=walk(v,found)
                if c2: newf[k]=y;ch.append(k)
            if ch: plans.append((d['name'],newf,ch,found));allfound.update(found)
    print('fiches à alléger',len(plans),'images distinctes',len(allfound),'poids %.1f Mo'%(sum(len(v) for v in allfound.values())/1e6))
    if mode!='run': return
    # 1) images d'abord (jamais une fiche ne pointe vers une image absente)
    up=0
    for h,s in allfound.items():
        ex=R.http('GET',R.BASE+'/imgs/'+h,None,t) if False else None
        try:
            R.http('PATCH',R.BASE+'/imgs/'+h+'?currentDocument.exists=false',{'fields':{'d':{'stringValue':s},'t':{'integerValue':str(int(time.time()*1000))}}},t);up+=1
        except SystemExit as e:
            if 'ALREADY_EXISTS' in str(e) or '409' in str(e): pass
            else: raise
    print('images envoyées',up)
    # 2) vérification : chaque image relue
    for h in allfound:
        r=R.http('GET',R.BASE+'/imgs/'+h,None,t)
        assert r['fields']['d']['stringValue']==allfound[h],h
    print('images vérifiées')
    # 3) fiches
    for name,newf,ch,found in plans:
        path=name.split('/documents/')[1]
        q='&'.join('updateMask.fieldPaths='+fp(k) for k in ch)
        R.http('PATCH',R.BASE+'/'+path+'?'+q+'&currentDocument.exists=true',{'fields':newf},t)
    print('fiches allégées',len(plans))
if __name__=='__main__' and sys.argv[1] in ('plan','run'):
    run(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
