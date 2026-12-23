import D from '/home/claude/whisky/data/whisky.js'; import fs from 'fs';
const I={ // vlastní rytiny ke kraji
 vlny:'<path d="M8 62q10-12 21 0t21 0 21 0 21 0M8 76q10-12 21 0t21 0 21 0 21 0M50 50V18M50 20l22 27H50M46 26 28 47h18M22 50h56"/>',
 hora:'<path d="M6 80 34 32l14 22 14-30 32 56zM34 32l-5 22 8-5 6 9M62 24l-6 24 10-7 7 12M12 90h76"/>',
 klas:'<path d="M50 92V22M50 22q-9-8 0-18 9 10 0 18M50 40q-16 0-18-16 16 1 18 16M50 40q16 0 18-16-16 1-18 16M50 58q-16 0-18-16 16 1 18 16M50 58q16 0 18-16-16 1-18 16M50 76q-16 0-18-16 16 1 18 16M50 76q16 0 18-16-16 1-18 16"/>',
 kotel:'<path d="M26 84h48q8-24-8-34-10-7-10-22l2-14 26 6v12M26 84q-8-24 8-34 10-7 10-22l-2-14M42 14h16M18 92h64M30 68h40"/>',
 slunce:'<circle cx="50" cy="50" r="18"/><path d="M50 8v14M50 78v14M8 50h14M78 50h14M20 20l10 10M70 70l10 10M80 20 70 30M30 70 20 80"/>',
 jetel:'<path d="M50 48q-24-4-20-22 12-8 20 6 8-14 20-6 4 18-20 22M50 48q-4 24-22 20-8-12 6-20-14-8-6-20M50 48q4 24 22 20 8-12-6-20 14-8 6-20M50 48q0 26 12 44"/>',
 strom:'<path d="M50 94V34M50 60 28 40M50 52l22-20M50 74 24 60M50 70l26-14M50 34q-22 2-24-12 6-14 24-14t24 14q-2 14-24 12M36 94h28"/>',
};
const pal=w=>{const r=w.region,t=w.id;
 if(/Islay/.test(r))return['#ece6d8','#1d211f','#7c5a24','vlny','ob'];
 if(/Skye|Orkn|Campbel/.test(r))return['#18242d','#ede4d0','#c39a55','hora','hr'];
 if(/Speyside/.test(r))return['#f1e7d2','#2a1a14','#9c6a2a','klas','ob'];
 if(/Highlands/.test(r))return['#23392e','#f0e6d0','#c9a25c','hora','ob'];
 if(/blend/.test(r))return['#17120f','#f0e2c4','#c79a4c','kotel','hr'];
 if(/Irsko/.test(r))return['#e9e6d4','#19301f','#8a6a2c','jetel','hr'];
 if(/Anglie/.test(r))return['#f2ede2','#23262e','#8c5a2a','kotel','hr'];
 if(/Norsko/.test(r))return['#dfe4e4','#16222a','#6d5c3a','strom','hr'];
 if(/Tchaj|Izrael/.test(r))return['#3a1614','#f2e4c8','#cc9f55','slunce','ob'];
 if(/Japon/.test(r))return['#f4f0e6','#1c1a18','#8f2a1e','slunce','hr'];
 return['#d9c19a','#241a12','#6a3416','klas','hr'];};
fs.writeFileSync('etikety.json',JSON.stringify(D.whisky.map(w=>({id:w.id,no:w.no,name:w.name,region:w.region.split(' · ')[0],origin:w.origin.split(' · ')[0],druh:w.origin.split(' · ')[1]||'',abv:w.abv,vol:w.vol,tint:w.tint,p:pal(w),svg:I[pal(w)[3]]}))));
