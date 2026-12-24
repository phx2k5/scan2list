/* Code 128-B encoder for local, printable Scan2List commands. MIT. */
(() => {
  const patterns = [
    "212222","222122","222221","121223","121322","131222","122213","122312","132212","221213",
    "221312","231212","112232","122132","122231","113222","123122","123221","223211","221132",
    "221231","213212","223112","312131","311222","321122","321221","312212","322112","322211",
    "212123","212321","232121","111323","131123","131321","112313","132113","132311","211313",
    "231113","231311","112133","112331","132131","113123","113321","133121","313121","211331",
    "231131","213113","213311","213131","311123","311321","331121","312113","312311","332111",
    "314111","221411","431111","111224","111422","121124","121421","141122","141221","112214",
    "112412","122114","122411","142112","142211","241211","221114","413111","241112","134111",
    "111242","121142","121241","114212","124112","124211","411212","421112","421211","212141",
    "214121","412121","111143","111341","131141","114113","114311","411113","411311","113141",
    "114131","311141","411131","211412","211214","211232","2331112",
  ];
  function encode(text) {
    if (!/^[\x20-\x7e]+$/.test(text)) throw new Error("Invalid Code 128-B data");
    const values = Array.from(text, c => c.charCodeAt(0) - 32);
    const checksum = (104 + values.reduce((sum, v, i) => sum + v * (i + 1), 0)) % 103;
    return [104, ...values, checksum, 106].map(value => patterns[value]);
  }
  function draw(canvas, entries) {
    const module = 4;
    const quiet = 12 * module;
    const codes = entries.map(([text, label]) => ({text, label, pattern: encode(text)}));
    const width = code => code.pattern.join("").split("").reduce((sum, n) => sum + Number(n), 0) * module;
    const cols = codes.length > 8 ? 2 : 1;
    const cell = Math.max(...codes.map(width)) + 2 * quiet;
    canvas.width = cell * cols;
    canvas.height = Math.ceil(codes.length / cols) * 250;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#000";
    ctx.textAlign = "center";
    for (const [i, code] of codes.entries()) {
      const y = Math.floor(i / cols) * 250;
      const cx = (i % cols) * cell + cell / 2;
      ctx.font = "bold 28px sans-serif";
      ctx.fillText(code.label, cx, y + 34);
      let x = Math.floor(cx - width(code) / 2);
      let black = true;
      for (const n of code.pattern.join("")) {
        const w = Number(n) * module;
        if (black) ctx.fillRect(x, y + 54, w, 130);
        black = !black;
        x += w;
      }
      ctx.font = "22px monospace";
      ctx.fillText(code.text, cx, y + 216);
    }
    return canvas;
  }
  const api = {encode, draw};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.Scan2ListControlCodes = api;
})();
