/* Инструменты раздела 3D. Данные: assets/3d/data.json и map.json */
(function () {
'use strict';
var P = document.body.getAttribute('data-p'), VER = document.body.getAttribute('data-v'), root = document.getElementById('app'), D, IT, MOB = {}, FROM = {}, SOLD = {}, MAKE = {}, USED = {}, TOOLFOR = {}, OBJ = {};
var CAT = { sword: 'Мечи', bow: 'Луки', arrow: 'Стрелы', staff: 'Посохи', robe: 'Мантии', armor: 'Доспехи', shield: 'Щиты', jewel: 'Украшения', art: 'Артефакты', power: 'Удары, выстрелы и ауры', food: 'Еда и зелья', scroll: 'Свитки и телепорты', bag: 'Котомки', tool: 'Инструменты', res: 'Ресурсы', recipe: 'Рецепты' };
var $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || document).querySelectorAll(s)); };
var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
var num = function (n) { var p = String(Math.round(n * 100) / 100).split('.'); return p[0].replace(/\B(?=(\d{3})+$)/g, ' ') + (p[1] ? ',' + p[1] : ''); };
var nrm = function (s) { return String(s).toLowerCase().replace(/ё/g, 'е').trim(); };
var plu = function (n, a, b, c) { var x = n % 100, y = n % 10; return y === 1 && x !== 11 ? a : y > 1 && y < 5 && (x < 12 || x > 14) ? b : c; };
var low = function (s) { return s.charAt(0).toLowerCase() + s.slice(1); };
var zn = function (i, m) { return '<span class="zn' + (m ? ' m' : '') + '" style="background-position:' + -(i % 32) * (m ? 24 : 36) + 'px ' + -Math.floor(i / 32) * (m ? 24 : 36) + 'px"></span>'; };
var it = function (id, t) { var o = IT[id]; return o ? '<button type="button" class="lk" data-i="' + id + '">' + zn(o.i, 1) + esc(t || o.n) + '</button>' : esc(t || '?'); };
var lic = function (f, b) { return '<img class="lic' + (b ? ' b' : '') + '" src="/img/3d/lico/' + (f || 'rat') + '.webp" alt="" width="65" height="87" loading="lazy">'; };
var price = function (pt, au) { return [pt ? num(pt) + ' Pt' : '', au ? num(au) + ' Au' : ''].filter(Boolean).join(' + ') || 'бесплатно'; };
var pct = function (c) { return (c >= .01 ? num(c) : String(c).replace('.', ',')) + '%'; };
var best = function (id) { var l = SOLD[id]; return l && l.slice().sort(function (a, b) { return a[1] - b[1] || a[2] - b[2]; })[0]; };
var maps = function (h, t) { return '<a href="/3d/karta/#' + h + '">' + t + '</a>'; };
var hash = function () { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ''; } };
var keep = function (h) { history.replaceState(null, '', h ? '#' + h : location.pathname); };
var store = { get: function (k) { try { return JSON.parse(localStorage.getItem('d3-' + k)); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem('d3-' + k, JSON.stringify(v)); } catch (e) {} } };
var ur = function (o) { return o.k ? D.skills[o.k] + ' ' + (o.l || 0) : o.l ? 'с ' + o.l + ' уровня' : ''; };
function push(o, k, v) { (o[k] = o[k] || []).push(v); }

