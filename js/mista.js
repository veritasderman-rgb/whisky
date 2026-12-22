// Kde palírna stojí (u značek bez palírny místo původu z karty). [šířka, délka, oblast podrobné mapy, popisek]
const I = 'ostrovy', C = 'cesko', N = 'norsko', J = 'japonsko';
const laph = [55.630, -6.152, I, 'Laphroaig'], ard = [55.6405, -6.108, I, 'Ardbeg'], tal = [57.3026, -6.3563, I, 'Talisker'], tom = [57.295, -3.412, I, 'Tomintoul'], duf = [57.445, -3.127, I, 'Dufftown'], eng = [52.452, .899, I, 'Roudham'], biv = [69.6, 20.35, N, 'Lyngen'];
export default {
  'caol-ila-moch': [55.854, -6.110, I, 'Caol Ila'], 'laphroaig-oak-select': laph, 'laphroaig-10': laph, 'laphroaig-quarter-cask': laph, 'lagavulin-16': [55.6356, -6.126, I, 'Lagavulin'],
  'ardbeg-wee-beastie-5': ard, 'ardbeg-an-oa': ard, 'port-charlotte-10': [55.766, -6.3617, I, 'Bruichladdich'], 'bunnahabhain-cruach-mhona': [55.883, -6.1263, I, 'Bunnahabhain'],
  'talisker-10': tal, 'talisker-skye': tal, 'highland-park-12': [58.9691, -2.955, I, 'Kirkwall'], 'kilkerran-12': [55.4268, -5.609, I, 'Campbeltown'],
  'the-macallan-12-double-cask': [57.484, -3.207, I, 'The Macallan'], 'aberlour-casg-annamh': [57.467, -3.229, I, 'Aberlour'], 'glenallachie-12': [57.458, -3.249, I, 'GlenAllachie'], 'glenfiddich-15-solera': [57.4547, -3.1285, I, 'Glenfiddich'],
  'tomintoul-tlath': tom, 'tomintoul-16': tom, 'tomintoul-peaty-tang': tom, 'tomintoul-tarn': tom, 'tomintoul-tundra': tom, 'monkey-shoulder-original': duf, 'monkey-shoulder-smokey-monkey': duf,
  'glengoyne': [56.0137, -4.3637, I, 'Glengoyne'], 'glenglassaugh-revival': [57.685, -2.73, I, 'Portsoy'],
  'ballantines-finest': [55.9533, -3.1883, I, 'Edinburgh'], 'johnnie-walker-black-label-12': [55.6117, -4.4957, I, 'Kilmarnock'], 'chivas-regal-18-gold-signature': [57.1497, -2.0943, I, 'Aberdeen'], 'dewars-21-double-double': [56.395, -3.431, I, 'Perth'],
  'tullamore-d-e-w': [53.274, -7.489, I, 'Tullamore'], 'jameson-black-barrel': [51.9143, -8.165, I, 'Midleton'], 'proper-no-twelve': [53.326, -6.313, I, 'Dublin'], 'connemara-peated': [54.017, -6.213, I, 'Cooley'],
  'the-english-smokey': eng, 'the-english-sherry-cask': eng, 'bivrost-yggdrasil-2026': biv, 'bivrost-seidr-2026': biv,
  'kavalan-king-car-conductor': [24.726, 121.689, 'tchajwan', 'Kavalan'], 'mh-christmas-treat': [32.054, 34.766, 'izrael', 'Tel Aviv'],
  'nikka-from-the-barrel': [43.19, 140.788, J, 'Yoichi'], 'tenjaku-blended': [35.55, 138.75, J, 'pohoří Misaka'],
  'svachs-old-well-honeywine': [48.84, 14.35, C, 'Svachovka'], 'trebitsch-rum-finish': [49.2149, 15.8817, C, 'Třebíč'], 'stouted-czech-single-malt': [49.594, 17.123, C, 'Těšetice'],
};
export const ODKUD = [49.8, 15.5];
export const MESTA = [['Glasgow', 55.861, -4.25], ['Edinburgh', 55.953, -3.188], ['Inverness', 57.478, -4.225], ['Aberdeen', 57.15, -2.094], ['Londýn', 51.507, -.128], ['Norwich', 52.63, 1.297], ['Dublin', 53.35, -6.26], ['Belfast', 54.597, -5.93], ['Cork', 51.898, -8.475], ['Tromsø', 69.649, 18.956], ['Praha', 50.088, 14.42], ['Brno', 49.195, 16.608], ['Vídeň', 48.208, 16.373], ['Tchaj-pej', 25.033, 121.565], ['Sapporo', 43.062, 141.354], ['Tokio', 35.677, 139.76], ['Haifa', 32.794, 34.99]];
