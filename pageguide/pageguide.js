/* 페이지 사용 안내 — 인사·관리·추천·개척 페이지 공통 모듈
 * 쓰는 법: <script src="/pg/guides.js"></script><script src="/pg/pageguide.js" data-page="hr" defer></script>
 * 안내 글은 pageguide/guides.json 한 곳에만 있다(봇이 /pg/guides.js 로 내주고, 디스코드 링크 메시지도 같은 글을 쓴다). 페이지는 data-page 이름만 정한다.
 *  - 처음 온 사람: 이 페이지에서 할 일 3가지 카드 → [안내 따라가기]로 화면을 짚어 가며 설명
 *  - 탭·장마다 맨 위에 한 줄 설명(접을 수 있음)
 *  - 왼쪽 아래 [❓ 사용 안내] 버튼: 안내 다시 보기 · 탭 설명 켜기/끄기 · 메뉴 한눈에 보기
 */
(function () {
  "use strict";
  var me = document.currentScript;
  var PAGE = (me && me.dataset.page) || document.body.getAttribute("data-guide") || "";
  var BASE = (window.PAGE_GUIDES || {})[PAGE];
  if (!BASE) return;
  try { if (window.frameElement) return; } catch (e) {}             // 같은 사이트 안 숨은 창(추천 계산기 등)에서는 띄우지 않는다
  if (/[?&](pop|win|embed)=1/.test(location.search)) return;          // 따로 띄운 작은 창·끼워 넣은 화면도 마찬가지
  /* 한 페이지 안에 도구가 여럿이면(예: 추천 도구 모음의 예전 화면) 지금 도구에 맞는 안내(variants)를 고른다.
     variantFrom: "session:키" → 처음 열 때 sessionStorage 값 · current: [선택자, {화면 이름: 안내 이름}] → 지금 보고 있는 화면 */
  function curVariant(first) {
    var v = "";
    if (BASE.current) { var c = document.querySelector(BASE.current[0]); if (c) v = BASE.current[1][c.textContent.trim()] || ""; }
    if (!v && first && BASE.variantFrom) { var m = /^session:(.+)$/.exec(BASE.variantFrom); try { if (m) v = sessionStorage.getItem(m[1]) || ""; } catch (e) {} }
    return BASE.variants && BASE.variants[v] ? v : "";
  }
  var VAR = "", G = BASE;
  function useVariant(v) { VAR = v; G = v ? Object.assign({}, BASE, BASE.variants[v], { tabs: BASE.tabs }) : BASE; KEY = "pg:" + PAGE + (v ? ":" + v : "") + ":v" + (G.ver || 1); }
  var KEY = "", TIPKEY = "pg:" + PAGE + ":tips";
  useVariant("");
  var qs = new URLSearchParams(location.search);
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } }
  if (qs.has("guide")) { try { Object.keys(localStorage).forEach(function (k) { if (k.indexOf("pg:" + PAGE + ":") === 0) localStorage.removeItem(k); }); } catch (e) {} }   // ?guide=1 이면 처음 안내를 다시 띄운다
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var rich = function (s) { return esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>"); };   // **굵게**만 허용
  var mob = function () { return matchMedia("(max-width:899px)").matches; };
  var root = document.createElement("div"); root.className = "pg-root";
  function mount() { document.body.appendChild(root); }

  function pick(sel) {                                          // "a, b" 중 화면에 보이는 첫 요소
    if (!sel) return null;
    var list = Array.isArray(sel) ? sel : [sel];
    for (var i = 0; i < list.length; i++) {
      var els = document.querySelectorAll(list[i]);
      for (var j = 0; j < els.length; j++) { var r = els[j].getBoundingClientRect(); if (r.width > 0 && r.height > 0 && getComputedStyle(els[j]).visibility !== "hidden") return els[j]; }
    }
    return null;
  }
  function act(a) {                                             // 단계 전에 할 일: "click:선택자" 또는 "pick:장 번호(0부터)"
    if (!a) return;
    String(a).split(";").forEach(function (x) {
      var k = /^pick:(\d+)$/.exec(x.trim());                       // 바퀴 페이지(추천·개척): N번째 장 열기
      if (k) { var nd = document.querySelectorAll("#dnodes .dnode")[+k[1]]; if (nd && !nd.classList.contains("on")) nd.click(); return; }
      var m = /^click:(.+)$/.exec(x.trim()); if (!m) return;
      var el = pick(m[1]) || document.querySelector(m[1]); if (el) el.click();
    });
  }

  /* ---------- 탭·장 설명 ---------- */
  function tipsOn() { return store(TIPKEY) !== "off"; }
  function setTips(on) { store(TIPKEY, on ? null : "off"); document.documentElement.classList.toggle("pg-tips-off", !on); }
  function placeTips() {
    (G.tabs || []).forEach(function (t) {
      if (!t.panel || !t.text) return;
      if (t.match) { var mm = document.querySelector(t.match[0]); if (!mm || mm.textContent.indexOf(t.match[1]) < 0) return; }
      document.querySelectorAll(t.panel).forEach(function (p) {
        var host = t.after ? p.querySelector(t.after) : null;
        var cur = p.querySelector(":scope > .pg-tip, :scope > * > .pg-tip.pg-in");
        if (cur) return;
        var d = document.createElement("div"); d.className = "pg-tip" + (t.after ? " pg-in" : ""); d.setAttribute("role", "note");
        d.innerHTML = '<span class="pg-ic">' + esc(t.icon || "💡") + '</span><span class="pg-tx">' + rich(t.text) + '</span><button type="button" aria-label="설명 접기">접기</button>';
        d.querySelector("button").onclick = function () { setTips(false); toast("탭 설명을 접었어요. 왼쪽 아래 ❓ 사용 안내에서 다시 켤 수 있어요."); };
        if (host) host.insertAdjacentElement("afterend", d); else p.insertBefore(d, p.firstChild);
      });
    });
  }
  var tipTimer = 0;
  function watchTips() {                                        // 페이지가 탭 내용을 다시 그려도 설명이 남게
    placeTips();
    new MutationObserver(function () { clearTimeout(tipTimer); tipTimer = setTimeout(placeTips, 60); }).observe(document.body, { childList: true, subtree: true });
  }

  /* ---------- 처음 안내 카드 ---------- */
  function welcome() {
    var dim = document.createElement("div"); dim.className = "pg-dim";
    var n = (G.steps || []).length;
    dim.innerHTML = '<div class="pg-card pg-welcome" role="dialog" aria-modal="true" aria-labelledby="pg-wt">' +
      '<button class="pg-x" type="button" aria-label="닫기">✕</button>' +
      '<div class="pg-hd"><span class="pg-badge" aria-hidden="true">' + esc(G.icon || "✦") + '</span><div><div class="pg-kick">' + esc(G.kick || "처음 오셨나요?") + '</div><h2 id="pg-wt">' + esc(G.title) + '</h2></div></div>' +
      '<div class="pg-chips">' + (G.cmd ? '<span>디스코드 ' + esc(G.cmd) + '</span>' : "") + (G.who ? '<span>' + esc(G.who) + '</span>' : "") + '</div>' +
      '<p class="pg-intro">' + rich(G.intro) + '</p>' +
      '<ol>' + (G.does || []).map(function (x, i) { return '<li><span class="pg-n">' + (i + 1) + '</span><span class="pg-t">' + rich(x) + "</span></li>"; }).join("") + '</ol>' +
      '<div class="pg-row"><button class="pg-btn" type="button" data-k="skip">혼자 둘러볼게요</button>' +
      (n ? '<button class="pg-btn pri" type="button" data-k="go">화면 짚어 보기 (' + n + '단계)</button>' : "") + '</div>' +
      '<small class="pg-foot">왼쪽 아래 <b>사용 안내</b> 단추로 언제든 다시 볼 수 있어요.</small></div>';
    root.appendChild(dim);
    var done = function (go) { store(KEY, "1"); store("pg:" + PAGE + ":seen", String(G.ver || 1)); dim.remove(); if (go) tour(0); else pulse(); };
    dim.querySelector(".pg-x").onclick = function () { done(false); };
    dim.querySelector('[data-k="skip"]').onclick = function () { done(false); };
    var g = dim.querySelector('[data-k="go"]'); if (g) { g.onclick = function () { done(true); }; g.focus(); }
    dim.addEventListener("keydown", function (e) { if (e.key === "Escape") done(false); });
  }

  /* ---------- 화면 짚어 보기 ---------- */
  var T = null;
  function tour(i) {
    endTour(); useVariant(curVariant(false) || VAR);
    var steps = (G.steps || []).filter(function (s) { return !s.only || (s.only === "mobile") === mob(); });
    if (!steps.length) return;
    T = { i: 0, steps: steps, block: document.createElement("div"), spot: document.createElement("div"), bub: document.createElement("div") };
    T.block.className = "pg-block"; T.spot.className = "pg-spot"; T.bub.className = "pg-card pg-bub"; T.bub.setAttribute("role", "dialog");
    root.appendChild(T.block); root.appendChild(T.spot); root.appendChild(T.bub);
    T.key = function (e) { if (e.key === "Escape") endTour(); else if (e.key === "ArrowRight") go(T.i + 1); else if (e.key === "ArrowLeft") go(T.i - 1); };
    T.re = function () { if (T) place(); };
    addEventListener("keydown", T.key); addEventListener("resize", T.re); addEventListener("scroll", T.re, true);
    go(i || 0);
  }
  function go(i) {
    if (!T) return;
    if (i >= T.steps.length) { endTour(); pulse(); return; }
    if (i < 0) return;
    T.i = i; var s = T.steps[i];
    act(s.before);
    setTimeout(function () {
      if (!T) return;
      T.el = pick(s.el);
      if (T.el) T.el.scrollIntoView({ block: s.block || "center", behavior: "auto" });
      var last = i === T.steps.length - 1;
      T.bub.innerHTML = '<button class="pg-x" type="button" aria-label="안내 끝내기">✕</button>' +
        '<div class="pg-step"><span>' + (i + 1) + '</span> / ' + T.steps.length + '</div><div class="pg-prog"><i style="width:' + Math.round((i + 1) / T.steps.length * 100) + '%"></i></div><h3>' + esc(s.title) + '</h3><p>' + rich(s.text) + '</p>' +
        '<div class="pg-row"><button class="pg-btn pg-ghost" type="button" data-k="skip">그만 볼게요</button><span class="pg-sp"></span>' +
        '<button class="pg-btn" type="button" data-k="prev"' + (i ? "" : " disabled") + '>이전</button>' +
        '<button class="pg-btn pri" type="button" data-k="next">' + (last ? "다 봤어요" : "다음") + '</button></div>';
      T.bub.querySelector(".pg-x").onclick = endTour;
      T.bub.querySelector('[data-k="prev"]').onclick = function () { go(T.i - 1); };
      T.bub.querySelector('[data-k="skip"]').onclick = function () { endTour(); pulse(); };
      T.bub.querySelector('[data-k="next"]').onclick = function () { go(T.i + 1); };
      place(); T.bub.querySelector('[data-k="next"]').focus({ preventScroll: true });
    }, s.before ? (/pick:/.test(s.before) ? 800 : 220) : 30);
  }
  function place() {
    var el = T.el, b = T.bub, vw = innerWidth, vh = innerHeight, pad = 6;
    if (!el || !el.isConnected) {
      T.spot.className = "pg-spot pg-none"; T.spot.style.cssText = "left:50%;top:50%;width:0;height:0";
      b.style.left = Math.max(12, (vw - b.offsetWidth) / 2) + "px"; b.style.top = Math.max(12, (vh - b.offsetHeight) / 2) + "px"; return;
    }
    var r = el.getBoundingClientRect();
    var L = Math.max(4, r.left - pad), Tp = Math.max(4, r.top - pad), W = Math.min(vw - 8, r.width + pad * 2), H = Math.min(vh - 8, r.height + pad * 2);
    T.spot.className = "pg-spot"; T.spot.style.cssText = "left:" + L + "px;top:" + Tp + "px;width:" + W + "px;height:" + H + "px";
    var bw = b.offsetWidth, bh = b.offsetHeight, gap = 12, top;
    if (Tp + H + gap + bh <= vh - 8) top = Tp + H + gap;            // 아래 자리가 있으면 아래
    else if (Tp - gap - bh >= 8) top = Tp - gap - bh;               // 아니면 위
    else top = Math.max(8, vh - bh - 8);                             // 둘 다 없으면 화면 아래쪽
    var left = Math.min(Math.max(8, L + W / 2 - bw / 2), vw - bw - 8);
    if (top < Tp + H && top + bh > Tp && W > vw * 0.5 && L + W / 2 > vw / 2) left = 8;  // 큰 요소 위에 겹치면 옆으로 비킨다
    b.style.left = left + "px"; b.style.top = top + "px";
  }
  function endTour() {
    if (!T) return;
    removeEventListener("keydown", T.key); removeEventListener("resize", T.re); removeEventListener("scroll", T.re, true);
    T.block.remove(); T.spot.remove(); T.bub.remove(); T = null;
  }

  /* ---------- 왼쪽 아래 버튼과 안내 메뉴 ---------- */
  var fab, panel;
  function pulse() { if (!fab) return; fab.classList.remove("pg-pulse"); void fab.offsetWidth; fab.classList.add("pg-pulse"); }
  function toast(m) {
    var t = document.createElement("div"); t.className = "pg-card"; t.setAttribute("role", "status");
    t.style.cssText = "position:fixed;left:50%;bottom:calc(70px + var(--pg-fab-bottom,0px));transform:translateX(-50%);z-index:2147482999;padding:9px 14px;font-size:13px;max-width:calc(100vw - 24px)";
    t.textContent = m; root.appendChild(t); setTimeout(function () { t.remove(); }, 3200);
  }
  function togglePanel(open) {
    if (panel) { panel.remove(); panel = null; if (open !== true) return; }
    if (open === false) return;
    useVariant(curVariant(false) || VAR);
    panel = document.createElement("div"); panel.className = "pg-card pg-panel"; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", "사용 안내");
    var map = (G.tabs || []).filter(function (t) { return t.name; });
    panel.innerHTML = '<button class="pg-x" type="button" aria-label="닫기">✕</button><h3>' + esc(G.title) + ' 사용 안내</h3><div class="pg-who">' + esc(G.who || "") + " · " + rich(G.open || "") + '</div>' +
      '<div class="pg-acts"><button class="pg-btn pri" type="button" data-k="tour">화면 짚어 보기</button><button class="pg-btn" type="button" data-k="intro">처음 안내</button>' +
      ((G.tabs || []).length ? '<button class="pg-btn" type="button" data-k="tips">' + (tipsOn() ? "탭 설명 끄기" : "탭 설명 켜기") + '</button>' : "") + '</div>' +
      (map.length ? "<h4>" + esc(G.mapTitle || "메뉴 한눈에 보기") + '</h4><ul class="pg-map">' + map.map(function (t, k) { return '<li' + (t.go ? ' class="go" tabindex="0" data-i="' + k + '"' : "") + "><b>" + esc(t.name) + "</b><span>" + rich(t.text) + "</span></li>"; }).join("") + "</ul>" : "") +
      (G.help ? '<h4>막히면</h4><div style="font-size:13px;color:var(--pg-sub)">' + rich(G.help) + "</div>" : "");
    root.appendChild(panel);
    panel.querySelector(".pg-x").onclick = function () { togglePanel(false); };
    panel.querySelector('[data-k="tour"]').onclick = function () { togglePanel(false); tour(0); };
    panel.querySelector('[data-k="intro"]').onclick = function () { togglePanel(false); welcome(); };
    var tb = panel.querySelector('[data-k="tips"]'); if (tb) tb.onclick = function () { setTips(!tipsOn()); togglePanel(true); };
    panel.querySelectorAll(".pg-map li.go").forEach(function (li) {
      var f = function () { var t = map[+li.dataset.i]; togglePanel(false); act(t.go); var el = pick(t.panel); if (el) setTimeout(function () { el.scrollIntoView({ block: "start" }); }, 200); };
      li.onclick = f; li.onkeydown = function (e) { if (e.key === "Enter") f(); };
    });
  }
  /* ---------- 안내 단추 옮기기·숨기기: 길게 눌러 끌면 옮기고, 화면 아래 끝으로 끌어 내리면 숨긴다. 안내가 업데이트되면(ver) 다시 나온다 ---------- */
  var POSKEY = "pg:" + PAGE + ":fabpos", HIDEKEY = "pg:" + PAGE + ":fabhide";
  function fabPlace(p) {
    if (!p) { fab.style.left = fab.style.top = fab.style.right = ""; fab.style.bottom = ""; return; }
    var w = fab.offsetWidth || 110, h = fab.offsetHeight || 38;
    fab.style.left = Math.min(Math.max(6, p.x * innerWidth - w / 2), innerWidth - w - 6) + "px";
    fab.style.top = Math.min(Math.max(6, p.y * innerHeight - h / 2), innerHeight - h - 6) + "px"; fab.style.bottom = "auto";
  }
  function fabSetup() {
    if (store(HIDEKEY) === String(G.ver || 1)) fab.hidden = true; else store(HIDEKEY, null);        // 숨긴 뒤 안내가 바뀌면 다시 보인다
    var p = null; try { p = JSON.parse(store(POSKEY) || "null"); } catch (e) {}
    fabPlace(p); addEventListener("resize", function () { try { fabPlace(JSON.parse(store(POSKEY) || "null")); } catch (e) {} });
    var t = 0, sx = 0, sy = 0, on = false;
    fab.addEventListener("pointerdown", function (e) {
      if (e.button !== undefined && e.button !== 0) return;
      sx = e.clientX; sy = e.clientY; on = false; clearTimeout(t);
      t = setTimeout(function () { on = true; fab.classList.add("pg-dragging"); try { fab.setPointerCapture(e.pointerId); } catch (x) {} if (navigator.vibrate) navigator.vibrate(20); }, 380);
    });
    fab.addEventListener("pointermove", function (e) {
      if (!on) { if (Math.abs(e.clientX - sx) + Math.abs(e.clientY - sy) > 10) clearTimeout(t); return; }
      e.preventDefault(); var w = fab.offsetWidth, h = fab.offsetHeight;
      fab.style.left = (e.clientX - w / 2) + "px"; fab.style.top = (e.clientY - h / 2) + "px"; fab.style.bottom = "auto";
      fab.classList.toggle("pg-gone", e.clientY > innerHeight - 28);
    });
    var end = function (e) {
      clearTimeout(t); if (!on) return; on = false; fab._drag = true; fab.classList.remove("pg-dragging");
      if (e && e.clientY > innerHeight - 28) {                       // 화면 아래 끝까지 끌어 내리면 숨기기
        fab.classList.remove("pg-gone"); fab.hidden = true; store(HIDEKEY, String(G.ver || 1)); store(POSKEY, null); fabPlace(null);
        toast("사용 안내 단추를 숨겼어요. 안내가 업데이트되면 다시 나와요."); return;
      }
      var r = fab.getBoundingClientRect(); store(POSKEY, JSON.stringify({ x: (r.left + r.width / 2) / innerWidth, y: (r.top + r.height / 2) / innerHeight }));
      setTimeout(function () { fab._drag = false; }, 400);
    };
    fab.addEventListener("pointerup", end); fab.addEventListener("pointercancel", function () { clearTimeout(t); on = false; fab.classList.remove("pg-dragging", "pg-gone"); });
    fab.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }

  /* ---------- 업데이트 소식: 전에 본 적 있는 사람에게는 처음 안내 대신, 그 뒤로 바뀐 점(news)만 보여 준다 ---------- */
  function seenVer() {
    var v = +(store("pg:" + PAGE + ":seen") || 0);
    if (!v) { try { Object.keys(localStorage).forEach(function (k) { var m = new RegExp("^pg:" + PAGE + "(?::[^:]+)?:v(\\d+)$").exec(k); if (m) v = Math.max(v, +m[1]); }); } catch (e) {} }
    return v;
  }
  function news(since) {
    var L = (BASE.news || []).filter(function (n) { return +n.v > since; });
    if (!L.length) return false;
    var dim = document.createElement("div"); dim.className = "pg-dim";
    var items = []; L.slice().sort(function (a, b) { return b.v - a.v; }).forEach(function (n) { (n.items || []).forEach(function (x) { items.push({ d: n.d || "", x: x }); }); });
    dim.innerHTML = '<div class="pg-card pg-welcome pg-news" role="dialog" aria-modal="true" aria-labelledby="pg-nt">' +
      '<button class="pg-x" type="button" aria-label="닫기">✕</button>' +
      '<div class="pg-hd"><span class="pg-badge" aria-hidden="true">✨</span><div><div class="pg-kick">' + esc(G.title) + ' · 업데이트</div><h2 id="pg-nt">새로 바뀐 점</h2></div></div>' +
      '<ol>' + items.slice(0, 8).map(function (o, i) { return '<li><span class="pg-n">' + (i + 1) + '</span><span class="pg-t">' + rich(o.x) + (o.d ? ' <small class="pg-nd">' + esc(o.d) + '</small>' : "") + "</span></li>"; }).join("") + '</ol>' +
      '<div class="pg-row"><button class="pg-btn" type="button" data-k="all">전체 안내 보기</button><button class="pg-btn pri" type="button" data-k="ok">확인했어요</button></div></div>';
    root.appendChild(dim);
    var done = function () { store(KEY, "1"); store("pg:" + PAGE + ":seen", String(G.ver || 1)); dim.remove(); pulse(); };
    dim.querySelector(".pg-x").onclick = done; dim.querySelector('[data-k="ok"]').onclick = done;
    dim.querySelector('[data-k="all"]').onclick = function () { done(); togglePanel(true); };
    dim.addEventListener("keydown", function (e) { if (e.key === "Escape") done(); });
    dim.querySelector('[data-k="ok"]').focus();
    return true;
  }

  function start() {
    mount();
    var off = G.fabBottom || 0; if (typeof off === "object") off = mob() ? (off.mobile || 0) : (off.desktop || 0);
    document.documentElement.style.setProperty("--pg-fab-bottom", off + "px");
    fab = document.createElement("button"); fab.type = "button"; fab.className = "pg-fab"; fab.innerHTML = "<i>?</i>사용 안내";
    fab.setAttribute("aria-label", G.title + " 사용 안내 열기 (길게 누르고 끌면 옮겨지고, 화면 아래로 끌어 내리면 숨겨져요)");
    fab.onclick = function () { if (fab._drag) { fab._drag = false; return; } togglePanel(); };
    root.appendChild(fab); fabSetup();
    setTips(tipsOn()); watchTips();
    var later = function () {
      var h = document.querySelector(".pg-hold:not([hidden])"); if (h) { setTimeout(later, 800); return; }
      useVariant(curVariant(true)); if (store(KEY)) return;
      var sv = seenVer();
      if (sv) { if (!news(sv)) { store(KEY, "1"); store("pg:" + PAGE + ":seen", String(G.ver || 1)); } return; }   // 전에 본 사람: 바뀐 점만(없으면 조용히 넘김)
      welcome();
    };   // 페이지가 먼저 띄운 창(공지 팝업 등, .pg-hold)이 닫힌 뒤에
    setTimeout(later, G.delay || 600);
    window.PageGuide = { tour: tour, welcome: welcome, open: function () { togglePanel(true); } };
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
