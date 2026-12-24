# Whisky večer

Portál k domácí sbírce whisky. Běží na Vercelu bez sestavování, data drží Neon (Postgres). Bez přihlášení je vidět jen přihlašovací stránka.

| Stránka | K čemu je |
|---|---|
| `index.html` | ovládání na počítači: sbírka, ochutnávky, hudba, hlasitost |
| `tv.html` | scéna pro televizi (Chromecast přes „Odeslat kartu“, nebo HDMI) |
| `katalog.html` | katalog karet pro iPad, po přidání na plochu funguje i offline |
| `hoste.html` | lístek pro hosty na iPad: lahve, výběr podle chuti, přání hostů se ukáže v ovládání (pole `prani` ve stavu) |

## Nastavení na Vercelu

| Proměnná | Hodnota |
|---|---|
| `DATABASE_URL` | připojení k databázi Neon, projekt `whisky` (tabulky jsou v `db/schema.sql`) |
| `HESLO` | heslo ke čtení deníku, aspoň 10 znaků; jeho změna odhlásí všechna zařízení |

Portál je veřejný, kdo zná adresu, může ovládat i televizi. Heslo chrání jen čtení, úpravy a mazání deníku.

## Jak to drží pohromadě

- Okna na jednom počítači se domlouvají hned přes `BroadcastChannel`, telefon a iPad přes `/api/stav`. Scéna se ptá zhruba jednou za vteřinu, po delší pauze řidčeji.
- QR kód na televizi otevře ovládání v telefonu.
- Deník funguje i bez signálu, zápis se odešle po připojení.
- `data/tahaky.js`: tahák pro hostitele ke každé whisky (první věta, historka, chuť, závěr). Otevírá se tlačítkem Tahák v ovládání a v katalogu, na televizi se neukazuje. Nová whisky funguje i bez něj.
- `data/pribehy.js`: příběhy pro lístek hostů, skládá je `node nastroje/pribehy.mjs` z taháku a karet. Po změně taháku ho spusť znovu a zvyš verzi v `sw.js`.
- `zatisi/`: zátiší podle domácího baru jako pozadí k jazzu (tlačítko Zátiší u krbu). Světla z Blenderu (`nastroje/lahve/zatisi.py`) skládá a plameny počítá `js/zatisi.js`, žádná smyčka se neopakuje. Zhruba jednou za dvě minuty se něco stane: jiskry, blikající žárovka, auto za oknem, nebo scénka z videa. Scénky (`zatisi/klipy/*.mp4`) kreslí `nastroje/lahve/scenky.py` v Blenderu (spouští `spust.py`), `videa.py` z nich skládá videa (vlevo barva, vpravo průhlednost; u nalévání, sklenky a knihy vlevo světla, vpravo oheň). Nové scénky s hotovými modely kreslí `nastroje/lahve/scenky2.py` a `sceny2.py` (také Blender), kouř počítá vlastní řešič v C (`nastroje/kour`) a výsledný klip skládá `sklad.py`. Whisky ve sklence ubývá asi 7 minut a pak se dolije. Po návštěvě hosta je na stole jiná lahev (`zatisi/lahve`). Klávesa E na televizi scénku vyvolá hned.
- `js/okno.js`: okno v zátiší. Výška slunce se počítá, počasí v Mariánských Lázních dává [Open-Meteo](https://open-meteo.com) (CC BY 4.0, bez klíče, jednou za 15 minut), výzdoba jde podle data včetně Velikonoc. Na Silvestra od 23.50 běží odpočet.
- `zatisi/hlas/<id>.m4a`: historky hostitele k lahvím, namluvené přes ElevenLabs podle `data/tahaky.js`. Pustí se samy u kroku Historie (jednou za večer), nebo z ovladače.
- `kWhisky()` v `js/scenky.js`: která scénka patří ke které whisky. Po návratu ke krbu přijde jednou, po konci večera s vítězem přijde anděl.
- `js/scenky.js`: seznam scének pro ovladač (oddíl Scénky u krbu). `HOTOVE` určuje, které už mají video. Ovladač posílá `trik: 'klíč:čas'` ve společném stavu, televize ho zahraje jen čerstvý (do 3 minut).
- Po minutě bez ovládání text na televizi ustoupí (klidový režim), vrátí ho jakýkoli příkaz nebo myš.
- Whisky se do večera započítá po 45 vteřinách na obrazovce, nebo když se u ní jde na další krok. Večer se uzavře tlačítkem, nebo sám po 8 hodinách bez další whisky. Vítěz se počítá ze známek v deníku od začátku večera.
- Souřadnice palíren jsou v `js/mista.js`. Mapová data jsou z Natural Earth (volné dílo).

## Přidat lahev

Do `data/whisky.js` přidej položku do pole `whisky`:

- `id` jedinečné, malými písmeny s pomlčkami
- `smoke` 0 až 3 (kouř kolem lahve a filtr), `shape` `tall`, `round`, `broad` nebo `flask`, `tint` barva whisky (jen pro kresbu)
- `video` buď `null`, nebo `{ yt, sec, exact, title }`; jen z kanálu Alkohol.cz, `exact: false` = příbuzná whisky

Místo pro přelet nad mapou doplň do `js/mista.js`. Po větší změně zvyš číslo verze v `sw.js`.

## Klávesy ve scéně

šipky nebo mezerník = kroky degustace, `M` = mapa, `V` = video, `Q` = QR kód, `K` = konec večera, `F` = celá obrazovka, `J` nebo `Esc` = zpět k jazzu

Lahve jsou vlastní 3D kresby s vlastní etiketou, ne fotografie výrobků. Písma EB Garamond a Cormorant Garamond (SIL OFL), three.js, qrcode-generator (MIT), d3-geo a topojson-client (ISC).

## Modely a autoři

Scénky u krbu používají modely ze Sketchfabu pod licencí [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modely jsou upravené a rozhýbané pro potřeby scén.

| Autor | Model | Scénka |
|---|---|---|
| matisosanimation | Bat | Netopýr |
| s8819296 (Pigcraft) | Corrupted Archangel Six Wings Boss | Anděl si bere svůj podíl |
| LasquetiSpice | Animated Astronaut Character | Teleport |
| Desertsage | Toy Rocket 4K | Přistání rakety |
| sebslom | UFO | Létající talíř |
| Yandrack | Cute Home Robot | Robot připije |
| Spinnee | Flint Maw | Drak |
| Evil_Katz | An Animated Cat | Kočka a myš |
| meewn | Field Mouse | Kočka a myš |
| GremorySaiyan | White Eagle Animation Fast Fly | Orel |
| warrenblyth | American Crow V1 | Havran |
| Nikita2013 | Goliath birdeater | Pavouk |
| M_Michalak | Gradient Fantasy Sword | Meč v desce stolu |
| joseph.payeur | Mimic_Chest | Truhla, která kouše |
| ArtistForge16 (danielcr677) | HellDemon Reborn | Bitva s démonem |
| manoeldarochadeoliveira | Solus The Knight | Bitva s démonem |
| alienkatgames | Sorceress | Bitva s démonem |
| Tim0 | Infernal Magma Hound | Bitva s démonem |
| bsishir | Ruined Column | Bitva s démonem |
| Northcliffe | Dwarf Warrior | Trpaslík |
| norberto3d | phoenix bird | Fénix z krbu |
| danielmclogan | Skeleton animated | Kostlivec z knihy |
| Okopchi | Sheep animation lowpoly | Ovce na baru |
| olemuzyka | Pirate Ship | Pirátská loď |
| cmzw | Wooden Chess Set | Šachy dohrají partii |
| Sirolalo | Bottle of Champagne | Silvestr |
| Sasha.Vladyka | Stylized Toy Train | Vánoční vláček |
| bluekiwi.dog | Hare (animated) | Velikonoční vajíčko |
| BBangzip | Stylized Red/Black dragon_baby | Velikonoční vajíčko |
| massive-graphisme | Bewitched | Čarodějnice |
| zhaoqinzzq | hedgehog 3d model | Podzimní vítr a ježek |
| Nathanson | Halloween pumpkin | Dýně |

Host, dudák, poutníci a bílá paní jsou postavy a pohyby z knihovny [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), licence MIT, Copyright (c) 2020 Microsoft (plné znění v `nastroje/lahve/lide/LICENSE-Rocketbox.txt`). Oblečení, dudy a pohyby rukou jsou doplněné ve skriptech v `nastroje/lahve/lide/`. Dudák hraje lidovou Scotland the Brave, zvuk i prstoklad počítá `dudy.py` ze stejných not.

## Lahve na televizi

`lahve/<id>/` má pro každou whisky 7 světel (`zaklad`, `ohen`, `pozadi`, `s1`–`s4`) a stejná světla s prázdnou sklenkou (`p_*`). `js/foto.js` je skládá živě, proto se odlesk po skle hýbe. Whisky bez složky se ukáže jako jednodušší 3D lahev (`js/lahev.js`).

Nová lahev: v `nastroje/lahve/spec.py` jí dej tvar, barvu skla a uzávěr, spusť `etikety.mjs` a `etikety.py` (etiketa) a pak `blender -b --factory-startup -P render.py -- <id>`. Skripty mají cesty podle stroje, na kterém vznikly. Trvá to asi 22 s na RTX 5070. Etikety jsou vlastní návrh, ne kopie značek.
