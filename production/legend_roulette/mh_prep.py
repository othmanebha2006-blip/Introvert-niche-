# captions, mouth envelope and time map for the MC Hammer episode. usage: mh_prep.py workdir -> mh_data.json
# a caption is "white|coloured#n": n = number of words in the transcript when it differs from the words shown (numbers are written as digits there)
import sys,json,numpy as np,scipy.io.wavfile as w
W=sys.argv[1]+'/';E=json.load(open(W+'mh_edl.json'));q=json.load(open(W+'in.wav.json'))
def at(t):
    for a,b,c,d in E:
        if t<a:return c
        if t<=b:return c+(t-a)/(b-a)*(d-c)
    return E[-1][3]
def snap(t):
    # a phrase that starts right at the end of the piece before really starts with the next piece
    for k in range(len(E)-1):
        if E[k][0]+.5<t and E[k][1]-.38<t<E[k+1][0] and E[k+1][0]-t<.48:return E[k+1][0]
    return t
C="""|MC HAMMER?!;OH;YOUR KNEES ARE|NOT READY;|NINE AM#3;YOU OPEN|YOUR FRONT DOOR;AND THERE’S;TWO HUNDRED PEOPLE|ON YOUR LAWN#5;WAIT;THAT’S JUST|HIS STAFF?;THAT ONE|CARRIES THE COFFEE;THAT ONE CARRIES|THE GUY;WITH|THE COFFEE;AND THAT ONE JUST|BLOWS WIND;AT|THE PANTS;|ELEVEN AM#3;HAMMER TAKES|ONE LOOK;AT YOUR|SKINNY JEANS;AND DRIVES YOU|STRAIGHT;TO|HIS CLOSET;OOH;THE|GOLD ONES;CAN’T|TOUCH THIS;OKAY;THE|BLUE ONES;WHY ARE THERE|SO MANY POCKETS?;IS THAT|A SANDWICH?;HOLD ON;SOMEBODY|LIVES IN HERE?!;|THREE PM#3;YOU’RE ON THE WAY|TO DANCE PRACTICE;WHEN THE LIGHT|TURNS GREEN;|STOP!;OH NO;|NOT HERE;TWO HUNDRED|PEOPLE#2;ARE DANCING|IN TRAFFIC?!;GREAT;NOW THERE’S|A COP;WHY IS THE COP|BETTER THAN YOU?;|FIVE PM#1;ONE|WRONG STEP;AT PRACTICE|IS A FINE;|FIFTY DOLLARS#1;YOU|SNEEZED;A|HUNDRED;YOU SNEEZED ON;|BEAT;OKAY;HE GAVE|IT BACK;|TEN PM#1;|SOLD OUT;AND YOU’RE DANCING|RIGHT BEHIND HIM;SLIDE|LEFT;SLIDE|RIGHT;YOU’RE ACTUALLY|DOING IT;WAIT;WHAT ARE YOU|STANDING ON?;THOSE ARE THE|GOLD ONES;DO NOT|MOVE;YOU|MOVED;TWENTY THOUSAND|PEOPLE#3;JUST|HEARD THAT;AND THE|SANDWICH GUY;|FELL OUT?!;|MIDNIGHT;HAMMER HANDS YOU|THE FINE;THAT’S A LOT OF|ZEROS;TWO HUNDRED PEOPLE#2;ARE|STARING AT YOU;JUST;|PAY THE MAN;CAN’T|TOUCH THIS;OH;YOU DID|NOT;HE’S|SMILING?!;DAY EIGHT;|SUCCESS;HOLD ON;I KNOW|THAT CLOCK;FOLLOW TO FIND OUT|WHO’S NEXT""".split(';')
i=0;o=[]
for c in C:
    c,_,m=c.partition('#');n=int(m) if m else len(c.replace('|',' ').split());a,b=c.split('|') if '|' in c else (c,'');s=snap(q[i][0]);o.append([at(s),at(max(s+.1,q[i+n-1][1])),a,b,' '.join(x[2] for x in q[i:i+n])]);i+=n
assert i==len(q),(i,len(q))
caps=[[a,b,p,r,''] for a,b,p,r in[(0,.72,'YOU JUST','WON'),(.72,1.22,'A','DAY'),(1.22,1.93,'WITH A','RAPPER!'),(1.93,2.64,'AND','IT’S...'),(2.64,3.26,'','IT’S...'),(3.26,4.40,'','IT’S...')]]+o
end=E[-1][3];out=[]
for k,(a,b,p,r,z) in enumerate(caps):
    n=caps[k+1][0] if k+1<len(caps) else end+.2;out.append([round(max(0,a-.02)*24,1),round(min(n-.02,b+.3)*24,1),p,r,285])
sr,x=w.read(W+'voice.wav');x=x/32768.;H=sr//60;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');e=np.clip(e/np.percentile(e,95)*.85,0,1)
json.dump({'caps':out,'env':[round(float(v),2) for v in e],'end':round(end+.25,3)},open('mh_data.json','w'),ensure_ascii=False)
for c,z in zip(out,caps):print(f"{c[0]/24:.2f}-{c[1]/24:.2f} {c[2]}|{c[3]} <{z[4]}>",end='; ')
print(end)
