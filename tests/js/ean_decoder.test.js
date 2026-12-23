const E = require("../../custom_components/scan2list/www/ean-decoder.js");
const L = ["0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"];
const R = L.map(s=>[...s].map(c=>c==="0"?"1":"0").join(""));
const G = R.map(s=>[...s].reverse().join(""));
const P = ["LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"];
function ck(d){let s=0;for(let i=0;i<d.length;i++)s+=d[d.length-1-i]*(i%2===0?3:1);return (10-s%10)%10;}
function bits(code){
  if(code.length===13){const f=+code[0];const l=[...code.slice(1,7)].map((c,i)=>(P[f][i]==="L"?L:G)[+c]).join("");const r=[...code.slice(7)].map(c=>R[+c]).join("");return "101"+l+"01010"+r+"101";}
  const l=[...code.slice(0,4)].map(c=>L[+c]).join("");const r=[...code.slice(4)].map(c=>R[+c]).join("");return "101"+l+"01010"+r+"101";
}
let seed=1;const rnd=()=>{seed=(seed*1664525+1013904223)%4294967296;return seed/4294967296;};
function render(code,mod,{noise=20,blur=1,grad=40,rev=false,margin=12}={}){
  let b="0".repeat(margin)+bits(code)+"0".repeat(margin);
  const n=Math.round(b.length*mod)+20;const off=10+rnd()*3;
  const g=new Float32Array(n);
  for(let x=0;x<n;x++){ // box-sampled area coverage
    const a=(x-off)/mod,c=(x+1-off)/mod;let cov=0;
    for(let k=Math.floor(a);k<Math.ceil(c);k++){if(k<0||k>=b.length)continue;if(b[k]==="1"){cov+=Math.min(c,k+1)-Math.max(a,k);}}
    cov/=(c-a);g[x]=235-cov*190;
  }
  const o=new Float32Array(n);
  for(let x=0;x<n;x++){let s=0,w=0;for(let k=-blur;k<=blur;k++){const j=Math.min(n-1,Math.max(0,x+k));s+=g[j];w++;}o[x]=s/w-grad*(x/n)+(rnd()-0.5)*noise*2;}
  return rev?o.reverse():o;
}
const codes13=[],codes8=[];
for(let i=0;i<40;i++){let d=Array.from({length:12},()=>Math.floor(rnd()*10));codes13.push(d.join("")+ck(d));}
for(let i=0;i<15;i++){let d=Array.from({length:7},()=>Math.floor(rnd()*10));codes8.push(d.join("")+ck(d));}
codes13.push("4000417025005","4006381333931","0012345678905");codes8.push("40084107","96385074");
let ok=0,total=0,fails=[];
for(const mod of [3,3.5,4.5,6]){
  for(const code of [...codes13,...codes8]){
    for(const rev of [false,true]){
      total++;
      const hit=E.decodeRow(render(code,mod,{rev,blur:1}));
      if(hit&&hit.code===code)ok++;else fails.push([mod,code,rev,hit&&hit.code]);
    }
  }
}
console.log(`decoded ${ok}/${total}`);
console.log("fails by mod:",JSON.stringify(fails.reduce((a,f)=>(a[f[0]]=(a[f[0]]||0)+1,a),{})));
console.log("sample fails",fails.slice(0,4));
if(fails.length){console.error("FAIL: decoder missed codes");process.exitCode=1;}
// false positives: noise rows and wrong data
let fp=0;for(let i=0;i<3000;i++){const n=400;const g=new Float32Array(n).map(()=>rnd()*255);const h=E.decodeRow(g);if(h)fp++;}
console.log("false positives on random noise:",fp,"/3000");
if(fp>10){console.error("FAIL: too many false positives");process.exitCode=1;}
// corrupted checksum must be rejected
const bad="4000417025006";const rejected=E.decodeRow(render(bad,3))===null;console.log("bad checksum rejected:",rejected);
if(!rejected){console.error("FAIL: bad checksum accepted");process.exitCode=1;}