function index() {
  IT = D.items; D.mobs.forEach(function (m) { MOB[m.id] = m; m.d.forEach(function (l) { push(FROM, l[0], [m, l]); }); });
  Object.keys(FROM).forEach(function (k) { FROM[k].sort(function (a, b) { return b[1][3] - a[1][3] || a[0].l - b[0].l; }); });
  Object.keys(D.shops).forEach(function (n) { D.shops[n].forEach(function (g) { push(SOLD, g[0], [n, g[1], g[2]]); }); });
  Object.keys(D.rec).forEach(function (k) { var r = D.rec[k]; r.id = +k; r.m.forEach(function (m) { push(USED, m[0], r); }); (r.t || []).forEach(function (t) { push(TOOLFOR, t, r); }); if (r.o && (!MAKE[r.o[0]])) MAKE[r.o[0]] = r; });
  Object.keys(D.src).forEach(function (k) { push(OBJ, D.src[k][2], [k, D.src[k][0], D.src[k][1]]); });
}
function shopsHtml(id) {   // одинаковые торговцы с одинаковой ценой одной строкой
  var g = {}, ord = []; (SOLD[id] || []).slice().sort(function (a, b) { return a[1] - b[1] || a[2] - b[2]; }).forEach(function (s) {
    D.npcs.forEach(function (n, i) { if (n[1] !== +s[0]) return; var k = n[0] + '|' + s[1] + '|' + s[2]; if (!g[k]) { g[k] = [n[0], s, []]; ord.push(k); } if (!g[k][2].some(function (c) { return c[0] === n[4]; })) g[k][2].push([n[4], i]); }); });
  return ord.map(function (k) { var q = g[k]; return '<li class="r"><span><b>' + esc(q[0]) + '</b><small>' + q[2].map(function (c) { return maps('n' + c[1], esc(c[0])); }).join(' · ') + '</small></span><span>' + price(q[1][1], q[1][2]) + '</span></li>'; }).join('');
}
function sost(r) { return r.m.map(function (m) { return it(m[0]) + ' × ' + num(m[1]); }).join(', '); }
function recHtml(r) {
  return '<p>' + sost(r) + '</p><div class="chi">' + (r.n ? '<span>' + esc(D.skills[r.n]) + ': ' + (r.u || 0) + ' уровень</span>' : '') + (r.t ? '<span>Инструмент: ' + esc(low(IT[r.t[0]].n)) + '</span>' : '') + (r.s ? '<span>Где: ' + esc(r.s) + '</span>' : '') + (r.o && r.o[1] > 1 ? '<span>Выходит ' + num(r.o[1]) + ' шт.</span>' : '') + (r.p ? '<span>Чинит вещи до +' + r.p + '</span>' : '') + '</div>';
}
function dlg(html, h) {
  var d = $('#okno'); if (!d) { d = document.createElement('dialog'); d.id = 'okno'; d.className = 'okno'; document.body.appendChild(d); d.addEventListener('click', function (e) { if (e.target === d || e.target.closest('[data-x]')) d.close(); }); d.addEventListener('close', function () { if (/^[im]\d+$/.test(hash()) && P !== 'karta') keep(''); }); }
  d.innerHTML = html; if (!d.open) d.showModal(); d.scrollTop = 0; var x = $('[data-x]', d); if (x) x.focus({ preventScroll: true }); if (P !== 'karta' && P !== 'primerka' && P !== 'remeslo') keep(h);
}
var X = '<button type="button" data-x aria-label="Закрыть">✕</button>';
function openItem(id) {
  var o = IT[id]; if (!o) return; var s = '', r = MAKE[id], own = D.rec[id], from = FROM[id] || [], sub = [CAT[o.c]];
  if (ur(o)) sub.push(ur(o)); if (o.u) sub.push('прочность ' + o.u);
  s += '<div class="okh">' + zn(o.i) + '<h2>' + esc(o.n) + '<small>' + esc(sub.join(' · ')) + '</small></h2>' + X + '</div><div class="okb">';
  if (o.p) s += '<div class="chi">' + o.p.map(function (p) { return '<span>' + esc(p) + '</span>'; }).join('') + '</div><p></p>';
  if (o.d) s += '<p>' + esc(o.d) + '</p>';
  if (SOLD[id]) s += '<h3>Где купить</h3><ul>' + shopsHtml(id) + '</ul>';
  if (o.b) s += '<p class="muted" style="margin-top:10px">Торговцы скупают за ' + num(o.b) + ' Au (без навыка «Наценка»).</p>';
  if (o.g) s += '<h3>Где добыть</h3><ul>' + (OBJ[id] || []).map(function (q) { return '<li class="r"><span>' + maps('o' + encodeURIComponent(q[0]), esc(q[0].charAt(0).toUpperCase() + q[0].slice(1))) + '</span><span>' + (q[2] ? 'с ' + q[2] + ' уровня навыка' : 'с самого начала') + '</span></li>'; }).join('') + '</ul>';
  if (own) s += '<h3>' + (own.o ? 'Делает ' + it(own.o[0]) : 'Что нужно для починки') + '</h3>' + recHtml(own);
  if (r && r !== own) s += '<h3>Как сделать</h3>' + recHtml(r) + '<p style="margin-top:12px">' + it(r.id) + '</p><p><a href="/3d/remeslo/#p' + id + '">Посчитать всё сырьё →</a></p>';
  if (from.length) s += '<h3>С кого падает</h3><ul>' + from.slice(0, 12).map(function (f) { var l = f[1]; return '<li class="r"><span><button type="button" class="lk" data-m="' + f[0].id + '">' + esc(f[0].n) + '</button><small>' + Math.max(0, f[0].l) + ' уровень' + (l[2] > 1 ? ', по ' + (l[1] === l[2] ? l[1] : l[1] + '–' + l[2]) + ' шт.' : '') + '</small></span><span>' + pct(l[3]) + '</span></li>'; }).join('') + '</ul>' + (from.length > 12 ? '<p class="muted" style="margin-top:8px">И ещё с ' + (from.length - 12) + ' видов.</p>' : '');
  if (USED[id]) s += '<h3>Куда идёт</h3><p>' + USED[id].slice(0, 24).map(function (q) { return it(q.o ? q.o[0] : q.id); }).join(' &nbsp; ') + (USED[id].length > 24 ? ' и ещё ' + (USED[id].length - 24) : '') + '</p>';
  dlg(s + '</div>', 'i' + id);
}
function openMob(id) {
  var m = MOB[id]; if (!m) return;
  dlg('<div class="okh">' + lic(m.f, 1) + '<h2>' + esc(m.n) + '<small>' + (m.a ? '<span class="zloy">Нападает сам</span>' : '<span class="mir">Мирный</span>') + '</small></h2>' + X + '</div><div class="okb"><div class="chi"><span>Уровень ' + Math.max(0, m.l) + '</span><span>Здоровье ' + num(m.h) + '</span><span>Опыт ' + num(m.x) + '</span></div><h3>Где живёт</h3><p>' + m.p.map(function (p) { return esc(p[0]) + ' <span class="muted">(' + p[1] + ')</span>'; }).join(' · ') + '</p><p>' + maps('m' + id, 'Показать на карте →') + '</p><h3>Добыча</h3>' + (m.d.length ? '<ul>' + m.d.map(function (l) {
    return '<li class="r"><span>' + (l[0] ? it(l[0]) : 'Силовые удары или ауры') + (l[2] > 1 ? ' × ' + (l[1] === l[2] ? l[1] : l[1] + '–' + l[2]) : '') + '</span><span>' + pct(l[3]) + '</span></li>'; }).join('') + '</ul>' : '<p class="muted">Ничего не роняет.</p>') + '</div>', 'm' + id);
}
document.addEventListener('click', function (e) { var b = e.target.closest('[data-i],[data-m]'); if (!b || b.closest('[data-noopen]')) return; if (b.dataset.i) openItem(b.dataset.i); else openMob(b.dataset.m); });
function byHash() { var h = hash(), q = h.match(/^([im])(\d+)$/); if (!q) return; if (P === 'karta') return; if (q[1] === 'i') openItem(q[2]); else openMob(q[2]); }

var step = function (id, v, t) { return '<div class="fld"><label for="' + id + '">' + t + '</label><div class="step"><button type="button" data-st="-1" data-for="' + id + '" aria-label="Меньше">−</button><input id="' + id + '" type="number" inputmode="numeric" min="0" max="50" value="' + v + '"><button type="button" data-st="1" data-for="' + id + '" aria-label="Больше">+</button></div></div>'; };
document.addEventListener('click', function (e) { var b = e.target.closest('[data-st]'); if (!b) return; var i = document.getElementById(b.dataset.for); i.value = Math.max(+i.min, Math.min(+i.max, (+i.value || 0) + +b.dataset.st)); i.dispatchEvent(new Event('input', { bubbles: true })); });
function chips(el, list, cur, cb) { el.innerHTML = list.map(function (q) { return '<button type="button" data-k="' + q[0] + '" aria-pressed="' + (q[0] === cur) + '">' + q[1] + '</button>'; }).join(''); el.onclick = function (e) { var b = e.target.closest('button'); if (!b) return; $$('button', el).forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); cb(b.dataset.k); }; }

