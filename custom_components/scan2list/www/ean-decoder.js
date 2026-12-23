/* Own EAN-13 / EAN-8 / UPC-A decoder for camera frames (no libraries).
 * Works on grayscale rows; used when the browser has no BarcodeDetector. */
(function (root) {
  "use strict";
  const L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"];
  const R = L.map((s) => [...s].map((c) => (c === "0" ? "1" : "0")).join(""));
  const G = R.map((s) => [...s].reverse().join(""));
  const PARITY = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"];

  function runWidths(bits) {
    const out = [];
    let run = 1;
    for (let i = 1; i < bits.length; i++) {
      if (bits[i] === bits[i - 1]) run++;
      else {
        out.push(run);
        run = 1;
      }
    }
    out.push(run);
    return out;
  }
  const TL = L.map(runWidths);
  const TG = G.map(runWidths);
  const TR = R.map(runWidths);

  // Best digit for four measured run widths
  function matchDigit(quad, tables) {
    const total = quad[0] + quad[1] + quad[2] + quad[3];
    let best = null;
    for (const [type, table] of tables) {
      for (let d = 0; d < 10; d++) {
        let err = 0;
        for (let i = 0; i < 4; i++) {
          const diff = (quad[i] * 7) / total - table[d][i];
          err += diff * diff;
        }
        if (best === null || err < best.err) best = { digit: d, type, err };
      }
    }
    return best;
  }

  function checksumOk(code) {
    const digits = [...code].map(Number);
    const check = digits.pop();
    let sum = 0;
    for (let i = 0; i < digits.length; i++) {
      sum += digits[digits.length - 1 - i] * (i % 2 === 0 ? 3 : 1);
    }
    return (10 - (sum % 10)) % 10 === check;
  }

  function nearEqual(widths, unit, tol) {
    return widths.every((w) => Math.abs(w - unit) <= unit * tol);
  }

  // runs: alternating run lengths; runs[i] is a bar (black) at a start guard
  function decodeAt(runs, i) {
    const a = runs[i], b = runs[i + 1], c = runs[i + 2];
    const unit = (a + b + c) / 3;
    if (!nearEqual([a, b, c], unit, 0.5)) return null;
    if (i > 0 && runs[i - 1] < unit * 2.5) return null;

    for (const digitsPerSide of [6, 4]) {
      const need = 3 + digitsPerSide * 4 + 5 + digitsPerSide * 4 + 3;
      if (i + need > runs.length) continue;
      const left = [];
      const parity = [];
      let err = 0;
      let ok = true;
      const leftTables = digitsPerSide === 6 ? [["L", TL], ["G", TG]] : [["L", TL]];
      for (let k = 0; k < digitsPerSide && ok; k++) {
        const p = i + 3 + k * 4;
        const quad = runs.slice(p, p + 4);
        const total = quad[0] + quad[1] + quad[2] + quad[3];
        if (total < unit * 4.5 || total > unit * 9.5) { ok = false; break; }
        const m = matchDigit(quad, leftTables);
        left.push(m.digit);
        parity.push(m.type);
        err += m.err;
      }
      if (!ok) continue;
      const mid = i + 3 + digitsPerSide * 4;
      const midRuns = runs.slice(mid, mid + 5);
      if (!nearEqual(midRuns, unit, 0.55)) continue;
      const right = [];
      for (let k = 0; k < digitsPerSide && ok; k++) {
        const p = mid + 5 + k * 4;
        const quad = runs.slice(p, p + 4);
        const total = quad[0] + quad[1] + quad[2] + quad[3];
        if (total < unit * 4.5 || total > unit * 9.5) { ok = false; break; }
        const m = matchDigit(quad, [["R", TR]]);
        right.push(m.digit);
        err += m.err;
      }
      if (!ok) continue;
      let code;
      if (digitsPerSide === 6) {
        const first = PARITY.indexOf(parity.join(""));
        if (first < 0) continue;
        code = String(first) + left.join("") + right.join("");
      } else {
        code = left.join("") + right.join("");
      }
      if (!checksumOk(code)) continue;
      return { code, err: err / (digitsPerSide * 2) };
    }
    return null;
  }

  // Sub-pixel runs from the edges (strongest slope), independent of contrast
  function rowToRuns(gray) {
    const n = gray.length;
    if (n < 40) return { runs: [], colors: [] };
    const smooth = new Float32Array(n);
    for (let x = 0; x < n; x++) {
      smooth[x] = (gray[Math.max(0, x - 1)] + gray[x] + gray[Math.min(n - 1, x + 1)]) / 3;
    }
    const slope = new Float32Array(n);
    let peak = 0;
    for (let x = 1; x < n - 1; x++) {
      slope[x] = smooth[x + 1] - smooth[x - 1];
      peak = Math.max(peak, Math.abs(slope[x]));
    }
    const thr = Math.max(8, peak * 0.25);
    const edges = []; // {pos, dark}: dark = changes to a bar
    for (let x = 2; x < n - 2; x++) {
      const v = Math.abs(slope[x]);
      if (v < thr || v < Math.abs(slope[x - 1]) || v <= Math.abs(slope[x + 1])) continue;
      const l = Math.abs(slope[x - 1]);
      const r = Math.abs(slope[x + 1]);
      const denom = l - 2 * v + r;
      const shift = denom === 0 ? 0 : (0.5 * (l - r)) / denom;
      const edge = { pos: x + shift, dark: slope[x] < 0, v };
      const last = edges[edges.length - 1];
      if (last && last.dark === edge.dark) {
        if (edge.v > last.v) edges[edges.length - 1] = edge; // keep the stronger
      } else {
        edges.push(edge);
      }
    }
    if (edges.length < 4) return { runs: [], colors: [] };
    const bounds = [0, ...edges.map((e) => e.pos), n];
    const runs = [];
    const colors = [];
    for (let j = 0; j + 1 < bounds.length; j++) {
      runs.push(bounds[j + 1] - bounds[j]);
      // run j follows edge j-1; the run before the first edge is the opposite colour
      const dark = j === 0 ? !edges[0].dark : edges[j - 1].dark;
      colors.push(dark ? 1 : 0);
    }
    return { runs, colors };
  }

  function decodeRow(gray) {
    let best = null;
    const fwd = rowToRuns(gray);
    const variants = [fwd, { runs: fwd.runs.slice().reverse(), colors: fwd.colors.slice().reverse() }];
    for (const { runs, colors } of variants) {
      for (let i = 0; i + 2 < runs.length; i++) {
        if (colors[i] !== 1) continue;
        const hit = decodeAt(runs, i);
        if (hit && (best === null || hit.err < best.err)) best = hit;
      }
    }
    return best;
  }

  // imageData: {data: RGBA, width, height}; returns the best code or null
  function decodeImage(imageData, rowCount) {
    const { data, width, height } = imageData;
    const rows = rowCount || 15;
    let best = null;
    for (let r = 0; r < rows; r++) {
      const y = Math.min(height - 1, Math.floor(height * (0.25 + (0.5 * r) / Math.max(1, rows - 1))));
      const gray = new Float32Array(width);
      for (let x = 0; x < width; x++) {
        const p = (y * width + x) * 4;
        gray[x] = 0.299 * data[p] + 0.587 * data[p + 1] + 0.114 * data[p + 2];
      }
      const hit = decodeRow(gray);
      if (hit && (best === null || hit.err < best.err)) best = hit;
    }
    return best ? best.code : null;
  }

  const api = { decodeRow, decodeImage, checksumOk };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.Scan2ListEan = api;
})(typeof window !== "undefined" ? window : globalThis);
