// Z taháku a karet složí texty pro lístek hostů (data/pribehy.js): bez opakování a bez poznámek určených hostiteli.
// node nastroje/pribehy.mjs
import fs from 'node:fs'; import T from '../data/tahaky.js'; import D from '../data/whisky.js';
const norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), slova = s => [...new Set(norm(s).split(/[^a-z0-9]+/).filter(x => x.length > 3 || /^\d{3,}$/.test(x)).map(x => x.slice(0, 5)))];
const vety = s => s ? s.replace(/(\d)\. (?=[a-zá-ž0-9])/g, '$1.\u00a0').replace(/\b(sv)\. /g, '$1.\u00a0').split(/(?<=[.!?“])\s+(?=[„A-ZÁ-Ž0-9])/) : [];
const HOSTITEL = /host[yéů]|zeptejte|vedle sebe|dejte ji|nechte|dobrá první|ideální pro|kdo má rád tuhle|mrkni/i, out = {};
// ruční opravy tam, kde by po vynechání opakovaných vět zůstal zbytek bez souvislosti: [historie, zajímavost], undefined = nechat
const OPRAVY = {
  'talisker-skye': ['Edice Skye vyšla v roce 2015 jako nejpřístupnější tvář Taliskeru.'], 'aberlour-casg-annamh': ['Palírna vznikla u pramene sv.\u00a0Drostana, který tu prý v 6.\u00a0století křtil.'],
  'the-macallan-12-double-cask': ['Alexander Reid získal licenci v roce 1824, rok po zákonu, který whisky ve Skotsku zlegalizoval. Palírna proslula nezvykle malými kotli a od roku 2018 pálí v nové budově se zatravněnou střechou.'],
  'tomintoul-16': [undefined, 'Voda pro palírnu pochází z pramene Ballantruan, který vyvěrá v kopcích nad ní. Jmenuje se po něm i kouřová řada palírny, Old Ballantruan.'], 'tomintoul-peaty-tang': [undefined, '„Tang“ je anglicky ostrá, pikantní chuťová stopa.'],
  'tomintoul-tarn': ['', 'Některá plesa v Cairngorms existují od konce poslední doby ledové a obklopují je prastará rašeliniště.'], 'tomintoul-tundra': ['Legální palírna tu vyrostla až v roce 1965.'],
  'ballantines-finest': [undefined, ''], 'chivas-regal-18-gold-signature': ['V roce 1843 získali královský patent od královny Viktorie.', 'Osmnáctku sestavil master blender Colin Scott, značka v ní uvádí 85 chuťových tónů.'],
  'tullamore-d-e-w': ['Palírna vznikla v roce 1829 v Tullamore.'], 'proper-no-twelve': [''], 'connemara-peated': [undefined, 'Jméno má po kraji Connemara na západě Irska, plném rašelinišť. Kouřová irská whiskey je dodnes rarita, Irové rašelinu tradičně nepoužívají.'],
  'the-english-sherry-cask': [undefined, ''], 'kavalan-king-car-conductor': ['Skupina King Car vznikla v roce 1979. Palírnu Kavalan otevřela v roce 2006 v kraji Yilan a během pár let sbírala světová ocenění.'],
  'mh-christmas-treat': ['Palírna vznikla z nápadu z roku 2012 a v květnu 2017 představila první izraelskou single malt.'], 'nikka-from-the-barrel': [''], 'svachs-old-well-honeywine': ['Rmut pro whisky vaří palírně vedlejší pivovar Glokner.'],
};
for (const w of D.whisky) {
  const t = T[w.id], zna = new Set(slova(t.start + ' ' + t.pribeh)), nove = s => vety(s).filter(v => { if (HOSTITEL.test(v)) return false; const l = slova(v), r = l.filter(x => zna.has(x)).length / Math.max(1, l.length); if (r >= .42) return false; l.forEach(x => zna.add(x)); return true; }).join(' ');
  out[w.id] = [t.start.replace('jaký v téhle sbírce mám', 'jaký tu na polici stojí'), t.pribeh, nove(w.history), nove(w.trivia + ' ' + t.zaver)];
  (OPRAVY[w.id] || []).forEach((x, i) => { if (x !== undefined) out[w.id][i + 2] = x; });
}
fs.writeFileSync(new URL('../data/pribehy.js', import.meta.url), '// vytváří nastroje/pribehy.mjs: [úvodní věta, příběh, historie, zajímavost]\nexport default ' + JSON.stringify(out, null, 1) + ';\n');
