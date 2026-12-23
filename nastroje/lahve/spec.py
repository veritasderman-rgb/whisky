# tvary: R polomer, Rb polomer u dna, z1 konec tela, z2 konec ramen, a/b oblost ramen, rn hrdlo, z3 konec hrdla, pruh prurez, dy hloubka, boule v hrdle
def T(R,z1,z2,a,b,rn,z3,Rb=None,sec='round',dy=1,boule=0,dno=.12):
    return dict(R=R,z1=z1,z2=z2,a=a,b=b,rn=rn,z3=z3,Rb=Rb or R,sec=sec,dy=dy,boule=boule,dno=dno)
TV=dict(
 klasik=T(.385,1.86,2.36,.62,.36,.145,2.86,boule=.012),
 svazite=T(.385,1.72,2.40,.45,.45,.145,2.86,boule=.02),
 vysoka=T(.365,1.94,2.32,.70,.30,.145,2.80),
 ardbeg=T(.385,1.84,2.24,.80,.30,.150,2.86,boule=.03),
 sirokaramena=T(.435,1.56,1.98,.85,.25,.150,2.50,Rb=.42),
 klin=T(.440,1.74,2.10,.72,.20,.150,2.70,Rb=.375,dno=.16),
 baculata=T(.450,1.32,1.90,.75,.30,.155,2.42,Rb=.44,dno=.15),
 soudek=T(.440,1.46,1.98,.66,.30,.150,2.52,Rb=.43,dno=.15),
 ostra=T(.400,1.82,2.12,.95,.15,.145,2.78,dno=.18),
 trojhran=T(.400,1.78,2.30,.60,.35,.145,2.80,sec='tri'),
 ctverec=T(.365,1.86,2.14,.85,.30,.145,2.80,sec='sq',dno=.14),
 placka=T(.450,1.62,1.98,.80,.25,.150,2.52,sec='sq',dy=.68,dno=.14),
 kalamar=T(.430,1.20,1.42,.95,.15,.170,1.78,sec='sq',dno=.16),
 valec=T(.420,1.34,1.62,.92,.18,.155,2.06,dno=.17),
)
# id: tvar, sklo, uzaver, barva uzaveru
c,g,o,h='ciré','zelené','olivové','hnědé'
L={
'caol-ila-moch':('svazite',c,'kapsle','#20414a'),
'laphroaig-oak-select':('klasik',g,'korek','#16201a'),'laphroaig-10':('klasik',g,'korek','#16201a'),'laphroaig-quarter-cask':('klasik',g,'korek','#16201a'),
'lagavulin-16':('svazite',o,'kapsle','#5a1f1a'),
'ardbeg-wee-beastie-5':('ardbeg',g,'kapsle','#14140f'),'ardbeg-an-oa':('ardbeg',g,'kapsle','#14140f'),
'port-charlotte-10':('vysoka',o,'korek','#101211'),
'bunnahabhain-cruach-mhona':('sirokaramena',h,'korek','#1a1512'),
'talisker-10':('svazite',c,'kapsle','#1c2c44'),'talisker-skye':('svazite',c,'kapsle','#27506b'),
'highland-park-12':('sirokaramena',c,'korek','#17181a'),
'kilkerran-12':('klasik',g,'korek','#2b2420'),
'the-macallan-12-double-cask':('klin',c,'korek','#1d2b45'),
'aberlour-casg-annamh':('baculata',c,'korek','#3b2417'),
'glenallachie-12':('ostra',c,'korek','#4a1d1b'),
'glenfiddich-15-solera':('trojhran',c,'korek','#5a2a18'),
'tomintoul-tlath':('soudek',c,'korek','#8a7a5c'),'tomintoul-16':('soudek',c,'korek','#22344f'),'tomintoul-peaty-tang':('soudek',c,'korek','#4a3a22'),'tomintoul-tarn':('soudek',c,'korek','#24484a'),'tomintoul-tundra':('soudek',c,'korek','#59646b'),
'monkey-shoulder-original':('baculata',c,'korek','#6b4a2a'),'monkey-shoulder-smokey-monkey':('baculata',c,'korek','#2a2522'),
'glengoyne':('klasik',c,'korek','#23422f'),'glenglassaugh-revival':('sirokaramena',c,'korek','#2f3438'),
'ballantines-finest':('placka',c,'sroub','#2a3a52'),'johnnie-walker-black-label-12':('ctverec',c,'sroub','#111112'),
'marks-spencer-8y-scotch':('klasik',c,'korek','#27231f'),'chivas-regal-18-gold-signature':('sirokaramena',c,'korek','#1f2c4a'),
'dewars-21-double-double':('placka',c,'korek','#2a1d14'),
'tullamore-d-e-w':('ctverec',c,'sroub','#1f3d2b'),'jameson-black-barrel':('klasik',c,'sroub','#121212'),'proper-no-twelve':('soudek',c,'sroub','#141414'),'connemara-peated':('svazite',c,'kapsle','#2a4634'),
'the-english-smokey':('klasik',c,'korek','#3a3a3a'),'the-english-sherry-cask':('klasik',c,'korek','#5b1f23'),
'bivrost-yggdrasil-2026':('valec',c,'korek','#1b2a33'),'bivrost-seidr-2026':('valec',c,'korek','#3a2440'),
'kavalan-king-car-conductor':('vysoka',c,'kapsle','#6a1f1f'),'mh-christmas-treat':('ostra',c,'korek','#1d1d1d'),
'nikka-from-the-barrel':('kalamar',c,'sroub','#3a2f26'),'tenjaku-blended':('klasik',c,'sroub','#1c1c24'),
'svachs-old-well-honeywine':('valec',c,'korek','#7a4a1a'),'trebitsch-rum-finish':('placka',c,'korek','#23303a'),'stouted-czech-single-malt':('valec',c,'korek','#191512'),
}
