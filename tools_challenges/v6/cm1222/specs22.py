ST='/home/claude/st/'; R='/home/claude/htr-videos/fetch/'; C='/home/claude/cm22/'
SHOW='/home/claude/htr-videos/audio/ref_htr_word.mp3'   # whole approved showroom line, 3.58 s, never cut
S={}
b=ST+'cm1222b.mp4'
S['complaint']=dict(src=b,audio=C+'complaint.wav',dur=30.0,end=26.3,hit=16.0,
 stamps=[8.62+i*0.667 for i in range(8)],
 clips=[[0.0,b,0.35,5.95,1,.03],[5.6,b,5.9,8.65,1,.03],[16.85,b,153.85,157.8,1.1,.04],[21.2,R+'sw1719_fric2.mp3',0,1.5,1.1,.02],[23.7,R+'sw1719_thufo.mp3',0,2.56,1.1,.02],[26.35,SHOW,0,3.58,1.1,.01]],
 cuts=[3.1,5.6,8.3,11.0,13.6,15.0,19.0,21.0,23.6,26.3,29.4],
 segs=[dict(t0=0,t1=3.1,v='freeze',s0=153.2,f0=0.35),
  dict(t0=3.1,t1=8.3,v='face',s0=3.45),
  dict(t0=8.3,t1=13.6,v='hand',s0=128.0,sp=4.1,f0=128.0,fsp=4.1),
  dict(t0=13.6,t1=15.0,v='hand',s0=150.6,f0=150.6),
  dict(t0=15.0,t1=21.0,v='hand',s0=152.0,f0=152.0),
  dict(t0=21.0,t1=23.6,v='face',s0=157.6),
  dict(t0=23.6,t1=26.3,v='split',s0=152.6,sp=.6,f0=158.8),
  dict(t0=26.3,t1=29.4,v='face',s0=160.2),
  dict(t0=29.4,t1=30.0,v='freeze',s0=153.2,f0=0.35)],
 caps=[[0.05,2.65,'أنا من الناس اللي أكره ميغا إيفولوشن','I\'m one of those who hate Mega Evolution'],[2.7,5.55,'لأنه.. ما يعطيني أي شي!','Because it never gives me anything!'],[5.6,8.3,'ما فيه مرة فتحته وطلع لي شي','Not once did it give me a hit'],
  [13.65,14.95,'آخر كرت..','Last card..'],[16.9,18.7,'جالك تشارزارد! مبروك','You got Charizard! Congrats'],[18.75,20.95,'تشارزارد.. بس EX!','Charizard.. ex!'],
  [21.2,22.75,'منشن خويك بالتعليقات','Tag a friend in the comments'],[23.7,26.25,'تابعنا · حط لايك · واحفظه عشان ترجع له','Follow · like · save it for later']])
c=ST+'cm1222c.mp4'
S['lesson']=dict(src=c,audio=C+'lesson.wav',dur=27.7,end=24.0,hit=11.0,over=16.75,
 clips=[[0.5,c,5.74,7.92,1,.03],[4.1,c,23.32,25.12,1,.03],[6.4,c,69.3,71.75,1,.03],[10.55,c,71.85,75.35,1,.04],[14.5,c,81.12,83.25,1,.03],[16.6,c,85.36,88.35,1,.03],[19.75,R+'sw1719_fric2.mp3',0,1.5,1.1,.02],[21.4,R+'stream_lastpack_vo.mp3',9.04,11.42,1.1,.02],[24.05,SHOW,0,3.58,1.1,.01]],
 cuts=[3.05,4.0,6.3,8.0,9.7,11.0,12.7,14.4,16.55,19.6,21.4,24.0],
 segs=[dict(t0=0,t1=3.05,v='face',s0=5.24,k='hook'),
  dict(t0=3.05,t1=4.0,v='face',s0=8.85,k=1),
  dict(t0=4.0,t1=6.3,v='face',s0=23.22,k=2),
  dict(t0=6.3,t1=9.7,v='face',s0=69.2,k=3),
  dict(t0=9.7,t1=14.4,v='hand',s0=71.0,f0=71.0,k='bonus'),
  dict(t0=14.4,t1=16.55,v='face',s0=81.02,k='over'),dict(t0=16.55,t1=19.6,v='face',s0=85.26,k='over'),
  dict(t0=19.6,t1=24.0,v='split',s0=73.0,sp=.7,f0=88.4,k='task'),
  dict(t0=24.0,t1=27.7,v='face',s0=24.8,k='end')],
 caps=[[0.5,3.0,'مزيان مزيان بزاف أخويا!','Mezyan bezzaf, brother!'],[4.1,6.25,'واعر واعر بزاف أخويا','Wa3er bezzaf, brother'],[6.4,9.65,'وش راك داير؟ راك سافا؟','Wesh rak dayer? Rak sava?'],
  [10.55,12.1,'أوه..!','Oh..!'],[12.15,14.35,'نايس!','Nice!'],[14.5,16.5,'نهدر المغربي يا خويا..','I speak Moroccan, bro..'],[16.6,19.55,'بس تراني نسيتها والله ما نعلمش!','But I forgot it, wallah I don\'t know!'],
  [19.75,21.35,'منشن خويك بالتعليقات','Tag a friend in the comments'],[21.4,23.95,'تابعنا · حط لايك · واحفظه','Follow · like · save it']])
a=ST+'cm1222a.mp4'; I='/home/claude/htr-videos/fetch/cm1217_img'
S['race']=dict(src=a,audio=C+'race.wav',dur=30.3,end=26.7,go=3.0,fin=18.0,
 racers=[dict(id='A',img=I+'498734.jpg',ar='ون بيس OP-05',en='Awakening of the New Era · Booster Box',then=765.15,now=999.13),
         dict(id='B',img=I+'610317.jpg',ar='بريزماتك إيفولوشنز',en='Prismatic Evolutions · Booster Bundle Display',then=1385.91,now=1791.15),
         dict(id='C',img=I+'513405.jpg',ar='بوكيمون 151',en='Pokémon 151 · Booster Bundle Display',then=1367.06,now=1651.39),
         dict(id='D',img=I+'450086.jpg',ar='ون بيس OP-01',en='Romance Dawn · Booster Box (Wave 1)',then=3998.49,now=4051.30)],
 clips=[[0.25,R+'cm1226_vo_raw.mp3',3.85,6.62,1.1,.015],[22.4,R+'sw1719_fric2.mp3',0,1.5,1.1,.02],[24.6,R+'stream_lastpack_vo.mp3',9.04,11.42,1.1,.02],[26.75,SHOW,0,3.58,1.1,.01]],
 cuts=[3.2,6.5,10.0,13.5,15.8,18.9,22.2,24.5,26.7],
 segs=[dict(t0=0,t1=3.0,v='hand',s0=140.0),dict(t0=3.0,t1=15,v='face',s0=99.0),dict(t0=15,t1=30.3,v='face',s0=124.0)],
 caps=[[0.15,3.0,'البوكسات المسكّرة.. قبل سنة.. واليوم؟','Sealed boxes.. a year ago.. and today?'],[3.1,5.4,'توقّع الفائز قبل خط النهاية!','Guess the winner before the finish line!'],[22.4,23.95,'منشن خويك بالتعليقات','Tag a friend in the comments'],[24.6,26.65,'تابعنا · حط لايك · واحفظه','Follow · like · save it']])