/* ---------- главная раздела: поиск по всему ---------- */
function hub() {
  var i = $('#nai'), ul = $('#nair');
  function go() {
    var q = nrm(i.value), l = []; if (q.length < 2) { ul.hidden = true; return; }
    var rate = function (n) { n = nrm(n); var k = n.indexOf(q); return k < 0 ? -1 : k === 0 ? 3 : n.charAt(k - 1) === ' ' ? 2 : 1; };
    Object.keys(IT).forEach(function (k) { var r = rate(IT[k].n); if (r > 0) l.push([r + (IT[k].c === 'recipe' ? 0 : .5), '<li><button type="button" class="lk" data-i="' + k + '">' + zn(IT[k].i) + esc(IT[k].n) + '<small>' + CAT[IT[k].c] + '</small></button></li>']); });
    D.mobs.forEach(function (m) { var r = rate(m.n); if (r > 0) l.push([r + .7, '<li><button type="button" class="lk" data-m="' + m.id + '">' + lic(m.f) + esc(m.n) + '<small>Монстр, ' + Math.max(0, m.l) + ' ур.</small></button></li>']); });
    D.spells.forEach(function (s) { var r = rate(s.n); if (r > 0) l.push([r + .6, '<li><a href="/3d/magiya/?q=' + encodeURIComponent(s.n) + '">' + zn(s.i) + esc(s.n) + '<small>Умение</small></a></li>']); });
    var seen = {}; D.npcs.forEach(function (n, k) { if (seen[n[0]]) return; var r = rate(n[0]); if (r > 0) { seen[n[0]] = 1; l.push([r + .6, '<li><a href="/3d/karta/#n' + k + '">' + esc(n[0]) + '<small>Житель, на карте</small></a></li>']); } });
    l.sort(function (a, b) { return b[0] - a[0]; }); ul.innerHTML = l.slice(0, 10).map(function (x) { return x[1]; }).join('') || '<li><span>Ничего не нашлось. Попробуйте часть слова.</span></li>'; ul.hidden = false;
  }
  i.addEventListener('input', go); go();
}

/* ---------- вещи и лавки ---------- */
function veshchi() {
  var q = new URLSearchParams(location.search), f = { c: '', s: '', q: q.get('q') || '', l: '', o: 'l' }, lim = 60;
  root.innerHTML = '<div class="tbar"><div class="fld grow"><label for="vq">Название</label><input id="vq" type="search" placeholder="Например, меч" value="' + esc(f.q) + '"></div><div class="fld"><label for="vl">Уровень до</label><input id="vl" type="number" min="0" max="50" inputmode="numeric" placeholder="любой" style="width:120px"></div><div class="fld"><label for="vs">Где взять</label><select id="vs"><option value="">всё равно</option><option value="shop">купить в лавке</option><option value="au">купить за золото</option><option value="mob">выбить с монстра</option><option value="make">сделать самому</option></select></div><div class="fld"><label for="vo">Порядок</label><select id="vo"><option value="l">по уровню</option><option value="p">сначала дешёвые</option><option value="n">по названию</option></select></div><div class="sg" id="vc" role="group" aria-label="Раздел"></div></div><p class="kol" id="vk" aria-live="polite"></p><div class="vl" id="vr"></div><p id="vm" hidden style="text-align:center;margin:20px 0"><button type="button" class="btn">Показать ещё</button></p>';
  chips($('#vc'), [['', 'Все']].concat(Object.keys(CAT).map(function (k) { return [k, CAT[k]]; })), '', function (k) { f.c = k; lim = 60; draw(); });
  function draw() {
    var n = nrm(f.q), l = Object.keys(IT).filter(function (k) { var o = IT[k]; return k !== '47' && k !== '104' && (!f.c || o.c === f.c) && (!n || nrm(o.n).indexOf(n) >= 0) && (f.l === '' || (o.l || 0) <= +f.l) && (!f.s || (f.s === 'shop' ? SOLD[k] : f.s === 'au' ? (SOLD[k] || []).some(function (s) { return !s[1]; }) : f.s === 'mob' ? FROM[k] : MAKE[k])); });
    var cost = function (k) { var b = best(k); return b ? b[1] * 1e7 + b[2] : 1e15; }, ord = Object.keys(CAT);
    l.sort(f.o === 'n' ? function (a, b) { return IT[a].n.localeCompare(IT[b].n, 'ru'); } : f.o === 'p' ? function (a, b) { return cost(a) - cost(b); } : function (a, b) { return ord.indexOf(IT[a].c) - ord.indexOf(IT[b].c) || (IT[a].l || 0) - (IT[b].l || 0) || IT[a].n.localeCompare(IT[b].n, 'ru'); });
    $('#vk').textContent = l.length ? 'Нашлось: ' + l.length : 'Ничего не нашлось. Смягчите условия.';
    $('#vr').innerHTML = l.slice(0, lim).map(function (k) { var o = IT[k], b = best(k), w = []; if (FROM[k]) w.push('с монстров'); if (MAKE[k]) w.push('ремесло'); if (o.g) w.push('добыча');
      return '<button type="button" class="vk" data-i="' + k + '">' + zn(o.i) + '<b>' + esc(o.n) + '</b><span class="ur">' + (ur(o) || CAT[o.c]) + '</span>' + (o.p ? '<span class="sv">' + o.p.slice(0, 4).map(esc).join(' · ') + '</span>' : '') + '<span class="ce">' + (b ? price(b[1], b[2]) : '') + (w.length ? '<i>' + (b ? ' · ' : '') + w.join(', ') + '</i>' : '') + '</span></button>'; }).join('');
    $('#vm').hidden = l.length <= lim;
  }
  $('#vq').oninput = function () { f.q = this.value; lim = 60; draw(); }; $('#vl').oninput = function () { f.l = this.value; draw(); }; $('#vs').onchange = function () { f.s = this.value; draw(); }; $('#vo').onchange = function () { f.o = this.value; draw(); }; $('#vm button').onclick = function () { lim += 120; draw(); };
  draw();
}

/* ---------- кого бить ---------- */
function moby() {
  var L = store.get('lv'); root.innerHTML = '<div class="tbar">' + step('ml', L == null ? 1 : L, 'Мой уровень') + '<div class="fld grow"><label for="mq">Название или добыча</label><input id="mq" type="search" placeholder="Например, шкура волка"></div><div class="fld"><label for="mo">Порядок</label><select id="mo"><option value="x">быстрее опыт</option><option value="l">по уровню</option><option value="g">больше золота</option></select></div><label class="chk"><input type="checkbox" id="mm"> Только мирные</label><label class="chk"><input type="checkbox" id="ma"> Все уровни</label></div><p class="kol" id="mk" aria-live="polite"></p><div class="vl" id="mr"></div>';
  var gold = function (m) { var g = m.d.filter(function (l) { return l[0] === 47; })[0]; return g ? (g[1] + g[2]) / 2 * g[3] / 100 : 0; };
  function draw() {
    var lv = +$('#ml').value || 0, q = nrm($('#mq').value), all = $('#ma').checked || !!q, o = $('#mo').value; store.set('lv', lv);
    var l = D.mobs.filter(function (m) { return (all || m.l >= lv - 4 && m.l <= lv + 3) && (!$('#mm').checked || !m.a) && (!q || nrm(m.n).indexOf(q) >= 0 || m.d.some(function (d) { return IT[d[0]] && nrm(IT[d[0]].n).indexOf(q) >= 0; })); });
    l.sort(o === 'l' ? function (a, b) { return a.l - b.l; } : o === 'g' ? function (a, b) { return gold(b) - gold(a); } : function (a, b) { return b.x / b.h - a.x / a.h; });
    $('#mk').textContent = l.length ? (all ? 'Монстров: ' + l.length : 'Монстры с ' + Math.max(0, lv - 4) + ' по ' + (lv + 3) + ' уровень: ' + l.length) + (o === 'x' ? '. Сверху те, за кого дают больше опыта на единицу здоровья.' : '.') : 'Никого не нашлось.';
    $('#mr').innerHTML = l.map(function (m) { return '<button type="button" class="vk mk" data-m="' + m.id + '">' + lic(m.f) + '<span><b>' + esc(m.n) + '</b><br><span class="ur">' + Math.max(0, m.l) + ' уровень · </span>' + (m.a ? '<span class="zloy">нападает</span>' : '<span class="mir">мирный</span>') + '</span><span class="ch">' + num(m.x) + '<small>опыта</small></span><span class="st">Здоровье ' + num(m.h) + ' · золота около ' + num(Math.round(gold(m))) + '</span><span class="gd">' + m.p.slice(0, 3).map(function (p) { return esc(p[0]); }).join(' · ') + (m.p.length > 3 ? ' и ещё ' + (m.p.length - 3) : '') + '</span></button>'; }).join('');
  }
  root.addEventListener('input', draw); root.addEventListener('change', draw); draw();
}

