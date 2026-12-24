// Scénky v zátiší u krbu: klíč (stejný jako v js/zatisi.js) a název na ovladači
export const SCENKY = [
  ['Na baru', [['nalev', 'Dolít sklenku'], ['postava', 'Host vymění lahev'], ['sklenka', 'Posunout sklenku'], ['kniha', 'Půjčit si knihu'], ['jiskry', 'Jiskry z krbu'], ['zarovka', 'Zabliká žárovka'], ['auto', 'Venku projede auto']]],
  ['Návštěvy', [['dudak', 'Dudák'], ['kocka', 'Kočka a myš'], ['trpaslik', 'Trpaslík'], ['andilek', 'Anděl si bere svůj podíl'], ['lochneska', 'Lochneska ve sklence'], ['darek', 'Dárek od Ježíška'], ['ovce', 'Ovce na baru'], ['sachy', 'Šachy dohrají partii'], ['kotlik', 'Destilační kotlík'], ['lod', 'Pirátská loď']]],
  ['Kouzla', [['drak', 'Drak'], ['letajici', 'Létající kniha'], ['krouzky', 'Kouřové kroužky'], ['kostka', 'Hod dvacetistěnkou'], ['fenix', 'Fénix z krbu'], ['kostlivec', 'Kostlivec z knihy'], ['golem', 'Golem z kamenů']]],
  ['Roční období', [['silvestr', 'Silvestr'], ['vlacek', 'Vánoční vláček'], ['velikonoce', 'Velikonoční vajíčko'], ['carodejnice', 'Čarodějnice'], ['leto', 'Světlušky a bouřka'], ['podzim', 'Podzimní vítr a ježek'], ['halloween', 'Dýně']]],
  ['Z dračího doupěte', [['mec', 'Meč v desce stolu'], ['mimik', 'Truhla, která kouše'], ['demoni', 'Bitva s démonem']]],
  ['Ze severských ság', [['prsten', 'Prsten'], ['runy', 'Runy'], ['orel', 'Orel'], ['pruvod', 'Průvod poutníků'], ['pavouk', 'Pavouk']]],
  ['Z vesmíru', [['teleport', 'Teleport'], ['talir', 'Létající talíř'], ['raketa', 'Přistání rakety'], ['robot', 'Robot připije'], ['planeta', 'Hologram planety'], ['skok', 'Nadsvětelný skok']]],
  ['Ze slovanských pověstí', [['bludicky', 'Bludičky'], ['netopyr', 'Netopýr'], ['lektvar', 'Lektvar'], ['vodnik', 'Vodník'], ['pani', 'Bílá paní'], ['havran', 'Havran']]],
];
// Které scénky už mají vykreslené video v zatisi/klipy; ostatní se neukazují ani samy nehrají
export const HOTOVE = new Set(['nalev', 'sklenka', 'kniha', 'jiskry', 'zarovka', 'auto', 'postava', 'dudak', 'kocka', 'drak', 'letajici', 'krouzky', 'kostka', 'lochneska', 'andilek', 'darek', 'prsten', 'runy', 'orel', 'pruvod', 'pavouk', 'bludicky', 'netopyr', 'lektvar', 'vodnik', 'trpaslik', 'pani', 'havran', 'teleport', 'talir', 'raketa', 'robot', 'planeta', 'skok', 'mimik', 'mec', 'vlacek', 'kotlik', 'silvestr', 'lod', 'fenix', 'sachy', 'kostlivec', 'ovce', 'golem', 'velikonoce', 'podzim', 'leto', 'halloween', 'carodejnice', 'demoni']);

// Scénky, které samy přijdou jen v daném období (z ovladače kdykoli)
export const SEZONA = { darek: ['vanoce'], vlacek: ['vanoce'], silvestr: ['silvestr'], velikonoce: ['velikonoce'], carodejnice: ['jaro', 'halloween'], leto: ['leto'], podzim: ['podzim', 'halloween'], halloween: ['halloween'] };
// Která scénka patří ke které whisky: po návratu ke krbu přijde první z nich, která ten večer ještě nebyla
const K_LAHVI = {
  'ardbeg-an-oa': ['raketa', 'planeta'], 'ardbeg-wee-beastie-5': ['drak'], 'lagavulin-16': ['jiskry', 'krouzky'], 'caol-ila-moch': ['bludicky'], 'highland-park-12': ['orel', 'runy'], 'kilkerran-12': ['pani', 'dudak'], 'the-macallan-12-double-cask': ['prsten', 'andilek'],
  'monkey-shoulder-original': ['kostka'], 'monkey-shoulder-smokey-monkey': ['kostka', 'krouzky'], 'glengoyne': ['mec', 'havran'], 'dewars-21-double-double': ['auto', 'robot'], 'tullamore-d-e-w': ['drak', 'talir'], 'the-english-sherry-cask': ['letajici', 'mec'], 'the-english-smokey': ['letajici', 'krouzky'],
  'bivrost-yggdrasil-2026': ['runy', 'pruvod'], 'bivrost-seidr-2026': ['lektvar', 'runy'], 'kavalan-king-car-conductor': ['andilek', 'teleport'], 'mh-christmas-treat': ['darek'], 'svachs-old-well-honeywine': ['vodnik', 'bludicky'], 'trebitsch-rum-finish': ['pani', 'havran'], 'stouted-czech-single-malt': ['netopyr', 'vodnik'],
};
export function kWhisky(w) {
  const r = w.region || '', z = [...(K_LAHVI[w.id] || [])];
  if (/Islay/.test(r)) z.push('krouzky', 'drak'); if (/Skye|Highlands|Orkneje/.test(r)) z.push('lochneska', 'dudak'); if (/Speyside|blend/.test(r)) z.push('andilek', 'dudak'); if (/Irsko/.test(r)) z.push('lektvar', 'havran'); if (/Česko/.test(r)) z.push('vodnik', 'bludicky', 'pani'); if (/Norsko/.test(r)) z.push('runy', 'orel'); if (/Japonsko|Tchaj/.test(r)) z.push('robot', 'planeta');
  if (w.smoke > 1) z.push('krouzky'); return [...new Set(z.filter(k => HOTOVE.has(k)))];
}
