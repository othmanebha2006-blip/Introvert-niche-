# captions, mouth envelope and time map for the Eminem episode. usage: em_prep.py workdir -> em_data.json
import sys,json,re,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'em_edl.json'));ws=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
q=[]
for a,b,s in ws:
    if q and s[0] in '&-.,':q[-1][1]=b;q[-1][2]+=s
    else:q.append([a,b,s])
i=[k for k,x in enumerate(q) if x[2].startswith('then')][0];q[i][1]=57.95;q[i+1:i+1]=[[58.3,58.62,'He'],[58.62,59.29,'smiled']];q[i+3][0]=59.62
C="""|EMINEM?!;NINE|A.M.;EMINEM PULLS|UP;TO GET|YOU.;HE’S NOT|SMILING.;YOU TELL|HIM;YOUR BEST|JOKE.;|NOTHING.;ARE YOU|OKAY?;I’M HAVING|FUN.;HE IS NOT|HAVING FUN.;ELEVEN|A.M.;YOU STOP FOR|BURGERS.;CAN I TAKE YOUR|ORDER?;HE TAKES A DEEP|BREATH.;OH|NO.;TWO|BURGERS,;NO|CHEESE,;EXTRA|FRIES,;HOLD THE|PEAS,;THREE|SHAKES,;LARGE|PLEASE,;AND SOME|NAPKINS;FOR MY|KNEES!;THE WHOLE STREET|GOES;|QUIET.;DO YOU WANT|KETCHUP;WITH|THAT?;HE TOOK THAT|PERSONALLY.;NOW HE’S|BATTLING;THE|DRIVE~THROUGH!;YOUR BURGER’S|COLD,;YOUR FRIES ARE|OLD,;NOW DRIVE TO THE|WINDOW;LIKE YOU’RE|TOLD.;AND THE|DRIVE~THROUGH;IS|WINNING?!;THREE|P.M.;YOU TAKE HIM ON THE|BIGGEST;ROLLER|COASTER;IN THE|WORLD.;EVERYBODY’S|SCREAMING.;HE’S CHECKING HIS|WATCH.;I’M HAVING|FUN.;TEN|P.M.;HE PULLS YOU ON|STAGE.;50,000|PEOPLE.;HE HANDS YOU THE|MIC.;SAY|SOMETHING.;YOUR MIND GOES|BLANK.;|UH...;DO YOU WANT|KETCHUP;WITH|THAT?;|SILENCE.;AND|THEN...;HE|SMILED?!;SOMEBODY JUST|FAINTED!;|MIDNIGHT.;HE DROPS YOU|HOME.;SO, DID YOU HAVE|FUN;|TODAY?;|NO.;|WAIT.;IS HE|LAUGHING;IN|THERE?;|KETCHUP.""".split(';')
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').split());a,b=c.split('|');
    if c.startswith('NINE') or c.startswith('TEN') or c.startswith('THREE|P') or c.startswith('ELEVEN'):n=2
    if c=='|KETCHUP.':n=2
    o.append([at(q[i][0]),at(q[i+n-1][1]),a,b.replace('~',' ')]);i+=n
assert i==len(q),(i,len(q),q[-3:])
caps=[[-.05+a/24,-.05+b/24,p,r] for a,b,p,r in[(1,19,'YOU JUST','WON'),(19,31,'A','DAY'),(31,48,'WITH A','RAPPER!'),(48,64,'AND','IT’S...'),(65,80,'','IT’S...'),(80,102,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('em_data.json','w'),ensure_ascii=False)
for c in out:print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}",end='; ')
