# captions, mouth envelope and time map for the The Rock episode. usage: rk_prep.py workdir -> rk_data.json
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'rk_edl.json'));ws=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
q=[]
for a,b,s in ws:
    if q and s[0] in '&-.,':q[-1][1]=b;q[-1][2]+=s
    else:q.append([a,b,s])
# "7 a .m." comes as three words
z=[];k=0
while k<len(q):
    if k+1<len(q) and q[k+1][2] in('a.m.','p.m.') or k+2<len(q) and q[k+1][2] in('a','p') and q[k+2][2].strip('.')=='m':
        z.append(q[k]);n=1 if '.m' in q[k+1][2] else 2;z.append([q[k+1][0],q[k+n][1],'am']);k+=n+1
    else:z.append(q[k]);k+=1
q=z
C="""|THE ROCK?!;OH~NO;YOU WERE SHAVING|HIS HEAD;YOU|SNEEZED;HIS EYEBROW IS|GONE;NOT THAT ONE;|THE EYEBROW;HE CAN’T FIND OUT;SO YOU FIND A|CATERPILLAR;AND YOU STICK IT|ON HIS FACE;BRO, THAT IS|NOT;GOING TO WORK;|FIVE AM;THE GYM;HE LOOKS IN|THE MIRROR;THE EYEBROW|WAVES;AT HIM;HE SAYS;I DIDN’T|DO THAT;HE STARTS|SWEATING;AND IT’S|SLIDING DOWN;NOW IT’S A|MUSTACHE;YOU PUSH IT|BACK UP;HE SAYS;|THANKS;|TEN AM;BREAKFAST;HE EATS|FORTY~PANCAKES;AND HIS EYEBROW;EATS|THE SALAD;HE ASKS;WHO ATE|MY SALAD?;WHY ARE YOU LOOKING;AT|HIS FACE?!;|ONE PM;HE’S FILMING|A MOVIE;IN THE|JUNGLE;AGAIN;HE ASKS;IS MY EYEBROW|GETTING BIGGER?;YOU SAY;YOU’VE BEEN|TRAINING IT;HE ASKS;YOU CAN|TRAIN AN EYEBROW?;YOU SAY;|EVERY DAY;HE ASKS;THEN WHY DOES IT|HAVE LEGS?;YOU SAY;|LEG DAY;|LEG DAY?!;WHAT?!;HE NODS;HE SAYS;|RESPECT;|SIX PM;THE EYEBROW|STOPS MOVING;IT’S WRAPPED IN A|TINY BLANKET;HE ASKS;IS IT|OKAY?;YOU SAY;|REST DAY;HE WHISPERS;GOOD NIGHT,|CHAMP;|NINE PM;THE RING;|TWENTY_THOUSAND;PEOPLE;THEY ALL WANT|ONE THING;DO|NOT;ASK FOR|THE EYEBROW;YOU ASKED FOR|THE EYEBROW?!;HE LOOKS AT|THE CAMERA;HE|RAISES IT;IT|OPENS;IT HAS|WINGS;IT|FLIES AWAY;NOBODY|SAYS A WORD;HE TOUCHES|HIS FACE;HE ASKS;WHERE’S|MY EYEBROW?;YOU SAY;|CARDIO;HE|ALMOST;BELIEVES YOU;THEN YOU|SNEEZE;AND THE|REAL ONE;FALLS OUT OF|YOUR POCKET;WHY DID YOU|KEEP IT?!;HE’S NOT ANGRY;HE’S|SMILING;HE’S HOLDING|THE RAZOR;HE SAYS;|MY TURN;DAY ONE;|FAILED;HOLD ON;I KNOW|THOSE BANGS!;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
assert q[0][2]=='The'
i=0;o=[]
for c in C:
    n=len(c.replace('|',' ').replace('~',' ').split());a,b=c.split('|') if '|' in c else (c,'');o.append([at(q[i][0]),at(q[i+n-1][1]),a.replace('~',' '),b.replace('~',' ').replace('_',' '),' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[a,b,p,r,''] for a,b,p,r in[(.02,.66,'YOU JUST','WON'),(.67,.98,'A DAY',''),(1.0,2.0,'WITH A','CELEBRITY!'),(2.03,2.9,'AND IT’S...',''),(2.94,3.6,'IT’S...',''),(3.62,4.4,'IT’S...','')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'edl':[[round(v,3) for v in r] for r in E],'end':round(end,3)},open('rk_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]}  <{z[4]}>",end='; ')