/* ---------- умения и магия ---------- */
function magiya() {
  var q = new URLSearchParams(location.search).get('q') || '', sc = ''; root.innerHTML = '<div class="tbar">' + step('gl', 50, 'Навык до уровня') + '<div class="fld grow"><label for="gq">Название или действие</label><input id="gq" type="search" placeholder="Например, лечит" value="' + esc(q) + '"></div><div class="sg" id="gc" role="group" aria-label="Школа"></div></div><p class="kol" id="gk" aria-live="polite"></p><div class="vl" id="gr"></div>';
  chips($('#gc'), [['', 'Все'], ['0', 'Приёмы боя'], ['19', 'Стихии'], ['20', 'Свет'], ['21', 'Хаос']], '', function (k) { sc = k; draw(); });
  function draw() {
    var lv = $('#gl').value === '' ? 50 : +$('#gl').value, n = nrm($('#gq').value), l = D.spells.filter(function (s) { return s.l <= lv && (!sc || (sc === '0' ? !s.k : s.s === +sc)) && (!n || nrm(s.n + ' ' + s.d).indexOf(n) >= 0); });
    $('#gk').textContent = l.length ? 'Умений: ' + l.length : 'Ничего не нашлось.';
    $('#gr').innerHTML = l.map(function (s) { return '<div class="vk" style="cursor:default">' + zn(s.i) + '<b>' + esc(s.n) + '</b><span class="ur">' + esc(D.skills[s.s]) + ', ' + s.l + ' уровень</span><span class="sv">' + esc(s.d) + '</span><span class="ce">' + s.m + ' маны<i>' + (s.c ? ' · чтение ' + num(s.c) + ' с' : '') + (s.q ? ' · перезарядка ' + num(s.q) + ' с' : '') + (s.r ? ' · радиус ' + num(s.r) : '') + '</i></span></div>'; }).join('');
  }
  root.addEventListener('input', draw); draw();
}

