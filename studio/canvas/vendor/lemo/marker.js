// SPDX-FileCopyrightText: 2026 Lemomo (LemoLab)
// SPDX-License-Identifier: MIT
// Adapted excerpts, see LICENSE.txt and PROVENANCE.json.
import {clamp,lerp,vnoise,hash,TAU} from './lib.js';
let SEED=1;
function resample(p, step) {                       // flat [x,y,...] → evenly spaced
  const o = [p[0], p[1]]; let carry = 0;
  for (let i = 2; i < p.length; i += 2) {
    const ax = p[i - 2], ay = p[i - 1], bx = p[i], by = p[i + 1], d = Math.hypot(bx - ax, by - ay);
    let s = step - carry;
    while (s <= d) { o.push(ax + (bx - ax) * s / d, ay + (by - ay) * s / d); s += step; }
    carry = d - (s - step);
  }
  const n = p.length; if (Math.hypot(o[o.length - 2] - p[n - 2], o[o.length - 1] - p[n - 1]) > step * .25) o.push(p[n - 2], p[n - 1]);
  return o;
}
function chaikin(p, it = 1) {
  for (let k = 0; k < it; k++) {
    const o = [p[0], p[1]];
    for (let i = 0; i < p.length - 2; i += 2) {
      const ax = p[i], ay = p[i + 1], bx = p[i + 2], by = p[i + 3];
      o.push(ax * .75 + bx * .25, ay * .75 + by * .25, ax * .25 + bx * .75, ay * .25 + by * .75);
    }
    o.push(p[p.length - 2], p[p.length - 1]); p = o;
  }
  return p;
}
export class Stroke {
  // pts: flat world coords. o: {color, w, jitter, wav, seed, over, alpha, kind, speed, smooth}
  constructor(pts, o = {}) {
    this.color = o.color || null; this.w = o.w ?? 9; this.alpha = o.alpha ?? .94;
    this.kind = o.kind || 'line'; this.speed = o.speed; this.seed = o.seed ?? SEED++;
    const step = Math.max(3, this.w * .6);
    let p = resample(o.smooth ? chaikin(pts, o.smooth) : pts, step);
    const J = o.jitter ?? 1, wav = o.wav ?? 220;
    if (J > 0 && p.length > 4) {                   // hand wobble: low-frequency offset along the normal
      const q = p.slice(); let s = 0;
      for (let i = 0; i < p.length; i += 2) {
        const j = Math.min(i, p.length - 4), tx = p[j + 2] - p[j], ty = p[j + 3] - p[j + 1], tl = Math.hypot(tx, ty) || 1;
        if (i) s += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]);
        const off = J * 2.6 * ((vnoise(s / wav + this.seed * 7.31) - .5) * 2 + .45 * (vnoise(s / (wav * .23) + this.seed * 3.1) - .5));
        q[i] = p[i] - ty / tl * off; q[i + 1] = p[i + 1] + tx / tl * off;
      }
      p = q;
    }
    if (o.over && p.length > 4) {                  // overshoot + tiny hook at the end
      const n = p.length, tx = p[n - 2] - p[n - 4], ty = p[n - 1] - p[n - 3], tl = Math.hypot(tx, ty) || 1;
      const hk = (hash(this.seed) - .5) * .5;
      for (let k = 1; k <= 4; k++) {
        const f = o.over * k / 4, a = hk * k / 4;
        p.push(p[n - 2] + (tx / tl * Math.cos(a) - ty / tl * Math.sin(a)) * f, p[n - 1] + (ty / tl * Math.cos(a) + tx / tl * Math.sin(a)) * f);
      }
    }
    this.clip = o.clip || null;
    this.pts = Float32Array.from(p);
    const n = p.length / 2; this.cum = new Float32Array(n);
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < n; i++) {
      if (i) this.cum[i] = this.cum[i - 1] + Math.hypot(p[2 * i] - p[2 * i - 2], p[2 * i + 1] - p[2 * i - 1]);
      x0 = Math.min(x0, p[2 * i]); x1 = Math.max(x1, p[2 * i]); y0 = Math.min(y0, p[2 * i + 1]); y1 = Math.max(y1, p[2 * i + 1]);
    }
    this.len = this.cum[n - 1] || 0.001; this.box = [x0 - this.w, y0 - this.w, x1 + this.w, y1 + this.w];
    this.t0 = 1e9; this.t1 = 1e9;                  // set by Timeline
  }
  at(L) {                                          // point at arc length L
    const c = this.cum, p = this.pts; L = clamp(L, 0, this.len);
    let lo = 0, hi = c.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (c[m] < L) lo = m; else hi = m; }
    const u = (L - c[lo]) / ((c[hi] - c[lo]) || 1);
    return [lerp(p[2 * lo], p[2 * hi], u), lerp(p[2 * lo + 1], p[2 * hi + 1], u)];
  }
  get start() { return [this.pts[0], this.pts[1]]; }
  get end() { const n = this.pts.length; return [this.pts[n - 2], this.pts[n - 1]]; }
  // stroke progress 0..1 at time t (hand speed: slow in, fast middle, slow out)
  prog(t) { if (t <= this.t0) return 0; if (t >= this.t1) return 1; const u = (t - this.t0) / (this.t1 - this.t0); return u - Math.sin(TAU * u) / TAU * .8; }
}
export function ribbon(ctx, s, L, k) {
  const p = s.pts, c = s.cum, n = c.length; if (L <= 0) return;
  let m = n; for (let i = 1; i < n; i++) if (c[i] > L) { m = i + 1; break; }
  const X = new Float32Array(m), Y = new Float32Array(m), H = new Float32Array(m);
  for (let i = 0; i < m; i++) {
    if (i === m - 1 && c[Math.min(i, n - 1)] > L) { const q = s.at(L); X[i] = q[0]; Y[i] = q[1]; }
    else { X[i] = p[2 * i]; Y[i] = p[2 * i + 1]; }
  }
  const w = s.w * k;
  for (let i = 0; i < m; i++) {
    const a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1);
    const th = Math.atan2(Y[b] - Y[a], X[b] - X[a]);
    const d = c[Math.min(i, n - 1)];
    const pr = Math.min(1, .72 + d / (s.w * 2.2)) * (1 - .12 * clamp((d - (s.len - s.w * 2)) / (s.w * 2)));
    H[i] = w * .5 * (.8 + .2 * Math.abs(Math.sin(th - 2.35))) * pr;
  }
  if (m < 2 || s.len < s.w * 1.2) { const r = s.w * .6 * k; ctx.moveTo(X[0] + r, Y[0]); ctx.arc(X[0], Y[0], r, 0, TAU); return; }   // dots
  const nx = new Float32Array(m), ny = new Float32Array(m);
  for (let i = 0; i < m; i++) {
    const a = Math.max(0, i - 1), b = Math.min(m - 1, i + 1); let tx = X[b] - X[a], ty = Y[b] - Y[a]; const tl = Math.hypot(tx, ty) || 1;
    nx[i] = -ty / tl; ny[i] = tx / tl;
  }
  ctx.moveTo(X[0] + nx[0] * H[0], Y[0] + ny[0] * H[0]);
  for (let i = 1; i < m; i++) ctx.lineTo(X[i] + nx[i] * H[i], Y[i] + ny[i] * H[i]);
  const ae = Math.atan2(ny[m - 1], nx[m - 1]); ctx.arc(X[m - 1], Y[m - 1], H[m - 1], ae, ae - Math.PI, true);
  for (let i = m - 2; i >= 0; i--) ctx.lineTo(X[i] - nx[i] * H[i], Y[i] - ny[i] * H[i]);
  const as = Math.atan2(-ny[0], -nx[0]); ctx.arc(X[0], Y[0], H[0], as, as - Math.PI, true);
  ctx.closePath();
}
