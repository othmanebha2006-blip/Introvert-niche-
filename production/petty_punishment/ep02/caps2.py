import json,soundfile as sf
W=json.load(open('ep2/words.json'));n=sf.info('ep2/voice.wav').duration
# (tokens, caption, shot that starts here)
P=[(1,'Your','dog'),(1,'*DOG'),(2,'just got'),(1,'*DELETED'),(1,'by','guy'),(2,'*THIS guy'),(3,'So he gets','rack'),(2,'the *RACK'),
(2,'Ropes on','hands'),(2,'his *HANDS'),(2,'ropes on','feet'),(2,'his *FEET'),(2,'and every','turn'),(1,'*HOUR'),(2,'the wheel'),(1,'*TURNS'),
(2,'Minute one','m1'),(2,'"A free'),(1,'*STRETCH?'),(2,'My back'),(2,'*NEEDED this."'),(1,'*CRACK','crack'),(1,'"Ooh,'),(2,'*THANK you."'),
(2,'Minute ten','m10'),(3,'One more *TURN'),(2,'The smile'),(2,'is *GONE'),
(2,'His muscles','muscle'),(3,'feel the *PULL'),(2,'so they'),(2,'pull *BACK'),(3,"It's a *REFLEX",'switch'),(2,"He can't"),(3,'turn it *OFF'),
(3,'His own body','fight'),(2,'is *FIGHTING'),(2,'the rope'),(3,'and the rope','rope'),(2,"doesn't get"),(1,'*TIRED'),
(2,'Hour two','h2'),(2,'His shoulders'),(1,'*BURN'),(2,'His fingers','numb'),(2,'go *NUMB'),(2,'The goat','goat'),(2,'is turning'),(2,'the *WHEEL'),
(2,'Hour four','h4'),(2,'He is'),(2,'two inches'),(1,'*TALLER'),(2,'The smirk','six'),(2,'is *BACK'),(1,'"Finally,'),(2,'*SIX_FEET."'),
(1,'Astronauts','astro'),(3,'grow two inches'),(1,'too'),(2,'but in'),(1,'*SPACE'),(2,'and even','ache'),(2,'their backs'),(1,'*HURT'),
(3,'But the pulling','worst'),(2,"isn't the"),(2,'*WORST part'),(2,"It's the",'click'),(1,'*CLICK'),(2,'Every click','locked'),(2,'means the'),(2,'wheel is'),(1,'*LOCKED'),(2,'It never'),(2,'goes *BACK'),
(2,'In 1605,','king'),(2,'Guy Fawkes'),(2,'tried to'),(2,'blow up'),(2,'the *KING'),(2,'The king','allow'),(2,'allowed *TORTURE'),(3,'and it was','mach'),(1,'*PROBABLY'),(2,'this machine'),
(2,'Look at','sign'),(2,'his signature'),(1,'*AFTER'),(2,'He could'),(2,'barely write'),(2,'his *NAME'),
(2,'Hour nine','h9'),(3,'The goat *STOPS'),(2,"It's *OVER",'over'),(1,'No','change'),(3,'the goat is'),(2,'just changing'),(1,'*HANDS'),
(1,'*CLICK','tell'),(3,'"I\'ll tell you'),(1,'*EVERYTHING!"'),(2,'To make','one'),(2,'it *STOP'),(2,'he gives'),(2,'one word'),(1,'"*THE."'),
(2,'Wait, the','what'),(2,'the *WHAT?'),(2,'Next, *YOU'),(1,'pick'),(1,'*A','A'),(2,'the bronze'),(1,'*BULL'),(2,'or *B','B'),(2,'the iron'),(1,'*MAIDEN?')]
i=0;C=[];S={}
for p in P:
    if len(p)>2:S[p[2]]=len(C)
    C.append([W[i][0],p[1],' '.join(x[1] for x in W[i:i+p[0]])]);i+=p[0]
assert i==len(W),(i,len(W),C[-8:])
C[0][0]=0.0;json.dump({'len':round(n,3),'cap':[c[:2] for c in C],'shot':S},open('app/ep02.json','w'))
print(n);print(' | '.join(f'{c[0]} {c[1]}={c[2]}' for c in C))