/* ---------- карта ---------- */
var KOL = { mob: '#ff5a45', npc: '#ffd45c', tree: '#59d07c', mine: '#7cc4ff', st: '#e6a2ff' };
function karta() {
  fetch('/assets/3d/map.json?v=' + VER).then(function (r) { return r.json(); }).then(function (M) {
    var trees = Object.keys(D.src).filter(function (k) { return D.src[k][0] === 'tree'; }), mines = Object.keys(D.src).filter(function (k) { return D.src[k][0] === 'mine'; }), byl = function (a, b) { return D.src[a][1] - D.src[b][1]; }, C = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); };
    var names = []; D.npcs.forEach(function (n) { if (names.indexOf(n[0]) < 0) names.push(n[0]); });
    var opt = function (v, t) { return '<option value="' + esc(v) + '">' + esc(t) + '</option>'; };
    root.innerHTML = '<div class="tbar"><div class="fld grow"><label for="k1">Монстры</label><select id="k1"><option value="">не показывать</option><option value="*">все сразу</option>' + D.mobs.map(function (m) { return opt(m.id, Math.max(0, m.l) + ' ур. ' + m.n); }).join('') + '</select></div><div class="fld grow"><label for="k2">Жители и лавки</label><select id="k2"><option value="*">все</option><option value="">не показывать</option>' + names.map(function (n) { return opt(n, n); }).join('') + '</select></div><div class="fld grow"><label for="k3">Деревья и рудники</label><select id="k3"><option value="">не показывать</option><optgroup label="Деревья">' + trees.sort(byl).map(function (n) { return opt(n, C(n) + ', с ' + D.src[n][1] + ' ур.'); }).join('') + '</optgroup><optgroup label="Рудники">' + mines.sort(byl).map(function (n) { return opt(n, C(n) + ', с ' + D.src[n][1] + ' ур.'); }).join('') + '</optgroup></select></div><label class="chk"><input type="checkbox" id="k4"> Станки</label></div><div class="kw"><canvas id="kc" tabindex="0" aria-label="Карта мира 3D. Стрелки двигают, плюс и минус меняют масштаб"></canvas><div class="kp" id="kp" hidden></div><div class="kb2"><button type="button" data-z="1.5" aria-label="Ближе">+</button><button type="button" data-z=".6667" aria-label="Дальше">−</button></div></div><div class="kleg"><span><i style="background:' + KOL.mob + '"></i>монстры</span><span><i style="background:' + KOL.npc + '"></i>жители</span><span><i style="background:' + KOL.tree + '"></i>деревья</span><span><i style="background:' + KOL.mine + '"></i>рудники</span><span><i style="background:' + KOL.st + '"></i>станки</span><span>Нажмите на точку, чтобы узнать, кто там.</span></div>';
    var cv = $('#kc'), g = cv.getContext('2d'), W, H, cx = 1440, cz = 1800, k = .45, tiles = {}, P0 = [], sel = null, wait = 0, pop = $('#kp');
    function collect() {
      P0 = []; var a = $('#k1').value, b = $('#k2').value, c = $('#k3').value; sel = null; pop.hidden = true;
      var add = function (l, col, t) { for (var i = 0; i < l.length; i += 2) P0.push([l[i], l[i + 1], col, t]); };
      if (c) add(M.objs[c], KOL[D.src[c][0]], { o: c }); if (a) (a === '*' ? Object.keys(M.mobs) : [a]).forEach(function (m) { add(M.mobs[m] || [], KOL.mob, { m: m }); });
      if ($('#k4').checked) M.st.forEach(function (s) { P0.push([s[1], s[2], KOL.st, { t: s[0] }]); }); if (b) D.npcs.forEach(function (n, i) { if (b === '*' || n[0] === b) P0.push([n[2], n[3], KOL.npc, { n: i }]); }); ask();
    }
    function fit() { var l = P0.filter(function (p) { return p[2] !== KOL.npc || !$('#k1').value && !$('#k3').value; }); if (!l.length) return; var x0 = 1e9, x1 = 0, z0 = 1e9, z1 = 0; l.forEach(function (p) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }); cx = (x0 + x1) / 2; cz = (z0 + z1) / 2; k = Math.max(.12, Math.min(1.6, .86 * Math.min(W / (x1 - x0 + 60), H / (z1 - z0 + 60)))); ask(); }
    function ask() { if (!wait) wait = requestAnimationFrame(function () { wait = 0; draw(); }); }
    function size() { var q = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * q; cv.height = H * q; g.setTransform(q, 0, 0, q, 0, 0); ask(); }
    function draw() {
      cx = Math.max(0, Math.min(3000, cx)); cz = Math.max(0, Math.min(3000, cz)); g.fillStyle = '#1c2f44'; g.fillRect(0, 0, W, H); var X = function (x) { return (x - cx) * k + W / 2; }, Y = function (z) { return (z - cz) * k + H / 2; };
      for (var a = 0; a < 6; a++) for (var b = 0; b < 6; b++) { var x = X(a * 500), y = Y(b * 500), s = 500 * k; if (x > W || y > H || x + s < 0 || y + s < 0) continue; var n = a + '_' + b, t = tiles[n]; if (!t) { t = tiles[n] = new Image(); t.onload = ask; t.src = '/img/3d/map/' + n + '.webp'; } if (t.complete && t.naturalWidth) g.drawImage(t, x, y, s + .6, s + .6); }
      var r = Math.max(2.6, Math.min(7, 3 + k * 2.2)); P0.forEach(function (p) { var x = X(p[0]), y = Y(p[1]); if (x < -9 || y < -9 || x > W + 9 || y > H + 9) return; var big = p[2] === KOL.npc ? 1.5 : 0; g.beginPath(); g.arc(x, y, r + big + (p === sel ? 5 : 0), 0, 7); g.fillStyle = p[2]; g.fill(); g.lineWidth = p === sel ? 3 : 1.2; g.strokeStyle = p === sel ? '#fff' : 'rgba(8,16,14,.85)'; g.stroke(); });
      g.textAlign = 'center'; g.lineJoin = 'round'; M.mesta.forEach(function (m) { if (!m[3] && k < .5) return; var x = X(m[1]), y = Y(m[2]); if (x < -80 || y < -20 || x > W + 80 || y > H + 20) return; g.font = (m[3] ? '800 ' : '600 ') + (m[3] ? k < .3 ? 11 : 14 : 12) + 'px Manrope,Arial,sans-serif'; g.lineWidth = 4; g.strokeStyle = 'rgba(8,16,14,.85)'; g.strokeText(m[0], x, y - 12); g.fillStyle = m[3] ? '#fff' : '#d6eef5'; g.fillText(m[0], x, y - 12); });
    }
    function zoom(f, x, y) { var n = Math.max(.1, Math.min(6, k * f)); x = x == null ? W / 2 : x; y = y == null ? H / 2 : y; cx += (x - W / 2) * (1 / k - 1 / n); cz += (y - H / 2) * (1 / k - 1 / n); k = n; ask(); }
    function show(p) {
      sel = p; var t = p[3], s; if (t.n != null) { var n = D.npcs[t.n]; s = '<b>' + esc(n[0]) + '</b><small>' + esc(n[4]) + '</small>' + (n[1] ? '<br><a href="/3d/lavki/#n' + t.n + '">Что продаёт и почём →</a>' : ''); } else if (t.m) { var m = MOB[t.m]; s = '<b>' + esc(m.n) + '</b><small>' + Math.max(0, m.l) + ' уровень, опыт ' + num(m.x) + (m.a ? ', нападает сам' : ', мирный') + '</small><br><button type="button" class="lk" data-m="' + t.m + '">Добыча и места</button>'; } else if (t.o) s = '<b>' + esc(C(t.o)) + '</b><small>нужен навык ' + D.src[t.o][1] + '</small><br>' + it(D.src[t.o][2]); else s = '<b>' + esc(t.t) + '</b><small>станок</small>';
      pop.innerHTML = s; pop.hidden = false; ask();
    }
    var pt = {}, moved = 0, dist = 0; cv.addEventListener('pointerdown', function (e) { cv.setPointerCapture(e.pointerId); pt[e.pointerId] = [e.offsetX, e.offsetY]; if (Object.keys(pt).length === 1) moved = 0; dist = 0; });
    cv.addEventListener('pointermove', function (e) { var o = pt[e.pointerId]; if (!o) return; var x = e.offsetX, y = e.offsetY, ks = Object.keys(pt); moved += Math.abs(x - o[0]) + Math.abs(y - o[1]); if (ks.length === 1) { cx -= (x - o[0]) / k; cz -= (y - o[1]) / k; } pt[e.pointerId] = [x, y]; if (ks.length === 2) { var a = pt[ks[0]], b = pt[ks[1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (dist) zoom(d / dist, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); dist = d; moved = 99; } ask(); });
    var up = function (e) { var one = pt[e.pointerId]; delete pt[e.pointerId]; dist = 0; if (e.type === 'pointerup' && one && moved < 8 && !Object.keys(pt).length) { var bd = 18, bp = null; P0.forEach(function (p) { var d = Math.hypot((p[0] - cx) * k + W / 2 - e.offsetX, (p[1] - cz) * k + H / 2 - e.offsetY); if (d <= bd) { bd = d; bp = p; } }); if (bp) show(bp); else { sel = null; pop.hidden = true; ask(); } } }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', function (e) { e.preventDefault(); zoom(Math.exp(-Math.max(-100, Math.min(100, e.deltaY)) * .003), e.offsetX, e.offsetY); }, { passive: false });
    cv.addEventListener('keydown', function (e) { var d = 60 / k, m = { ArrowLeft: [-d, 0], ArrowRight: [d, 0], ArrowUp: [0, -d], ArrowDown: [0, d] }[e.key]; if (m) { cx += m[0]; cz += m[1]; ask(); e.preventDefault(); } else if (e.key === '+' || e.key === '=') zoom(1.5); else if (e.key === '-') zoom(.6667); });
    $$('[data-z]').forEach(function (b) { b.onclick = function () { zoom(+b.dataset.z); }; });
    ['k1', 'k2', 'k3', 'k4'].forEach(function (i) { $('#' + i).onchange = function () { collect(); if (this.value && this.value !== '*' && i !== 'k4') fit(); keep(i === 'k1' && this.value > 0 ? 'm' + this.value : i === 'k3' && this.value ? 'o' + encodeURIComponent(this.value) : ''); }; });
    function open() { var h = hash(), q = h.match(/^([mno])(.+)$/); if (q && q[1] === 'm' && MOB[q[2]]) { $('#k1').value = q[2]; collect(); fit(); } else if (q && q[1] === 'o' && D.src[q[2]]) { $('#k3').value = q[2]; collect(); fit(); } else if (q && q[1] === 'n' && D.npcs[q[2]]) { $('#k2').value = '*'; collect(); var n = D.npcs[q[2]]; cx = n[2]; cz = n[3]; k = 2.4; P0.forEach(function (p) { if (p[3].n === +q[2]) show(p); }); } else collect(); }
    size(); if (W < 500) k = .3; open(); addEventListener('hashchange', open); addEventListener('resize', size);
  }).catch(fail);
}

