const fs=require("fs"),D="/home/user/skyrim-argonia/newworld/proposals/issue-166/paper/stealth",P="/home/user/skyrim-argonia/tools/newworld/design_pages/play";const Paper=globalThis.Paper=require(P+"/core.js");require(D+"/stealth.js");
const bands=JSON.parse(require("child_process").execFileSync(process.env.HOME+"/.argonia/venv/bin/python",["-c","import json;from tools.newworld import bands;print(json.dumps(bands.play()))"],{cwd:"/home/user/skyrim-argonia"}));
const g=new Paper.Game(Paper.dungeons.stealth,"health-first",bands);
g.tele("top",[19,10],"S");g.v.bar=1;g.set("irondoor",{barred:null});g.v.told=9;
const bad=()=>g.dead||Object.values(g.s.foes).some(f=>f.map==="top"&&(f.state==="look"||f.state==="hunt"));
const fin=()=>{for(let q=0;q<30&&g.s.act;q++)g.run(60);return !bad()};
const go=(x,y)=>{for(let q=0;q<6&&Math.hypot(g.s.x-x-.5,g.s.y-y-.5)>.5;q++){if(!g.go(x+.5,y+.5,"creep"))return false;if(!fin())return false}return true};
const use=id=>{g.use?0:0;g.fire("use",id);return fin()};
const wait=n=>{for(let t=0;t<n;t++){g.wait(1);if(!fin())return false}return true};
const base=g.snapshot();
const pre=[["use","irondoor"],["go",19,13],["use","irondoor"],["go",22,13]],post=[["go",20,14],["go",21,15],["use","chest"],["go",19,13],["use","irondoor"],["go",19,11],["use","irondoor"]];
const run=l=>{for(const [k,a,b] of l){const ok=k==="go"?go(a,b):k==="w"?wait(1):use(a);if(!ok)return k+a}return ""};
const A=[],leadsAt=()=>{const L=g.s.foes.leader;return L.i%5+"/"+(L.w||0).toFixed(0)};
for(let a=0;a<73;a+=6){g.load(base);if(!wait(a)){A.push(a+":x");continue}const r=run(pre);A.push(a+":"+(r||"ok "+leadsAt()));if(r)continue;const s=g.snapshot(),B=[];for(let b=0;b<40;b++){g.load(s);if(!wait(b))break;const st=leadsAt(),q=run(post);if(!q&&g.holds("list")&&wait(20))B.push(b+"@"+st)}A.push(" -> "+B.join(" "))}
console.log(A.join("\n"));
