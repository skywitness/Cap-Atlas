import fs from 'fs';
// 檢查一家公司的資料檔。用法：node scripts/check.mjs apple
const slug=process.argv[2];const d=JSON.parse(fs.readFileSync(new URL(`../data/${slug}.json`,import.meta.url),'utf8'));
const err=[],warn=[];const need=(o,ks,p)=>ks.forEach(k=>{if(o==null||o[k]===undefined)err.push(`${p}.${k} 缺少`)});
need(d,['slug','nameZh','nameEn','legal','ticker','listed','ipo','founded','founders','hq','ceo','tagline','summary','asOf','facts','history','capMilestones','revenueAnnual','latestQuarter','segments','products','people','supply','strengths','risks','recent','sources'],'root');
const used=new Set();const walk=(o,p)=>{if(Array.isArray(o))o.forEach((x,i)=>walk(x,`${p}[${i}]`));else if(o&&typeof o==='object'){for(const k in o){if(k==='src'){if(!Array.isArray(o.src))err.push(p+'.src 要是陣列');else o.src.forEach(s=>{used.add(s);if(!d.sources[s])err.push(`${p}.src 引用了不存在的 ${s}`)})}else if(k!=='sources')walk(o[k],`${p}.${k}`)}}
else if(typeof o==='string'&&/(不僅|值得注意的是|引領未來|扮演.{0,4}關鍵)/.test(o))warn.push(`${p} 套句：${o.slice(0,40)}`)};walk(d,'root');
const rng=(a,n,x,p)=>{if(!Array.isArray(a)||a.length<n||a.length>x)err.push(`${p} 應有 ${n}–${x} 項，現在 ${a?.length}`)};
rng(d.facts,6,6,'facts');rng(d.history.eras,4,5,'eras');rng(d.history.milestones,14,20,'milestones');rng(d.segments,1,3,'segments');rng(d.products,6,9,'products');rng(d.people.points,4,6,'people.points');rng(d.people.leaders,4,7,'leaders');rng(d.supply.upstream,6,12,'upstream');rng(d.supply.downstream,3,7,'downstream');rng(d.supply.steps,4,6,'steps');rng(d.strengths,3,4,'strengths');rng(d.risks,3,5,'risks');rng(d.recent,5,8,'recent');
const kinds=['founding','product','finance','deal','people','policy','infra'];d.history.milestones.forEach((m,i)=>{if(!kinds.includes(m.kind))err.push(`milestones[${i}].kind`);if(!/^\d{4}(-\d\d(-\d\d)?)?$/.test(m.date))err.push(`milestones[${i}].date`)});
const sorted=(a,f,p)=>{for(let i=1;i<a.length;i++)if(f(a[i])<f(a[i-1]))err.push(`${p} 順序錯在 ${i}`)};
sorted(d.history.milestones,m=>m.date,'milestones');sorted(d.capMilestones,m=>m.date,'capMilestones');sorted([...d.recent].reverse(),m=>m.date,'recent(新到舊)');
d.supply.upstream.forEach((u,i)=>{if(!u.tier)err.push(`upstream[${i}].tier 缺少（可自訂分類名稱）`)});
d.revenueAnnual.rows.forEach((r,i)=>{if(typeof r.revenue!=='number')err.push(`rows[${i}].revenue 要是數字`)});
d.segments.forEach((s,i)=>{rng(s.items,2,7,`segments[${i}].items`);const sum=s.items.reduce((a,b)=>a+(b.value||0),0);const row=d.revenueAnnual.rows.find(r=>r.fy===s.period);if(row&&Math.abs(sum-row.revenue)/row.revenue>0.02)warn.push(`segments[${i}] 合計 ${sum.toFixed(1)} 與 ${s.period} 營收 ${row.revenue} 不符，請確認並在 note 說明`)});
d.people.headcount.forEach((h,i)=>{if(!Number.isInteger(h.count))err.push(`headcount[${i}].count`)});
for(const s in d.sources){if(!used.has(s))err.push(`sources.${s} 沒被引用`);if(!/^https?:\/\//.test(d.sources[s].url))err.push(`sources.${s}.url`)}
console.log(err.length?'錯誤：\n'+err.join('\n'):'OK');if(warn.length)console.log('提醒：\n'+warn.join('\n'));