/* ---------- лавки ---------- */
function lavki() {
  var cities = []; D.npcs.forEach(function (n) { if (n[1] && cities.indexOf(n[4]) < 0) cities.push(n[4]); }); cities.sort(function (a, b) { return a.localeCompare(b, 'ru'); });
  root.innerHTML = '<div class="tbar"><div class="fld grow"><label for="lc">Город или место</label><select id="lc">' + cities.map(function (c) { return '<option' + (c === 'Город БК' ? ' selected' : '') + '>' + esc(c) + '</option>'; }).join('') + '</select></div><div class="fld grow"><label for="lq">Товар</label><input id="lq" type="search" placeholder="Например, хлеб"></div><div class="sg" id="ln" role="group" aria-label="Торговец"></div></div><div id="lr"></div>';
  var cur = null;
  function draw() {
    var q = nrm($('#lq').value), n = D.npcs[cur]; if (!n) return; var l = D.shops[n[1]].filter(function (g) { return !q || nrm(IT[g[0]].n).indexOf(q) >= 0; }), by = {}; l.forEach(function (g) { push(by, IT[g[0]].c, g); });
    $('#lr').innerHTML = '<section><h2>' + esc(n[0]) + '</h2><p class="kol">' + esc(n[4]) + '. ' + maps('n' + cur, 'Показать на карте') + '</p>' + (l.length ? Object.keys(CAT).filter(function (c) { return by[c]; }).map(function (c) { return '<h3 style="margin:22px 0 10px;font-size:17px">' + CAT[c] + '</h3><div class="vl">' + by[c].map(function (g) { var o = IT[g[0]]; return '<button type="button" class="vk" data-i="' + g[0] + '">' + zn(o.i) + '<b>' + esc(o.n) + '</b><span class="ur">' + ur(o) + '</span>' + (o.p ? '<span class="sv">' + o.p.slice(0, 4).map(esc).join(' · ') + '</span>' : '') + '<span class="ce">' + price(g[1], g[2]) + '</span></button>'; }).join('') + '</div>'; }).join('') : '<p>Такого товара у этого торговца нет. ' + (q ? '<a href="/3d/veshchi/?q=' + encodeURIComponent($('#lq').value) + '">Поискать во всех лавках →</a>' : '') + '</p>') + '</section>';
  }
  function city(c, pick) { var l = [], seen = {}; D.npcs.forEach(function (n, i) { if (n[1] && n[4] === c && (!seen[n[0]] || i === pick)) { if (seen[n[0]]) l = l.filter(function (x) { return x[1] !== n[0]; }); seen[n[0]] = 1; l.push([String(i), n[0]]); } }); cur = pick != null ? String(pick) : l[0][0]; chips($('#ln'), l, cur, function (k) { cur = k; keep('n' + k); draw(); }); draw(); }
  $('#lc').onchange = function () { city(this.value); keep('n' + cur); }; $('#lq').oninput = draw;
  function open() { var h = hash().match(/^n(\d+)$/), n = h && D.npcs[h[1]]; if (n && n[1]) { $('#lc').value = n[4]; city(n[4], +h[1]); } else if (!h) city($('#lc').value); }
  open(); addEventListener('hashchange', open);
}

