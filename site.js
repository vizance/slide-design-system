const $ = (q, e = document) => e.querySelector(q), $$ = (q, e = document) => [...e.querySelectorAll(q)], root = document.documentElement;

// 縮圖跟著寬度縮放
const ro = new ResizeObserver(es => es.forEach(e => e.target.style.setProperty('--k', e.contentRect.width / 1920)));
$$('.sl').forEach(e => ro.observe(e));

// 分層：網址的 # 決定打開到哪一層，其他都收起來
const L1 = $('#L1'), R1 = $('#R1');
const only = (q, keep) => $$(q).forEach(e => e.hidden = e !== keep);
const mark = (a, on, v) => on ? a.setAttribute('aria-current', v) : a.removeAttribute('aria-current');
const pick = (box, id) => $$('.tile', box).forEach(a => mark(a, a.hash === '#' + id, 'true'));
function go(h) {
  const e = document.getElementById(h);
  const rule = e?.matches('.rule') ? e : null, inRules = h === 'rules' || !!rule;
  const fig = e?.closest('.v'), mod = e?.closest('.mod');
  const chain = [], steps = [];   // 從最外面一路走到目前這一層
  for (let g = mod ? document.getElementById(mod.dataset.g) : e?.matches('.layer[id^=g]') ? e : null; g; g = document.getElementById(g.dataset.p)) chain.unshift(g);
  steps.push(...chain.map(g => g.id)); if (mod) steps.push(mod.id);
  const clu = mod && (e.closest('.clu') || $('.clu', mod)), tabs = mod && $('[data-tabs]', mod);
  $('#find').hidden = inRules; $('#rules').hidden = !inRules;
  $$('[data-nav]').forEach(a => mark(a, (a.dataset.nav === 'rules') === inRules, 'page'));
  $$('.layer[id^=g]').forEach(g => g.hidden = !chain.includes(g)); only('.mod', mod); only('.clu', clu); only('.rule', rule);
  $('.home-end').hidden = steps.length > 0;
  [L1, ...chain].forEach((g, i) => { g.classList.toggle('done', !!steps[i]); pick(g, steps[i]); });
  if (tabs) pick(tabs, clu.id);
  R1.classList.toggle('done', !!rule); pick(R1, rule?.id);
  $$('.v.hit').forEach(x => x.classList.remove('hit'));
  if (fig) { fig.classList.add('hit'); fig.scrollIntoView(); } else scrollTo(0, 0);
}
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#"]');
  if (!a || a.hash === '#main') return;
  e.preventDefault();
  try { history.pushState(null, '', a.hash); } catch (x) {}
  clear(); go(a.hash.slice(1));
});
addEventListener('popstate', () => go(location.hash.slice(1)));

// 搜尋：編號和名稱優先，再看使用時機，最後看其他說明
const FIND = JSON.parse($('#data').textContent), box = $('.seek input'), out = $('.seek-r');
const esc = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
const clear = () => { box.value = ''; out.hidden = true; };
const score = (f, words) => words.reduce((n, w) => { const k = f.findIndex(t => t.toLowerCase().includes(w)); return k < 0 ? -99 : n + 4 - k; }, 0);
const find = () => {
  const words = box.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) { out.hidden = true; return; }
  const hit = FIND.map(f => [f, score(f, words)]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]).map(x => x[0]);
  out.innerHTML = hit.slice(0, 4).map(f => `<a href="#${f[0]}"><span><b>${f[0]}</b>${esc(f[1])}</span><small>${esc(f[2])}</small></a>`).join('')
    + (hit.length > 4 ? `<p>還有 ${hit.length - 4} 個，多打幾個字會更準</p>` : hit.length ? '' : '<p>找不到，換一個詞試試看</p>');
  out.hidden = false;
};
box.oninput = box.onfocus = find;
box.onkeydown = e => { if (e.key === 'Enter') $('a', out)?.click(); if (e.key === 'Escape') clear(); };
document.addEventListener('pointerdown', e => { if (!e.target.closest('.seek')) out.hidden = true; });

// 放大：大圖，加上什麼時候用、製作時注意
const dlg = $('dialog'), stage = $('.dlg-s');
$$('[data-zoom]').forEach(b => b.onclick = () => {
  const f = b.closest('figure'), from = $$('figcaption p', f), to = $$('.dlg-d p', dlg);
  stage.replaceChildren($('.sl', f).cloneNode(true)); ro.observe(stage.firstChild);
  $('.v-t', dlg).innerHTML = from[0].innerHTML; to[0].textContent = from[1].textContent; to[1].textContent = from[2].textContent;
  dlg.showModal();
});
$('button', dlg).onclick = () => dlg.close();
dlg.onclick = e => { if (e.target === dlg) dlg.close(); };

// 配色
const swatch = $$('[data-c]'), paint = () => swatch.forEach(b => b.setAttribute('aria-pressed', b.dataset.c === root.dataset.theme));
swatch.forEach(b => b.onclick = () => {
  root.dataset.theme = b.dataset.c; paint();
  try { localStorage.setItem('c', b.dataset.c); const u = new URL(location); u.searchParams.set('c', b.dataset.c); history.replaceState(null, '', u); } catch (x) {}
});
paint();
go(location.hash.slice(1));
