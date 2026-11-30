import json
O=3.05  # raw voice time -> video time for the part after the intro
v=lambda t: round(t+O,2)
F='/home/claude/work/ep37/'
MT=F+'n37_704194.jpg'; MW=F+'n37_704193.jpg'; BB=F+'n37_704171.jpg'
S=[]
S.append({'s':0,'e':3.10,'els':[
 {'k':'text','t':'BLACK FRIDAY','f':'num','size':150,'col':'ink','y':330,'pop':False},
 {'k':'text','t':'يرخّص كروت بوكيمون؟','f':'ar','size':104,'col':'ink','y':500},
 {'k':'img','src':MT,'w':900,'h':560,'y':930,'pop':False,'push':.04},
 {'k':'tag','t':'$39.99','col':'red','sub':'Target','x':330,'y':1360,'rot':-4},
 {'k':'tag','t':'$29.99','col':'teal','sub':'Best Buy','x':760,'y':1360,'rot':3},
 {'k':'stamp','kind':'myth','x':540,'y':1640,'at':1.98,'rot':-7}]})
S.append({'s':3.10,'e':4.75,'els':[
 {'k':'text','t':'أخبار وأسعار','f':'ar','size':150,'col':'ink','y':760},
 {'k':'text','t':'TCG','f':'num','size':230,'col':'violet','y':990,'at':.25},
 {'k':'line','w':520,'y':1150,'col':'ink','at':.4},
 {'k':'text','t':'١ ديسمبر ٢٠٢٦','f':'tx','size':54,'col':'grey','y':1240,'at':.6},
 {'k':'img','src':BB,'h':300,'w':300,'x':230,'y':1550,'at':1.0,'rot':-6}]})
S.append({'s':4.75,'e':6.50,'cut':1,'els':[
 {'k':'text','t':'TCG','f':'num','size':300,'col':'violet','y':560,'pop':False},
 {'k':'text','t':'مع HTR','f':'ar','size':140,'box':'ink','y':820,'at':.3},
 {'k':'img','src':BB,'h':420,'w':360,'x':250,'y':1330,'pop':False,'rot':-6},
 {'k':'img','src':MW,'h':300,'w':480,'x':700,'y':1240,'at':.2},
 {'k':'img','src':MT,'h':300,'w':480,'x':720,'y':1560,'at':.5,'rot':5}]})
S.append({'s':6.50,'e':8.33,'els':[
 {'k':'text','t':'TARGET  vs  BEST BUY','f':'num','size':96,'col':'ink','y':330},
 {'k':'text','t':'نفس البوكس… بسعرين','f':'ar','size':84,'col':'grey','y':460,'at':.2},
 {'k':'img','src':MT,'w':960,'h':560,'y':860,'push':.04},
 {'k':'tag','t':'$39.99','col':'red','sub':'Target','x':300,'y':1330,'at':v(5.28)-6.50,'rot':-4}]})
S.append({'s':8.33,'e':11.03,'cut':1,'els':[
 {'k':'img','src':MT,'w':1040,'h':620,'y':700,'pop':False,'push':.05},
 {'k':'tag','t':'$39.99','col':'red','sub':'Target','x':300,'y':1180,'rot':-4,'pop':False},
 {'k':'tag','t':'$29.99','col':'teal','sub':'Best Buy','x':780,'y':1180,'at':v(7.38)-8.33,'rot':3},
 {'k':'text','t':'+$10 بالبلاك فرايدي!','f':'ar','size':96,'box':'red','y':1560,'at':v(7.6)-8.33,'rot':-2}]})
S.append({'s':11.03,'e':13.57,'els':[
 {'k':'text','t':'تنزيلة Target للكروت؟','f':'ar','size':100,'col':'ink','y':360},
 {'k':'img','src':MW,'w':860,'h':500,'y':900,'at':.2,'push':.05},
 {'k':'text','t':'BLACK FRIDAY = FRI 27','f':'num','size':90,'col':'grey','y':1400,'at':.6}]})
S.append({'s':13.57,'e':15.49,'cut':1,'els':[
 {'k':'text','t':'تنزيلة Target للكروت؟','f':'ar','size':100,'col':'ink','y':360,'pop':False},
 {'k':'cal','day':'FRI','n':'27','col':'grey','x':300,'y':860,'cross':True,'rot':-4,'pop':False},
 {'k':'cal','day':'SAT','n':'28','col':'teal','x':780,'y':860,'circle':True,'at':v(11.42)-13.57,'rot':4},
 {'k':'text','t':'مو يوم الجمعة… السبت!','f':'ar','size':92,'box':'teal','y':1260,'at':v(11.92)-13.57},
 {'k':'img','src':MW,'w':560,'h':330,'y':1640,'at':.3}]})
S.append({'s':15.49,'e':19.25,'els':[
 {'k':'text','t':'بس مو كل شي فخ','f':'ar','size':104,'col':'ink','y':360},
 {'k':'img','src':BB,'h':760,'w':640,'x':400,'y':960,'push':.05},
 {'k':'stamp','kind':'fact','x':820,'y':640,'at':.25,'rot':8,'size':.85},
 {'k':'tag','t':'$31.99','col':'teal','sub':'Booster Bundle','x':800,'y':1150,'at':v(15.04)-15.49,'rot':3},
 {'k':'text','t':'سعره بالسوق اليوم $62.66 (TCGplayer)','f':'tx','size':46,'col':'grey','y':1500,'at':v(15.6)-15.49}]})