/* ---------- примерочная ---------- */
var SLOT = [[8, 'Шлем'], [14, 'Амулет'], [9, 'Броня'], [13, 'Плащ или мантия'], [5, 'Оружие'], [6, 'Щит или стрелы'], [10, 'Пояс'], [11, 'Штаны'], [12, 'Ботинки'], [15, 'Кольцо']];
function primerka() {
  var S = store.get('pr') || { k: 'voin', l: 5, s: {}, a: {} }, h = hash().match(/^s=(.+)$/);
  if (h) try { var z = h[1].split(';'); S = { k: /^(voin|luk|mag)$/.test(z[0]) ? z[0] : 'voin', l: Math.max(0, Math.min(50, +z[1] || 0)), s: {}, a: {} }; z.slice(2).forEach(function (q) { var p = q.split('.'); if (IT[p[1]] && IT[p[1]].s === +p[0]) { S.s[p[0]] = +p[1]; if (IT[p[2]] && IT[p[2]].a) S.a[p[0]] = +p[2]; } }); } catch (e) {}
  root.innerHTML = '<div class="tbar">' + step('pl', S.l, 'Уровень героя') + '<div class="fld grow"><label for="pb">Что подбирать</label><select id="pb"><option value="au">только из лавок за золото</option><option value="">любые вещи</option></select></div><button type="button" class="btn hot" id="pg">Подобрать по уровню</button><div class="sg" id="pk" role="group" aria-label="Кем играю"></div></div><div class="prm"><div class="slt" id="ps"></div><aside class="itg" id="pt" aria-live="polite"></aside></div>';
  chips($('#pk'), [['voin', 'Воин'], ['luk', 'Лучник'], ['mag', 'Маг']], S.k, function (k) { S.k = k; auto(); });
  var W = { voin: { 5: 'dmg', 6: 'def' }, luk: { 5: 'bow', 6: 'arrow' }, mag: { 5: 'suc', 6: 'def', 13: 'mdm' } };
  function fits(o, sl) { if (o.s !== sl || o.c === 'tool' || o.c === 'bag') return false; if (sl === 5) return S.k === 'luk' ? o.c === 'bow' : S.k === 'mag' ? o.c === 'staff' : o.c === 'sword'; if (sl === 6) return S.k === 'luk' ? o.c === 'arrow' : o.c === 'shield'; if (sl === 13 && S.k !== 'mag') return o.c !== 'robe'; return true; }
  function list(sl) { return Object.keys(IT).filter(function (k) { return fits(IT[k], sl) && (IT[k].l || 0) <= S.l; }).sort(function (a, b) { return (IT[b].l || 0) - (IT[a].l || 0) || IT[a].n.localeCompare(IT[b].n, 'ru'); }); }
  function score(o, sl) { var v = o.v || {}, m = W[S.k][sl], s = m && v[m] ? v[m] * 1e4 : 0; return s + (v.def || 0) * 100 + (v.res || 0) * 60 + (v.abs || 0) * 60 + (v.hp || 0) + (v.mp || 0) * (S.k === 'mag' ? 1 : .1) + (v.dex || 0) * (S.k === 'mag' ? 1 : 90) + (o.l || 0) * .1; }
  function auto() { var au = $('#pb').value === 'au'; S.s = {}; SLOT.forEach(function (q) { var b = null; list(q[0]).forEach(function (k) { var o = IT[k]; if (au && !(SOLD[k] || []).some(function (s) { return !s[1]; })) return; if (o.c === 'arrow') return; if (!b || score(o, q[0]) > score(IT[b], q[0])) b = k; }); if (b) S.s[q[0]] = +b; }); if (S.k === 'luk') S.s[6] = +(list(6).filter(function (k) { return SOLD[k]; }).sort(function (a, b) { return best(a)[1] - best(b)[1] || best(a)[2] - best(b)[2]; })[0] || 0) || undefined; Object.keys(S.a).forEach(function (k) { if (!artOk(+k, IT[S.a[k]])) delete S.a[k]; }); draw(); }
  function artOk(sl, a) { var o = IT[S.s[sl]]; return !!(o && a && o.c !== 'arrow' && a.a[2] === (sl === 5 ? 'w' : 'a') && (o.l || 0) >= a.a[3]); }
  function draw() {
    SLOT.forEach(function (q) { if (S.s[q[0]] && (!IT[S.s[q[0]]] || !fits(IT[S.s[q[0]]], q[0]) || (IT[S.s[q[0]]].l || 0) > S.l)) delete S.s[q[0]]; if (S.a[q[0]] && !artOk(q[0], IT[S.a[q[0]]])) delete S.a[q[0]]; });
    var arts = Object.keys(IT).filter(function (k) { return IT[k].a; });
    $('#ps').innerHTML = SLOT.map(function (q) {
      var s = q[0], id = S.s[s], al = arts.filter(function (k) { return artOk(s, IT[k]); }).sort(function (a, b) { return IT[a].a[0] - IT[b].a[0] || IT[a].a[1] - IT[b].a[1]; });
      return '<div class="sl">' + (id ? '<button type="button" class="lk" data-i="' + id + '" aria-label="' + esc(IT[id].n) + '">' + zn(IT[id].i) + '</button>' : '<span class="pus"></span>') + '<div><label for="s' + s + '">' + (s === 6 ? S.k === 'luk' ? 'Стрелы' : 'Щит' : s === 13 && S.k !== 'mag' ? 'Плащ' : q[1]) + '</label><select id="s' + s + '" data-s="' + s + '"><option value="">пусто</option>' + list(s).map(function (k) { return '<option value="' + k + '"' + (+k === id ? ' selected' : '') + '>' + esc(IT[k].n) + (IT[k].l ? ' (' + IT[k].l + ')' : '') + '</option>'; }).join('') + '</select></div><div><label for="a' + s + '">Артефакт</label><select id="a' + s + '" data-a="' + s + '"' + (al.length ? '' : ' disabled') + '><option value="">нет</option>' + al.map(function (k) { return '<option value="' + k + '"' + (+k === S.a[s] ? ' selected' : '') + '>' + esc(D.skills[IT[k].a[0]]) + ' +' + IT[k].a[1] + '</option>'; }).join('') + '</select></div></div>'; }).join('');
    var T = {}, ar = {}, pt = 0, au = 0, no = [];
    SLOT.forEach(function (q) { var id = S.s[q[0]], a = S.a[q[0]]; [id, a].forEach(function (x) { if (!x) return; var b = best(x); if (b) { pt += b[1]; au += b[2]; } else no.push(x); }); if (id) (IT[id].p || []).forEach(function (p) { var m = p.match(/^(.*) ([+-][\d,]+)$/); if (m) T[m[1]] = (T[m[1]] || 0) + parseFloat(m[2].replace(',', '.')); }); if (a) { var y = IT[a].a; ar[y[0]] = (ar[y[0]] || 0) + y[1]; } });
    var tk = Object.keys(T); $('#pt').innerHTML = '<h2>Что даёт комплект</h2>' + (tk.length || Object.keys(ar).length ? '<dl>' + tk.map(function (k) { return '<dt>' + esc(k) + '</dt><dd>+' + num(T[k]) + '</dd>'; }).join('') + Object.keys(ar).map(function (k) { return '<dt>' + esc(D.skills[k]) + ' (артефакты)</dt><dd>+' + ar[k] + '</dd>'; }).join('') + '</dl>' : '<p class="muted">Выберите вещи слева.</p>') + '<div class="sum">Купить в лавках<b>' + (pt || au ? price(pt, au) : '—') + '</b>' + (no.length ? '<span class="muted">Не продаются, нужно выбить или сделать: </span>' + no.map(function (k) { return it(k); }).join(', ') : '') + (S.k === 'luk' && S.s[6] ? '<span class="muted">Стрелы посчитаны за одну штуку.</span>' : '') + '</div><button type="button" class="btn" id="pc">Скопировать ссылку</button>';
    store.set('pr', S); keep('s=' + [S.k, S.l].concat(SLOT.filter(function (q) { return S.s[q[0]]; }).map(function (q) { return q[0] + '.' + S.s[q[0]] + (S.a[q[0]] ? '.' + S.a[q[0]] : ''); })).join(';'));
    $('#pc').onclick = function () { var b = this; (navigator.clipboard ? navigator.clipboard.writeText(location.href) : Promise.reject()).then(function () { b.textContent = 'Ссылка скопирована'; }, function () { b.textContent = 'Ссылка в адресной строке'; }); };
  }
  $('#ps').addEventListener('change', function (e) { var t = e.target, i = t.id; if (t.dataset.s) S.s[t.dataset.s] = +t.value || undefined; if (t.dataset.a) S.a[t.dataset.a] = +t.value || undefined; draw(); var n = document.getElementById(i); if (n) n.focus({ preventScroll: true }); });
  $('#pl').oninput = function () { S.l = Math.max(0, Math.min(50, +this.value || 0)); draw(); }; $('#pg').onclick = auto;
  if (Object.keys(S.s).length) draw(); else auto();
}

