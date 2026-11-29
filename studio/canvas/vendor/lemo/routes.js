// SPDX-FileCopyrightText: 2026 Lemomo (LemoLab)
// SPDX-License-Identifier: MIT
// Adapted excerpts, see LICENSE.txt and PROVENANCE.json.
import {clamp,lerp} from './lib.js';
export function rounded(pts, r) { // dense polyline with circular fillets at corners (world units)
  const P = pts.filter((q, i) => { if (i === 0 || i === pts.length - 1) return true; const a = pts[i - 1], b = pts[i + 1];
    return Math.abs((q[0] - a[0]) * (b[1] - q[1]) - (q[1] - a[1]) * (b[0] - q[0])) > 1e-6; });
  const out = [P[0]];
  for (let i = 1; i < P.length - 1; i++) {
    const [ax, ay] = P[i - 1], [bx, by] = P[i], [cx, cy] = P[i + 1];
    let ux = ax - bx, uy = ay - by, vx = cx - bx, vy = cy - by;
    const lu = Math.hypot(ux, uy), lv = Math.hypot(vx, vy); ux /= lu; uy /= lu; vx /= lv; vy /= lv;
    const ang = Math.acos(clamp(ux * vx + uy * vy, -1, 1));
    const tlen = Math.min(r / Math.tan(ang / 2), lu * .45, lv * .45), rr = tlen * Math.tan(ang / 2);
    const p1 = [bx + ux * tlen, by + uy * tlen], p2 = [bx + vx * tlen, by + vy * tlen];
    const bis = [ux + vx, uy + vy], bl = Math.hypot(...bis), d = rr / Math.sin(ang / 2);
    const ox = bx + bis[0] / bl * d, oy = by + bis[1] / bl * d;
    let a1 = Math.atan2(p1[1] - oy, p1[0] - ox), a2 = Math.atan2(p2[1] - oy, p2[0] - ox);
    let da = a2 - a1; while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
    out.push(p1); for (let k = 1; k < 12; k++) { const a = a1 + da * k / 12; out.push([ox + Math.cos(a) * rr, oy + Math.sin(a) * rr]); } out.push(p2);
  }
  out.push(P[P.length - 1]);
  const L = [0]; for (let i = 1; i < out.length; i++) L.push(L[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
  return { p: out, L, total: L[L.length - 1] };
}
export function pointAt(path, len) {
  const { p, L } = path; if (len <= 0) return p[0]; if (len >= path.total) return p[p.length - 1];
  let lo = 0, hi = L.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (L[m] < len) lo = m; else hi = m; }
  const f = (len - L[lo]) / (L[hi] - L[lo] || 1); return [lerp(p[lo][0], p[hi][0], f), lerp(p[lo][1], p[hi][1], f)];
}
export function dirAt(path, len) { const a = pointAt(path, len - 2), b = pointAt(path, len + 2); return Math.atan2(b[1] - a[1], b[0] - a[0]); }
export function subPath(c, path, a, b) { // trace the part [a, b] of a path into the current context path
  if (b < a) [a, b] = [b, a]; if (b - a < .01) return false;
  const { p, L } = path; const s = pointAt(path, a); c.moveTo(s[0], s[1]);
  for (let i = 1; i < p.length; i++) { if (L[i] <= a) continue; if (L[i] >= b) break; c.lineTo(p[i][0], p[i][1]); }
  const e = pointAt(path, b); c.lineTo(e[0], e[1]); return true;
}
