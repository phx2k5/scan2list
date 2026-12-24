/* Quick best-before input: "1805" -> 18 May. Own code, MIT. */
(() => {
  const pad = (n) => String(n).padStart(2, "0");
  function valid(y, m, d) {
    const date = new Date(Date.UTC(y, m - 1, d));
    return date.getUTCFullYear() === y && date.getUTCMonth() === m - 1 && date.getUTCDate() === d;
  }
  /* Returns "YYYY-MM-DD" or null. Without a year the next sensible one is used. */
  function parse(text, today = new Date()) {
    const raw = String(text || "").trim();
    if (!raw) return null;
    let m = raw.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
    let day, month, year;
    if (m) {
      [year, month, day] = [Number(m[1]), Number(m[2]), Number(m[3])];
    } else {
      const parts = raw.split(/[.\-/\s]+/).filter(Boolean);
      if (parts.length >= 2) {
        day = Number(parts[0]);
        month = Number(parts[1]);
        if (parts[2] !== undefined) year = Number(parts[2]);
      } else if (/^\d+$/.test(raw)) {
        if (raw.length === 4) { day = Number(raw.slice(0, 2)); month = Number(raw.slice(2)); }
        else if (raw.length === 6) { day = Number(raw.slice(0, 2)); month = Number(raw.slice(2, 4)); year = Number(raw.slice(4)); }
        else if (raw.length === 8) { day = Number(raw.slice(0, 2)); month = Number(raw.slice(2, 4)); year = Number(raw.slice(4)); }
        else return null;
      } else return null;
    }
    if (![day, month].every(Number.isInteger)) return null;
    if (year !== undefined) {
      if (!Number.isInteger(year)) return null;
      if (year < 100) year += 2000;
    } else {
      const base = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
      year = today.getFullYear();
      if (valid(year, month, day) && Date.UTC(year, month - 1, day) < base - 31 * 86400000) year += 1;
    }
    if (year < 2000 || year > 2100 || !valid(year, month, day)) return null;
    return `${year}-${pad(month)}-${pad(day)}`;
  }
  function format(iso) {
    const m = String(iso || "").match(/^(\d{4})-(\d{2})-(\d{2})$/);
    return m ? `${m[3]}.${m[2]}.${m[1]}` : "";
  }
  const api = { parse, format };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.Scan2ListExpiry = api;
})();
