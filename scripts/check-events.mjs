// 檢查大事檔 data/{slug}.events.json（月曆用）。用法：node scripts/check-events.mjs apple
import fs from 'node:fs';
const J = p => JSON.parse(fs.readFileSync(new URL('../data/' + p, import.meta.url), 'utf8')), slug = process.argv[2], P = J('_props.json'), a = J(`${slug}.events.json`), err = [], warn = [];
const KIND = ['財報', '產品', '法律', '人事', '交易', '基礎建設', '政策', '活動'], SURE = ['確定', '預計', '報導'];
if (!Array.isArray(a) || a.length < 3 || a.length > 10) err.push(`要有 3–10 則，現在 ${a?.length}`);
a.forEach((e, i) => { const p = `[${i}] ${e.title ?? ''}`;
  for (const k of ['date', 'title', 'body', 'kind', 'pic', 'sure', 'src']) if (!e[k]) err.push(`${p} 缺 ${k}`);
  if (!/^20(27|28)(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?|-Q[1-4]|-H[12])?$/.test(e.date ?? '')) err.push(`${p} date 格式不對：${e.date}`);
  if (!KIND.includes(e.kind)) err.push(`${p} kind 不可用「${e.kind}」`); if (!SURE.includes(e.sure)) err.push(`${p} sure 不可用「${e.sure}」`); if (!P[e.pic]) err.push(`${p} 沒有「${e.pic}」這個道具`);
  if (!/^https?:\/\//.test(e.src?.url ?? '')) err.push(`${p} src.url`); if (!e.src?.title || !e.src?.publisher) err.push(`${p} src 缺 title 或 publisher`);
  if ([...(e.title ?? '')].length > 26) warn.push(`${p} 標題超過 26 字`); if ([...(e.body ?? '')].length > 80) warn.push(`${p} 內文超過 80 字`); });
if (!a.some?.(e => e.kind === '財報')) err.push('至少要有一則財報日（沒有公開財報的公司除外）');
console.log(slug === 'openai' && err.length === 1 && err[0].startsWith('至少要有一則財報') ? 'OK' : err.length ? '錯誤：\n' + err.join('\n') : 'OK'); if (warn.length) console.log('提醒：\n' + warn.join('\n'));
