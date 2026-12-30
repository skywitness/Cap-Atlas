// 檢查 dist 內所有站內連結、錨點與圖片是否存在。用法：node build.mjs && node scripts/check-links.mjs
import fs from 'node:fs'; import path from 'node:path';
const root = path.join(import.meta.dirname, '../dist'), files = []; (function w(d) { for (const f of fs.readdirSync(d, { withFileTypes: true })) f.isDirectory() ? w(path.join(d, f.name)) : f.name.endsWith('.html') && files.push(path.join(d, f.name)); })(root);
const html = Object.fromEntries(files.map(f => [f, fs.readFileSync(f, 'utf8')])), bad = new Set();
for (const f of files) for (const m of html[f].matchAll(/(?:href|src)="([^"]+)"|srcset="([^"]+)"/g)) for (const u of m[1] ? [m[1]] : m[2].split(', ').map(x => x.split(' ')[0])) { if (/^(https?:|data:|mailto:)/.test(u)) continue; const [p, h] = u.split('#'); let t = p ? path.resolve(path.dirname(f), p.split('?')[0]) : f; if (fs.existsSync(t) && fs.statSync(t).isDirectory()) t = path.join(t, 'index.html'); if (!fs.existsSync(t)) bad.add(`${path.relative(root, f)} → ${u}`); else if (h && html[t] && !html[t].includes(`id="${h}"`)) bad.add(`${path.relative(root, f)} → ${u}（沒有這個錨點）`); }
console.log(files.length, '頁'); console.log(bad.size ? [...bad].slice(0, 40).join('\n') : '站內連結全部正常');
