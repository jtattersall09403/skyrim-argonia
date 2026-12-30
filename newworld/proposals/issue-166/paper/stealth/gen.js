const fs=require("fs"),D="/home/user/skyrim-argonia/newworld/proposals/issue-166/paper/stealth",P="/home/user/skyrim-argonia/tools/newworld/design_pages/play";const Paper=globalThis.Paper=require(P+"/core.js");require(D+"/stealth.js");
const bands=JSON.parse(require("child_process").execFileSync(process.env.HOME+"/.argonia/venv/bin/python",["-c","import json;from tools.newworld import bands;print(json.dumps(bands.play()))"],{cwd:"/home/user/skyrim-argonia"}));
const g=new Paper.Game(Paper.dungeons.stealth,"health-first",bands),L=[];let log=[];
const fl=()=>{for(const o of g.out)log.push(o.how+": "+o.text);g.out=[]};fl();
const bad=()=>!g.s.won&&(g.dead||(g.modal&&!g.modal.text.startsWith("It's sixteen"))||Object.entries(g.s.foes).some(([i,f])=>f.life>0&&(f.state==="look"||f.state==="hunt")&&f.map===g.s.map));
const one=c=>{const [a,b,p]=c.split(" ");const s=g.s;if(s.won)return true;if(a==="go"){const [x,y]=b.split(",").map(Number);for(let k=0;k<30;k++){if(Math.hypot(s.x-x-.5,s.y-y-.5)<.3)return true;if(!g.go(x+.5,y+.5,p))return false;L.push(c);g.run();fl();if(g.s.won)return true;if(bad())return false}return false}
 if(a==="wait"){g.wait(+b);L.push(c);g.run();fl();return !bad()}
 if(a==="do"){const o=JSON.parse(c.slice(3));g.s.v[o.name]=o.value;L.push(c);return true}
 if(a==="choose"){L.push(c);g.choose(0);fl();return true}
 if(g.s.won)return true;
 for(let k=0;k<20;k++){if(!g.s.met[b]&&!g.foeDef[b]){log.push("not met "+b);return false}if(!g.act(a,b,p))return false;L.push(c);g.run();fl();if(bad())return false;if(g.fired===b+a){g.fired=null;for(let q=0;q<9&&g.s.act;q++){const w=Math.ceil((g.s.act.t||1)*10)/10;g.wait(w);L.push("wait "+w);g.run();fl();if(bad())return false}return true}if(g.modal)return true;if(k>18)return false}};
const of=g.finish.bind(g);g.finish=a=>{g.fired=a.id+a.verb;return of(a)};
const leg=(note,cs,max=140,step=2)=>{L.push("// "+note);const s0=g.snapshot(),n0=L.length,l0=log.length;let r0=g.v;for(let n=0;n<=max;n+=step){g.s=JSON.parse(s0);g.touch();g.dead=null;g.modal=null;g.out=[];L.length=n0;log.length=l0;let left=n,ok=true;const t0=g.s.t;while(ok&&left>.05){L.push("wait "+left);g.wait(left);g.run();fl();ok=!bad();left=Math.round((n-(g.s.t-t0))*10)/10}if(!ok)break;if(cs.every(one)){console.log(note,"after waiting",n,"s at",g.s.t.toFixed(0));return true}if(process.env.WHY&&n<9)console.log("   ",n,"fails at",g.s.x.toFixed(1),g.s.y.toFixed(1),log.slice(-2).join(" | "))}console.log("STUCK",note,log.slice(-4));fs.writeFileSync(D+"/stealth.play.txt",L.join("\n"));process.exit(1)};
L.push("// Fort Blackdoor crept through from end to end, unseen, with nobody touched. Made by trying each stage at every moment of the round and","// keeping the first that works, so every 'wait' is somebody standing behind something solid. Coordinates are the squares of geo.js.");


