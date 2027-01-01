import { readFileSync,writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const {instance}=await WebAssembly.instantiate(readFileSync(new URL('../web/game.wasm',import.meta.url)),{});
const x=instance.exports, s0=x.start(), f=(s,n)=>x.field(s,n), k=s=>s&((1n<<25n)-1n);
assert.equal(f(s0,0),3);assert.equal(f(s0,1),6);assert.equal(f(s0,7),6);
assert.equal(x.tile(0,0,5,0),1);assert.equal(x.tile(0,2,7,0),6);
assert.equal(f(x.step(s0,4,0),10),1);assert.equal(f(x.step(s0,5,0),10),7);
assert.equal(f(x.step(s0,6,0),10),7);assert.notEqual(x.tile(1,6,2,0),x.tile(1,6,2,1));
function search(seed,goal){
  const q=[[s0,[]]],seen=new Set([k(s0)]);let i=0;
  while(i<q.length){const [s,path]=q[i++];if(goal(s))return {path,state:s};
    for(let cmd=1;cmd<=6;cmd++){const n=x.step(s,cmd,seed),id=k(n);if(goal(n))return {state:n,path:[...path,cmd]};if(!seen.has(id)){seen.add(id);q.push([n,[...path,cmd]])}}
  }
  throw new Error('no path, '+i+' states examined')
}
const paths=[];
for(const seed of [20270102,20270103]){
 const {path,state}=search(seed,s=>f(s,6)===1);assert.equal(f(state,2),0);assert.equal(f(state,3),1);assert.equal(f(state,4),1);assert.equal(f(state,5),1);
 let s=s0,events=[];
 for(const cmd of path){s=x.step(s,cmd,seed);if(f(s,10))events.push(f(s,10))}
 assert.ok(events.includes(4)&&events.includes(5)&&events.includes(6)&&events.includes(8));assert.equal(x.step(state,0,seed),s0);
 paths.push({seed,path,events});console.log('complete seed',seed,'steps',path.length,'events',events);
}
const outOfRange=search(20270102,s=>f(s,10)===10);assert.equal(f(outOfRange.state,5),0);assert.equal(f(outOfRange.state,4),1);console.log('out-of-range spell did not defeat guardian');
const defeat=search(20270102,s=>f(s,7)===0);assert.equal(x.step(defeat.state,0,20270102),s0);console.log('defeat and restart',defeat.path.length);
writeFileSync(new URL('replays.json',import.meta.url),JSON.stringify({paths,defeat:defeat.path},null,2));
