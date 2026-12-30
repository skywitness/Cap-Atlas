import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
// 用首頁島群合成社群分享圖
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1200, height: 630 } }); await p.goto(process.argv[2] || 'http://localhost:8123/');
await p.addStyleTag({ content: `.top,.neat,.scale,.chips,.lede,.depth{display:none!important}.h-hero{height:630px;padding:0!important}.h-hero .wrap.head{position:absolute;left:0;top:26px;z-index:9;display:block;max-width:none;padding:0 46px}.h-hero h1{font-size:46px!important}.chart{width:1010px!important;margin:0!important;position:absolute!important;left:170px;top:92px}` });
await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].slice(0, 30).map(i => i.decode().catch(() => {}))); }); await p.waitForTimeout(500);
await p.screenshot({ path: new URL('../assets/og.jpg', import.meta.url).pathname, type: 'jpeg', quality: 86, clip: { x: 0, y: 0, width: 1200, height: 630 } }); await b.close();
