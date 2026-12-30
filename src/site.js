(() => {
  const $ = (s, r = document) => [...r.querySelectorAll(s)];
  // 提示框
  const tip = document.createElement('div'); tip.id = 'tip'; tip.setAttribute('role', 'status'); document.body.append(tip);
  const show = (el, x, y) => { tip.textContent = el.dataset.tip; tip.classList.add('on'); const r = tip.getBoundingClientRect(); tip.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, x - r.width / 2)) + 'px'; tip.style.top = (y - r.height - 14 < 8 ? y + 18 : y - r.height - 14) + 'px'; };
  addEventListener('pointermove', e => { const el = e.target.closest?.('[data-tip]'); el ? show(el, e.clientX, e.clientY) : tip.classList.remove('on'); });
  addEventListener('focusin', e => { const el = e.target.closest?.('[data-tip]'); if (!el) return tip.classList.remove('on'); const r = el.getBoundingClientRect(); show(el, r.left + r.width / 2, r.top + 20); });
  addEventListener('scroll', () => tip.classList.remove('on'), { passive: true });
  // 分頁
  $('[role=tablist]').forEach(tl => { const bs = $('[role=tab]', tl); const pick = b => { bs.forEach(x => { const on = x === b; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = !on; }); tl.dispatchEvent(new CustomEvent('pick', { detail: b.dataset.k })); };
    bs.forEach((b, i) => { b.onclick = () => pick(b); b.onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const n = bs[(i + d + bs.length) % bs.length]; n.focus(); pick(n); } }; }); });
  // 拆解圖編號連動
  $('.plist li[data-p]').forEach(li => { const d = document.getElementById(li.dataset.p); if (!d) return; const s = on => () => d.classList.toggle('on', on); li.onpointerenter = s(true); li.onpointerleave = s(false); d.onpointerenter = () => { d.classList.add('on'); }; d.onpointerleave = s(false); });
  // 章節導覽
  const links = $('.subnav a'); if (links.length) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.forEach(a => { const on = a.hash === '#' + e.target.id; a.classList.toggle('on', on); if (on) { const p = a.parentElement; p.scrollTo({ left: a.offsetLeft - p.clientWidth / 2 + a.clientWidth / 2, behavior: 'auto' }); } }); }), { rootMargin: '-30% 0px -65% 0px' }); links.forEach(a => { const t = document.querySelector(a.hash); t && io.observe(t); }); }
  // 產業篩選（首頁島群、排名、比較頁共用）
  let ind = ''; const setInd = v => { ind = v; $('.chips button').forEach(b => b.setAttribute('aria-pressed', b.dataset.ind === v)); $('[data-i]').forEach(e => { const off = !!v && e.dataset.i !== v; e.classList.toggle('off', off); if (e.classList.contains('isle')) e.toggleAttribute('inert', off); }); dispatchEvent(new CustomEvent('ind')); };
  $('.chips button').forEach(b => b.onclick = () => setInd(b.dataset.ind));
  // 比較頁
  const box = document.getElementById('cmp'); if (box) { const M = JSON.parse(document.getElementById('cmp-data').textContent); let cur = 'revenue'; const draw = k => { cur = k; const m = M.metrics[k]; const rows = M.rows.filter(r => !ind || r.ind === ind).map(r => ({ ...r, v: r.vals[k], t: r.txt[k] })).sort((a, b) => (b.v ?? -1e99) - (a.v ?? -1e99)); const max = Math.max(...rows.map(r => r.v ?? 0));
      document.getElementById('cmp-note').textContent = m.note; box.replaceChildren(...rows.map(r => { const d = document.createElement('div'); d.className = 'bar'; d.style.setProperty('--mark', r.mark); d.dataset.tip = `${r.name}\n${m.label}：${r.t}\n${r.tip[k] || ''}`.trim(); const l = document.createElement('div'); l.className = 'l'; const a = document.createElement('a'); a.href = r.href; a.textContent = r.name; l.append(a); const t = document.createElement('div'); t.className = 't'; const i = document.createElement('i'); i.style.width = r.v > 0 ? `calc((100% - 120px) * ${r.v / max})` : '2px'; const b = document.createElement('b'); b.textContent = r.t; if (r.v == null || r.v < 0) b.className = 'na'; t.append(i, b); d.append(l, t); return d; })); };
    document.getElementById('cmp-tabs').addEventListener('pick', e => draw(e.detail)); addEventListener('ind', () => draw(cur)); draw(cur); }
})();