leg("tree to tree, while he watches the road",["go 15,53 creep"]);leg("the next",["go 15,44 creep"]);leg("to the outside of the ring wall",["go 14,27 creep"]);
leg("over the cord and up the yard to the hatch",['do {"do":"var","name":"cord","value":1}',"go 15,21 creep","go 21,10 creep","use hatch creep"]);
leg("down the chute, back under it, and into the store",["go 8,3 creep","go 8,6 creep","go 4,6 creep","go 4,8 creep","go 7,11 creep"]);
leg("round the stack to the pillar",["go 1,19 creep"]);leg("behind the south stack",["go 5,27 creep"]);leg("along behind it",["go 12,26 creep"]);
leg("into the water, to the pillar",["go 13,27 creep","go 17,24 creep"]);leg("and out at the far side",["go 26,27 creep","go 33,28 creep"]);
leg("the first cell",["go 28,24 creep","go 30,21 creep"]);leg("on to the far cell",["go 30,9 creep"]);leg("the stair foot",["go 35,4 creep"]);
leg("up, and round the backs of the chimneys",["use cellarstair creep","go 28,6 creep"]);
leg("to the dresser, while he fills a bowl",["go 27,11 creep","go 28,14 creep"]);leg("down behind his back to the barrels",["go 29,23 creep"]);
leg("through the door behind him",["go 28,23 creep","go 27,26 creep","go 25,27 creep","go 25,24 creep","go 23,24 creep"]);
leg("from pillar to pillar across the hall, to the cart",["go 22,22 creep","go 14,22 creep","go 14,20 creep"],260);
leg("out to the stable, behind the hay",["go 13,20 creep","go 12,20 creep","go 8,20 creep"]);
leg("behind the man with the fork",["go 2,21 creep","go 2,24 creep"]);
leg("up the stair, over the fourth step",["go 5,27 creep","go 8,27 creep",'do {"do":"var","name":"step","value":1}',"use guardstair creep","go 2,24 creep"]);
leg("over his head, as far as the chimney",["go 4,21 creep","go 4,14 creep"]);leg("and over to the door",["go 13,14 creep","go 14,18 creep"]);
leg("the bunkroom, along the nails",["go 16,20 creep","go 16,21 creep","go 19,21 creep","go 19,24 creep","go 23,24 creep","go 23,20 creep","go 28,20 creep","go 28,23 creep","go 33,23 creep","go 33,18 creep"]);
const leg3=(note,pre,post,mo=100,mi=45,step=3)=>{const s0=g.snapshot(),n0=L.length;const set=(s,n)=>{g.s=JSON.parse(s);g.touch();g.dead=null;g.modal=null;g.out=[];L.length=n};const hold=w=>{let left=w;const t0=g.s.t;while(left>.05){L.push("wait "+left);g.wait(left);g.run();fl();if(bad())return false;left=Math.round((w-(g.s.t-t0))*10)/10}return true};
for(let a=0;a<=mo;a+=step){set(s0,n0);L.push("// "+note);if(!hold(a)){console.log("hold broke",a,g.s.x,g.s.y,log.slice(-3).join(" | "));break}const li=log.length;if(!pre.every(one)){if(process.env.D)console.log(a,"pre fails",g.s.x.toFixed(1),g.s.y.toFixed(1),["sentry1","sentry2","tally","slops"].map(i=>i+" "+g.s.foes[i].x.toFixed(0)+","+g.s.foes[i].y.toFixed(0)+" "+g.s.foes[i].state).join(" "));continue}const s1=g.snapshot(),n1=L.length;for(let b=0;b<=mi;b+=step){set(s1,n1);if(!hold(b)){if(process.env.D)console.log(a,b,"mid hold broke",log.slice(-1));break}if(post.every(one)){fs.writeFileSync("save_"+note.length+".json",g.snapshot());console.log(note,"after waiting",a,"and",b,"s at",g.s.t.toFixed(0));return}}}
console.log("STUCK",note,log.slice(-4));process.exit(1)};
leg3("behind the man with the lamp to the shelves, and out of the window after him",["go 33,14 creep","go 29,9 creep","go 32,6 creep"],["go 33,4 creep","go 38,6 creep","go 40,6 creep"]);
leg("the ledge",["go 40,26 creep","use turret creep"]);
leg3("round the corner of the wall, while both have their backs turned, and behind the crates",["go 35,26 creep","go 35,17 creep","go 33,14 creep"],["go 31,13 creep","go 33,11 creep"],200,30);
leg("the hammer starts: run",["go 28,6 run","use slophole run"]);
leg("up into the strongroom, over the plank",["go 16,10 creep",'do {"do":"var","name":"plank","value":1}',"use strongstair creep","take cuirass creep","go 19,10 creep","look irondoor creep","use irondoor creep"]);
leg3("out behind the east screen, and to the chest and back as he gets up",["use irondoor creep","go 19,13 creep","use irondoor creep","go 22,13 creep"],["go 20,14 creep","go 21,15 creep","use chest creep","go 19,13 creep","use irondoor creep","go 19,11 creep","use irondoor creep"],100,30);
leg("down to the well, and away",["use strongdown creep","go 17,10 creep","use wellmouth creep","choose 1","use outlet creep","go 44,1 creep"]);
fs.writeFileSync(D+"/stealth.play.txt",L.join("\n")+"\n");console.log(g.s.won,g.s.t);fs.writeFileSync("log.txt",log.join("\n"));
