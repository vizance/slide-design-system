const $ = (q, e = document) => e.querySelector(q), $$ = (q, e = document) => [...e.querySelectorAll(q)], root = document.documentElement;

// 縮圖跟著寬度縮放
const ro = new ResizeObserver(es => es.forEach(e => e.target.style.setProperty('--k', e.contentRect.width / 1920)));
$$('.sl').forEach(e => ro.observe(e));

// 左邊選，右邊看：網址的 # 決定右邊放哪一頁
const views = $$('.view'), links = $$('.side a'), sides = $$('[data-side]');
const swatch = $$('[data-c]'), paint = () => swatch.forEach(b => b.setAttribute('aria-pressed', b.dataset.c === root.dataset.theme));
const DATA = JSON.parse($('#data').textContent), FIND = DATA.find;
const name = h => { try { h = decodeURIComponent(h); } catch (x) {} return DATA.old[h] || h; };   // 以前的編號換成現在的
function go(h) {
  const e = document.getElementById(name(h)), view = e?.closest('.view') || $('#home'), fig = e?.closest('.v'), line = view.dataset.style === 'line', top = line ? 'line' : 'home';
  views.forEach(v => v.hidden = v !== view);
  links.forEach(a => name(a.hash.slice(1)) === view.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  sides.forEach(s => s.hidden = (s.dataset.side === 'line') !== line);   // 極簡線條有自己的選單，也固定用自己的顏色
  root.dataset.theme = line ? 'line' : root.dataset.color; paint();
  $('.back').hidden = view.id === top; $('.back').hash = top;
  $$('.v.hit').forEach(x => x.classList.remove('hit'));
  if (fig) { fig.classList.add('hit'); fig.scrollIntoView({ block: 'center' }); } else if (e && e !== view) e.scrollIntoView(); else scrollTo(0, 0);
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
const box = $('.seek input'), out = $('.seek-r');
const esc = t => t.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
const clear = () => { box.value = ''; out.hidden = true; };
const score = (f, words) => words.reduce((n, w) => { const k = [f[0] + ' ' + f[4], ...f.slice(1, 4)].findIndex(t => t.toLowerCase().includes(w)); return k < 0 ? -99 : n + 4 - k; }, 0);
const find = () => {
  const words = box.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) { out.hidden = true; return; }
  const hit = FIND.map(f => [f, score(f, words)]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]).map(x => x[0]);
  out.innerHTML = hit.slice(0, 4).map(f => `<a href="#${f[0].replaceAll(' ', '')}"><span><b>${f[0]}</b>${esc(f[1])}</span><small>${esc(f[2])}</small></a>`).join('')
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

// 最上面的按鈕：前三顆換配色，最後一顆換成極簡線條
const show = h => { try { history.pushState(null, '', '#' + h); } catch (x) {} go(h); };
swatch.forEach(b => b.onclick = () => {
  const c = b.dataset.c, was = root.dataset.theme;
  if (c === 'line') { if (was !== 'line') show('line'); return; }
  root.dataset.color = root.dataset.theme = c; paint();
  try { localStorage.setItem('c', c); const u = new URL(location); u.searchParams.set('c', c); history.replaceState(null, '', u); } catch (x) {}
  if (was === 'line') show('home');
});
go(location.hash.slice(1) || (new URLSearchParams(location.search).get('c') === 'line' ? 'line' : 'home'));
