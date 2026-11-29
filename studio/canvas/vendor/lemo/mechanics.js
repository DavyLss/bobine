// SPDX-FileCopyrightText: 2026 Lemomo (LemoLab)
// SPDX-License-Identifier: MIT
// Adapted excerpts from Lemo-Opuscar, Copyright (c) 2026 SecondFirst Pty Ltd, trading as LemoLab.
// MIT: LICENSE.txt. Extraction and local constants by Bobine; no film, narration or prompts.
const TAU=Math.PI*2;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eio=t=>{t=clamp(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;};
const EXSEQ=['vane','net','cw','boom','head','mast','chain','bellows','base','gauge','crank','big','idler','pinion'];
export function gearPts(cx, cy, T, m, rot = 0) {   // involute approximation: trapezoidal teeth
  const r = m * T / 2, ra = r + m, rf = r - 1.25 * m, p = [];
  for (let i = 0; i < T; i++) {
    const a = rot + i * TAU / T, h = TAU / T;
    const pts = [[rf, -.30], [ra, -.16], [ra, .16], [rf, .30]];
    for (const [rr, fa] of pts) { const aa = a + fa * h; p.push([cx + Math.cos(aa) * rr, cy + Math.sin(aa) * rr]); }
    for (let k = 1; k <= 3; k++) { const aa = a + (.30 + .4 * k / 4) * h; p.push([cx + Math.cos(aa) * rf, cy + Math.sin(aa) * rf]); }
  }
  return p;
}
export function meshAngle(t1, T1, T2, c1, c2) { const phi = Math.atan2(c2[1] - c1[1], c2[0] - c1[0]); return phi + Math.PI - Math.PI / T2 - (t1 - phi) * T1 / T2; }
export function explodeOf(part, E) {
  const i = EXSEQ.indexOf(part); if (i < 0) return 0;
  return eio(clamp((E * (1 + EXSEQ.length * .055) - i * .055) / 1));
}
