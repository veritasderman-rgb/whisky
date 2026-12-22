# Whisky večer

Portál k domácí sbírce whisky. Čistý web bez sestavování: stačí ho nahrát na libovolný hosting (Vercel, GitHub Pages).

| Stránka | K čemu je |
|---|---|
| `index.html` | ovládání na počítači: sbírka, ochutnávky, hudba, hlasitost |
| `tv.html` | scéna pro televizi (Chromecast přes „Odeslat kartu“, nebo HDMI) |
| `katalog.html` | katalog karet pro iPad, po přidání na plochu funguje i offline |

Ovládání a scéna se domlouvají přes `BroadcastChannel`, musí proto běžet **ve stejném Chromu na stejném počítači**.
Videa a hudba z YouTube potřebují adresu `http(s)://`. Otevření souboru z disku nestačí. Lokálně: `python3 -m http.server` a `http://localhost:8000`.

## Přidat lahev

Do `data/whisky.js` přidej položku do pole `whisky`:

- `id` jedinečné, malými písmeny s pomlčkami
- `smoke` 0 až 3 (kouř kolem lahve a filtr), `shape` `tall`, `round`, `broad` nebo `flask`, `tint` barva whisky (jen pro kresbu)
- `video` buď `null`, nebo `{ yt, sec, exact, title }`; jen z kanálu Alkohol.cz, `exact: false` = příbuzná whisky

Po větší změně zvyš verzi `whisky-v1` v `sw.js`.

## Klávesy ve scéně

šipky nebo mezerník = kroky degustace, `V` = video, `J` nebo `Esc` = zpět k jazzu

Lahve jsou vlastní 3D kresby s vlastní etiketou, ne fotografie výrobků. Písma EB Garamond a Cormorant Garamond (SIL OFL), 3D knihovna three.js (MIT).
