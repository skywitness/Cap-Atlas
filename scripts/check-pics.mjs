// 檢查配圖檔 data/{slug}.pics.json：每一段文字配哪個 3D 道具（名稱見 data/_props.json）。用法：node scripts/check-pics.mjs apple
import fs from 'node:fs';
const J = p => JSON.parse(fs.readFileSync(new URL('../data/' + p, import.meta.url), 'utf8')), slug = process.argv[2], P = J('_props.json'), p = J(`${slug}.pics.json`), a = J(`${slug}.json`), x = J(`${slug}.ext.json`), err = [], warn = [];
const L = { eras: a.history.eras, products: a.products, milestones: a.history.milestones, strengths: a.strengths, risks: a.risks, recent: a.recent, points: a.people.points, upstream: a.supply.upstream, downstream: a.supply.downstream, steps: a.supply.steps, competitors: x.competitors, deals: x.deals, faq: x.faq, trivia: x.trivia, footprint: x.footprint.items, benefits: x.benefits.items, sites: x.sites.items };
for (const [k, list] of Object.entries(L)) {
  const v = p[k]; if (!Array.isArray(v) || v.length !== list.length) { err.push(`${k} 要有 ${list.length} 項，現在 ${v?.length}`); continue; }
  const cnt = {}; v.forEach((q, i) => { const multi = k === 'eras' || k === 'products', arr = multi ? q : [q]; if (multi && !Array.isArray(q)) return err.push(`${k}[${i}] 要是陣列`); if (k === 'eras' && (q.length < 2 || q.length > 4)) err.push(`eras[${i}] 要 2–4 個`); if (k === 'products' && (q.length < 1 || q.length > 2)) err.push(`products[${i}] 要 1–2 個`); for (const n of arr) { if (typeof n !== 'string' || !P[n]) err.push(`${k}[${i}] 沒有「${n}」這個道具`); } cnt[arr[0]] = (cnt[arr[0]] ?? 0) + 1; });
  for (const [n, c] of Object.entries(cnt)) if (c > Math.max(2, list.length / 5)) warn.push(`${k} 裡「${n}」用了 ${c} 次，請換一些`);
}
console.log(err.length ? '錯誤：\n' + err.join('\n') : 'OK'); if (warn.length) console.log('提醒：\n' + warn.join('\n'));
