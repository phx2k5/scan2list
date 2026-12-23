const assert = require("node:assert/strict");
const {encode} = require("../../custom_components/scan2list/www/control-barcodes.js");
// Known Code 128-B example: 'A' = 33; checksum (104 + 33) % 103 = 34.
assert.deepEqual(encode("A"), ["211214", "111323", "131123", "2331112"]);
for (const code of ["S2L-CONSUME", "S2L-RESTOCK", "S2L-LOCK"]) {
  const pattern = encode(code);
  assert.equal(pattern.length, code.length + 3);
  assert.equal(pattern[0], "211214");
  assert.equal(pattern.at(-1), "2331112");
  assert(pattern.slice(0,-1).every(p=>p.length===6 && [...p].reduce((a,b)=>a+Number(b),0)===11));
}
assert.throws(()=>encode("ä"));
console.log("Control barcode encoder passed");