S.append({'s':19.25,'e':22.89,'els':[
 {'k':'text','t':'نصيحة','f':'ar','size':120,'box':'violet','y':400},
 {'k':'text','t':'قبل لا تشتري أي «عرض»','f':'ar','size':96,'col':'ink','y':620,'at':v(16.96)-19.25},
 {'k':'text','t':'قارن بالسعر الأصلي MSRP','f':'ar','size':96,'col':'teal','y':780,'at':v(18.54)-19.25},
 {'k':'img','src':MT,'w':560,'h':330,'x':320,'y':1220,'at':.3,'rot':-4},
 {'k':'img','src':BB,'h':420,'w':340,'x':800,'y':1240,'at':.6,'rot':4},
 {'k':'text','t':'✓','f':'tx','size':150,'col':'teal','x':540,'y':1600,'at':v(19.4)-19.25}]})
S.append({'s':22.89,'e':26.07,'els':[
 {'k':'text','t':'كمّل الجملة بالتعليقات','f':'ar','size':92,'col':'ink','y':360},
 {'k':'text','t':'أغلى «عرض» شفته كان…','f':'ar','size':110,'box':'ink','y':560,'at':v(21.56)-22.89},
 {'k':'line','w':760,'y':720,'col':'red','at':v(22.6)-22.89},
 {'k':'img','src':MW,'w':820,'h':480,'y':1060,'at':.2,'push':.06}]})
S.append({'s':26.07,'e':28.93,'cut':1,'els':[
 {'k':'text','t':'أغلى «عرض» شفته كان…','f':'ar','size':96,'box':'ink','y':360,'pop':False},
 {'k':'img','src':BB,'h':560,'w':420,'x':540,'y':820,'pop':False,'push':.06},
 {'k':'text','t':'احفظ الفيديو','f':'ar','size':84,'box':'teal','x':320,'y':1300,'rot':-3},
 {'k':'text','t':'تابعنا','f':'ar','size':84,'box':'violet','x':800,'y':1300,'at':v(24.48)-26.07,'rot':3},
 {'k':'text','t':'عشان ما تنغش!','f':'ar','size':100,'box':'red','y':1520,'at':v(25.3)-26.07}]})
S.append({'s':28.93,'e':31.07,'els':[
 {'k':'text','t':'والسعر الصح؟','f':'ar','size':120,'col':'ink','y':380},
 {'k':'text','t':'تلقاه في معرضنا','f':'ar','size':100,'box':'teal','y':560,'at':v(27.06)-28.93},
 {'k':'img','src':BB,'h':520,'w':380,'x':250,'y':1000,'at':.2,'rot':-6},
 {'k':'img','src':MT,'h':330,'w':560,'x':720,'y':900,'at':.4,'rot':4},
 {'k':'img','src':MW,'h':330,'w':560,'x':720,'y':1180,'at':.6,'rot':-3}]})
S.append({'s':31.07,'e':33.0,'cut':1,'els':[
 {'k':'text','t':'معرض HTR','f':'ar','size':130,'col':'violet','y':420},
 {'k':'text','t':'أبحر الجنوبية','f':'ar','size':110,'box':'ink','y':640,'at':v(28.6)-31.07+.0},
 {'k':'text','t':'العليا سكوير · جدة','f':'ar','size':100,'box':'teal','y':820,'at':1.0},
 {'k':'img','src':BB,'h':560,'w':420,'x':540,'y':1330,'pop':False,'push':.06}]})
S.append({'s':33.0,'e':34.8,'cut':1,'els':[
 {'k':'text','t':'كمّل الجملة','f':'ar','size':120,'col':'ink','y':520},
 {'k':'text','t':'أغلى «عرض» شفته كان…','f':'ar','size':104,'box':'red','y':720},
 {'k':'img','src':MT,'w':820,'h':480,'y':1160,'pop':False,'push':.18},
 {'k':'text','t':'تابع HTR','f':'ar','size':90,'box':'violet','y':1560,'at':.3,'pulse':.08,'wob':4}]})
subs=[(0,3.10,'Black Friday makes Pokémon cards cheaper? MYTH!'),(3.10,6.50,'This is TCG News & Prices with HTR'),
 (6.50,v(5.8)+.4,'Target priced the Mew & Mewtwo box at $39.99…'),(v(6.2),11.03,'…and Best Buy sells it for $29.99!'),
 (11.03,v(9.84),"Target's card drop?"),(v(9.84),15.49,"It wasn't even on Friday… it was Saturday."),
 (15.49,v(13.82),'But not everything is a trap:'),(v(13.82),19.25,'the Booster Bundle was $31.99.'),
 (19.25,22.89,'My tip: before buying any deal, compare it to the original price.'),
 (22.89,v(23.02),'Finish the sentence in the comments: the priciest "deal" I saw was…'),(v(23.02),28.93,"Save the video and follow us so you don't get fooled."),
 (28.93,v(27.8),'The right price? You will find it'),(v(27.8),34.8,'at our showroom in South Obhur, Olaya Square')]
json.dump({'total':34.8,'scenes':S,'subs':[{'s':a,'e':b,'t':t} for a,b,t in subs]},open(F+'spec.json','w'),ensure_ascii=False,indent=1)
