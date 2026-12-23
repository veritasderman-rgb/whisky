// Scénky v zátiší u krbu: klíč (stejný jako v js/zatisi.js) a název na ovladači
export const SCENKY = [
  ['Na baru', [['nalev', 'Dolít sklenku'], ['postava', 'Host vymění lahev'], ['sklenka', 'Posunout sklenku'], ['kniha', 'Půjčit si knihu'], ['jiskry', 'Jiskry z krbu'], ['zarovka', 'Zabliká žárovka'], ['auto', 'Venku projede auto']]],
  ['Návštěvy', [['dudak', 'Dudák'], ['kocka', 'Kočka a myš'], ['trpaslik', 'Trpaslík'], ['andilek', 'Anděl si bere svůj podíl'], ['lochneska', 'Lochneska ve sklence'], ['darek', 'Dárek od Ježíška']]],
  ['Kouzla', [['drak', 'Drak'], ['letajici', 'Létající kniha'], ['krouzky', 'Kouřové kroužky'], ['kostka', 'Hod dvacetistěnkou']]],
  ['Z dračího doupěte', [['mec', 'Meč v desce stolu'], ['mimik', 'Truhla, která kouše'], ['demoni', 'Bitva s démonem']]],
  ['Ze severských ság', [['prsten', 'Prsten'], ['runy', 'Runy'], ['orel', 'Orel'], ['pruvod', 'Průvod poutníků'], ['pavouk', 'Pavouk']]],
  ['Z vesmíru', [['teleport', 'Teleport'], ['talir', 'Létající talíř'], ['raketa', 'Přistání rakety'], ['robot', 'Robot připije'], ['planeta', 'Hologram planety'], ['skok', 'Nadsvětelný skok']]],
  ['Ze slovanských pověstí', [['bludicky', 'Bludičky'], ['netopyr', 'Netopýr'], ['lektvar', 'Lektvar'], ['vodnik', 'Vodník'], ['pani', 'Bílá paní'], ['havran', 'Havran']]],
];
// Které scénky už mají vykreslené video v zatisi/klipy; ostatní se neukazují ani samy nehrají
export const HOTOVE = new Set(['nalev', 'sklenka', 'kniha', 'jiskry', 'zarovka', 'auto', 'postava', 'dudak', 'kocka', 'drak', 'letajici', 'krouzky', 'kostka', 'lochneska', 'andilek', 'darek', 'prsten', 'runy', 'orel', 'pruvod', 'pavouk', 'bludicky', 'netopyr', 'lektvar', 'vodnik', 'trpaslik', 'pani', 'havran', 'teleport', 'talir', 'raketa', 'robot', 'planeta', 'skok']);