/* ---------- ремесло ---------- */
function remeslo() {
  var made = Object.keys(MAKE).filter(function (k) { return IT[k]; }).sort(function (a, b) { return IT[a].n.localeCompare(IT[b].n, 'ru'); }), kinds = {}; made.forEach(function (k) { push(kinds, IT[k].c, k); });
  var h = hash().match(/^p(\d+)$/), cur = h && MAKE[h[1]] ? h[1] : '10', sk = '';
  root.innerHTML = '<div class="tbar"><div class="fld grow"><label for="rp">Что делаем</label><select id="rp">' + Object.keys(CAT).filter(function (c) { return kinds[c]; }).map(function (c) { return '<optgroup label="' + CAT[c] + '">' + kinds[c].map(function (k) { return '<option value="' + k + '">' + esc(IT[k].n) + '</option>'; }).join('') + '</optgroup>'; }).join('') + '</select></div><div class="fld"><label for="rn">Сколько штук</label><input id="rn" type="number" inputmode="numeric" min="1" max="9999" value="1" style="width:130px"></div></div><div id="rr"></div><section><h2>Все рецепты</h2><div class="tbar">' + step('ru', 50, 'Навык до уровня') + '<div class="sg" id="rk" role="group" aria-label="Ремесло"></div></div><div class="vl" id="rl"></div></section>';
  $('#rp').value = cur;
  function where(id) {
    if (id === 104) return 'платина'; var l = [], b = best(id), o = OBJ[id], f = FROM[id]; if (b) l.push('в лавке за ' + price(b[1], b[2])); if (o) l.push(o.map(function (q) { return maps('o' + encodeURIComponent(q[0]), esc(q[0])); }).slice(0, 2).join(', ') + ' (навык ' + Math.min.apply(null, o.map(function (q) { return q[2]; })) + ')');
    if (f) l.push('с монстров: ' + f.slice(0, 3).map(function (x) { return '<button type="button" class="lk" data-m="' + x[0].id + '">' + esc(x[0].n) + '</button> ' + pct(x[1][3]); }).join(', ')); return l.join('; ') || 'в лавках и у монстров нет';
  }
  function calc() {
    var n = Math.max(1, Math.min(9999, +$('#rn').value || 1)), need = {}, order = [], raw = {}, seen = {};
    (function walk(id, way) { if (seen[id] || way[id]) return; way[id] = 1; var r = MAKE[id]; if (r) r.m.forEach(function (m) { walk(String(m[0]), way); }); delete way[id]; seen[id] = 1; order.push(id); })(cur, {});
    need[cur] = n; var steps = [];
    order.reverse().forEach(function (id) { var r = MAKE[id], q = need[id]; if (!q) return; if (!r || +id !== +cur && r.m.some(function (m) { return order.indexOf(String(m[0])) <= order.indexOf(id); })) { raw[id] = q; return; } var c = Math.ceil(q / (r.o[1] || 1)); steps.unshift([id, r, c]); r.m.forEach(function (m) { need[m[0]] = (need[m[0]] || 0) + m[1] * c; }); });
    var sks = {}, tools = {}; steps.forEach(function (s) { if (s[1].n) sks[s[1].n] = Math.max(sks[s[1].n] || 0, s[1].u || 0); (s[1].t || []).slice(0, 1).forEach(function (t) { tools[t] = 1; }); if (IT[s[1].id].c === 'tool') tools[s[1].id] = 1; });
    $('#rr').innerHTML = '<section><h2>' + it(cur) + ' × ' + num(n) + '</h2><div class="chi" style="margin-bottom:18px">' + Object.keys(sks).map(function (k) { return '<span>' + esc(D.skills[k]) + ': ' + sks[k] + ' уровень</span>'; }).join('') + '</div><h3 style="margin:0 0 10px;font-size:18px">Собрать или купить</h3><ul class="list">' + Object.keys(raw).map(function (k) { return '<li><b>' + it(k) + ' × ' + num(raw[k]) + '</b><br><span class="muted">' + where(+k) + '</span></li>'; }).join('') + '</ul>' + (Object.keys(tools).length ? '<h3 style="margin:0 0 10px;font-size:18px">Инструменты</h3><p>' + Object.keys(tools).map(function (k) { return it(k); }).join(' &nbsp; ') + '</p>' : '') + '<h3 style="margin:18px 0 10px;font-size:18px">По шагам</h3><ol class="shg">' + steps.map(function (s) { var r = s[1]; return '<li><b>' + it(s[0]) + ' × ' + num(s[2] * (r.o[1] || 1)) + '</b> из: ' + r.m.map(function (m) { return esc(low(IT[m[0]].n)) + ' × ' + num(m[1] * s[2]); }).join(', ') + '<small>' + it(r.id) + (r.s ? ' · ' + esc(r.s) : '') + (r.n ? ' · ' + esc(D.skills[r.n]) + ' ' + (r.u || 0) : '') + '</small></li>'; }).join('') + '</ol></section>';
  }
  function table() { var lv = $('#ru').value === '' ? 50 : +$('#ru').value, l = Object.keys(D.rec).map(function (k) { return D.rec[k]; }).filter(function (r) { return (r.u || 0) <= lv && (!sk || r.n === +sk); }).sort(function (a, b) { return a.n - b.n || (a.u || 0) - (b.u || 0); }); $('#rl').innerHTML = l.map(function (r) { var x = r.o ? r.o[0] : r.id, o = IT[x]; return '<button type="button" class="vk" ' + (r.o && MAKE[x] === r ? 'data-r="' + x + '"' : 'data-i="' + r.id + '"') + '>' + zn(o.i) + '<b>' + esc(o.n) + '</b><span class="ur">' + (r.n ? esc(D.skills[r.n]) + ', ' + (r.u || 0) + ' уровень' : 'без навыка') + '</span><span class="sv">' + r.m.map(function (m) { return esc(low(IT[m[0]].n)) + ' × ' + num(m[1]); }).join(', ') + '</span></button>'; }).join('') || '<p>Таких рецептов нет.</p>'; }
  chips($('#rk'), [['', 'Все']].concat([12, 13, 14, 15, 16].map(function (k) { return [k, D.skills[k]]; })), '', function (k) { sk = k; table(); });
  $('#rp').onchange = function () { cur = this.value; keep('p' + cur); calc(); }; $('#rn').oninput = calc; $('#ru').oninput = table;
  $('#rl').addEventListener('click', function (e) { var b = e.target.closest('[data-r]'); if (!b) return; cur = b.dataset.r; $('#rp').value = cur; keep('p' + cur); calc(); root.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); });
  calc(); table();
}

function fail(e) { if (window.console) console.error(e); if (root) root.innerHTML = '<p>Не удалось загрузить данные. Обновите страницу.</p>'; }
fetch('/assets/3d/data.json?v=' + VER).then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(function (d) { D = d; index(); ({ hub: hub, veshchi: veshchi, lavki: lavki, moby: moby, magiya: magiya, karta: karta, primerka: primerka, remeslo: remeslo })[P](); if (P !== 'lavki' && P !== 'karta') { byHash(); addEventListener('hashchange', byHash); } }).catch(fail);
})();
