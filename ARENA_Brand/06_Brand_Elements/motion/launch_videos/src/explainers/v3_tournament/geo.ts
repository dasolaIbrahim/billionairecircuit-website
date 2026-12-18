// Shapes for video 3: the line-drawn Lagos map, the route the pin takes, curves and keyframes. All pure maths, no
// measuring in the page.

export type P = [number, number];

/** A value at a frame from keys [frame, value], on a monotone cubic (Fritsch-Carlson): speed is continuous through
 * every key and nothing overshoots, so the camera never starts or stops hard. */
export function keys(frame: number, ks: [number, number][]): number {
  const n = ks.length;
  if (frame <= ks[0][0]) return ks[0][1];
  if (frame >= ks[n - 1][0]) return ks[n - 1][1];
  const d = ks.slice(0, -1).map((k, i) => (ks[i + 1][1] - k[1]) / (ks[i + 1][0] - k[0]));
  const m = ks.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2));
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i];
    const s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  // The first and last keys hold: zero speed in and out.
  m[0] = 0; m[n - 1] = 0;
  let i = 0;
  while (frame > ks[i + 1][0]) i++;
  const [x0, y0] = ks[i], [x1, y1] = ks[i + 1];
  const h = x1 - x0, t = (frame - x0) / h;
  const t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * y0 + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * y1 + (t3 - t2) * h * m[i + 1];
}

/** A smooth line through points (centripetal-ish Catmull-Rom), sampled into a polyline with its running length. */
export function spline(pts: P[], per = 24) {
  const out: P[] = [];
  const at = (i: number) => pts[Math.max(0, Math.min(pts.length - 1, i))];
  for (let i = 0; i < pts.length - 1; i++) {
    const [p0, p1, p2, p3] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    for (let s = 0; s < per; s++) {
      const t = s / per, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map(k => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)) as P);
    }
  }
  out.push(pts[pts.length - 1]);
  const len = [0];
  for (let i = 1; i < out.length; i++) len.push(len[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
  /** Where each input point falls along the line, in px. */
  const knots = pts.map((_, i) => len[Math.min(out.length - 1, i * per)]);
  const total = len[len.length - 1];
  const pointAt = (d: number): P => {
    d = Math.max(0, Math.min(total, d));
    let i = 1;
    while (i < len.length - 1 && len[i] < d) i++;
    const f = (d - len[i - 1]) / (len[i] - len[i - 1] || 1);
    return [out[i - 1][0] + (out[i][0] - out[i - 1][0]) * f, out[i - 1][1] + (out[i][1] - out[i - 1][1]) * f];
  };
  const d = 'M' + out.map(p => `${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join(' L');
  return {pts: out, len, total, knots, pointAt, d};
}

// ---------- Lagos, stylised ----------
// Drawn from real positions (lon 3.30 to 3.56 E across x 72 to 1008, lat 6.64 to 6.40 N down y 600 to 1464, 3600 px a
// degree both ways), then simplified: the mainland's lagoon shore, Lagos Island, the Ikoyi-Lekki shore, the Atlantic
// coast, the Third Mainland Bridge and a few main roads. In frame pixels at camera scale 1.

export const AREAS = [
  {name: 'Ikeja', at: [257, 738] as P, label: 'right' as const},
  {name: 'Surulere', at: [245, 1115] as P, label: 'left' as const},
  {name: 'Yaba', at: [330, 1066] as P, label: 'right' as const},
  {name: 'Lekki', at: [792, 1312] as P, label: 'right' as const},
];

/** Water edges and the bridge: full chalk. */
export const SHORE = [
  // the mainland's lagoon shore, Oworonshoki down to Ebute Metta and the harbour
  'M 492 600 C 478 690 458 800 446 900 C 436 990 408 1110 390 1196 C 382 1240 360 1292 322 1326',
  // Lagos Island
  'M 386 1246 C 404 1226 452 1226 472 1246 C 486 1262 474 1292 444 1298 C 410 1304 378 1284 386 1246 Z',
  // the lagoon's south shore: Ikoyi, then Lekki running east
  'M 494 1248 C 560 1232 640 1236 720 1258 C 818 1284 918 1268 1008 1246',
  // the lagoon's north shore, toward Ikorodu
  'M 616 600 C 668 690 800 752 1008 770',
  // the Atlantic coast: Apapa, Victoria Island, the Lekki beaches
  'M 72 1440 C 200 1414 320 1392 446 1374 C 600 1352 800 1356 1008 1334',
];
/** The Third Mainland Bridge, across the water. */
export const BRIDGE = 'M 452 934 C 462 1010 452 1130 418 1238';
/** Main roads: thinner and fainter. */
export const ROADS = [
  'M 257 738 C 280 840 300 960 330 1066',            // Ikorodu Road, Ikeja to Yaba
  'M 150 640 C 200 690 236 716 257 738',             // Agege Motor Road into Ikeja
  'M 257 738 C 330 716 400 700 486 690',             // to the airport road and the shore
  'M 96 1176 C 160 1146 210 1122 245 1115 C 280 1108 306 1094 330 1066', // through Surulere to Yaba
  'M 245 1115 C 236 1010 232 900 257 738',           // Surulere north to Ikeja
  'M 520 1302 C 640 1306 800 1320 1008 1300',        // the Lekki-Epe Expressway
  'M 472 1262 C 492 1276 506 1288 520 1302',         // the Island to Ikoyi
];
/** Smaller streets, faintest of all: enough of the city's grain to read as a place. */
export const STREETS = [
  'M 330 1066 C 345 1140 362 1200 386 1246',   // Herbert Macaulay Way, Yaba to the Island
  'M 245 1115 C 300 1170 340 1222 386 1262',   // Western Avenue
  'M 290 1300 C 330 1282 360 1268 386 1262',   // Apapa Road
  'M 330 1066 C 362 1004 402 962 446 930',     // up to the bridge
  'M 257 738 C 228 830 200 1000 172 1180 C 162 1240 200 1296 290 1300', // Oshodi down to Apapa
  'M 96 600 C 150 650 200 694 257 738',        // the Abeokuta road
  'M 72 980 C 140 1000 192 1046 245 1115',
  'M 72 826 C 140 806 200 772 257 738',
  'M 120 1262 C 190 1240 236 1190 245 1115',
  'M 300 760 C 330 860 380 900 446 900',
  'M 600 1262 L 612 1304', 'M 700 1266 L 708 1310', 'M 812 1282 L 818 1318', 'M 912 1272 L 916 1306', // Lekki's estates
  'M 472 1300 C 500 1330 540 1350 600 1352',   // Victoria Island
  'M 520 1302 C 540 1320 560 1336 600 1352',
];

/** The pin's road trip: Ikeja, down to Surulere, across to Yaba, over the bridge to the Island and along to Lekki. */
export const ROUTE: P[] = [
  [257, 738], [244, 860], [236, 990], [245, 1115],
  [290, 1104], [330, 1066],
  [402, 1062], [430, 1150], [436, 1236], [520, 1272], [660, 1286], [792, 1312],
];
/** Which ROUTE point each area is. */
export const STOP = [0, 3, 5, 11];
