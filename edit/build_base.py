# Builds jump-cut base video (zoom per caption) + audio, then overlays B-roll.
import json,sys,subprocess,os
S=sys.argv[1]; W=f'{S}/work'
sys.path.insert(0,f'{S}/scripts'); from spec import CAPS,CARDS,BROLL
FPS=30
segs=json.load(open(f'{W}/segs.json'))
bounds=sorted(set([c[0] for c in CAPS]+[c[0] for c in CARDS]))
# pieces
pieces=[]
for a,b in segs:
    cuts=[a]+[t for t in bounds if a+0.25<t<b-0.25]+[b]
    for x,y in zip(cuts,cuts[1:]): pieces.append((x,y))
ZOOMS=[1.0,1.22,1.08,1.32]
def o2n(t):
    n=0
    for a,b in segs:
        if t>=b: n+=b-a
        elif t>=a: return n+t-a
        else: return n
    return n
json.dump({'segs':segs},open(f'{W}/map.json','w'))
os.makedirs(f'{W}/pc',exist_ok=True)
lst=open(f'{W}/pc/list.txt','w'); fstart=0; procs=[]
for i,(a,b) in enumerate(pieces):
    n0=round(o2n(a)*FPS); n1=round(o2n(b-1e-6)*FPS) if False else round((o2n(a)+(b-a))*FPS)
    nf=max(1,n1-n0)
    z=ZOOMS[i%len(ZOOMS)]
    cw=int(1440/z)//2*2; ch=int(2560/z)//2*2
    cx=720; cy=int(2560*0.40)
    x=min(max(cx-cw//2,0),1440-cw); y=min(max(cy-ch//2,0),2560-ch)
    out=f'{W}/pc/p{i:03d}.mp4'
    cmd=['ffmpeg','-loglevel','error','-y','-ss',f'{a:.4f}','-i',f'{W}/main.mp4','-an','-frames:v',str(nf),
         '-vf',f'crop={cw}:{ch}:{x}:{y},scale=1080:1920:flags=lanczos,vignette=PI/5,setsar=1',
         '-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-r','30',out]
    procs.append(cmd); lst.write(f"file '{out}'\n")
lst.close()
# run 4 at a time
import concurrent.futures as cf
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda c: subprocess.run(c,check=True),procs))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',f'{W}/pc/list.txt','-c','copy',f'{W}/jc_v.mp4'],check=True)
# audio
fc=''.join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02:.4f}:d=0.02[a{i}];" for i,(a,b) in enumerate(segs))
fc+=''.join(f'[a{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=0:a=1,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=9[aout]'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{W}/main.mp4','-filter_complex',fc,'-map','[aout]','-ar','48000',f'{W}/jc_a.wav'],check=True)
# b-roll overlay (new timeline)
inputs=['-i',f'{W}/jc_v.mp4']; fc=''; last='0:v'
for k,(t,clip,sp) in enumerate(BROLL):
    st=o2n(t); inputs+=['-i',f'{W}/{clip}.mp4']
    fc+=f"[{k+1}:v]setpts=PTS/{sp}+{st:.4f}/TB[b{k}];[{last}][b{k}]overlay=eof_action=pass:enable='gte(t,{st:.4f})'[o{k}];"
    last=f'o{k}'
fc=fc.rstrip(';')
subprocess.run(['ffmpeg','-loglevel','error','-y',*inputs,'-filter_complex',fc,'-map',f'[{last}]','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-r','30',f'{W}/base.mp4'],check=True)
print('pieces',len(pieces),'dur',o2n(1000))
