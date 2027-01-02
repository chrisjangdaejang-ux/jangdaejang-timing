/* 운영 화면(calc 31784fa4)의 loadTx 로 옛 모양과 새 모양을 읽어 줄마다 견줌. node RI.js <폴더> <시군구> <해> */
const fs=require('fs'),path=require('path'),D=process.argv[2];const L=require(process.env.RI_W+'/calc/assets/trade-list.js');
(async()=>{const o={};const isR=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(const k of ['house','hrent','comm','bldg','indu','land','villa']){const r={};for(const s of ['old','new']){const f=path.join(D,s,k+'.json.gz');if(!fs.existsSync(f))continue;
 r[s]=await L.loadTx(k,process.argv[3],{idx:{y:{[process.argv[4]]:1},at:'r2'},getBin:async()=>fs.readFileSync(f)});for(const x in L.TXC)delete L.TXC[x];}
 if(!r.old&&!r.new)continue;const a=r.old||[],b=r.new||[];let d=0,e='';for(let i=0;i<Math.max(a.length,b.length);i++)if(!isR(a[i],b[i])){d++;if(!e)e=Object.keys(a[i]||{}).filter(x=>!isR(a[i][x],(b[i]||{})[x])).join(',')}
 o[k]=[a.length,b.length,d,e, isR(L.summary?L.summary(k,a):0,L.summary?L.summary(k,b):0)];}
console.log(JSON.stringify(o));})().catch(e=>{console.log(JSON.stringify({err:String(e.stack).slice(0,300)}))});
