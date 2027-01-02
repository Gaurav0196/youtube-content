# Hindi SRT + YouTube chapters from plan.json, Whisper word times and the script.  Run from the episode v2 dir.
import json,re,os
plan=json.load(open('voice_el/plan.json')); tr=json.load(open('voice_el/transcripts.json'))
SC=json.load(open('audio/voice/scenes.json',encoding='utf8'))
sc={s['id']:s['text'] for s in SC}
chap={s['id']:s['chapter'] for s in SC if s.get('chapter')}   # new episodes: "chapter" field in scenes.json
if not chap and os.path.exists('../scenes.js'):                # Ep01: chapters live in the old scenes.js
    js=open('../scenes.js',encoding='utf8').read()
    chap=dict(re.findall(r"id: '(\w+)',(?: dur: [\d.]+,)? chapter: '([^']+)'",js))
def fmt(t):
    ms=int(round(t*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def chunks(text):
    text=text.replace('द Inked Archive','The Inked Archive')
    parts=re.findall(r'[^।?!,]+[।?!,]?',text); out=[]
    for p in parts:
        p=p.strip()
        if not p: continue
        if out and len(out[-1])+len(p)<34 and not out[-1].endswith(('।','?','!')): out[-1]+=' '+p
        else: out.append(p)
    # split long
    res=[]
    for c in out:
        while len(c)>60:
            ws=c.split(); half=len(ws)//2; res.append(' '.join(ws[:half])); c=' '.join(ws[half:])
        res.append(c)
    return res
srt=[];n=1;items=[]
for s in plan:
    if s['id'] not in sc: continue
    words=tr[s['id']]['words']; base=s['voiceAt']
    # whisper char timeline
    tot=sum(len(w['w']) for w in words); cum=[];c=0
    for w in words: c+=len(w['w']); cum.append(c/tot)
    cs=chunks(sc[s['id']]); L=sum(len(x) for x in cs); acc=0
    for x in cs:
        a=acc/L; acc+=len(x); b=acc/L
        i=next(k for k,v in enumerate(cum) if v>a+1e-6); j=next(k for k,v in enumerate(cum) if v>=b-1e-6)
        t0=base+words[i]['s']; t1=base+words[j]['e']+0.15
        items.append([t0,t1,x.rstrip(',')])
for k in range(len(items)-1):
    if items[k][1]>items[k+1][0]-0.04:
        m=max(items[k][0]+0.6,items[k+1][0]-0.04); items[k][1]=m; items[k+1][0]=max(items[k+1][0],m+0.04)
for t0,t1,x in items: srt.append(f"{n}\n{fmt(t0)} --> {fmt(t1)}\n{x}\n"); n+=1
open('final/subtitles_hi.srt','w',encoding='utf8').write('\n'.join(srt))
lines=[]
for s in plan:
    if s['id'] in chap:
        t=int(s['start']); lines.append(f"{t//60}:{t%60:02} {chap[s['id']]}")
if not lines[0].startswith('0:00'): lines.insert(0,'0:00 शुरुआत')
open('final/chapters.txt','w',encoding='utf8').write('\n'.join(lines)+'\n')
print('\n'.join(lines)); print(n-1,'subs')
