/* 웹페이지 다국어: 한국어 화면 글자를 어휘표(DB sam_i18n)의 중국어(간체·번체)로 바꿔 보여 준다.
   언어 고르는 순서: 주소 ?lang= → 봇이 알려 준 언어(인증·/언어에서 고른 나라) → 이 기기에서 고른 언어 → 브라우저 언어 → 한국어.
   화면 왼쪽 아래 🌐 단추로 언제든 바꿀 수 있다. 어휘표에 없는 글자는 한국어 그대로 둔다. */
(function () {
  "use strict";
  var LANGS = { ko: "🇰🇷 한국어", "zh-CN": "🇨🇳 简体中文", "zh-TW": "🇹🇼 繁體中文" };
  function norm(v) {
    v = String(v || "").toLowerCase().replace("_", "-");
    if (v === "zh-tw" || v === "zh-hant" || v === "zh-hk" || v === "tw") return "zh-TW";
    if (v === "zh-cn" || v === "zh-hans" || v === "zh" || v === "cn") return "zh-CN";
    if (v === "ko" || v === "kr") return "ko";
    return "";
  }
  function cookie(k) { var m = document.cookie.match(new RegExp("(?:^|; )" + k + "=([^;]*)")); return m ? decodeURIComponent(m[1]) : ""; }
  function saved() { try { return localStorage.getItem("sgk_lang") || ""; } catch (e) { return ""; } }
  function save(l) {
    try { localStorage.setItem("sgk_lang", l); } catch (e) {}
    document.cookie = "sgk_lang=" + l + "; path=/; max-age=31536000; SameSite=Lax";
  }
  function pick() {
    var q = norm(new URLSearchParams(location.search).get("lang"));
    if (q) { save(q); return q; }
    var u = norm(saved()) || norm(cookie("sgk_lang")) || norm(window.SGK_LANG);
    if (u) return u;
    var n = String(navigator.language || "").toLowerCase();
    return n.indexOf("zh-tw") === 0 || n.indexOf("zh-hk") === 0 ? "zh-TW" : n.indexOf("zh") === 0 ? "zh-CN" : "ko";
  }
  var L = pick();

  function switcher() {
    if (document.getElementById("sgk-lang")) return;
    // 한국어로 보는 사람(대부분)에게는 단추를 띄우지 않는다: 아래 탭바·안내 단추를 가렸다(1-2 두배님 "추천사이트 이상해졌어").
    var nav = String(navigator.language || "").toLowerCase();
    if (L === "ko" && nav.indexOf("zh") !== 0) return;
    var s = document.createElement("select"); s.id = "sgk-lang"; s.setAttribute("data-noi18n", "1"); s.title = "Language";
    s.style.cssText = "position:fixed;left:0;top:38%;z-index:2147483000;max-width:118px;font:12px system-ui,sans-serif;padding:3px 4px;border-radius:0 8px 8px 0;border:1px solid rgba(128,128,128,.5);border-left:0;background:rgba(20,20,24,.82);color:#fff;opacity:.8";   // 왼쪽 가운데: 아래 탭바·안내 단추·맨 위 헤더와 겹치지 않게
    Object.keys(LANGS).forEach(function (k) { var o = document.createElement("option"); o.value = k; o.textContent = "🌐 " + LANGS[k]; if (k === L) o.selected = true; s.appendChild(o); });
    s.onchange = function () {
      save(s.value);
      var u = new URL(location.href); u.searchParams.delete("lang"); location.replace(u.toString());
    };
    (document.body || document.documentElement).appendChild(s);
  }
  function whenReady(f) { if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", f); else f(); }
  whenReady(switcher);
  if (L === "ko") return;
  document.documentElement.lang = L;

  var HG = /[가-힣]/, NUM = /\d+(?:\.\d+)?/g;
  var exact = Object.create(null), tpl = Object.create(null), phraseRe = null, phraseMap = Object.create(null);
  function build(d) {
    var ph = [];
    Object.keys(d).forEach(function (ko) {
      var v = d[ko]; if (!v) return;
      exact[ko] = v;
      var kn = ko.match(NUM);
      if (kn) {                                          // 숫자가 든 문구: 숫자 자리만 바꿔 끼우는 틀
        var vn = v.match(NUM) || [];
        if (vn.length === kn.length && kn.every(function (x, i) { return vn[i] === x; })) {
          var j = 0, t = v.replace(NUM, function () { return "\u0001" + (j++) + "\u0001"; });
          tpl[ko.replace(NUM, "\u0000")] = t;
        }
      }
      if (ko.length >= 2 && !NUM.test(ko)) ph.push(ko);
      NUM.lastIndex = 0;
    });
    ph.sort(function (a, b) { return b.length - a.length; });
    ph.forEach(function (k) { phraseMap[k] = d[k]; });
    if (ph.length) phraseRe = new RegExp(ph.map(function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }).join("|"), "g");
  }
  // 숫자 + 단위(어휘표에 통째로 없는 동적 문구용): "12위" → "第12名", "3월 4일" → "3月4日"
  var TW = L === "zh-TW";
  var UNITS = [
    [/(\d+)\s*월\s*(\d+)\s*일/g, "$1月$2日"], [/(\d+)\s*위/g, "第$1名"], [/(\d+)\s*명/g, "$1人"], [/(\d+)\s*개/g, TW ? "$1個" : "$1个"],
    [/(\d+)\s*건/g, "$1件"], [/(\d+)\s*점/g, "$1分"], [/(\d+)\s*시간/g, TW ? "$1小時" : "$1小时"], [/(\d+)\s*분/g, TW ? "$1分鐘" : "$1分钟"],
    [/(\d+)\s*초/g, "$1秒"], [/(\d+)\s*일/g, "$1日"], [/(\d+)\s*주/g, TW ? "$1週" : "$1周"], [/(\d+)\s*회/g, "$1次"], [/(\d+)\s*턴/g, TW ? "$1回合" : "$1回合"],
    [/(\d+)\s*월/g, "$1月"], [/(\d+)\s*년/g, "$1年"], [/(\d+)\s*군/g, TW ? "$1隊" : "$1队"], [/(\d+)\s*조/g, TW ? "$1組" : "$1组"]
  ];
  var CMDN = TW ? { "/인증": "/認證", "/언어": "/語言" } : { "/인증": "/认证", "/언어": "/语言" };
  function units(t) { UNITS.forEach(function (u) { t = t.replace(u[0], u[1]); }); return t; }
  function tr(s) {
    if (!s || !HG.test(s)) return null;
    if (/\n/.test(s)) {                                     // 여러 줄(HTML 줄바꿈)은 줄마다 옮긴다: 어휘표도 줄 단위로 모았다
      var parts = s.split(/(\s*\n\s*)/), ch = false;
      for (var i = 0; i < parts.length; i += 2) { var r = tr1(parts[i]); if (r != null) { parts[i] = r; ch = true; } }
      return ch ? parts.join("") : null;
    }
    return tr1(s);
  }
  function tr1(s) {
    if (!s || !HG.test(s)) return null;
    var m = s.match(/^([\s:,.·!?~\-\/*#>]*)([\s\S]*?)([\s:,.·!?~\-\/*#>]*)$/), a = m[1], t = m[2].replace(/\s+/g, " "), z = m[3];   // 앞뒤 문장부호는 떼고 찾는다(어휘표도 뗀 채로 모았다)
    if (exact[t]) return a + exact[t] + z;
    var nums = t.match(NUM);
    if (nums) {
      var k = tpl[t.replace(NUM, "\u0000")];
      if (k) return a + k.replace(/\u0001(\d+)\u0001/g, function (_, i) { return nums[+i]; }) + z;
    }
    var cmds = [], t2 = t.replace(/\/[가-힣]+/g, function (c) { cmds.push(CMDN[c] || c); return "\u0002" + (cmds.length - 1) + "\u0002"; });   // /추천 같은 명령어 이름은 그대로
    var out = phraseRe ? t2.replace(phraseRe, function (w) { return phraseMap[w] || w; }) : t2;
    out = out.replace(/\u0002(\d+)\u0002/g, function (_, i) { return cmds[+i]; });
    out = units(out);
    return out === t ? null : a + out + z;
  }
  var SKIP = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, NOSCRIPT: 1, CODE: 1, PRE: 1 };
  var done = new WeakMap();                                // 바꾼 글자 → 다시 바꾸지 않게
  function skipEl(el) {
    for (var e = el; e && e.nodeType === 1; e = e.parentNode) {
      if (SKIP[e.tagName] || e.isContentEditable || (e.hasAttribute && e.hasAttribute("data-noi18n"))) return true;
    }
    return false;
  }
  function doText(n) {
    if (done.get(n) === n.nodeValue) return;
    var p = n.parentNode; if (!p || skipEl(p)) return;
    var v = tr(n.nodeValue);
    if (v != null && v !== n.nodeValue) n.nodeValue = v;
    done.set(n, n.nodeValue);
  }
  var ATTRS = ["placeholder", "title", "aria-label", "alt", "data-tip"];
  function doAttrs(el) {
    if (skipEl(el)) return;
    ATTRS.forEach(function (a) {
      var v = el.getAttribute && el.getAttribute(a); if (!v) return;
      var t = tr(v); if (t != null && t !== v) el.setAttribute(a, t);
    });
    if (el.tagName === "INPUT" && /^(button|submit|reset)$/i.test(el.type) && el.value) { var t2 = tr(el.value); if (t2 != null) el.value = t2; }
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) return doText(root);
    if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;
    if (root.nodeType === 1) { if (skipEl(root)) return; doAttrs(root); }
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, null), n;
    while ((n = w.nextNode())) { if (n.nodeType === 3) doText(n); else doAttrs(n); }
  }
  var pend = [], timer = 0;
  function flush() { timer = 0; var q = pend; pend = []; q.forEach(walk); if (document.title) { var t = tr(document.title); if (t) document.title = t; } }
  function queue(n) { pend.push(n); if (!timer) timer = setTimeout(flush, 30); }

  var v = window.SGK_I18N_VER || "";
  fetch("/api/i18n?l=" + encodeURIComponent(L) + "&v=" + encodeURIComponent(v)).then(function (r) { return r.ok ? r.json() : {}; }).then(function (d) {
    build(d || {});
    whenReady(function () {
      walk(document.body); flush();
      new MutationObserver(function (ms) {
        ms.forEach(function (m) {
          if (m.type === "characterData") queue(m.target);
          else if (m.type === "attributes") queue(m.target);
          else m.addedNodes.forEach(queue);
        });
      }).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    });
  }).catch(function () {});
  window.SGK_TR = function (s) { var t = tr(String(s)); return t == null ? s : t; };   // 페이지 스크립트가 알림창 글 등을 옮길 때
})();
