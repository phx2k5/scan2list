const assert = require("node:assert/strict");
const { categoryOrder, groupItems } = require("../../custom_components/scan2list/www/scan2list-shopping-card.js");
const item = (summary, uid, status = "needs_action") => ({summary, uid, status});
const items = [item("Milch","1"), item("Rinti Hundefutter","2"), item("Brot","3"),
  item("Mystery","4"),item("MILCH","5"),item("Done","6","completed"),item("same","7")];
const products = [
  {shopping_names:["Milch"],category:"dairy"},
  {shopping_names:["Hundefutter","Rinti Hundefutter"],category:"pet"},
  {shopping_names:["Brot"],category:"bakery"},
  {shopping_names:["same"],category:"pet"},
  {shopping_names:["same"],category:"other"},
];
assert.deepEqual(categoryOrder(["frozen","frozen","bogus"]).slice(0,2), ["frozen","fruit_veg"]);
assert.equal(categoryOrder([]).length, 12);
assert.deepEqual(groupItems(items,products,["pet","dairy"]).map(([c, rows])=>[c,rows.map(r=>r.uid)]),
  [["pet",["2"]],["dairy",["1","5"]],["bakery",["3"]],["",["4","7"]]]);
assert.deepEqual(groupItems([item("same","7")],[{shopping_names:["same"],category:"pet"},
  {shopping_names:["same"],category:null}],[])[0][0],"");
assert.deepEqual(groupItems([],products,[]),[]);
console.log("Shopping card grouping: all assertions passed");
