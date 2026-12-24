const assert = require("node:assert/strict");
const { parse, format } = require("../../custom_components/scan2list/www/expiry-input.js");
const today = new Date(2026, 11, 24); // 24 Dec 2026
assert.equal(parse("1805", today), "2027-05-18"); // already passed this year -> next year
assert.equal(parse("2812", today), "2026-12-28");
assert.equal(parse("2012", today), "2026-12-20"); // a few days ago still this year
assert.equal(parse("18.5.", today), "2027-05-18");
assert.equal(parse("18.05.2027", today), "2027-05-18");
assert.equal(parse("180527", today), "2027-05-18");
assert.equal(parse("18052027", today), "2027-05-18");
assert.equal(parse("18.5.27", today), "2027-05-18");
assert.equal(parse("2027-05-18", today), "2027-05-18");
assert.equal(parse("3002", today), null);
assert.equal(parse("1813", today), null);
assert.equal(parse("abc", today), null);
assert.equal(parse("", today), null);
assert.equal(parse("185", today), null);
assert.equal(parse("2902", new Date(2027, 0, 5)), null); // 2027 is no leap year
assert.equal(format("2027-05-18"), "18.05.2027");
console.log("Expiry input parser passed");
