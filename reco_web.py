"""추천덱 HTML 페이지(/reco): 내 추천덱(장수 카드·전법·돌·턴 순서·평가 버튼) + 추천덱 랭킹 + 시너지 점수."""
import html, json

TPL = r'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>덱 검색기</title>
<style>
:root{--bg:#0f1a18;--card:#16262a;--card2:#0e1718;--line:#2b4448;--txt:#e8efe9;--mute:#8fa8a3;--gold:#f0c75e;--jade:#5fcfb1}
@media (prefers-color-scheme: light){:root{--bg:#eef3f1;--card:#fff;--card2:#f4f8f6;--line:#cdd9d5;--txt:#1b2a27;--mute:#5d716c;--gold:#9a6b00;--jade:#0d8a6a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font-family:'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif;font-size:14px}
.wrap{max-width:1040px;margin:0 auto;padding:14px 14px 40px}h1{font-size:20px;margin:6px 0 2px}.sub{color:var(--mute);font-size:12px;margin-bottom:10px}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0}.tab,.sbtn{background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:7px 14px;cursor:pointer;font-size:13px;text-decoration:none}
.tab.on,.sbtn.on{background:var(--jade);color:#06231c;border-color:var(--jade);font-weight:700}.sp{flex:1}
.unit{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:14px}
.uh{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px}.badge{background:var(--gold);color:#2b2000;border-radius:14px;padding:2px 10px;font-weight:700;font-size:12px}
.uh .nm{font-size:16px;font-weight:700}.uh .tr{color:var(--mute);font-size:12px}.votes{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.vg{display:flex;align-items:center;gap:3px;background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:2px 4px;font-size:11px;color:var(--mute)}
.tpg{display:inline-flex;gap:3px;margin-left:4px;vertical-align:middle}.tpb{border:1px solid #d6d6d6;background:#fff;border-radius:10px;font-size:11px;line-height:1;padding:2px 5px;cursor:pointer;opacity:.55}.tpb.on{opacity:1}.tpb.u.on{background:#e3f6ea;border-color:#2e9f5f}.tpb.d.on{background:#fde8e6;border-color:#d9534f}
.vb{background:transparent;border:1px solid var(--line);color:var(--txt);border-radius:6px;padding:3px 7px;cursor:pointer;font-size:12px}.vb.u.on{background:#2e7d4f;border-color:#2e7d4f;color:#fff}.vb.d.on{background:#a64040;border-color:#a64040;color:#fff}
.hs{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}@media(max-width:760px){.hcols{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:6px}.hblk,.hcol,.hst{display:contents!important}.sumw{display:block!important}.stw{display:none!important}.stw.op{display:block!important}.r1{grid-row:1}.r2{grid-row:2}.r3{grid-row:3}.r4{grid-row:4}.r5{grid-row:5;grid-column:1/-1}.c0{grid-column:1}.c1{grid-column:2}.c2{grid-column:3}.sumw{display:block}.sbs{display:block!important}.sbs0{display:block!important}.stw{display:none}.stw.op{display:block}.sbx{display:block!important}.sbn{display:inline!important;font-size:14px}.hs{gap:5px;grid-template-columns:repeat(3,minmax(0,1fr))}.unit{padding:8px}.h,.hi,.tac>div{min-width:0}.h{flex-direction:column;gap:5px;padding:5px}.pic{width:100%;height:auto;aspect-ratio:3/4}.pic .lb{font-size:11px;padding:12px 0 2px}
 .hn{font-size:13px;flex-wrap:wrap;gap:3px}.nat{font-size:10px;padding:0 4px}.hi>.m,.hi>.sk{display:none}.stats{gap:2px}.stats span{font-size:9.5px;padding:0 3px}.stats span:nth-child(-n+3){display:none}
 .tac{gap:4px;margin-top:3px}.tac img{width:20px;height:28px}.tac .t{font-size:11px;line-height:1.2;word-break:keep-all}.tac .k{display:none}.eqp{font-size:10px}.src{font-size:10px}
 .gems{margin-bottom:0}.rk{transform:scale(.85)}}
.h{background:var(--card2);border:1px solid var(--line);border-radius:10px;padding:8px;display:flex;gap:10px}
.pic{position:relative;width:96px;height:150px;flex:none;border-radius:6px;overflow:hidden;background:#0a1110}.pic img.p{width:100%;height:100%;object-fit:cover}
.pic .lb{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,rgba(0,0,0,.85));color:#fff;text-align:center;font-size:12px;padding:16px 0 3px}
.gems{display:flex;justify-content:center;gap:1px;margin-bottom:1px}.gems i{width:13px;height:17px;background:var(--st) center/contain no-repeat;filter:grayscale(1) brightness(.5);display:block}.gems i.on{filter:none}
.hi{flex:1;min-width:0}.hn{font-size:16px;font-weight:700;display:flex;align-items:center;gap:6px}.nat{font-size:11px;padding:0 6px;border-radius:5px;color:#10201a}
.rk{margin-left:auto;background:var(--jade);color:#06231c;border-radius:8px;width:22px;height:22px;display:inline-flex;align-items:center;justify-content:center;font-size:12px}
.lgturn{background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:4px 8px;margin:4px 0;font-size:12px}.lgturn summary{cursor:pointer;padding:3px 0}.lgr{display:grid;grid-template-columns:1fr auto 70px;gap:6px;align-items:center;padding:2px 0;border-top:1px dashed var(--line)}.lgt{color:var(--gold)}.lgd{color:#ea7a62;font-weight:700}.lgh{color:var(--jade);font-weight:700}.lgs{color:var(--mute)}.lgc{color:var(--gold)}.lg-a{color:var(--jade)}.lg-e{color:#ea7a62}.lgb{display:block;height:5px;background:var(--line);border-radius:3px;overflow:hidden}.lgb i{display:block;height:100%;background:var(--jade)}.lgsnap{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:4px 10px;margin-top:6px;padding-top:6px;border-top:1px solid var(--line)}.lgsnap>div{display:grid;grid-template-columns:auto 1fr auto;gap:5px;align-items:center}.m{color:var(--mute);font-size:11px}.sk{color:var(--gold);font-size:12px}.stats{display:flex;gap:4px;flex-wrap:wrap;margin:3px 0}.stats span{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:0 5px;font-size:11px}.stats b{color:var(--jade)}.stats em{font-style:normal;color:#4cd37a}
.tac{display:flex;gap:6px;align-items:center;margin-top:5px}.tac img{width:26px;height:38px;border-radius:3px;object-fit:cover;background:#0a1110}.tac .t{font-size:13px;font-weight:600}.tac .k{font-size:11px}
.dot{color:#f0966c}.burst{color:#ea5a42}.norm{color:var(--mute)}.heal{color:#5ecfb1}.sup{color:#7fa6d1}.src{color:#f0966c;font-size:11px}.empty{color:var(--mute);font-size:12px;border:1px dashed var(--line);border-radius:6px;padding:6px;margin-top:5px}
.flow{margin-top:10px;font-size:12px;line-height:1.7}.flow div{display:flex;gap:8px}.flow b{width:64px;flex:none;color:var(--gold)}.flow span{color:var(--txt)}
table{width:100%;border-collapse:collapse;font-size:13px}th{color:var(--mute);font-size:11px;text-align:left;padding:6px;border-bottom:1px solid var(--line)}td{padding:7px 6px;border-bottom:1px solid var(--line)}
.pin{background:var(--card2);border:1px solid var(--line);color:var(--txt);border-radius:6px;padding:3px 8px;cursor:pointer;font-size:12px}.pin.on{background:var(--gold);color:#2b2000;border-color:var(--gold);font-weight:700}
h2{font-size:15px;color:var(--gold);margin:18px 0 8px}.chip{display:inline-block;background:var(--card2);border:1px solid var(--line);border-radius:12px;padding:0 8px;margin:1px;font-size:12px}
.fm{display:inline-flex;align-items:center;gap:4px;margin-right:6px}.fg{display:inline-grid;grid-template-columns:repeat(3,7px);gap:1px}.fg i{width:7px;height:7px;border-radius:2px;background:#cdd6d2}.fg i.on{background:#d9a94a}
.eqp{font-size:11.5px;color:#6b7c76;margin-top:3px}.eqp b{color:#8a6a1c}
.trow{margin-top:6px}.trow .rl{display:none}.tc{background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:5px 6px;min-width:0}.tc .tac{margin-top:0}
.tinfo{margin-top:6px}.tinfo summary{cursor:pointer;font-size:13px;font-weight:700;color:var(--gold);padding:4px 0}.tinfo .tc{white-space:normal;line-height:1.4}
.bs{border:1px solid var(--line);background:var(--card2);border-radius:8px;padding:5px 7px;display:flex;align-items:center;gap:5px;min-height:44px;cursor:pointer;position:relative;font-size:13px;min-width:0}.bs.empty{color:var(--mute);justify-content:center}.bs.dis{opacity:.4;cursor:default}.bs.sel{border-color:var(--jade);box-shadow:0 0 0 2px var(--jade)}.bs.t span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12px}.bs .x{margin-left:auto;font-style:normal;color:var(--mute);font-size:11px;padding:2px 4px}.bs b{font-size:13px}
#tip{position:fixed;z-index:99;display:none;max-width:320px;pointer-events:none;background:linear-gradient(160deg,#16322d,#0e1d1a);color:#e8efe9;border:1px solid var(--jade);border-left:4px solid var(--gold);border-radius:10px;padding:9px 12px;font-size:12.5px;line-height:1.5;box-shadow:0 8px 24px rgba(0,0,0,.35)}#tip b{font-size:14px;color:var(--gold)}#tip .tm{color:#9fc3bb;font-size:11px}#tip .tk{color:var(--jade);font-size:11px;margin-top:2px}#tip .td{margin-top:4px;color:#dfe9e4}
@media(hover:hover){.oc.sc,.oc.hc{transition:transform .12s,box-shadow .12s,border-color .12s}.oc.sc:hover,.oc.hc:hover{transform:translateY(-2px);border-color:var(--jade);box-shadow:0 6px 16px rgba(0,0,0,.22)}.tac[data-tip]:hover{background:var(--card2);border-radius:8px}.bs:hover{border-color:var(--jade)}}
.gh.rec{color:var(--jade);font-weight:700;border-bottom-color:var(--jade)}.kw.rc{color:var(--jade)}.pdet{border-left:4px solid var(--gold);background:linear-gradient(160deg,var(--card),var(--card2))}.pdet .nm b{font-size:15px}
.bs img{pointer-events:none;-webkit-user-drag:none}.dgh{position:fixed;z-index:120;pointer-events:none;background:var(--jade);color:#06231c;font-weight:700;border-radius:8px;padding:5px 10px;font-size:13px;box-shadow:0 6px 18px rgba(0,0,0,.35);opacity:.95}.bs.dsrc{opacity:.35}.bs.dz{border-color:var(--gold);box-shadow:0 0 0 2px var(--gold);background:rgba(240,199,94,.15)}body.dragging{user-select:none;-webkit-user-select:none;cursor:grabbing}.bs[data-tu],.bs[data-du]{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}.dh{font-size:11px}
.shm{position:fixed;inset:0;z-index:130;background:rgba(0,0,0,.7);overflow:auto;padding:14px}.shb{max-width:760px;margin:0 auto;background:var(--card);border-radius:12px;padding:12px}.shb img{width:100%;border-radius:8px;margin-top:8px;display:block}
.kw{display:block;font-size:10px;color:var(--gold)}.picker{display:flex;flex-direction:column;overflow:hidden!important;max-height:62vh}.picker>.bar{flex:none;margin:0 0 6px}#pdet{flex:none}#pl{flex:1;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding-right:2px}.pdet.empty{text-align:center;padding:10px}.pdet{background:var(--card);border:1px solid var(--jade);border-radius:10px;padding:8px;margin:6px 0}.pdet .dsc{font-size:12.5px;line-height:1.5;margin:4px 0}.oc.pd{border-color:var(--gold);box-shadow:0 0 0 2px var(--gold)}.picker{position:sticky;top:0;z-index:5;background:var(--bg);border:2px solid var(--jade);border-radius:12px;padding:8px;margin-bottom:12px;}
.hchips{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}.hchip{position:relative;display:inline-block}.hchip .th{width:34px;height:42px;border-radius:6px;object-fit:cover;display:block}.hchip .ct{position:absolute;right:0;bottom:0;background:#0d7a66;color:#fff;font-style:normal;font-size:10px;font-weight:700;padding:0 4px;border-radius:6px 0 6px 0}.ans{border-top:1px dashed var(--line);margin-top:10px;padding-top:8px}.ans.ad{background:rgba(13,122,102,.07);border-radius:8px;padding:8px}.ansb{border:2px solid #0d7a66}.fmr{display:flex;align-items:center;gap:8px;margin:6px 0}.sbs{width:100%;box-sizing:border-box}.uh .dh{flex-basis:100%}.bs.ro{cursor:default}.bs.no{opacity:.55;border-style:dashed}.sbs.ro{cursor:default;pointer-events:none}.sbs.ro .sm{color:var(--mute)}.sbs.ro .sn em{font-style:normal;color:#0d7a66;font-size:10px;margin-left:1px}.mkv{margin-top:8px;background:var(--card2)}.bwrap{max-width:820px;margin:0 auto}.hcols{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:6px!important}.hblk,.hcol,.hst{display:contents!important}.r1{grid-row:1}.r2{grid-row:2}.r3{grid-row:3}.r4{grid-row:4}.r5{grid-row:5;grid-column:1/-1}.c0{grid-column:1}.c1{grid-column:2}.c2{grid-column:3}.sumw{display:block!important}.sbs,.sbs0{display:block!important}.stw{display:none!important}.stw.op{display:block!important}.sbx{display:block!important}.sbn{display:inline!important;font-size:14px}
.rn{margin:4px 0}.bimg{max-width:100%;max-height:360px;border-radius:8px;border:1px solid var(--line);display:block;margin:6px 0}.bprev{display:flex;align-items:flex-end;gap:8px;margin:6px 0}.bprev .bimg{max-height:120px;margin:0}.bdb{white-space:pre-wrap;word-break:break-word;margin:6px 0;line-height:1.55}.bdb.cl{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.bcs{border-top:1px dashed var(--line);margin-top:8px;padding-top:6px}.bc{padding:4px 0;border-bottom:1px solid var(--line);font-size:14px}.bc:last-of-type{border:0}.vb.d.on{background:#c0443a;color:#fff}.ttl{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}.ttl h1{margin:0 0 6px;flex:1 1 0;min-width:0;display:flex;gap:.3em;white-space:nowrap}.ttl h1 .ttn{min-width:0;overflow:hidden;text-overflow:ellipsis}.ttl h1 .tts{flex:none}.ttl>:not(h1){flex:none}
.dav{width:26px;height:26px;border-radius:50%;object-fit:cover;object-position:50% 15%;border:2px solid var(--gold);background:var(--card2);flex:none;margin-right:6px;vertical-align:middle}
.wrm{display:flex;align-items:center;gap:0;margin:4px 0}.wrm .wn{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.wrm b{margin-left:8px;font-size:14px}.dbtn{flex:none;white-space:nowrap}.hcols{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:8px}.hblk{display:flex;gap:8px;align-items:flex-start;min-width:0}.hcol{flex:0 0 130px;display:flex;flex-direction:column;gap:6px;min-width:0}.hst{flex:1;min-width:0}.sumw{display:none}.sbs,.sbs0{display:none}.sbs{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:4px 6px;text-align:left;cursor:pointer;font:inherit}.sbs.op{border-color:#0d7a66;background:var(--card2)}.sbs .sn{display:grid;grid-template-columns:1fr 1fr;gap:0 6px;font-weight:700;font-size:12px;color:#9a6b00}.sbs .sn i{font-style:normal;color:var(--mute);font-weight:600;margin-right:2px;font-size:11px}.sbs .sm{display:block;font-size:11px;color:#0d7a66;margin-top:2px;font-weight:700}.sbn{display:none}.sbx{border:1px solid var(--line);border-radius:10px;padding:6px 8px 8px;background:var(--card)}.sbh{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:12px;margin-bottom:4px}.sbt{display:flex;align-items:center;gap:6px;margin-bottom:5px}.sbt .sbtn{padding:4px 10px}.avl{flex:1;text-align:center;background:var(--card2);border:1px solid var(--line);border-radius:8px;padding:4px 6px;font-size:13px;color:var(--mute)}.avl b{color:#0d7a66;font-size:15px;margin-left:4px}.avl b.full{color:#b3541e}.avl i{font-style:normal;font-size:11px;margin-left:2px}.sbr{position:relative;display:flex;align-items:center;gap:6px;margin-top:4px;padding:3px 4px 3px 6px;background:var(--card2);border:1px solid var(--line);border-radius:8px}.sic{width:24px;height:24px;border-radius:6px;background:#0d7a66;color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;flex:none}.sl{font-weight:700;font-size:14px;min-width:34px}.sv{flex:1;font-weight:800;font-size:15px;color:#9a6b00;white-space:nowrap}.sv em{font-style:normal;font-size:12px;color:#0d7a66;margin-left:3px;font-weight:700}.rcm{background:#e8873a;color:#fff;font-size:10px;font-weight:700;padding:1px 6px;border-radius:9px;margin-left:-2px}.stb{border:1px solid var(--line);background:#fff;color:#0d7a66;border-radius:6px;width:32px;height:30px;font-size:17px;line-height:1;cursor:pointer;padding:0;font-weight:700}.stb:hover:not(:disabled){background:#0d7a66;color:#fff}.stb:disabled{opacity:.35;cursor:default}
.mk .nm{font-size:15px}.strat{background:#f0c75e;color:#2b2000;border-radius:10px;padding:1px 8px;font-size:11px;font-weight:700}.mu{display:grid;grid-template-columns:22px repeat(3,minmax(0,1fr));gap:6px;align-items:start;margin-top:5px}.badge.s{padding:0 6px;text-align:center;height:20px}.mh{display:flex;gap:5px;font-size:12px;min-width:0}.mh .th{flex:none}.mh.no .th{opacity:.45}.mt{font-size:11px;color:var(--jade);line-height:1.3}.mt.no{color:var(--mute);text-decoration:line-through}.x1{color:#c0504d;font-size:10px}.vb:disabled{opacity:.5;cursor:default}
@media(max-width:760px){.mu{grid-template-columns:18px repeat(3,minmax(0,1fr));gap:3px}.mh{flex-direction:column;gap:2px}.bs{padding:3px;font-size:11px;flex-direction:column;align-items:flex-start;gap:2px}.bs .x{position:absolute;top:0;right:0}.picker{max-height:66vh}}
.fr{width:100%;height:78vh;border:1px solid var(--line);border-radius:12px;background:#fff}.vs{width:2px;height:24px;background:var(--line);margin:0 2px}.tab.late{background:#f7f2e4}.tab.mt,.tab.lt{font-weight:700;background:var(--card2)}.tab.lt{background:#efe6c8}.mo{font-weight:700}
.ocs{display:flex;flex-wrap:wrap;gap:6px}.oc{display:flex;align-items:center;gap:6px;text-align:left}.oc .nm{font-weight:600}.oc .m{display:block;font-size:11px;color:var(--mute)}.th{width:33px;height:42px;border-radius:5px;object-fit:cover}.ts{width:30px;height:30px;border-radius:5px;object-fit:cover}.sts{display:flex;gap:3px;margin-top:3px}.sg{width:14px;height:18px;background:var(--st) center/contain no-repeat;filter:grayscale(1) brightness(.45);cursor:pointer;display:block}.sg.on{filter:none}.gh{flex:0 0 100%;font-size:12px;color:var(--gold);margin:6px 0 0;border-bottom:1px solid var(--line)}.oc{background:var(--card2);border:1px solid var(--line);color:var(--mute);border-radius:8px;padding:4px 9px;cursor:pointer;font-size:13px;opacity:.7}.oc.on{opacity:1;color:var(--txt);border-color:#2e9f5f;background:rgba(46,159,95,.15);font-weight:600}.sq{background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:8px;padding:7px 10px;font-size:13px;min-width:160px}\n.rw{cursor:pointer}.rw:hover{background:var(--card2)}.dt td{background:var(--card2)}.dr{display:flex;gap:10px;margin:6px 0}.dr>b{width:70px;flex:none;color:var(--gold);font-size:12px}.dh{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;flex:1}.dc{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px;line-height:2}.ownt{color:#2e9f5f}.tk{display:inline-flex;align-items:center;gap:3px;border:1px solid var(--line);border-radius:6px;padding:0 5px;font-size:12px;background:var(--card2)}.tk.own{border-color:#2e9f5f;color:#2e9f5f;font-weight:700}.tk img{width:16px;height:23px;object-fit:cover;border-radius:2px}
@media(max-width:760px){.dh{grid-template-columns:1fr}}
.err{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;text-align:center}
.eqt{display:flex;flex-direction:column;gap:6px}.eqr{display:flex;gap:6px;align-items:stretch}.eql{flex:0 0 52px;color:#fff;border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:4px 0}.eql b{font-size:22px;line-height:1}.eql span{font-size:10px;opacity:.9}.eqc{flex:1;display:flex;flex-wrap:wrap;gap:6px}.eqi{flex:1 1 150px;max-width:100%;border:1px solid;border-radius:8px;padding:6px 8px;background:var(--card,#fff);display:flex;flex-direction:column;gap:2px;font-size:12px}.eqi b{font-size:14px}.eqi small{color:#8a9a94;font-size:10.5px}
.tg{display:inline-flex;align-items:center;gap:1px;font-size:10px;color:var(--gold,#e0b65a);margin-left:3px}.tg:before{content:"";width:9px;height:12px;background:var(--st) center/contain no-repeat}
/* 초록 하단탭 테마 */
:root{--bg:#f3f8f3;--card:#fff;--card2:#eef5ee;--line:#d5e2d6;--txt:#17261a;--mute:#5d7262;--gold:#9a6b00;--jade:#2e7d32}
@media (prefers-color-scheme: dark){:root{--bg:#0d140e;--card:#1a251b;--card2:#121b13;--line:#2a3a2c;--txt:#e6f0e7;--mute:#9bb09e;--gold:#f0c75e;--jade:#66bb6a}}
.tab.on,.sbtn.on{color:#fff}@media (prefers-color-scheme: dark){.tab.on,.sbtn.on{color:#0d1f0f}}
.wrap{padding-bottom:84px}.mb{position:fixed;left:0;right:0;bottom:0;z-index:50;display:flex;background:var(--card);border-top:1px solid var(--line);padding-bottom:env(safe-area-inset-bottom,0)}
.mb button{flex:1;border:0;background:none;color:var(--mute);padding:8px 2px 10px;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:11px;cursor:pointer;font-family:inherit}
.mb button i{font-style:normal;font-size:19px}.mb button.on{color:var(--jade);font-weight:700}
.mb .x{display:none}
@media(min-width:900px){.mb{flex-wrap:wrap;justify-content:center;gap:2px;padding-top:4px}.mb .x{display:flex}.mb .mo{display:none}.mb button{flex:0 0 auto;flex-direction:row;gap:6px;padding:9px 13px;font-size:13px;border-radius:8px}.mb button i{font-size:16px}.wrap{padding-bottom:120px}}
.mbg{position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.4);display:flex;align-items:flex-end}
.msh{width:100%;max-height:70vh;overflow:auto;background:var(--card);border-radius:18px 18px 0 0;padding:14px 14px calc(14px + env(safe-area-inset-bottom,0));display:grid;grid-template-columns:1fr 1fr;gap:8px}
.msh h4{grid-column:1/-1;margin:0 0 2px;font-size:13px;color:var(--mute)}.msh button{padding:12px;border-radius:10px;border:1px solid var(--line);background:var(--card2);color:var(--txt);text-align:left;font-weight:600;font-size:13px;cursor:pointer;font-family:inherit}.msh button.on{background:var(--jade);color:#fff;border-color:var(--jade)}
.sbar{display:flex;gap:6px;align-items:center;margin:8px 0}
@media(max-width:699px){#pdet{max-height:120px;overflow-y:auto;-webkit-overflow-scrolling:touch}}
@media(min-width:700px){.picker.pt{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,34%);grid-template-rows:auto minmax(0,1fr);column-gap:12px;max-height:72vh}.picker.pt>.bar{grid-column:1/-1}.picker.pt #pl{grid-column:1;grid-row:2;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));align-content:start;gap:6px}.picker.pt #pl .gh{grid-column:1/-1}.picker.pt #pdet{grid-column:2;grid-row:2;overflow-y:auto;align-self:start;max-height:100%}.picker.pt .pdet{margin:0;padding:12px}}
.stb{touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}

/* 5부대 편성기 */
.builder-hero{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;padding:16px;border-radius:12px;color:#eef5ef;background:repeating-radial-gradient(ellipse at 105% 110%,transparent 0 12px,#b6dcac24 13px 14px,transparent 15px 22px),linear-gradient(115deg,#173c30,#234c3e)}
.builder-hero h2{margin:2px 0 4px;color:inherit;font-size:clamp(22px,4vw,30px);letter-spacing:-.045em}.builder-hero p{margin:0;color:#d5e7dc;font-size:12px}.builder-kicker{font-size:11px;letter-spacing:.14em;color:#d5e7dc}
.builder-hero .sbtn.on{color:#f3f7ee;background:#254c3e;border-color:#8fae9d}
.builder-board{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin:10px 0}
.builder-board .sbtn{min-width:0;min-height:46px;padding:5px;text-align:center}.builder-board small{display:block;font-size:11px}
.builder-tools{margin:8px 0}.builder-tools .sbtn{padding:6px 9px}
.builder-unit .uh{margin-bottom:6px}.builder-unit .uh h3{margin:0;font-size:16px}.builder-unit .fmr{display:flex;flex-wrap:wrap}
.builder-unit select.sq{min-width:0;max-width:100%}.builder-form{display:flex;align-items:center;gap:6px}
.builder-slots{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.builder-card{min-width:0;display:flex;flex-direction:column;gap:5px;border:1px solid var(--line);border-radius:9px;padding:6px;background:var(--card2)}
.builder-cell{position:relative;min-width:0}.builder-card .bs{width:100%;font:inherit;color:var(--txt);text-align:left;margin:0;background:var(--card);padding:5px 24px 5px 6px}
.builder-card .bs.empty{padding:5px 6px;color:var(--mute)}.builder-card .bs.t span{white-space:normal;overflow-wrap:anywhere}
.builder-card .builder-hero-slot{flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:6px 24px}
.builder-card .builder-hero-slot .th{width:62px;height:94px;object-fit:contain}
.builder-card .builder-clear{position:absolute;top:4px;right:4px;border:0;background:transparent;color:var(--mute);padding:3px;font-size:13px;cursor:pointer}
.builder-skills{display:grid;gap:5px;align-content:start}
.builder-card .sbs{min-height:44px}
.builder-editor{grid-column:1/-1;margin-top:1px}.builder-editor .sbx{margin:0}
.builder-editor .sbr{flex-wrap:wrap}.builder-editor .sl,.builder-editor .sv{min-width:0}
.builder-editor .builder-stat-input{width:57px;min-height:34px;background:var(--card);color:var(--txt);border:1px solid var(--line);border-radius:6px;padding:4px 6px;font:inherit}
.builder-editor .stb{background:var(--card);color:var(--jade)}
.builder-slots .picker{grid-column:1/-1;position:static;margin:0;scroll-margin-block-end:84px}
.builder-slots .picker .sq{width:min(100%,310px);min-width:0}
.builder-slots .picker h4{font-size:14px;margin:0}
@media(min-width:601px){.builder-card{grid-row:1}}
@media(max-width:600px){
  .builder-hero{padding:12px}.builder-board{gap:4px}.builder-board .sbtn{font-size:12px;padding:3px}
  .builder-slots{grid-template-columns:minmax(0,1fr);gap:6px}
  .builder-card{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);align-items:stretch}
  .builder-card .builder-hero-slot{flex-direction:row;justify-content:flex-start;min-height:100%;padding-left:5px}
  .builder-card .builder-hero-slot .th{width:38px;height:57px;flex:none}
  .builder-card .bs.t{flex-direction:row;align-items:center}.builder-card .bs.t .ts{width:22px;height:22px;flex:none}
  .builder-card .sbs{grid-column:1/-1}
  .builder-editor .sic{display:none}.builder-editor .sbr{gap:4px}.builder-editor .builder-stat-input{width:52px}
}
@media(pointer:coarse){
  .builder-editor .builder-stat-input{min-height:44px;font-size:16px}
  .builder-editor .stb{height:44px;width:38px}
  .builder-card .builder-clear{min-width:28px;min-height:32px}
}

/* 개인 추천 편성 */
.reco-head{padding:16px;border-radius:12px;color:#eef5ef;background:repeating-radial-gradient(ellipse at 105% 110%,transparent 0 12px,#b6dcac24 13px 14px,transparent 15px 22px),linear-gradient(115deg,#173c30,#234c3e)}
.reco-head h2{color:inherit;font-size:clamp(22px,4vw,30px);margin:3px 0;letter-spacing:-.04em}
.reco-head .m{color:#d5e7dc}.reco-layout{display:grid;grid-template-columns:164px minmax(0,1fr);gap:8px;align-items:start}
.reco-list{display:grid;gap:5px}.reco-list .sbtn{text-align:left;padding:7px 8px;min-width:0}.reco-list small{display:block}
.reco-list .sbtn:disabled{opacity:.65;cursor:default}.reco-detail{min-width:0}
.reco-heroes{grid-template-columns:repeat(3,minmax(0,1fr));align-items:start}
.reco-hero-card{min-width:0}.reco-hero-card .h{flex-direction:column;gap:5px}
.reco-hero-card .pic{width:min(100%,88px);height:auto;aspect-ratio:2/3;margin-inline:auto}
.reco-hero-card .pic img.p{object-fit:contain}.reco-hero-card .tc{margin-top:4px;overflow-wrap:anywhere}
.reco-detail .tinfo .flow{margin-top:0}
@media(max-width:699px){
  .reco-layout{grid-template-columns:minmax(0,1fr)}.reco-list{grid-template-columns:repeat(5,minmax(0,1fr))}
  .reco-list .sbtn{font-size:12px;text-align:center;padding:5px 2px;min-height:44px}.reco-list small{display:none}
  .reco-heroes{grid-template-columns:minmax(0,1fr)}
  .reco-hero-card{padding:5px;border:1px solid var(--line);border-radius:8px;background:var(--card2)}
  .reco-hero-card .h{flex-direction:row;border:0;padding:3px}
  .reco-hero-card .pic{width:50px;margin:0}.reco-hero-card .tac .t{overflow-wrap:anywhere}
  .reco-detail .votes{margin-left:0}
}

.rk-head{position:relative;margin:6px 0 4px;padding:12px 16px;border:1px solid var(--line);border-radius:12px;background:linear-gradient(100deg,var(--card) 55%,var(--card2));border-left:4px solid var(--gold)}.rk-head h2{margin:0 0 2px;font-size:22px}
.rk-top{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:10px 0}.rk-hl{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;gap:6px;min-width:0}.rk-hl>b{font-size:14px}.rk-hl .rk-pics img{width:64px;height:82px}.rk-hl .sbtn{align-self:flex-start}
.rk-big{font-size:30px;font-weight:800;color:var(--gold);line-height:1.1}.rk-big small{font-size:15px;color:var(--mute)}.rk-tier{align-self:flex-start;background:var(--gold);color:#2b2000;border-radius:10px;padding:0 9px;font-size:12px;font-weight:800}
.rk-tools{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:8px 0}.rk-tools .sq{flex:1;min-width:200px}.sbtn.on{background:var(--gold);color:#2b2000;border-color:var(--gold);font-weight:700}
.rk-hd,.rk-row{display:grid;grid-template-columns:34px minmax(0,2.2fr) minmax(0,1.6fr) 56px 128px;gap:10px;align-items:center}.rk-hd{color:var(--mute);font-size:11px;padding:6px 10px;border-bottom:1px solid var(--line)}
.rk-row{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-top:6px;cursor:pointer}.rk-row:hover{border-color:var(--gold)}
.rk-no{width:26px;height:26px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-weight:800;color:var(--mute)}.rk-no.n1{background:#c0443a;color:#fff}.rk-no.n2{background:#8aa0b4;color:#fff}.rk-no.n3{background:#a86b45;color:#fff}
.rk-deck{display:flex;gap:8px;align-items:center;min-width:0}.rk-pics{display:flex;gap:3px;flex:none}.rk-pics img{width:40px;height:48px;object-fit:cover;object-position:top;border-radius:5px;border:1px solid var(--gold)}.rk-nm{display:flex;flex-direction:column;gap:2px;min-width:0}.rk-act{display:flex;gap:5px;flex-wrap:wrap;margin-top:3px}.rk-act .sbtn{padding:3px 9px;font-size:12px}
.rk-tacs{display:flex;flex-direction:column;gap:2px;font-size:12px}.rk-tac{display:flex;align-items:center;gap:5px}.rk-tac img{width:18px;height:18px;border-radius:4px;object-fit:cover;object-position:top}.rk-t{font-weight:800;color:var(--gold)}
.rk-ok{color:#2e9f5f;font-weight:700;font-size:12px}.rk-lack{color:var(--mute);font-size:12px}.rk-dt{background:var(--card2);border:1px solid var(--line);border-top:0;border-radius:0 0 10px 10px;padding:8px 10px;margin-top:-4px}.rk-empty{padding:14px}
@media(max-width:760px){.rk-top{grid-template-columns:minmax(0,1fr)}.rk-hd{display:none}.rk-row{grid-template-columns:28px minmax(0,1fr) auto;grid-template-areas:"no deck t" ". tacs tacs" ". st st"}.rk-no{grid-area:no}.rk-deck{grid-area:deck}.rk-tacs{grid-area:tacs}.rk-t{grid-area:t}.rk-row>span:last-child{grid-area:st}.rk-pics img{width:34px;height:42px}}
/* 새 /추천 화면(개척 가이드 모양)에서 도구로 넘어왔을 때(?from=gc): 같은 종이·청동 색, 같은 머리·칩, 장(章) 머리로 보여 준다 */
html.gc{--bg:#e9e3d7;--card:#fffdf8;--card2:#f4efe4;--line:#ddd4c2;--txt:#1f2229;--mute:#6a6c72;--gold:#8a6a1c;--jade:#2c4a72;--iron:#2c4a72;--iron-d:#1d3352;--bronze:#b08a3e;--bronze-l:#e8d6a8;--fire:#b8432c;--wood:#6e4c2e;--serif:"Noto Serif KR","Nanum Myeongjo","Batang",serif;color-scheme:light}
html.gc body{font-size:14.5px;line-height:1.6;word-break:keep-all;overflow-wrap:anywhere;background:linear-gradient(180deg,rgba(233,227,215,0),#e9e3d7 520px),repeating-linear-gradient(0deg,transparent 0 31px,rgba(120,105,80,.10) 31px 32px),repeating-linear-gradient(90deg,transparent 0 63px,rgba(120,105,80,.08) 63px 64px),#e9e3d7}
html.gc .wrap{max-width:1180px;padding:0 18px 60px}
.gc-top{position:sticky;top:0;z-index:55;margin:0 -18px;background:rgba(255,253,248,.97);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);box-shadow:0 2px 10px rgba(40,30,10,.06)}
.gc-r1{display:flex;align-items:center;gap:12px;max-width:1180px;margin:0 auto;padding:10px 18px;flex-wrap:wrap}
.gc-logo{display:flex;flex-direction:column;text-decoration:none;color:var(--txt);line-height:1.15}.gc-logo b{font-family:var(--serif);font-weight:900;font-size:18px;letter-spacing:.02em}.gc-logo small{font-size:10px;letter-spacing:.28em;color:var(--bronze);font-weight:700}
.gc-back{flex:0 0 auto;font-size:12.5px;font-weight:700;border:1px solid var(--line);border-radius:999px;padding:5px 12px;color:var(--wood);background:#fff;text-decoration:none}.gc-back:hover{border-color:var(--bronze)}
html.gc .gc-r1 select.sbtn{margin:0!important;border-radius:999px;padding:5px 10px;font-size:12.5px}
.gc-chips{display:flex;gap:6px;max-width:1180px;margin:0 auto;padding:8px 18px;overflow-x:auto;scrollbar-width:none;border-top:1px solid #efe8da;background:#fbf8f1}.gc-chips::-webkit-scrollbar{display:none}
.gc-chips button{flex:0 0 auto;font:inherit;font-size:12.5px;font-weight:700;color:#555;border:1px solid var(--line);background:#fff;border-radius:999px;padding:4px 12px;white-space:nowrap;cursor:pointer}.gc-chips button.on{background:var(--iron);border-color:var(--iron);color:#fff}
.gc-head{text-align:center;margin:34px 0 22px}.gc-head .no{font-family:var(--serif);font-weight:700;color:var(--fire);font-size:13px;letter-spacing:.3em}
.gc-head h2{font-family:var(--serif);font-weight:900;font-size:clamp(24px,5vw,32px);letter-spacing:.08em;margin:2px 0 6px;color:var(--txt)}
.gc-head .orn{display:flex;align-items:center;justify-content:center;gap:10px;color:var(--bronze)}.gc-head .orn::before,.gc-head .orn::after{content:"";width:70px;height:1px;background:var(--bronze)}.gc-head .orn span{width:8px;height:8px;background:var(--bronze);transform:rotate(45deg)}
.gc-head p{color:var(--mute);font-size:14px;margin:8px 0 0}
.gc-foot{margin:40px -18px 0;padding:18px;text-align:center;font-size:12.5px;color:var(--mute);border-top:1px solid var(--line)}.gc-foot a{color:var(--iron)}
html.gc .tab,html.gc .sbtn,html.gc .pin{background:#fff;border-color:var(--line);color:var(--txt);border-radius:6px}
html.gc .tab.on,html.gc .sbtn.on,html.gc .pin.on{background:var(--iron);border-color:var(--iron);color:#fff;font-weight:700}
html.gc select.sq,html.gc input.sq,html.gc textarea{background:#fff;color:var(--txt);border:1px solid var(--line);border-radius:6px}
html.gc .unit{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--bronze);border-radius:4px;padding:18px 20px;box-shadow:0 4px 16px rgba(50,35,10,.05)}
html.gc .unit .uh h3{font-family:var(--serif);font-weight:900;font-size:19px;letter-spacing:.03em}
html.gc h2{color:var(--iron-d);font-family:var(--serif)}
html.gc .builder-hero{color:var(--txt);background:#fbf5e6;border:1px solid var(--bronze-l);border-radius:4px;padding:10px 14px}
html.gc .builder-hero .builder-kicker,html.gc .builder-hero h2{display:none}html.gc .builder-hero p{color:var(--wood);font-size:14px;font-weight:700}
html.gc .builder-hero .sbtn.on{background:var(--fire);border-color:var(--fire);color:#fff}
html.gc .builder-board{gap:8px;margin:14px 0}
html.gc .builder-board .sbtn{background:var(--card);border:1px solid var(--line);border-top:3px solid var(--bronze);border-radius:4px;color:var(--txt);box-shadow:0 4px 14px rgba(50,35,10,.07)}
html.gc .builder-board .sbtn b{font-family:var(--serif);font-weight:900;color:var(--fire)}html.gc .builder-board .sbtn small{color:var(--mute)}
html.gc .builder-board .sbtn.on{background:var(--card);color:var(--txt);border-color:var(--iron);border-top-color:var(--fire);box-shadow:0 0 0 2px var(--iron) inset}
html.gc .builder-card{background:var(--card2);border-color:var(--line);border-radius:6px}html.gc .builder-card .bs,html.gc .bs{background:#fff;border-color:var(--line)}
html.gc .builder-card .bs.empty{background:#fffdf8}html.gc .pic{background:#efe8da}
html.gc .chip{background:#fff;border-color:var(--line)}
html.gc .fr{border-radius:4px;border-top:3px solid var(--bronze)}
@media(max-width:600px){.gc-r1{gap:8px;padding:8px 12px}.gc-chips{padding:8px 12px}.gc-head{margin:22px 0 14px}html.gc .unit{padding:12px}html.gc .builder-board{gap:4px}}
</style></head><body><div class="wrap" id="app"></div>
<script>
const PH='data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%20104%20160%22%3E%3Crect%20width%3D%22104%22%20height%3D%22160%22%20rx%3D%228%22%20fill%3D%22%231d2430%22%2F%3E%3Crect%20x%3D%223%22%20y%3D%223%22%20width%3D%2298%22%20height%3D%22154%22%20rx%3D%226%22%20fill%3D%22none%22%20stroke%3D%22%235b6678%22%20stroke-width%3D%222%22%20stroke-dasharray%3D%225%204%22%2F%3E%3Ccircle%20cx%3D%2252%22%20cy%3D%2258%22%20r%3D%2217%22%20fill%3D%22none%22%20stroke%3D%22%237a8599%22%20stroke-width%3D%223%22%2F%3E%3Cpath%20d%3D%22M52%2050v10l7%205%22%20fill%3D%22none%22%20stroke%3D%22%237a8599%22%20stroke-width%3D%223%22%20stroke-linecap%3D%22round%22%2F%3E%3Ctext%20x%3D%2252%22%20y%3D%22102%22%20text-anchor%3D%22middle%22%20font-family%3D%22Malgun%20Gothic%2CApple%20SD%20Gothic%20Neo%2CNoto%20Sans%20KR%2Csans-serif%22%20font-size%3D%2215%22%20font-weight%3D%22700%22%20fill%3D%22%23c9d1de%22%3E%EC%9D%B4%EB%AF%B8%EC%A7%80%3C%2Ftext%3E%3Ctext%20x%3D%2252%22%20y%3D%22124%22%20text-anchor%3D%22middle%22%20font-family%3D%22Malgun%20Gothic%2CApple%20SD%20Gothic%20Neo%2CNoto%20Sans%20KR%2Csans-serif%22%20font-size%3D%2215%22%20font-weight%3D%22700%22%20fill%3D%22%23c9d1de%22%3E%EC%A4%80%EB%B9%84%EC%A4%91%3C%2Ftext%3E%3C%2Fsvg%3E';const IMS=b=>!b?'':(b.startsWith('/img/')||b.startsWith('data:'))?b:'data:image/jpeg;base64,'+b;const D=__DATA__;const ERR=__ERR__;const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const NAT={'촉':'#50aa6e','위':'#648cdc','오':'#dc645a','군':'#aaaaaa'};const KC={'한방딜':'burst','도트딜':'dot','일반딜':'norm','회복':'heal','지원':'sup'};
let MODE='pvp';try{if(sessionStorage.getItem('rmode')==='dev')MODE='dev'}catch(e){}
const RECOMMEND={pvp:{},dev:{}};
const FR={chart:'상성 차트',mx:'상성표',devg:'개척 가이드',ym:'연무'};
let DEXV='dogam';
const POPWIN=/[?&]pop=1/.test(location.search);const GCSKIN=/[?&]from=gc(&|$)/.test(location.search)&&!/[?&](win|pop)=1/.test(location.search);if(GCSKIN){document.documentElement.classList.add('gc');const l=document.createElement('link');l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&family=Noto+Serif+KR:wght@500;700;900&display=swap';document.head.appendChild(l)}      // 새 /추천 화면에서 도구로 넘어옴: 새 화면 모양으로 그린다
const GC_TOOLS=[['build','편성기','5부대를 직접 짜고 티어덱 불러오기·자동 편성을 써요. 장수·전법은 5부대에서 각각 한 번만 써요.'],['market','편성대요청','보유 장수·전법을 올려 의뢰하고, 동맹원이 짜 준 5부대를 채택해요.'],['board','자유게시판','동맹원끼리 덱 이야기와 질문을 나눠요.'],['strat','지략가','채택과 추천을 많이 받은 동맹원 순위예요.'],['ym','연무','연무 상대와 결과를 기록하고 돌아봐요.'],['chart','상성 차트','티어덱끼리 어느 쪽이 유리한지 차트로 봐요.'],['mx','상성표','덱별 강한 상대와 약한 상대를 표로 봐요.'],['devg','개척 가이드','시즌 개척 순서와 토지 수비군 정보를 봐요.']];
function gcBack(h){const u=new URL(location.href);['ui','from','tab','put','pop','win'].forEach(k=>u.searchParams.delete(k));return u.pathname+u.search+(h||'')}
const WINMODE=/[?&]win=1/.test(location.search);let EQ='';let TAB='mine';try{TAB=sessionStorage.getItem('rtab')||'mine';if(TAB==='own'||TAB==='guide'||TAB==='fill')TAB='mine';if(TAB==='dogam'||TAB==='skdex'){DEXV=TAB;TAB='dex'}}catch(e){}{const qt=(location.search.match(/[?&]tab=(\w+)/)||[])[1];if(qt==='build'||qt==='mine'||qt==='market'||(GCSKIN&&GC_TOOLS.some(x=>x[0]===qt)))TAB=qt;if(GCSKIN){try{sessionStorage.setItem('rtab',TAB)}catch(e){}}}      // 내정보 '편성기 열기'처럼 주소로 탭을 고른다
async function post(o){try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,...o})});const j=await r.json();if(!j.ok)alert(j.error||'실패');else location.reload()}catch(e){alert('네트워크 오류')}}
function US(){return RECOMMEND[MODE].units||[]}
function setMode(m){MODE=m;try{sessionStorage.setItem('rmode',m)}catch(e){}draw();document.querySelector(`[data-reco-mode="${m}"]`)?.focus({preventScroll:true})}
function vote(i,scope,kind){const u=US()[i];if(scope==='h')post({op:'vote',scope:'h',key:u.hk,kind,heroes:u.heroes.filter(h=>h.n).map(h=>h.n)});else post({op:'vote',scope:'t',key:u.tk,kind,pairs:u.heroes.flatMap(h=>h.n?h.tac.map(t=>[h.n,t.n]):[]),tset:u.tset})}
function tg(k){const e=document.getElementById('dt'+k),a=document.getElementById('ar'+k);const o=e.style.display==='none';e.style.display=o?'':'none';a.textContent=o?'▾':'▸'}
function acctSel(){if(!(D.accts||[]).length)return '';return `<select class="sbtn" style="margin-left:8px" onchange="acctGo(this.value)"><option value="">${esc(D.mainName||'본계')} (본계)</option>${D.accts.map(a=>`<option value="${esc(a.cid)}" ${a.cid===D.acct?'selected':''}>${esc(a.name)} (부계)</option>`).join('')}</select>`}
function acctGo(v){const u=new URL(location.href);v?u.searchParams.set('acct',v):u.searchParams.delete('acct');location.href=u.toString()}
let TRS=null,OWNS=null,OQ='',OF='all',DIRTY=false,RKQ='',RKS='tier',RKROWS=()=>'';
async function setTr(name,k){TRS=TRS||Object.assign({},D.own.tr||{});const n=(TRS[name]||0)===k?k-1:k;
  try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'tr',name,n})});const j=await r.json();if(!j.ok){alert(j.error||'실패');return}}catch(e){alert('네트워크 오류');return}
  TRS[name]=n;DIRTY=true;const y=scrollY;draw();scrollTo(0,y)}
async function toggleOwn(kind,name){OWNS=OWNS||{h:new Set(D.own.h),s:new Set(D.own.s)};const on=!OWNS[kind].has(name);
  try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'own',kind,name,on})});const j=await r.json();if(!j.ok){alert(j.error||'실패');return}}catch(e){alert('네트워크 오류');return}
  on?OWNS[kind].add(name):OWNS[kind].delete(name);DIRTY=true;const y=scrollY;draw();scrollTo(0,y)}
function setQ(v){OQ=v;const e=document.getElementById('ol');if(e)e.innerHTML=ownList()}
function setF(f){OF=f;draw()}
function fm(s){const ns=(s||'').split(/[\/·,]/).map(x=>({'안영진':'안형진','추행진':'추형진','기영진':'기형진','구형진':'구행진'}[x.trim()]||x.trim())).filter(x=>D.forms[x]);
  if(!ns.length)return s?esc(s):'';return ns.map(n=>`<span class="fm" title="${esc(n)}"><span class="fg">${D.forms[n].flat().map(v=>`<i class="${v?'on':''}"></i>`).join('')}</span>${esc(n)}</span>`).join(' ')}
function pin(name,on){post({op:'pin',deck:name,on})}
function showDon(){const m=document.createElement('div');m.className='shm';m.innerHTML=`<div class="shb" style="max-width:340px;text-align:center"><div class="bar"><b>☕ 제작자 커피 후원</b><span class="sp"></span><button class="sbtn" onclick="this.closest('.shm').remove()">닫기</button></div>`+donate()+`</div>`;m.onclick=e=>{if(e.target===m)m.remove()};document.body.appendChild(m)}
function openDon(){const l=(D.don||{}).link;if(!l)return;const mob=/Android|iPhone|iPad|iPod/i.test(navigator.userAgent);location.href=l;if(!mob)setTimeout(()=>alert('토스 앱이 설치된 휴대폰에서 송금 페이지가 열립니다.\n휴대폰 카메라로 QR을 스캔해 주세요.'),600)}
function donate(){const d=D.don||{};return `<div><div style="margin:8px 0;line-height:1.6">${esc(d.text||'봇 제작자의 커피타임을 만들어주시면 더욱 좋은 기능으로 찾아뵙겠습니다!')}</div>${d.img?`<img alt="후원 QR" src="data:image/${esc(d.ext||'png')};base64,${d.img}" style="max-width:260px;width:80%;border-radius:12px;border:1px solid var(--line);cursor:pointer" ondblclick="openDon()" title="더블클릭하면 송금 페이지로 이동">`:'<div class="m">QR 이미지를 준비 중입니다.</div>'}${d.link?`<div style="margin-top:10px"><button class="sbtn on" ondblclick="openDon()" onclick="this.nextElementSibling.style.display='block'">💸 송금하기 (더블클릭)</button><div class="m" style="display:none;margin-top:4px">QR 또는 이 버튼을 더블클릭하면 송금 페이지로 이동합니다.</div></div>`:''}<div class="m" style="margin-top:8px">후원은 자율이며, 모든 기능은 후원 없이 이용할 수 있습니다. 디스코드 <b>/후원</b> 명령이나 <b>#후원</b> 채널에서도 볼 수 있습니다.</div></div>`}
window.addEventListener('message',e=>{if(e.data&&e.data.dexSaved)DIRTY=true});
function setTab(t){if(t==='dogam'||t==='skdex'){DEXV=t;t='dex'}if(GCSKIN){try{const u=new URL(location.href);u.searchParams.set('tab',t);history.replaceState(null,'',u.pathname+u.search+location.hash)}catch(e){}}if(DIRTY&&(t==='build'||t==='market'||t==='mine')){DIRTY=false;try{sessionStorage.setItem('rtab',t)}catch(e){}location.reload();return}TAB=t;try{sessionStorage.setItem('rtab',t)}catch(e){}draw()}
function vg(label,v,i,scope){return `<span class="vg">${label}<button class="vb u ${v.m==='u'?'on':''}" onclick="vote(${i},'${scope}','u')">👍 ${v.u}</button><button class="vb d ${v.m==='d'?'on':''}" onclick="vote(${i},'${scope}','d')">👎 ${v.d}</button></span>`}
let TP={};
async function tpref(n,v){const cur=TP[n]||0;const nv=cur===v?0:v;
  try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'tpref',name:n,v:nv})});const j=await r.json();
    if(!j.ok){alert(j.error||'실패');return}TP=j.tp||{};RECOMMEND.pvp={};RECOMMEND.dev={};loadRecommendation(MODE,true);draw()}catch(e){alert('네트워크 오류')}}
const tpb=n=>'';
function tcell(t){return `<div class="tac" data-tip="${esc(tipHtml(t.n))}">${t.img?`<img src="${IMS(t.img)}">`:`<img src="${PH}">`}<div><div class="t">${esc(t.n)}</div><div class="k"><span class="${KC[t.kind]||''}">${esc(t.kind)}</span> <span class="m">${esc(t.type)}·${esc(t.trait)}</span></div></div></div>`}
function hero(h){
  if(!h.n)return `<div class="h"><div class="empty">${esc(h.src||'보유 장수 부족')}</div></div>`;
  const gem=h.tr>0?`<div class="gems" style="--st:url(${D.stone})">${[1,2,3,4,5].map(k=>`<i class="${h.tr>=k?'on':''}"></i>`).join('')}</div>`:'';
  const L=['무력','지력','통솔','선공'];
  const st=h.fin?L.map((l,k)=>`<span>${l} <b>${h.fin[k]}</b>${h.add[k]?`<em> (+${h.add[k]})</em>`:''}</span>`).join(''):'';
  const tac=h.tac.length?h.tac.map(t=>`<div class="tac">${t.img?`<img src="${IMS(t.img)}">`:`<img src="${PH}">`}<div><div class="t">${esc(t.n)} ${tpb(t.n)}</div><div class="k"><span class="${KC[t.kind]||''}">${esc(t.kind)}</span> <span class="m">${esc(t.type)}·${esc(t.trait)} · ${esc(t.why)}</span></div></div></div>`).join(''):`<div class="empty">전법 부족 (보유 전법 없음)</div>`;
  return `<div class="h"><div class="pic">${h.img?`<img class="p" src="${IMS(h.img)}">`:`<img class="p" src="${PH}">`}<div class="lb">${gem}50 ${esc(h.n)}</div></div><div class="hi">
  <div class="hn">${esc(h.n)}${h.nation?`<span class="nat" style="background:${NAT[h.nation]||'#999'}">${esc(h.nation)}</span>`:''}${h.rank?`<span class="rk" data-tip="행동 순서">${h.rank}</span>`:''}</div>
  <div class="m">${esc([h.pos,h.troop].filter(Boolean).join(' · '))}</div><div class="sk">${esc(h.sk)}${h.sktype?` (${esc(h.sktype)})`:''}</div>
  <div class="stats">${st}</div>${h.eq?`<div class="eqp" data-tip="특기 대체: ${esc(h.eq.alt)}">🛡 특기 <b>${esc(h.eq.trait)}</b> · 이펙트 <b>${esc(h.eq.effects.join(', '))}</b></div>`:''}${h.src?`<div class="src">← ${esc(h.src)}</div>`:''}</div></div>`}
function unit(u,i){
  const fl=u.flow,s=fl.start;
  const lines=[`<div><b>전투 시작</b><span>지휘 ${esc(s['지휘'].join(' · ')||'-')} → 패시브 ${esc(s['패시브'].join(' · ')||'-')}</span></div>`].concat(fl.turn.map((t,k)=>`<div><b>턴 ${k+1}번째</b><span>${esc(t[0])}${t[1]!=null?`(${t[1]})`:''} 액티브 ${esc(t[2].join(' · ')||'-')} → 평타${t[3].length?` → 추격 ${esc(t[3].join(' · '))}`:''}</span></div>`));
  if(u.status.g.length)lines.push(`<div><b>이상상태</b><span class="m">부여 ${esc(u.status.g.join(', '))}${u.status.miss.length?` · 부족 ${esc(u.status.miss.join(', '))}`:''}</span></div>`);
  return `<div class="unit reco-detail"><div class="uh"><span class="badge">${u.i}부대</span>${u.name?`<span class="m">${esc(u.tier)}</span><span class="nm">${esc(u.name)}</span><span class="tr" title="${esc(u.fw||'')}">${fm(u.form)}</span>`:`<span class="nm">자유 편성</span><span class="tr" title="${esc(u.fw||'')}">${fm(u.form)}</span>`}
  </div>
  <div class="hs reco-heroes">${u.heroes.map(h=>`<div class="reco-hero-card">${hero(h)}${h.n?[0,1].map(k=>`<div class="tc">${h.tac[k]?tcell(h.tac[k]):'<span class="m">전법 부족</span>'}</div>`).join(''):''}</div>`).join('')}</div>${tinfo(u)}<details class="tinfo"><summary>행동 순서와 이상상태</summary><div class="flow">${lines.join('')}</div></details>${wrBox(i)}</div>`}
const trMerge=(tr,sp)=>{const s=(sp||[]).join('/');return (tr||[]).map(t=>{const sw=/전환/.test(t),b=t.replace(/\s*-\s*전환|으로 전환/g,'');return s?`${b}-${s}${sw?'(전환)':''}`:t})};
const TILB={'병종':'병종','병종 특화':'병종 특화','스탯':'스탯 투자','병법':'병법','장비':'장비 스탯','장비 속성':'장비 속성','장비 특기':'장비 특기','장비 특성':'장비 특성','탈것 특기':'탈것 특기'};
let WRSEL=[];try{WRSEL=JSON.parse(sessionStorage.getItem('wrsel')||'[]').slice(0,3)}catch(e){}
const WRC={};
function wrSave(){try{sessionStorage.setItem('wrsel',JSON.stringify(WRSEL))}catch(e){}}
function wrAdd(v){if(v&&!WRSEL.includes(v)&&WRSEL.length<3){WRSEL.push(v);wrSave();draw()}}
function wrDel(v){WRSEL=WRSEL.filter(x=>x!==v);wrSave();draw()}
function wrBox(i){
  if(!D.rank||!(D.rank.decks||[]).length)return'';
  const ds=D.rank.decks.slice().sort((a,b)=>tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx);
  const full=WRSEL.length>=3;
  const sel=`<select class="sq" ${full?'disabled':''} onchange="wrAdd(this.value);this.value=''"><option value="">${full?'최대 3개까지 선택됨':'상대할 티어덱 선택 (최대 3개)'}</option>${ds.filter(d=>!WRSEL.includes(d.name)).map(d=>`<option value="${esc(d.name)}">${esc(d.tier)} ${esc(d.name)}</option>`).join('')}</select>`;
  const rows=WRSEL.map(n=>{const d=ds.find(x=>x.name===n);return `<div class="wr" data-wr="${i}|${esc(n)}" style="display:flex;align-items:center;gap:8px;margin:6px 0"><span style="min-width:120px;display:inline-flex;align-items:center">${deckAv(n)}<b>${esc(n)}</b> <span class="m">${esc(d?d.tier:'')}</span></span><span class="wv m" style="flex:1">계산 중…</span><button type="button" class="sbtn" onclick="wrDel('${esc(n).replace(/'/g,"\\'")}')">×</button></div>`}).join('');
  setTimeout(wrFill,0);
  return `<details class="tinfo" open><summary>⚔ 티어덱 상대 승률 (시뮬 참고)</summary><div class="bar">${sel}</div>${rows||'<div class="m">상대할 티어덱을 고르면 이 부대의 예상 승률을 계산합니다.</div>'}<div class="m" style="font-size:11px;margin-top:6px">시뮬레이션 100회 결과이며 참고용입니다. 화공 지속 피해·병종 상성 등 일부 효과가 반영되지 않아 실제 전투와 다를 수 있습니다.</div></details>`}
function deckAv(name){const o=oppList().find(x=>x.name===name&&(!x.base||oppEdited(x))),d=o?null:((D.rank||{}).decks||[]).find(x=>x.name===name),c=d&&(d.cards||[])[0],h=o?HM[o.h.find(Boolean)]:(c||(d&&HM[(d.heroes||[])[0]]));
  return `<img class="dav" src="${h&&h.img?IMS(h.img):PH}" alt="${esc(h?h.n:'')}" title="${esc(h?h.n:'')}">`}
function wrFill(){
  const els=[...document.querySelectorAll('[data-wr]')];let k=0;
  const next=async()=>{const el=els[k++];if(!el)return;const [i,n]=el.dataset.wr.split('|'),key=MODE+'|'+i+'|'+n,v=el.querySelector('.wv');
    try{let r=WRC[key];if(!r){const A=simFrom('m:'+i),B=simFrom('t:'+n);if(!A||!B){v.textContent='계산할 수 없습니다';return setTimeout(next,0)}
        const mk=u=>u.h.map((nm,q)=>nm?{n:nm,sk:(u.t[q]||[]).filter(Boolean),x:u.x[q]}:null).filter(Boolean);
        const pk='w'+simHash(SIMVER+JSON.stringify(SIM)+simSig(mk(A))+'|'+A.f+'~'+simSig(mk(B))+'|'+B.f),hit=simCacheGet(pk);
        if(!hit)await simSrvGet([pk]);const hit2=hit||simCacheGet(pk);
        if(hit2)r=WRC[key]=hit2;else{const o=simRun(mk(A),mk(B),SHD,SSKD,{up:0,troops:10000,f0:A.f,f1:B.f},100);r=WRC[key]={w:o.win,l:o.loss,d:o.draw,n:o.runs};simCachePut(pk,r)}}
      const p=Math.round(100*r.w/r.n);v.innerHTML=`<span style="display:inline-block;height:10px;border-radius:5px;background:#2e9f5f;width:${Math.max(2,p)}%;vertical-align:middle"></span> <b style="font-size:16px">${p}%</b>`}
    catch(e){v.textContent='계산 실패'}
    setTimeout(next,0)};
  next()}
function tinfo(u){if(!u.name||!u.heroes.some(h=>h.ti&&Object.values(h.ti).some(v=>(v||[]).length)))return'';
  const LB=TILB,KS=Object.keys(LB).filter(k=>!(k==='병종 특화'&&u.heroes.some(h=>((h.ti||{})['병종']||[]).length))&&u.heroes.some(h=>((h.ti||{})[k]||[]).length));
  return `<details class="tinfo"><summary>📋 티어덱 정보 — ${KS.map(k=>LB[k]).join('·')}${u.note?` <span class="m">${esc(u.note)}</span>`:''}</summary>`+KS.map(k=>`<div style="margin:8px 0 3px;font-weight:800;color:#8a5a00">▸ ${LB[k]}</div><div class="hs trow">${u.heroes.map(h=>`<div class="tc"><span class="m"><b>${LB[k]}</b> ${esc((k==='병종'?trMerge(h.ti[k],(h.ti||{})['병종 특화']):((h.ti||{})[k]||[])).join(' · ')||'-')}</span></div>`).join('')}</div>`).join('')+`</details>`}
// The same opponents, troop counts and trial count are used for every candidate.
// Seeded trials make retries stable; swapping sides avoids a left-side advantage.
// ---- 티어덱 상대 모의 승률 저장소: 같은 덱(장수·전법·진형)·같은 상대·같은 엔진 값이면 저장한 결과를 그대로 조회한다 ----
const SIMCK='sim_cache_v1',SIMVER=2;   /* 2: 배분 없는 장수 스탯 포인트 자동 배분(12-31) */
const SIMC=(()=>{try{return JSON.parse(localStorage.getItem(SIMCK)||'{}')||{}}catch(e){return{}}})();
let simSaveT=0;
function simHash(str){let h1=0xdeadbeef,h2=0x41c6ce57;for(let i=0;i<str.length;i++){const c=str.charCodeAt(i);h1=Math.imul(h1^c,2654435761);h2=Math.imul(h2^c,1597334677)}
  h1=Math.imul(h1^(h1>>>16),2246822507)^Math.imul(h2^(h2>>>13),3266489909);h2=Math.imul(h2^(h2>>>16),2246822507)^Math.imul(h1^(h1>>>13),3266489909);
  return (4294967296*(2097151&h2)+(h1>>>0)).toString(36)}
function simSig(team){return (typeof SIM_REFV!=='undefined'?'R'+SIM_REFV+'|':'')+JSON.stringify(team)+team.map(x=>JSON.stringify(SHD[x.n]||null)+(x.sk||[]).map(n=>JSON.stringify(SSKD[n]||null)).join(',')).join('|')}
function simCacheGet(key){const v=SIMC[key];if(v){v.t=Date.now()}return v?v.r:null}
function simCachePut(key,r,fromServer){SIMC[key]={r,t:Date.now()};const ks=Object.keys(SIMC);
  if(ks.length>400)ks.sort((a,b)=>SIMC[a].t-SIMC[b].t).slice(0,ks.length-300).forEach(k=>delete SIMC[k]);
  clearTimeout(simSaveT);simSaveT=setTimeout(()=>{try{localStorage.setItem(SIMCK,JSON.stringify(SIMC))}catch(e){}},400);
  if(!fromServer)simSrvPut(key,r)}
// 서버에도 내 계정 기준으로 저장 → 새 링크로 들어오거나 다른 기기·브라우저에서 열어도 저장한 결과를 불러온다
const simApi=body=>fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,...body})}).then(r=>r.json());
async function simSrvGet(keys){keys=keys.filter(k=>!SIMC[k]);if(!keys.length)return;
  try{const d=await simApi({op:'sget',keys});if(d&&d.ok&&d.hits)Object.keys(d.hits).forEach(k=>simCachePut(k,d.hits[k],true))}catch(e){}}
let simPutQ={},simPutT=0;
function simSrvPut(key,r){simPutQ[key]=r;clearTimeout(simPutT);simPutT=setTimeout(()=>{const items=simPutQ;simPutQ={};simApi({op:'sput',items}).catch(()=>{})},1500)}
function recommendationSeed(seed){return ()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}}
/* 티어덱 '스탯' 칸 글: 덱 이름이 있으면 그 덱의 칸, 없으면 그 장수에게 가장 자주 적힌 글(배분 없는 장수 자동 배분용) */
let PLANS=null;
function planOf(n,deck){const d=deck&&((D.rank&&D.rank.decks)||[]).find(x=>x.name===deck);
  if(d){const k=(d.cards||[]).findIndex(c=>c.n===n),c=k>=0?((d.ts||[])[k]||[])[0]:'';if(c)return c}
  if(!PLANS){PLANS={};const cnt={};((D.rank&&D.rank.decks)||[]).forEach(x=>(x.cards||[]).forEach((c,k)=>{const t=(((x.ts||[])[k]||[])[0]||'').trim();if(t){const m=cnt[c.n]=cnt[c.n]||{};m[t]=(m[t]||0)+1}}));
    Object.entries(cnt).forEach(([h,m])=>PLANS[h]=Object.keys(m).sort((a,b)=>m[b]-m[a])[0])}
  return PLANS[n]||''}
/* 장비·병법·병종(두배님 12-31: 추천 계산에도 넣기): 그 덱의 칸 → 없으면 티어덱에서 그 장수에 가장 자주 적힌 칸 → 장비가 비면 추천 장비 */
let GEARS=null;
const GEAR_K=['병종','병종 특화','장비 특성','장비 특기'];
function gearCells(n,deck){const DS=(D.rank&&D.rank.decks)||[],at=(d,k)=>{const o={};GEAR_K.forEach(key=>o[key]=((d.info||{})[key]||[])[k]);o['병법']=(d.cards[k]||{}).bf||((d.info||{})['병법']||[])[k];return o};
  const d=deck&&DS.find(x=>x.name===deck);if(d){const k=(d.cards||[]).findIndex(c=>c.n===n);if(k>=0)return at(d,k)}
  if(!GEARS){GEARS={};const cnt={};DS.forEach(x=>(x.cards||[]).forEach((c,k)=>{const o=at(x,k),key=JSON.stringify(o),m=cnt[c.n]=cnt[c.n]||{};if(m[key])m[key].c++;else m[key]={c:1,o}}));
    Object.entries(cnt).forEach(([h,m])=>GEARS[h]=Object.values(m).sort((a,b)=>b.c-a.c)[0].o)}
  return GEARS[n]||{}}
function gearOf(n,deck,sk,ti,eq){const t=ti&&Object.keys(ti).some(k=>[].concat(ti[k]||[]).join('').trim())?ti:gearCells(n,deck),g=simGear(n,t,sk,SHD,SSKD,eq&&eq.trait?eq:null);delete g.src;return g}
function recommendationTeam(cards,mine=false,deck=''){
  return cards.map(h=>{const sk=(h.tac||[]).map(t=>t.n);return {n:h.n,sk,x:{...gearOf(h.n,deck,sk,h.ti,h.eq),...(mine?{add:h.add||[0,0,0,0],stone:+h.tr||0,plan:planOf(h.n)}:{plan:planOf(h.n,deck)})}}});
}
function recommendationValid(team){
  return team.length===3&&new Set(team.map(h=>h.n)).size===3&&team.every(h=>{
    const d=SHD[h.n],st=d&&d.st;
    return d&&(d.season||1)<=D.season&&Array.isArray(st)&&st.length>=4&&st.slice(0,4).every(v=>Number.isFinite(parseFloat(v)))&&st.some(v=>+v>0)&&h.sk.every(n=>SSKD[n]&&(SSKD[n].season||1)<=D.season);
  });
}
function chooseRecommendations(ranked){
  const heroes=new Set(),skills=new Set(),out=[],nk=s=>s.replace(/[\s·\-*]/g,'');
  for(const u of ranked){
    const hh=u.heroes.map(h=>h.n),ss=u.heroes.flatMap(h=>(h.tac||[]).map(t=>nk(t.n)));
    if(new Set(hh).size!==3||new Set(ss).size!==ss.length||hh.some(n=>heroes.has(n))||ss.some(n=>skills.has(n)))continue;
    hh.forEach(n=>heroes.add(n));ss.forEach(n=>skills.add(n));out.push({...u,i:out.length+1});
    if(out.length===5)break;
  }
  return out;
}
const RECO_OPP=8;   // 승률을 겨루는 상대 티어덱 수(기본: 티어 순 상위 유효 덱)
// ---- 상대 티어덱: 기본은 티어 순 상위 유효 덱 8개. 내가 고르거나 고친 목록(D.opp, 계정·시즌별 저장)이 있으면 그 목록을 쓴다 ----
// 저장 항목: {base} = 티어덱 그대로 / {base,name,f,h,t} = 티어덱을 고친 덱 / {base:'',name,f,h,t} = 직접 만든 덱
function oppBase(name){return name?((D.rank&&D.rank.decks)||[]).find(d=>d.name===name)||null:null}
function oppFromDeck(d){const c=d.cards||[];return {base:d.name,name:d.name,f:normForm(d.form),h:[0,1,2].map(k=>(c[k]||{}).n||''),t:[0,1,2].map(k=>((c[k]||{}).tac||[]).slice(0,2).map(t=>t.n))}}
function oppTeam(o){return o.h.map((n,k)=>{const sk=((o.t||[])[k]||[]).filter(Boolean);return {n,sk,x:{...(n?gearOf(n,o.base,sk):{}),plan:planOf(n,o.base)}}}).filter(x=>x.n)}
function oppFull(x){
  if(!x||typeof x!=='object')return null;const d=oppBase(x.base);
  if(Array.isArray(x.h))return {base:d?d.name:'',name:String(x.name||(d&&d.name)||'내 덱'),f:x.f!=null?normForm(x.f):(d?normForm(d.form):''),
    h:[0,1,2].map(k=>String(x.h[k]||'')),t:[0,1,2].map(k=>(((x.t||[])[k])||[]).filter(Boolean).slice(0,2).map(String))};
  return d?oppFromDeck(d):null}
function oppEdited(o){if(!o.base)return false;const d=oppBase(o.base);if(!d)return true;const b=oppFromDeck(d);
  return o.f!==b.f||JSON.stringify(o.h)!==JSON.stringify(b.h)||JSON.stringify(o.t.map(a=>(a||[]).filter(Boolean)))!==JSON.stringify(b.t)}
function oppCustom(){return !!(D.opp&&Array.isArray(D.opp.decks)&&D.opp.decks.length)}
function oppDefaultList(){return ((D.rank&&D.rank.decks)||[]).slice().sort((a,b)=>tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx)
  .map(oppFromDeck).filter(o=>recommendationValid(oppTeam(o))).slice(0,RECO_OPP)}
function oppList(){return oppCustom()?D.opp.decks.map(oppFull).filter(Boolean).slice(0,RECO_OPP):oppDefaultList()}
function recoOpponents(){return oppList().map(o=>({name:o.name,form:o.f,team:oppTeam(o),base:o.base,edited:oppEdited(o)})).filter(o=>recommendationValid(o.team))}
// 한 부대(a, 진형 form)를 상대 덱들과 100회씩(양쪽 배치 50회씩, 같은 씨드) 겨룬다 — 추천 순위와 진단이 같은 방식을 쓴다
async function recoMatchSim(a,form,opponents,step=()=>{}){
  const matches=[];
  for(const [j,d] of opponents.entries()){
    let win=0,loss=0,draws=0;
    const random=recommendationSeed(20261130+j);
    for(let batch=0;batch<10;batch++){
      const reverse=batch%2===1;
      const r=simRun(reverse?d.team:a,reverse?a:d.team,SHD,SSKD,
        {up:0,troops:10000,f0:reverse?d.form:form,f1:reverse?form:d.form,random},10);
      win+=reverse?r.loss:r.win;loss+=reverse?r.win:r.loss;draws+=r.draw;
      await new Promise(resolve=>setTimeout(resolve,0));
    }
    matches.push({name:d.name,win,loss,draw:draws,runs:100});step(j+1,opponents.length);
  }
  const wins=matches.reduce((s,m)=>s+m.win,0),runs=matches.length*100;
  return {rate:wins/runs,runs,matches};
}
function recoOsig(opponents){return simHash(SIMVER+JSON.stringify(SIM)+opponents.map(o=>o.name+'|'+o.form+'|'+simSig(o.team)).join('~'))}
async function rankRecommendations(candidates,progress=()=>{}){
  if(!candidates.length)return [];
  const opponents=recoOpponents();
  if(!opponents.length)throw new Error(oppCustom()?'고른 상대 덱 중 계산할 수 있는 덱이 없습니다. 위쪽 「상대 티어덱 편집」에서 장수·전법을 확인하거나 기본값으로 되돌려 주세요.':'시뮬레이션에 필요한 티어덱 능력치·전법 데이터가 없습니다.');
  const ranked=[];
  const osig=recoOsig(opponents);
  const cks=candidates.map(u=>{const a=recommendationTeam(u.heroes,true);return recommendationValid(a)?'r'+simHash(osig+'|'+normForm(u.form)+'|'+simSig(a)):''}).filter(Boolean);
  await simSrvGet(cks);
  for(const [index,u] of candidates.entries()){
    const a=recommendationTeam(u.heroes,true);
    if(!recommendationValid(a))continue;
    const ckey='r'+simHash(osig+'|'+normForm(u.form)+'|'+simSig(a)),hit=simCacheGet(ckey);
    if(hit){ranked.push({...u,simulation:hit});progress(index+1,candidates.length);continue}
    const sim=await recoMatchSim(a,normForm(u.form),opponents);simCachePut(ckey,sim);
    ranked.push({...u,simulation:sim});
    progress(index+1,candidates.length);
  }
  if(!ranked.length)throw new Error('완성된 3인 편성의 능력치·전법 데이터를 확인해 주세요.');
  ranked.sort((a,b)=>b.simulation.rate-a.simulation.rate);
  return chooseRecommendations(ranked);
}
function recommendationScore(u){
  const r=u&&u.simulation;if(!r)return '';
  return `<div class="unit"><b>티어덱 상대 모의 승률 ${(r.rate*100).toFixed(1)}%</b>
    <p class="m">${oppCustom()?`내가 고른 상대 덱 ${r.matches.length}개`:`현재 시즌 상위 유효 티어덱 ${r.matches.length}개`} · 상대당 100회 · 양쪽 배치 50회씩 · 무승부는 승리에 포함하지 않습니다. 상대 덱은 위쪽 <b>⚙ 상대 티어덱 편집</b>에서 바꿀 수 있습니다.</p>
    ${r.matches.map(m=>`<div class="wrm">${deckAv(m.name)}<span class="wn">${esc(m.name)}${oppTag(m.name)}</span><b>${Math.round(100*m.win/(m.runs||100))}%</b></div>`).join('')}
    <p class="m">병력 1만, 보유 장수의 분배 스탯 적용. 장비·병법 추가 효과는 양쪽 모두 제외하고, 열전 인연은 반영합니다. 장수·전법·진형이 그대로면 저장해 둔 결과를 불러옵니다. 최대 60개 후보 중 모의 승률 순으로 중복 없이 선택하며, 전체 조합의 최적해나 실제 게임 승률을 보장하지 않습니다.</p></div>`;
}

function oppTag(name){const o=oppList().find(x=>x.name===name);if(!o)return'';return !o.base?' <span class="chip">직접 만든 덱</span>':oppEdited(o)?' <span class="chip">수정함</span>':''}
// ---- 상대 티어덱 편집기(내 추천 · PvP) — 고치는 동안은 OPPE(초안)에만 두고, 저장하면 서버(계정·시즌별)에 남기고 다시 계산한다 ----
let OPPE=null,OPPI=-1,OPPOPEN=false;
const oppRe=()=>{const y=scrollY;draw();scrollTo(0,y)};
function oppEdit(){if(!OPPE)OPPE=oppList().map(o=>JSON.parse(JSON.stringify(o)));return OPPE}
function oppOpen(i){oppEdit();OPPI=OPPI===i?-1:i;oppRe()}
function oppSet(i,key,v,k,j){const o=oppEdit()[i];if(!o)return;
  if(key==='h')o.h[k]=v;else if(key==='t'){const a=[...(o.t[k]||[])];a[j]=v;o.t[k]=[a[0]||'',a[1]||''].filter(Boolean)}else if(key==='f')o.f=v;
  else if(key==='name'){o.name=String(v||'').slice(0,20);return}
  oppRe()}
function oppMove(i,d){const L=oppEdit(),j=i+d;if(j<0||j>=L.length)return;[L[i],L[j]]=[L[j],L[i]];if(OPPI===i)OPPI=j;else if(OPPI===j)OPPI=i;oppRe()}
function oppDel(i){const L=oppEdit();L.splice(i,1);if(OPPI===i)OPPI=-1;else if(OPPI>i)OPPI--;oppRe()}
function oppRevert(i){const L=oppEdit(),d=oppBase(L[i]&&L[i].base);if(d){L[i]=oppFromDeck(d);oppRe()}}
function oppAddTier(name){const d=oppBase(name),L=oppEdit();if(!d||L.length>=RECO_OPP)return;L.push(oppFromDeck(d));oppRe()}
function oppAddNew(){const L=oppEdit();if(L.length>=RECO_OPP)return;let n=1;while(L.some(o=>o.name==='내 덱 '+n))n++;
  L.push({base:'',name:'내 덱 '+n,f:'',h:['','',''],t:[[],[],[]]});OPPI=L.length-1;oppRe()}
function oppCancel(){OPPE=null;OPPI=-1;oppRe()}
function oppProblem(o){const hs=o.h.filter(Boolean);
  if(hs.length<3)return '장수 3명을 모두 골라 주세요';if(new Set(hs).size<3)return '같은 장수가 두 번 들어 있습니다';
  return recommendationValid(oppTeam(o))?'':'능력치·전법 데이터가 없어 계산에서 빠집니다'}
async function oppSave(reset){
  let decks=null;
  if(!reset){const L=oppEdit();if(!L.length){alert('상대 덱을 1개 이상 넣어 주세요.');return}
    if(!L.some(o=>!oppProblem(o))){alert('계산할 수 있는 상대 덱이 없습니다. 장수 3명과 전법을 확인해 주세요.');return}
    const seen=new Set();
    decks=L.map(o=>{const b=(o.name||'').trim()||(o.base||'내 덱');let nm=b,c=2;while(seen.has(nm))nm=b+' '+(c++);seen.add(nm);
      return o.base&&!oppEdited(o)&&nm===o.base?{base:o.base}:{base:o.base||'',name:nm,f:o.f||'',h:o.h.slice(0,3),t:[0,1,2].map(k=>((o.t||[])[k]||[]).filter(Boolean).slice(0,2))}})}
  try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'opp',decks})});
    const j=await r.json();if(!j.ok){alert(j.error||'저장하지 못했습니다');return}D.opp=j.opp||null}catch(e){alert('네트워크 오류');return}
  OPPE=null;OPPI=-1;RECOMMEND.pvp={};loadRecommendation('pvp',true);oppRe()}
function oppPanel(){
  if(RECO_ENGINE_OFF)return'';   /* 엔진 순위를 끈 동안(두배님 1-2)에는 상대 티어덱 편집도 쓸 데가 없어 숨김 */
  if(MODE!=='pvp'||!((D.rank&&D.rank.decks)||[]).length)return'';
  const L=OPPE||oppList(),ed=!!OPPE,full=L.length>=RECO_OPP;
  const ko=(a,b)=>a.localeCompare(b,'ko');
  const opt=(arr,v,ph)=>`<option value="">${ph}</option>`+(v&&!arr.includes(v)?`<option selected>${esc(v)}</option>`:'')+arr.map(x=>`<option ${x===v?'selected':''}>${esc(x)}</option>`).join('');
  const editor=(o,i)=>{
    const hs=D.all.h.filter(h=>(h.season||1)<=D.season).map(h=>h.n).sort(ko),ss=D.all.s.filter(s=>(s.season||1)<=D.season).map(s=>s.n).sort(ko);
    const sel=(arr,v,fn,ph)=>`<select class="sq" style="width:100%;min-width:0;max-width:100%;font-size:12px;margin-top:3px" onchange="${fn}">${opt(arr,v,ph)}</select>`;
    return `<div style="margin:6px 0 4px;padding:8px;border:1px dashed var(--line);border-radius:8px">
      <div class="bar" style="margin:0 0 6px;gap:6px"><label class="m">이름 <input class="sq" maxlength="20" value="${esc(o.name)}" style="width:150px" onchange="oppSet(${i},'name',this.value)"></label>
      <label class="m">진형 <select class="sq" onchange="oppSet(${i},'f',this.value)">${opt(Object.keys(D.forms||{}),o.f,'진형 없음')}</select></label>
      ${o.base&&oppEdited(o)?`<button type="button" class="sbtn" onclick="oppRevert(${i})">원래 티어덱으로</button>`:''}</div>
      <div class="hs">${[0,1,2].map(k=>`<div class="tc"><span class="m">${k?'후열':'전열'} ${k+1}</span>${sel(hs,o.h[k],`oppSet(${i},'h',this.value,${k})`,'장수 선택')}${[0,1].map(j=>sel(ss,(o.t[k]||[])[j]||'',`oppSet(${i},'t',this.value,${k},${j})`,'전법 '+(j+1))).join('')}</div>`).join('')}</div></div>`};
  const rows=L.map((o,i)=>{const d=oppBase(o.base),pb=oppProblem(o);
    return `<div style="border-top:1px solid var(--line);padding:6px 0"><div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
      <span class="m" style="min-width:18px">${i+1}</span>${(()=>{const h=HM[o.h.find(Boolean)];return `<img class="dav" src="${h&&h.img?IMS(h.img):PH}" alt="">`})()}
      <span style="flex:1;min-width:140px"><b>${esc(o.name)}</b> ${d?`<span class="m">${esc(d.tier)}</span>`:''}${!o.base?' <span class="chip">직접 만든 덱</span>':oppEdited(o)?' <span class="chip">수정함</span>':''}
        <div class="m" style="font-size:12px">${o.h.map((n,k)=>n?`${esc(n)}${(o.t[k]||[]).length?` (${esc(o.t[k].join('·'))})`:''}`:'-').join(' / ')}${o.f?' · '+esc(o.f):''}</div>
        ${pb?`<div style="color:#c0392b;font-size:12px">⚠ ${esc(pb)}</div>`:''}</span>
      <span style="display:flex;gap:4px"><button type="button" class="sbtn" onclick="oppOpen(${i})">${OPPI===i&&ed?'접기':'고치기'}</button><button type="button" class="sbtn" aria-label="위로" onclick="oppMove(${i},-1)" ${i?'':'disabled'}>↑</button><button type="button" class="sbtn" aria-label="아래로" onclick="oppMove(${i},1)" ${i<L.length-1?'':'disabled'}>↓</button><button type="button" class="sbtn" aria-label="빼기" onclick="oppDel(${i})">✕</button></span></div>
      ${ed&&OPPI===i?editor(o,i):''}</div>`}).join('');
  const have=new Set(L.map(o=>o.base).filter(Boolean));
  const tds=[...D.rank.decks].sort((a,b)=>tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx).filter(d=>!have.has(d.name));
  const add=`<select class="sq" ${full?'disabled':''} onchange="if(this.value)oppAddTier(this.value);this.value=''"><option value="">${full?`최대 ${RECO_OPP}개까지`:'티어덱 추가…'}</option>${tds.map(d=>`<option value="${esc(d.name)}">${esc(d.tier)} ${esc(d.name)}</option>`).join('')}</select><button type="button" class="sbtn" onclick="oppAddNew()" ${full?'disabled':''}>＋ 새 덱 만들기</button>`;
  const save=ed?`<div class="bar"><button type="button" class="sbtn on" onclick="oppSave(false)">저장하고 다시 계산</button><button type="button" class="sbtn" onclick="oppCancel()">취소</button></div>`:'';
  const reset=oppCustom()?`<button type="button" class="sbtn" onclick="if(confirm('상대 덱을 기본값(티어 순 상위 ${RECO_OPP}개)으로 되돌릴까요?'))oppSave(true)">기본값으로 되돌리기</button>`:'';
  return `<details class="tinfo unit" ${OPPOPEN||ed?'open':''} ontoggle="OPPOPEN=this.open"><summary>⚙ 상대 티어덱 편집 — ${oppCustom()?`내가 고른 ${oppList().length}개`:`기본 (티어 순 상위 ${oppList().length}개)`}${ed?' · 저장 안 함':''}</summary>
    <div class="m" style="margin:4px 0 6px">아래 덱들과 100회씩 겨룬 모의 승률로 추천 순서를 정합니다. 티어덱을 빼거나 더하고, 장수·전법·진형을 고치거나, 새 덱을 만들 수 있어요(최대 ${RECO_OPP}개). 저장하면 이 계정·이 시즌에만 적용되고, 시뮬레이션 탭의 덱 목록에도 나옵니다.</div>
    ${rows||'<div class="m">상대 덱이 없습니다. 티어덱을 추가하거나 새 덱을 만들어 주세요.</div>'}
    <div class="bar">${add}<span class="sp"></span>${reset}</div>${save}</details>`}

// ---- 추천 부대 직접 고치기 + 진단(내 추천 · PvP) — 고친 덱은 이 브라우저에 원래 추천 덱별로 저장하고, 진단은 위 상대 덱 목록과 같은 방식(상대당 100회)으로 겨룬다 ----
const MEK=()=>'reco_mine_edit_v1:'+D.season+':'+(D.acct||'');
let MED=(()=>{try{return JSON.parse(localStorage.getItem(MEK())||'{}')||{}}catch(e){return{}}})(),MEOPEN=false,MEDX={};
let MEOS=null;function meOsig(){const k=JSON.stringify(D.opp||null)+'|'+D.season;if(!MEOS||MEOS.k!==k)MEOS={k,v:recoOsig(recoOpponents())};return MEOS.v}
function meSave(){try{localStorage.setItem(MEK(),JSON.stringify(MED))}catch(e){}}
function meFrom(u){return {f:normForm(u.form),h:[0,1,2].map(k=>((u.heroes||[])[k]||{}).n||''),t:[0,1,2].map(k=>(((u.heroes||[])[k]||{}).tac||[]).slice(0,2).map(t=>t.n))}}
function meKey(u){return JSON.stringify(meFrom(u))}
function meDraft(u){const x=MED[meKey(u)];return x?{f:x.f||'',h:[0,1,2].map(k=>String((x.h||[])[k]||'')),t:[0,1,2].map(k=>(((x.t||[])[k])||[]).filter(Boolean).slice(0,2))}:meFrom(u)}
function meChanged(u){return JSON.stringify(meDraft(u))!==meKey(u)}
function meTeam(u,d){return d.h.map((n,k)=>{if(!n)return null;const o=(u.heroes||[]).find(h=>h.n===n),sk=(d.t[k]||[]).filter(Boolean);return {n,sk,x:{...gearOf(n,'',sk,o&&o.ti,o&&o.eq),add:o?(o.add||[0,0,0,0]):defA(n),stone:trOf(n),plan:planOf(n)}}}).filter(Boolean)}
function meProblem(u,d){const hs=d.h.filter(Boolean);
  if(hs.length<3)return '장수 3명을 모두 골라 주세요';if(new Set(hs).size<3)return '같은 장수가 두 번 들어 있습니다';
  const ss=d.t.flat().filter(Boolean);if(new Set(ss).size<ss.length)return '같은 전법이 두 번 들어 있습니다';
  return recommendationValid(meTeam(u,d))?'':'능력치·전법 데이터가 없어 진단할 수 없습니다'}
function meSet(i,key,v,k,j){const u=US()[i];if(!u)return;const d=meDraft(u);
  if(key==='h')d.h[k]=v;else if(key==='t'){const a=[...(d.t[k]||[])];a[j]=v;d.t[k]=[a[0]||'',a[1]||''].filter(Boolean)}else if(key==='f')d.f=v;
  const kk=meKey(u);if(JSON.stringify(d)===kk)delete MED[kk];else MED[kk]=d;meSave();oppRe()}
function meReset(i){const u=US()[i];if(!u)return;delete MED[meKey(u)];meSave();oppRe()}
async function meDiag(i){const u=US()[i];if(!u)return;const d=meDraft(u),pb=meProblem(u,d);if(pb){alert(pb);return}
  const opponents=recoOpponents();if(!opponents.length){alert('진단할 상대 덱이 없습니다. 위쪽 「상대 티어덱 편집」에서 상대 덱을 확인해 주세요.');return}
  const a=meTeam(u,d),osig=meOsig(),ckey='r'+simHash(osig+'|'+d.f+'|'+simSig(a)),dk=meKey(u),run={sig:ckey,status:'loading',progress:'진단 준비 중…'};
  MEDX[dk]=run;oppRe();
  try{let sim=simCacheGet(ckey);if(!sim){await simSrvGet([ckey]);sim=simCacheGet(ckey)}
    if(!sim){sim=await recoMatchSim(a,d.f,opponents,(n,t)=>{run.progress=`진단 중… 상대 ${n}/${t}`;if(MEDX[dk]===run&&TAB==='mine')oppRe()});simCachePut(ckey,sim)}
    run.sim=sim;run.status='ready'}catch(e){run.status='error';run.progress='진단하지 못했습니다'}
  if(MEDX[dk]===run&&TAB==='mine')oppRe()}
function meResult(u,run,curSig){
  if(!run)return '<div class="m">고친 뒤 <b>🩺 진단</b>을 누르면 상대 덱 목록과 상대당 100회씩 겨뤄 봅니다.</div>';
  if(run.status==='loading')return `<p class="m" role="status">${esc(run.progress)}</p>`;
  if(run.status==='error')return `<p class="m" role="status">${esc(run.progress)}</p>`;
  const r=run.sim,base=u.simulation,bm=n=>base&&(base.matches||[]).find(m=>m.name===n),pc=m=>Math.round(100*m.win/(m.runs||100));
  const df=(a,b)=>{const x=a-b;return x?` <span style="color:${x>0?'#2e9f5f':'#c0392b'};font-size:12px">${x>0?'▲':'▼'}${Math.abs(x)}</span>`:' <span class="m" style="font-size:12px">±0</span>'};
  const tot=Math.round(r.rate*1000)/10,btot=base?Math.round(base.rate*1000)/10:null;
  return `${run.sig!==curSig?'<div style="color:#c0392b;font-size:12px">⚠ 진단한 뒤에 덱을 또 바꿨어요. 다시 진단하면 바뀐 덱으로 계산합니다.</div>':''}
    <div style="margin:6px 0"><b style="font-size:16px">진단 결과: 모의 승률 ${tot.toFixed(1)}%</b>${btot!=null?` <span class="m">(원래 추천 ${btot.toFixed(1)}%${df(Math.round(tot),Math.round(btot))})</span>`:''}</div>
    ${r.matches.map(m=>{const b=bm(m.name);return `<div class="wrm">${deckAv(m.name)}<span class="wn">${esc(m.name)}${oppTag(m.name)}</span><b>${pc(m)}%</b>${b?df(pc(m),pc(b)):''}</div>`}).join('')}
    <p class="m" style="font-size:11px">상대당 100회 · 양쪽 배치 50회씩 · 추천 순위와 같은 방식입니다. ▲▼는 원래 추천 덱과의 차이(%p)입니다. 참고용이며 실제 전투와 다를 수 있습니다.</p>`}
function meditPanel(u,i){
  if(MODE!=='pvp'||!u||!u.heroes)return'';
  const d=meDraft(u),ch=meChanged(u),pb=meProblem(u,d),dk=meKey(u),run=MEDX[dk];
  const ko=(a,b)=>a.localeCompare(b,'ko'),oh=ownH(),os=ownS(),nk=s=>s.replace(/[\s·\-*]/g,'');
  const hs=D.all.h.filter(h=>(h.season||1)<=D.season).map(h=>h.n).sort((a,b)=>(oh.has(b)-oh.has(a))||ko(a,b));
  const ss=D.all.s.filter(s=>(s.season||1)<=D.season).map(s=>s.n).sort((a,b)=>(os.has(nk(b))||os.has(b))-(os.has(nk(a))||os.has(a))||ko(a,b));
  const lab=(x,own)=>own?x+' ✓':x;
  const opt=(arr,v,ph,own)=>`<option value="">${ph}</option>`+(v&&!arr.includes(v)?`<option value="${esc(v)}" selected>${esc(v)}</option>`:'')+arr.map(x=>`<option value="${esc(x)}" ${x===v?'selected':''}>${esc(lab(x,own(x)))}</option>`).join('');
  const sel=(arr,v,fn,ph,own)=>`<select class="sq" style="width:100%;min-width:0;max-width:100%;font-size:12px;margin-top:3px" onchange="${fn}">${opt(arr,v,ph,own)}</select>`;
  const ownHero=x=>oh.has(x),ownSk=x=>os.has(x)||os.has(nk(x));
  const orig=meFrom(u),mark=(k)=>d.h[k]!==orig.h[k]||JSON.stringify(d.t[k])!==JSON.stringify(orig.t[k]);
  const curSig=pb?'':'r'+simHash(meOsig()+'|'+d.f+'|'+simSig(meTeam(u,d)));
  return `<details class="tinfo unit" ${MEOPEN||ch||run?'open':''} ontoggle="MEOPEN=this.open"><summary>✏ 이 부대 고쳐서 진단하기${ch?' <span class="chip">수정함</span>':''}</summary>
    <div class="m" style="margin:4px 0 6px">장수·전법·진형을 바꾸고 <b>🩺 진단</b>을 누르면, 위쪽 상대 덱 목록과 겨룬 모의 승률을 원래 추천과 비교해 보여 줍니다. ✓는 내가 보유한 장수·전법입니다. 고친 내용은 이 브라우저에 저장되고, 추천 순위는 바뀌지 않습니다.</div>
    <div class="bar" style="margin:0 0 6px;gap:6px"><label class="m">진형 <select class="sq" onchange="meSet(${i},'f',this.value)">${opt(Object.keys(D.forms||{}),d.f,'진형 없음',()=>false)}</select></label>${d.f!==orig.f?' <span class="chip">바꿈</span>':''}</div>
    <div class="hs">${[0,1,2].map(k=>`<div class="tc"><span class="m">${k?'후열':'전열'} ${k+1}${mark(k)?' <span class="chip">바꿈</span>':''}</span>${sel(hs,d.h[k],`meSet(${i},'h',this.value,${k})`,'장수 선택',ownHero)}${[0,1].map(j=>sel(ss,(d.t[k]||[])[j]||'',`meSet(${i},'t',this.value,${k},${j})`,'전법 '+(j+1),ownSk)).join('')}</div>`).join('')}</div>
    ${pb?`<div style="color:#c0392b;font-size:12px;margin-top:4px">⚠ ${esc(pb)}</div>`:''}
    <div class="bar"><button type="button" class="sbtn on" onclick="meDiag(${i})" ${pb||(run&&run.status==='loading')?'disabled':''}>🩺 진단</button>${ch?`<button type="button" class="sbtn" onclick="meReset(${i})">원래 추천으로</button>`:''}</div>
    ${meResult(u,run,curSig)}</details>`}

const RECO_ENGINE_OFF=true;   /* PvP 추천의 엔진(시뮬레이션) 순위: 작업 중이라 끔. 다시 켜려면 false 로 바꾸고 아래 loadRecommendation 의 rankRecommendations 를 되살린다 */
async function loadRecommendation(mode,retry=false) {
  const state=RECOMMEND[mode];
  if(state.status&&!retry)return;
  state.status='loading';state.progress='보유 편성 후보를 불러오는 중…';
  try{
    const response=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'recommend',mode})});
    const data=await response.json();
    if(!response.ok||!data.ok)throw new Error(data.error||'추천을 불러오지 못했습니다.');
    const candidates=Array.isArray(data.units)?data.units:[];
    state.units=candidates.slice(0,5);   /* PvP도 티어덱 채우기 결과 그대로(장수 다 찬 덱 먼저·티어덱 순서). 엔진 순위(rankRecommendations)는 작업 중이라 끔(두배님 1-2) */
    state.notice=data.notice;TP=data.tp||{};
    state.status='ready';
  }catch(error){
    state.status='error';
    state.notice=error.message||'추천을 불러오지 못했습니다.';
  }
  if((TAB==='mine'||TAB==='sim')&&MODE===mode)draw();
}
function retryRecommendation() {
  loadRecommendation(MODE,true);
  draw();
}
function selectRecommendation(index) {
  if(!US()[index])return;
  RECOMMEND[MODE].selected=index;
  draw();
  document.querySelector(`[data-reco-unit="${index}"]`)?.focus({preventScroll:true});
}
function useRecommendation() {
  if(ANS||!US().length)return;
  loadFrom(US().map(unit=>{
    const form=(unit.form||'').split(/[\/·,]/).map(name=>name.trim())
      .map(name=>({'안영진':'안형진','추행진':'추형진','기영진':'기형진','구형진':'구행진'}[name]||name))
      .find(name=>Object.hasOwn(D.forms,name))||'';
    return {h:unit.heroes.map(hero=>hero.n||''),t:unit.heroes.map(hero=>(hero.tac||[]).slice(0,2).map(tactic=>tactic.n)),
      a:unit.heroes.map(hero=>hero.add||Z4()),f:form};
  }));
}
function mine() {
  const state=RECOMMEND[MODE];
  if(!state.status)loadRecommendation(MODE);
  const title=`<section class="reco-head"><div class="m">SAMGUKBOT · 시즌 ${D.season}</div><h2>내 추천 편성</h2><p class="m">${MODE==='pvp'?'티어덱 순서대로 내 보유로 채움 · 장수 3명이 다 찬 덱 먼저 · 중복 없는 최대 5부대':'보유 장수와 전법에 맞춘 5부대'}</p></section>`;
  const modes=`<div class="bar"><button type="button" class="sbtn ${MODE==='pvp'?'on':''}" data-reco-mode="pvp" aria-pressed="${MODE==='pvp'}" onclick="setMode('pvp')">PvP</button><button type="button" class="sbtn ${MODE==='dev'?'on':''}" data-reco-mode="dev" aria-pressed="${MODE==='dev'}" onclick="setMode('dev')">개척</button><span class="sp"></span>${US().length&&!ANS?'<button type="button" class="sbtn" onclick="useRecommendation()">편성기에 가져오기</button>':''}</div>`;
  if(state.status==='loading')return title+modes+`<p class="m" role="status">${esc(state.progress)}</p>`;
  if(state.status==='error')return title+modes+oppPanel()+`<p class="m" role="status">${esc(state.notice)}</p><button class="sbtn" type="button" onclick="retryRecommendation()">다시 시도</button>`;
  if(!US().length)return title+modes+oppPanel()+`<div class="unit"><p>${esc(state.notice||'현재 보유 목록으로 만들 수 있는 추천 부대가 없습니다.')}</p><div class="bar"><button type="button" class="sbtn" onclick="setTab('dogam')">장수 도감</button><button type="button" class="sbtn" onclick="setTab('skdex')">전법 도감</button></div></div>`;
  const active=state.selected||0;
  const buttons=Array.from({length:5},(_,index)=>{
    const u=US()[index];
    return `<button type="button" class="sbtn ${index===active?'on':''}" data-reco-unit="${index}" aria-pressed="${index===active}" onclick="selectRecommendation(${index})" ${u?'':'disabled'}><b>${index+1}부대</b><small>${u?esc(u.name||'자유 편성'):'미편성'}</small></button>`;
  }).join('');
  return title+modes+oppPanel()+`<div class="reco-layout"><div class="reco-list" role="group" aria-label="추천 부대 선택">${buttons}</div><div>${recommendationScore(US()[active])}${meditPanel(US()[active],active)}${unit(US()[active],active)}</div></div>`;
}
function rank(){const R=D.rank;
  const own=new Set(D.ownsk||[]),nk=s=>s.replace(/[\s·\-*]/g,'');
  const rhero=h=>`<div class="h"><div class="pic">${h.img?`<img class="p" src="${IMS(h.img)}">`:`<img class="p" src="${PH}">`}<div class="lb">50 ${esc(h.n)}</div></div><div class="hi">
    <div class="hn">${esc(h.n)}${h.nation?`<span class="nat" style="background:${NAT[h.nation]||'#999'}">${esc(h.nation)}</span>`:''}</div>
    <div class="m">${esc([h.pos,h.troop].filter(Boolean).join(' · '))}${h.alts.length?` · 대체 ${esc(h.alts.join('/'))}`:''}</div><div class="sk">${esc(h.sk)}${h.sktype?` (${esc(h.sktype)})`:''}</div>
    ${h.tac.map(t=>t.memo?`<div class="tac memo"><div><div class="m">전법 메모: ${esc([t.n,...t.alt].join(' / '))}</div></div></div>`:`<div class="tac" data-tip="${esc(tipHtml(t.n))}">${t.img?`<img src="${IMS(t.img)}">`:`<img src="${PH}">`}<div><div class="t ${own.has(nk(t.n))?'ownt':''}">${esc(t.n)}${own.has(nk(t.n))?' ✓':''}</div><div class="k"><span class="${KC[t.kind]||''}">${esc(t.kind)}</span> <span class="m">${esc([t.type,t.trait].filter(Boolean).join('·'))}</span></div>${t.alt.length?`<div class="m">대체: ${esc(t.alt.join(' / '))}</div>`:''}</div></div>`).join('')}
    ${h.tac.length<2?'<div class="empty">추천 전법 정보 없음</div>':''}</div></div>`;
  const dinfo=d=>{const I=Object.assign({},d.info||{});if(I['병종']){I['병종']=I['병종'].map((c,i)=>trMerge(c,(I['병종 특화']||[])[i]));delete I['병종 특화']}const KS=Object.keys(TILB).filter(k=>(I[k]||[]).some(c=>(c||[]).length));if(!KS.length)return'';
    return `<details class="tinfo" open><summary>📋 티어덱 정보 — ${KS.map(k=>TILB[k]).join('·')}</summary>`+KS.map(k=>`<div style="margin:8px 0 3px;font-weight:800;color:#8a5a00">▸ ${TILB[k]}</div><div class="hs trow">${d.cards.map((c,i)=>`<div class="tc"><span class="m"><b>${esc(c.n)}</b> ${esc(((I[k]||[])[i]||[]).join(' · ')||'-')}</span></div>`).join('')}</div>`).join('')+`</details>`};
  const detail=d=>{const cb=R.tacs.filter(t=>t.deck===d.name);const rated=false?`<div class="flow"><div><b>평가된 전법 조합</b><span>${cb.map(t=>`${t.tset.map(x=>`<span class="chip">${esc(x)}</span>`).join('')} <span class="m">👍 ${t.u} 👎 ${t.d}</span>`).join('<br>')}</span></div></div>`:'';
    return `<div class="m" style="margin-bottom:6px">${fm(d.form)}${d.note?' · '+esc(d.note):''} · <span style="color:#2e9f5f;font-weight:700">✓</span> = 내가 보유한 전법 · 장수마다 추천 전법 2개</div><div class="hs">${d.cards.map(rhero).join('')}</div>${dinfo(d)}`};
  const sorted=R.decks.map((d,k)=>({d,k})).sort((a,b)=>tierNum(a.d.tier)-tierNum(b.d.tier)||a.d.idx-b.d.idx);let lastT=null;
  const stt=d=>{const st=deckStat(d);const miss=[...st.mh.map(m=>`<div>🔸 장수 <b>${esc(m.want)}</b> 없음 → 대체 후보 ${m.sub.length?m.sub.map(esc).join(', '):'없음'}</div>`),...st.mt.map(m=>`<div>🔹 ${esc(m.hero)}의 전법 <b>${esc(m.want)}</b> 없음 → 대체 후보 ${m.sub.length?m.sub.map(esc).join(', '):'없음'}</div>`)].join('');return{st,miss}};
  const qs=s=>esc(s).replace(/'/g,"\\'");
  const OH=ownH(),OS=ownS(),gh=n=>OH.has(n)?'':' style="filter:grayscale(1);opacity:.6"',gs=n=>OS.has(n)?'':' style="opacity:.5"';   /* 미보유 장수·전법은 흑백(두배님 1-2) */
  const pics=d=>`<div class="rk-pics">${d.cards.map(c=>`<img src="${c.img?IMS(c.img):PH}" alt="${esc(c.n)}" title="${esc(c.n)}"${gh(c.n)}>`).join('')}</div>`;
  const tacs=d=>d.cards.map(c=>{const ts=c.tac.filter(t=>!t.memo).slice(0,2).map(t=>t.n);return `<div class="rk-tac"><img src="${c.img?IMS(c.img):PH}" alt=""${gh(c.n)}><span>${ts.length?ts.map(t=>`<span${gs(t)}>${esc(t)}</span>`).join(' · '):'<span class="m">추천 전법 정보 없음</span>'}</span></div>`}).join('');
  const sts=sorted.map(o=>Object.assign(o,stt(o.d))),fulls=sts.filter(o=>o.st.full),rate=o=>(o.st.hh+o.st.ht)/Math.max(1,o.st.th+o.st.tt);
  const near=fulls[0]||sts.slice().sort((a,b)=>rate(b)-rate(a))[0];
  const badge=st=>st.full?'<span class="rk-ok">✓ 바로 편성 가능</span>':`<span class="rk-lack">장수 ${st.hh}/${st.th} · 전법 ${st.ht}/${st.tt}</span>`;
  const top=sts.length?`<div class="rk-top">
    <div class="rk-hl"><div class="m">티어 1위</div><b>${esc(sts[0].d.heroes.join(' · '))}</b>${pics(sts[0].d)}<span class="rk-tier">${esc(sts[0].d.tier)}</span></div>
    <div class="rk-hl"><div class="m">${fulls.length?'내 보유로 바로 가능':'내 보유에 가장 가까운 덱'}</div><b>${esc(near.d.heroes.join(' · '))}</b>${pics(near.d)}${badge(near.st)}</div>
    <div class="rk-hl"><div class="m">내 보유로 가능한 덱</div><div class="rk-big">${fulls.length}<small> / ${sts.length}</small></div>${ownH().size?`<div class="m">내 보유로 추천하는 덱</div>${sts.slice().sort((a,b)=>(b.st.full-a.st.full)||rate(b)-rate(a)||a.d.idx-b.d.idx).slice(0,3).map(o=>`<div class="m" style="margin-top:2px"><b>${esc(o.d.heroes.join(' · '))}</b> ${badge(o.st)}</div>`).join('')}<button type="button" class="sbtn" onclick="RKS='own';draw()">내 상황 순으로 보기 ›</button>`:`<div class="m">아직 등록한 보유 장수가 없어요. 장수·전법을 등록하면 덱마다 바로 가능 여부와 부족한 장수를 알려 드려요.</div><button type="button" class="sbtn" onclick="setTab('dex')">보유 등록 ›</button>`}</div>
  </div>`:'';
  RKROWS=()=>{const q=RKQ.trim().split(/\s+/).filter(Boolean);
    let l=sts.filter(o=>q.every(w=>(o.d.name+' '+o.d.heroes.join(' ')).includes(w)));
    if(RKS==='own')l=l.slice().sort((a,b)=>(b.st.full-a.st.full)||rate(b)-rate(a)||tierNum(a.d.tier)-tierNum(b.d.tier));
    if(!l.length)return '<div class="m rk-empty">찾는 장수가 들어간 덱이 없어요.</div>';
    return `<div class="rk-hd"><span>#</span><span>덱</span><span>추천 전법</span><span>티어</span><span>내 상황</span></div>`+l.map((o,i)=>{const{d,k,st,miss}=o;
      return `<div class="rk-row" onclick="tg(${k})"><span class="rk-no ${i<3?'n'+(i+1):''}">${i+1}</span>
        <div class="rk-deck">${pics(d)}<div class="rk-nm"><b>${esc(d.heroes.join(' · '))}</b><span class="m">${esc(d.name)} <span id="ar${k}">▸</span></span>
          <div class="rk-act"><button type="button" class="sbtn" onclick="event.stopPropagation();tierPut('${qs(d.name)}')">편성기에 담기 (전법까지) ›</button><button class="pin ${d.pin?'on':''}" onclick="event.stopPropagation();pin('${qs(d.name)}',${!d.pin})">${d.pin?'📌 적용 중':'내 추천에 적용'}</button></div></div></div>
        <div class="rk-tacs">${tacs(d)}</div><span class="rk-t">${esc(d.tier)}</span><span>${badge(st)}</span></div>
        <div class="rk-dt" id="dt${k}" style="display:none">${miss?`<div class="flow"><div><b>부족한 것 메우기</b><span>${miss}</span></div></div>`:''}${detail(d)}</div>`}).join('')};
  const dk=`<div class="rk-tools"><input class="sq" type="search" id="rkq" placeholder="장수 이름으로 덱 찾기 (여러 명은 띄어 쓰기)" value="${esc(RKQ)}" oninput="RKQ=this.value;document.getElementById('rklist').innerHTML=RKROWS()"><button type="button" class="sbtn ${RKS==='tier'?'on':''}" onclick="RKS='tier';draw()">티어 순</button><button type="button" class="sbtn ${RKS==='own'?'on':''}" onclick="RKS='own';draw()">내 상황 순</button></div><div class="rk-list" id="rklist">${RKROWS()}</div>`;
  const tc='';
  const KN={ht:'장수↔전법',tt:'전법↔전법',hh:'장수↔장수'};
  const sy=R.syn.length?`<table><tr><th>종류</th><th>궁합</th><th>점수</th><th>메모</th></tr>${R.syn.map(s=>`<tr><td>${KN[s.kind]||s.kind}</td><td><b>${esc(s.a)}</b> ↔ <b>${esc(s.b)}</b></td><td>${s.score>0?'+':''}${s.score}</td><td class="m">${esc(s.note)}</td></tr>`).join('')}</table>`:'<div class="m">저장된 시너지가 없습니다.</div>';
  return `<section class="rk-head"><h2>티어덱</h2><div class="m">덱 목록 · 추천 전법 · 내 보유 기준 · 시즌 ${esc(D.season)}</div></section>
  <div class="m" style="margin:2px 0 8px">덱을 누르면 장수별 전법·부족한 장수와 <b>대체 후보</b>가 나와요. <b>편성기에 담기</b>를 누르면 빈 부대에 이 덱을 내 보유 기준으로 채워 편성기로 넘어가요.</div>
  ${top}${dk}
  `}
function tierPut(name){let i=BLD.findIndex(u=>!u.h.some(Boolean));if(i<0){if(!confirm('5부대가 모두 차 있어요. 5부대를 이 덱으로 바꿀까요?'))return;i=4}
  fillTier(i,name);TAB='build';try{sessionStorage.setItem('rtab','build')}catch(e){}draw();scrollTo(0,0)}
function ownList(){TRS=TRS||Object.assign({},D.own.tr||{});OWNS=OWNS||{h:new Set(D.own.h),s:new Set(D.own.s)};const q=OQ.replace(/\s/g,'');
  const keep=(n,o,ss,kwx)=>(ss||1)<=D.season&&(!q||n.replace(/\s/g,'').includes(q)||(kwx||'').replace(/\s/g,'').includes(q))&&(OF==='all'||(OF==='own')===o);
  const ko=(a,b)=>a.n.localeCompare(b.n,'ko');
  const NK=x=>{const i=['촉','위','오','군'].indexOf(x.nation);return i<0?4:i},GK=x=>({'전설':0,'영웅':1}[x.grade]??2);
  const first=(set,k)=>(a,b)=>(set.has(a.n)?1:0)-(set.has(b.n)?1:0)||k(a)-k(b)||ko(a,b);     // 미보유 먼저 → 나라(장수)·등급(전법) → 이름
  const hs=D.all.h.filter(h=>keep(h.n,OWNS.h.has(h.n),h.season)).sort(first(OWNS.h,NK));
  const ss=D.all.s.filter(s=>keep(s.n,OWNS.s.has(s.n),s.season,(s.kw||[]).join('')+(s.trait||'')+(s.desc||''))).sort(first(OWNS.s,GK));
  const im=(b,c)=>b?`<img class="${c}" src="${IMS(b)}">`:`<img class="${c}" src="${PH}">`;
  const stones=h=>{const n=TRS[h.n]||0;return `<span class="sts" data-tip="돌 단계 (돌을 눌러 변경)" style="--st:url(${D.stone})">${[1,2,3,4,5].map(k=>`<i class="sg ${k<=n?'on':''}" onclick="event.stopPropagation();setTr('${esc(h.n)}',${k})"></i>`).join('')}</span>`};
  const card=h=>`<div class="oc hc ${OWNS.h.has(h.n)?'on':''}" onclick="toggleOwn('h','${esc(h.n)}')">${im(h.img,'th')}<span><span class="nm">${esc(h.n)}</span>${h.nation?` <span class="m">${esc(h.nation)}</span>`:''}${OWNS.h.has(h.n)?stones(h):''}</span></div>`;
  const scard=s=>`<button class="oc sc ${OWNS.s.has(s.n)?'on':''}" onclick="toggleOwn('s','${esc(s.n).replace(/'/g,"\\'")}')">${im(s.img,'ts')}<span class="nm">${esc(s.n)}</span><span class="m">${esc(s.grade||'')}${s.grade?'·':''}${esc(s.type)}·${esc(s.trait)}</span></button>`;
  const split=(l,set,f,lab)=>{if(OF!=='all')return l.map(f).join('');const no=l.filter(x=>!set.has(x.n)),ok=l.filter(x=>set.has(x.n));
    return (no.length?`<div class="gh">미등록 (${no.length}) · ${lab}</div>`+no.map(f).join(''):'')+(ok.length?`<div class="gh">보유 (${ok.length}) · ${lab}</div>`+ok.map(f).join(''):'')};
  const hc=split(hs,OWNS.h,card,'나라·가나다순'),sc=split(ss,OWNS.s,scard,'등급·가나다순');
  return `<h2>장수 (보유 ${OWNS.h.size})</h2><div class="ocs">${hc||'<span class="m">없음</span>'}</div><h2>전법 (보유 ${OWNS.s.size})</h2><div class="ocs">${sc||'<span class="m">없음</span>'}</div>`}
function own(){TRS=TRS||Object.assign({},D.own.tr||{});OWNS=OWNS||{h:new Set(D.own.h),s:new Set(D.own.s)};
  return `<div class="m" style="margin-bottom:8px">눌러서 보유 여부를 바꿉니다(자동 저장). 보유 장수의 <b>붉은 돌</b>을 눌러 돌 단계(0~5)를 정합니다. 스탯 조율은 <b>장수 도감</b> 탭에서 합니다. 바꾼 뒤 <b>내 추천덱</b> 탭으로 돌아가면 다시 편성합니다.</div>
  <div class="bar"><input id="oq" class="sq" placeholder="이름·키워드 검색 (예: 위협, 치유, 홍수)" value="${esc(OQ)}" oninput="setQ(this.value)"><button class="sbtn ${OF==='all'?'on':''}" onclick="setF('all')">전체</button><button class="sbtn ${OF==='own'?'on':''}" onclick="setF('own')">보유</button><button class="sbtn ${OF==='no'?'on':''}" onclick="setF('no')">미보유</button></div><div id="ol">${ownList()}</div>`}
function eqBody(){const E=D.equip,TC=[['필수','S','#c0392b'],['권장','A','#0f8a63'],['상황별','B','#8a6a1c'],['하위','C','#8a9a94']];const q=EQ.replace(/\s/g,'');
  const tbl=rows=>{const f=rows.filter(r=>!q||(r[0]+r[2]+r[3]).replace(/\s/g,'').includes(q));return `<div class="eqt">${TC.map(([k,L,c])=>{const g=f.filter(r=>r[1]===k);return g.length?`<div class="eqr"><div class="eql" style="background:${c}"><b>${L}</b><span>${k}</span></div><div class="eqc">${g.map(r=>`<div class="eqi" style="border-color:${c}55"><b>${esc(r[0])}</b><span>${esc(r[2])}</span><small>${esc(r[3])}</small></div>`).join('')}</div></div>`:''}).join('')||'<span class="m">검색 결과 없음</span>'}</div>`};
  return `<h2>장비 특기</h2>${tbl(E.traits)}<h2>이펙트</h2>${tbl(E.effects)}`}
function equip(){return `<div class="m" style="margin-bottom:8px">장비 특기 15종·이펙트 19종. 추천 부대 카드의 <b>🛡 특기·이펙트</b>는 장수 역할(병기·책략 딜러/탱커/서포터)과 쓰는 전법 종류로 고른 추천입니다. 평가는 중국 서버 기준이라 한국 서버와 다를 수 있습니다. (출처: cheonha-deck.xyz)</div>
  <div class="bar"><input class="sq" placeholder="특기·이펙트 검색" value="${esc(EQ)}" oninput="EQ=this.value;document.getElementById('el').innerHTML=eqBody()"></div>
  <div id="el">${eqBody()}</div>`}
function frame(v){return v==='ym'?`<iframe class="fr" src="/yeonmu?t=${encodeURIComponent(D.t)}&s=${D.season}&embed=1"></iframe>`:`<iframe class="fr" src="/tier?t=${encodeURIComponent(D.t)}&s=${D.season}&embed=1#${v}"></iframe>`}
let MENU=false,LATE=true;
function toggleMenu(){MENU=!MENU;draw()}
function toggleLate(){LATE=!LATE;try{sessionStorage.setItem('rlate',LATE?'1':'0')}catch(e){}draw()}

// ---------- 편성기 · 공유마켓 · 지략가 ----------
const HM=Object.fromEntries(D.all.h.map(h=>[h.n,h])),SM=Object.fromEntries(D.all.s.map(x=>[x.n,x])),SNK=Object.fromEntries(D.all.s.map(x=>[x.n.replace(/[\s·\-*]/g,''),x.n]));
const Z4=()=>[0,0,0,0];
const T0=()=>({h:['','',''],t:[['',''],['',''],['','']],f:'',a:[Z4(),Z4(),Z4()]});
const mkU=u=>({h:[...u.h],t:[0,1,2].map(k=>{const a=[...((u.t||[])[k]||[])];while(a.length<2)a.push('');return a}),f:u.f||'',a:[0,1,2].map(k=>{const x=((u.a||[])[k]||[]).slice(0,4).map(v=>+v||0);while(x.length<4)x.push(0);return x}),n:u.n});
const ser=u=>({h:u.h,t:u.t.map(a=>a.filter(Boolean)),f:u.f||'',a:u.a.map((x,k)=>u.h[k]?x:Z4())});
let BLD=(D.draft||[]).map(mkU);while(BLD.length<5)BLD.push(T0());
let PK=null,PQ='',MS='like',MF=false,MT='',MN='',SVT=null;
let ANS=null,MY=null,MKT='req',EXP=new Set(),RT='',RN='',AN='';
/* 작성 중 임시저장 (이 기기 브라우저에만 저장) */
const LK=k=>'rdraft:'+(D.t||'')+':'+k;
const lsGet=k=>{try{return JSON.parse(localStorage.getItem(LK(k))||'null')}catch(e){return null}};
const lsSet=(k,v)=>{try{v==null?localStorage.removeItem(LK(k)):localStorage.setItem(LK(k),JSON.stringify(v))}catch(e){}};
const saveRq=()=>lsSet('rq',(RT||RN)?{t:RT,n:RN}:null);
const saveAnsDraft=()=>{if(ANS)lsSet('ans:'+ANS.rid,{u:BLD.map(ser),n:AN})};
{const d=lsGet('rq');if(d){RT=d.t||'';RN=d.n||''}}
const ownH=()=>ANS?ANS.h:(OWNS?OWNS.h:new Set(D.own.h)),ownS=()=>ANS?ANS.s:(OWNS?OWNS.s:new Set(D.own.s));
const usedH=()=>new Set(BLD.flatMap(u=>u.h).filter(Boolean)),usedS=()=>new Set(BLD.flatMap(u=>u.t.flat()).filter(Boolean));
const imj=(b,c)=>b?`<img class="${c}" src="${IMS(b)}">`:`<img class="${c}" src="${PH}">`;
let draftWrite=Promise.resolve();
function saveDraft() {
  if(ANS){saveAnsDraft();return}
  clearTimeout(SVT);
  const body=JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'draft',units:BLD.some(u=>u.h.some(Boolean))?BLD.map(ser):null});
  SVT=setTimeout(()=>{
    draftWrite=draftWrite.then(()=>fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body})).catch(()=>{});
  },700);
}
async function mpost(o){try{const r=await fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,...o})});const j=await r.json();if(!j.ok){alert(j.error||'실패');return false}if(j.mk)D.mk=j.mk;if(j.saved)D.saved=j.saved;return true}catch(e){alert('네트워크 오류');return false}}
function focusBuildSlot(p) {
  if(!p)return;
  const selector=p.kind==='h'?`[data-du="${p.u}"][data-dk="${p.k}"]`:`[data-tu="${p.u}"][data-tk="${p.k}"][data-tj="${p.j}"]`;
  document.querySelector(selector)?.focus({preventScroll:true});
}
function pick(u,k,kind,j) {
  PD=null;SOP=null;PK={u,k,kind,j};PQ='';draw();
  const title=document.getElementById('builder-picker-title');
  title?.focus({preventScroll:true});
  title?.closest('.picker').scrollIntoView({block:'nearest'});
}
function closePicker() {
  const previous=PK;
  PK=null;PD=null;draw();focusBuildSlot(previous);
}
function setPQ(v){PQ=v;const e=document.getElementById('pl');if(e)e.innerHTML=pickBody()}
function assign(name){PD=null;const p=PK;if(!p)return;const u=BLD[p.u];if(p.kind==='h'){u.h[p.k]=name;u.a[p.k]=Z4();fixA(u)}else u.t[p.k][p.j]=name;PK=null;saveDraft();const y=scrollY;draw();scrollTo(0,y);focusBuildSlot(p)}
function clr(u,k,kind,j){if(kind==='h'){BLD[u].h[k]='';BLD[u].t[k]=['',''];BLD[u].a[k]=Z4()}else BLD[u].t[k][j]='';PK=null;saveDraft();draw()}
function clearAll(){if(!confirm('5부대를 모두 비울까요?'))return;BLD=[0,1,2,3,4].map(T0);PK=null;saveDraft();draw()}
function fillTier(u,name){const d=D.rank.decks.find(x=>x.name===name);if(!d)return;const o=BLD[u];BLD[u]=T0();BLD[u].src=name;BLD[u].f=(d.form||'').split(/[\/·,]/).map(x=>({'안영진':'안형진','추행진':'추형진','기영진':'기형진','구형진':'구행진'}[x.trim()]||x.trim())).find(x=>D.forms[x])||'';const uh=usedH(),us=usedS(),oh=ownH(),os=ownS();
  d.slots.forEach((slot,k)=>{const h=slot.split('/').find(x=>oh.has(x)&&!uh.has(x)&&HM[x]&&(HM[x].season||1)<=D.season);if(!h)return;BLD[u].h[k]=h;uh.add(h);
    ((d.tc||[])[k]||[]).slice(0,2).forEach((cell,j)=>{const t=cell.split(/[>\/]/).map(x=>SNK[x.trim().replace(/[\s·\-*]/g,'')]).find(x=>x&&os.has(x)&&!us.has(x)&&(SM[x].season||1)<=D.season);if(t){BLD[u].t[k][j]=t;us.add(t)}})});
  recA(u,true);fixA(BLD[u]);saveDraft();draw()}
function slotH(u,k) {
  const n=BLD[u].h[k],on=PK?.u===u&&PK.k===k&&PK.kind==='h',h=HM[n]||{};
  return `<div class="builder-cell"><button type="button" class="bs builder-hero-slot ${n?'':'empty'} ${on?'sel':''}" data-du="${u}" data-dk="${k}" aria-expanded="${!!on}" aria-label="장수 ${k+1}${n?', '+esc(n)+' 교체':' 선택'}" onclick="pick(${u},${k},'h')">${n?imj(h.img2||h.img,'th')+'<b>'+esc(n)+'</b>':'＋ 장수'}</button>${n?`<button type="button" class="builder-clear" aria-label="${esc(n)} 빼기" onclick="clr(${u},${k},'h')">×</button>`:''}</div>`;
}
function slotT(u,k,j) {
  const n=BLD[u].t[k][j],on=PK?.u===u&&PK.k===k&&PK.kind==='t'&&PK.j===j;
  if(!BLD[u].h[k])return `<div class="bs empty dis">전법 ${j+1}</div>`;
  return `<div class="builder-cell"><button type="button" class="bs t ${n?'':'empty'} ${on?'sel':''}" data-tu="${u}" data-tk="${k}" data-tj="${j}" aria-expanded="${!!on}" aria-label="장수 ${k+1} 전법 ${j+1}${n?', '+esc(n)+' 교체':' 선택'}" onclick="pick(${u},${k},'t',${j})">${n?imj((SM[n]||{}).img,'ts')+'<span>'+esc(n)+'</span>'+tgm(tsOf(n)):'＋ 전법 '+(j+1)}</button>${n?`<button type="button" class="builder-clear" aria-label="${esc(n)} 빼기" onclick="clr(${u},${k},'t',${j})">×</button>`:''}</div>`;
}


const CAN_HOVER=window.matchMedia&&matchMedia('(hover:hover) and (pointer:fine)').matches;let PD=null;
const SNM=k=>({3:'W1',5:'W2'})[+k]||'시즌'+k;   /* 시즌3은 W1, 시즌5는 W2로 부른다(두배님 12-31) */
const AR=t=>String(t||'').replace(/[\d.]+\s*%?\s*(?:→|->)\s*(?=[\d.])/g,'');   /* 전법 설명은 → 뒤 수치만 보여 준다(두배님 12-31) */
const tipOf=x=>`${x.n} · ${x.grade}·${x.type}·${x.trait}${(x.kw||[]).length?'\n키워드: '+x.kw.join(', '):''}\n${AR(x.desc)}`;
function tacClick(n){if(CAN_HOVER){assign(n);return}PD=PD===n?null:n;const e=document.getElementById('pl'),d=document.getElementById('pdet');if(e)e.innerHTML=pickBody();if(d)d.innerHTML=pdetBody()}
function hov(n){if(!CAN_HOVER)return;const d=document.getElementById('pdet');if(d)d.innerHTML=pdetBody(n,true)}
function pdetBody(nm,hv){nm=nm||PD;if(!PK||PK.kind!=='t')return'';if(!nm)return`<div class="pdet empty"><span class="m">${CAN_HOVER?'전법에 마우스를 올리면 설명이 여기에 고정 표시됩니다':'전법을 누르면 설명이 여기에 표시됩니다'}</span></div>`;const x=SM[nm];if(!x)return'';return `<div class="pdet"><div class="nm">${imj(x.img,'ts')} <b>${esc(x.n)}</b> <span class="m">${esc(x.grade)}·${esc(x.type)}·${esc(x.trait)}</span></div>${(x.kw||[]).length?`<div class="kw" style="margin:2px 0">키워드: ${x.kw.map(esc).join(' · ')}</div>`:''}<div class="dsc">${esc(AR(x.desc)||'설명 없음')}</div>${hv?'<div class="m">클릭하면 적용됩니다</div>':`<div class="bar"><button class="sbtn on" onclick="const n=PD;PD=null;assign(n)">✔ 적용</button><button class="sbtn" onclick="PD=null;document.getElementById('pdet').innerHTML=pdetBody();document.getElementById('pl').innerHTML=pickBody()">취소</button></div>`}</div>`}


// 테마 툴팁(PC 호버)
(function(){const t=document.createElement('div');t.id='tip';document.body.appendChild(t);let on=null;
  const mv=e=>{const w=t.offsetWidth,h=t.offsetHeight;let x=e.clientX+14,y=e.clientY+16;if(x+w>innerWidth-8)x=e.clientX-w-14;if(y+h>innerHeight-8)y=e.clientY-h-12;t.style.left=Math.max(6,x)+'px';t.style.top=Math.max(6,y)+'px'};
  document.addEventListener('mouseover',e=>{if(!matchMedia('(hover:hover)').matches)return;const el=e.target.closest&&e.target.closest('[data-tip]');if(!el){if(on){t.style.display='none';on=null}return}if(on===el)return;on=el;t.innerHTML=el.getAttribute('data-tip');t.style.display='block';mv(e)});
  document.addEventListener('mousemove',e=>{if(on)mv(e)});document.addEventListener('scroll',()=>{t.style.display='none';on=null},true)})();
function tipHtml(n){const x=SM[n];if(!x)return'';return `<b>${esc(x.n)}</b> <span class="tm">${esc(x.grade)}·${esc(x.type)}·${esc(x.trait)}</span>${(x.kw||[]).length?`<div class="tk">${x.kw.map(esc).join(' · ')}</div>`:''}<div class="td">${esc(x.desc||'')}</div>`}
function recTac(u,k){const h=BLD[u].h[k];if(!h)return[];const out=[],seen=new Set(),us=usedS(),os=ownS();
  const ds=D.rank.decks.slice().sort((a,b)=>(BLD[u].src===a.name?-1:0)-(BLD[u].src===b.name?-1:0)||tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx);
  for(const d of ds){const si=d.slots.findIndex(sl=>sl.split('/').includes(h));if(si<0)continue;
    for(const c of ((d.tc||[])[si]||[]).slice(0,2))for(const n of cellNames(c)){if(seen.has(n)||us.has(n)||!os.has(n)||(SM[n].season||1)>D.season)continue;seen.add(n);out.push({n,deck:d.name,tier:d.tier})}}
  return out.slice(0,8)}
function pickBody(){const q=PQ.replace(/\s/g,''),GR={'전설':0,'영웅':1};let body='';
  const grp=(l,key,order,lab)=>{const o=[...order];l.forEach(x=>{const k=key(x);if(!o.includes(k))o.push(k)});return o.map(k=>{const g=l.filter(x=>key(x)===k);return g.length?`<div class="gh">${esc(lab(k))} (${g.length})</div>`+g.map(x=>x._c).join(''):''}).join('')};
  if(PK.kind==='h'){const uh=usedH(),nu=new Set(D.nu||[]);
    const l=D.all.h.filter(h=>ownH().has(h.n)&&!uh.has(h.n)&&!nu.has(h.n)&&(h.season||1)<=D.season&&(!q||(h.n+h.nation+h.troop+h.pos).replace(/\s/g,'').includes(q))).sort((a,b)=>a.n.localeCompare(b.n,'ko'))
      .map(h=>({...h,_c:`<button class="oc hc on" onclick="assign('${esc(h.n)}')">${imj(h.img,'th')}<span class="nm">${esc(h.n)}</span><span class="m">${esc(h.troop)}</span></button>`}));
    body=grp(l,h=>h.nation||'기타',['촉','위','오','군'],k=>({'군':'군웅'}[k]||k))||'<span class="m">쓸 수 있는 보유 장수가 없습니다 (이미 다른 부대에서 썼거나 미보유)</span>'}
  else{const us=usedS();
    const l=D.all.s.filter(x=>ownS().has(x.n)&&!us.has(x.n)&&(x.season||1)<=D.season&&(!q||(x.n+x.trait+x.type+x.grade+(x.kw||[]).join('')+(x.desc||'')).replace(/\s/g,'').includes(q))).sort((a,b)=>((GR[a.grade]??9)-(GR[b.grade]??9))||a.n.localeCompare(b.n,'ko'))
      .map(x=>({...x,_c:`<button class="oc sc on ${PD===x.n?'pd':''}" onmouseenter="hov('${esc(x.n).replace(/'/g,"\\'")}')" onclick="tacClick('${esc(x.n).replace(/'/g,"\\'")}')">${imj(x.img,'ts')}<span class="nm">${esc(x.n)}</span><span class="m">${esc(x.grade)}·${esc(x.type)}</span>${(x.kw||[]).length?`<span class="kw">${(x.kw||[]).map(esc).join(' · ')}</span>`:''}</button>`}));
    const rc=recTac(PK.u,PK.k).filter(r=>l.some(x=>x.n===r.n)),recH=rc.length&&!q?`<div class="gh rec">⭐ 추천 전법 — ${esc(BLD[PK.u].h[PK.k])} (티어덱 기준 · ${rc.length})</div>`+rc.map(r=>l.find(x=>x.n===r.n)._c.replace('</button>',`<span class="kw rc">${esc(r.tier)} ${esc(r.deck)}</span></button>`)).join(''):'';
    body=recH+(grp(l,x=>x.trait||'기타',['책략','병기','방어','치유','보조','문무'],k=>k)||'')||'<span class="m">쓸 수 있는 보유 전법이 없습니다 (이미 다른 부대에서 썼거나 미보유)</span>'}
  return body}
function picker() {
  if(!PK)return '';
  return `<section class="picker${PK.kind==='t'?' pt':''}" aria-labelledby="builder-picker-title"><div class="bar"><h4 id="builder-picker-title" tabindex="-1">${PK.u+1}부대 · 장수 ${PK.k+1} ${PK.kind==='h'?'교체':'전법 '+(PK.j+1)}</h4><input id="pq" class="sq" aria-label="보유 ${PK.kind==='h'?'장수':'전법'} 검색" placeholder="${PK.kind==='h'?'이름·나라·병종 검색':'이름·계열·키워드 검색'}" value="${esc(PQ)}" oninput="setPQ(this.value)"><button type="button" class="sbtn" onclick="closePicker()">닫기</button></div><div id="pdet">${pdetBody()}</div><div class="ocs" id="pl">${pickBody()}</div></section>`;
}

// ---------- 내 상황 맞춤: 부족한 것 메우기 + 티어순 자동 편성 ----------
const tierNum=t=>{const m=String(t||'').match(/T?(\d+(?:\.\d+)?)([+-]?)/);return m?parseFloat(m[1])+(m[2]==='+'?-.1:m[2]==='-'?.1:0):99};
const NUSE=()=>new Set(D.nu||[]);
const cellNames=c=>String(c||'').split(/[>\/]/).map(x=>SNK[x.trim().replace(/[\s·\-*]/g,'')]).filter(Boolean);
const simH=(a,b)=>{if(!a||!b)return 0;const sa=new Set((a.style||'').split(/\s+/)),sb=(b.style||'').split(/\s+/);return 2*sb.filter(x=>x&&sa.has(x)).length+(a.pos===b.pos)+(a.troop===b.troop)+(a.nation===b.nation)*.5};
function subH(want,uh){const w=HM[want];return D.all.h.filter(h=>ownH().has(h.n)&&!uh.has(h.n)&&!NUSE().has(h.n)&&(h.season||1)<=D.season).map(h=>[simH(w,h),h]).sort((a,b)=>b[0]-a[0]||a[1].n.localeCompare(b[1].n,'ko'))}
function subT(want,us){const w=SM[want]||{};return D.all.s.filter(x=>ownS().has(x.n)&&!us.has(x.n)&&(x.season||1)<=D.season).map(x=>[(x.trait===w.trait)*2+(x.type===w.type),x]).filter(a=>a[0]>0).sort((a,b)=>b[0]-a[0]||a[1].n.localeCompare(b[1].n,'ko'))}
function deckStat(d,uh,us){uh=uh||new Set();us=us||new Set();const oh=ownH(),os=ownS();let hh=0,ht=0,th=0,tt=0;const mh=[],mt=[];
  d.slots.forEach((slot,k)=>{const alts=slot.split('/');const own=alts.find(x=>oh.has(x)&&!uh.has(x));th++;
    if(own){hh++;((d.tc||[])[k]||[]).slice(0,2).forEach(c=>{const names=cellNames(c);if(!names.length)return;tt++;if(names.some(x=>os.has(x)&&!us.has(x)))ht++;else mt.push({hero:own,want:names[0],sub:subT(names[0],us).slice(0,3).map(a=>a[1].n)})})}
    else mh.push({want:alts[0],sub:subH(alts[0],uh).slice(0,3).map(a=>a[1].n)})});
  return{hh,th,ht,tt,mh,mt,full:hh===th&&ht===tt}}
async function askReq(){
  const n=[...ownH()].filter(h=>HM[h]&&(HM[h].season||1)<=D.season).length;
  if(n<3){alert('보유 장수가 3명 미만이라 추천할 수 없습니다.\n먼저 \'장수 도감\' 탭에서 보유 장수와 전법을 체크해 주세요.');return}
  if(!confirm('추천덱 정보가 부족하여 추천할 수 없습니다.\n편성대를 의뢰하시겠습니까?'))return;
  if(await mpost({op:'rq_post',title:'편성 부탁드려요(추천 정보 부족)',note:'자동 편성으로 추천할 수 없어 의뢰합니다'})){alert('편성대요청에 올렸습니다. 다른 동맹원들이 내 보유 장수·전법으로 5부대를 짜 줍니다');setTab('market')}}
function autoCompose(){const ds=D.rank.decks.slice().sort((a,b)=>tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx),uh=new Set(),us=new Set(),oh=ownH(),os=ownS(),res=[],used=new Set();
  for(const minc of [3,2,1])for(const d of ds){if(res.length>=5)break;if(used.has(d.name))continue;
    const have=d.slots.filter(sl=>sl.split('/').some(x=>oh.has(x)&&!uh.has(x)&&!NUSE().has(x)&&HM[x]&&(HM[x].season||1)<=D.season)).length;
    if(have<minc)continue;used.add(d.name);const u=T0();
    d.slots.forEach((slot,k)=>{const h=slot.split('/').find(x=>oh.has(x)&&!uh.has(x)&&!NUSE().has(x)&&HM[x]&&(HM[x].season||1)<=D.season);if(h){u.h[k]=h;uh.add(h)}});
    d.slots.forEach((slot,k)=>{if(u.h[k])return;const c=subH(slot.split('/')[0],uh)[0];if(c){u.h[k]=c[1].n;uh.add(c[1].n)}});
    d.slots.forEach((slot,k)=>{if(!u.h[k])return;const own=slot.split('/').includes(u.h[k]);((d.tc||[])[k]||[]).slice(0,2).forEach((cell,j)=>{const names=cellNames(cell);let t=own?names.find(x=>os.has(x)&&!us.has(x)&&(SM[x].season||1)<=D.season):null;if(!t&&names.length){const c=subT(names[0],us)[0];if(c)t=c[1].n}if(t){u.t[k][j]=t;us.add(t)}})});
    u.src=d.name;res.push(u)}
  if(res.filter(u=>u.src).length===0||res.filter(u=>u.h.some(Boolean)).length<3){askReq();return}
  while(res.length<5)res.push(T0());BLD=res.slice(0,5);BLD.forEach((u,i)=>{if(u.src)recA(i,true)});BLD.forEach(fixA);saveDraft();draw()}

const SL=['무력','지력','통솔','선공'];
const trOf=h=>ANS?((ANS.tr||{})[h]||0):(((TRS||D.own.tr)||{})[h]||0);
const capOf=h=>50+10*trOf(h);
function defA(h){if(ANS)return Z4();const x=((D.own.tra||{})[h]||[]).slice(0,4).map(v=>+v||0);while(x.length<4)x.push(0);return clampA(x,h)}
function clampA(x,h){let c=capOf(h);return x.map(v=>{v=Math.max(0,Math.min(v,c));c-=v;return v})}
function fixA(u){[0,1,2].forEach(k=>{const h=u.h[k];if(!h)u.a[k]=Z4();else if(!u.a[k].some(Boolean))u.a[k]=defA(h);else u.a[k]=clampA(u.a[k],h)})}
function setA(i,k,q,v,rel) {
  const h=BLD[i].h[k];if(!h)return;
  const a=BLD[i].a[k],other=a.reduce((sum,n,j)=>sum+(j===q?0:n),0);
  const amount=Math.trunc(Number(v))||0;
  const next=Math.max(0,Math.min(rel?a[q]+amount:amount,capOf(h)-other));
  if(next!==a[q]){a[q]=next;saveDraft()}
  refreshStatBox(i,k);
}
function refreshStatBox(i,k) {
  const key=i+'-'+k,box=document.querySelector(`[data-builder-stat="${key}"]`),sum=document.querySelector(`[data-builder-sum="${key}"]`);
  const h=BLD[i].h[k],a=BLD[i].a[k],left=capOf(h)-a.reduce((s,n)=>s+n,0),bs=(HM[h]||{}).bs;
  if(box){
    const remaining=box.querySelector('[data-stat-left]');
    remaining.textContent=left;remaining.classList.toggle('full',left===0);
    box.querySelectorAll('[data-stat-input]').forEach((input,q)=>{
      input.max=a[q]+left;input.value=a[q];
      const row=input.closest('.sbr');
      row.querySelector('[data-stat-total]').textContent=bs?'총 '+(bs[q]+a[q]):'';
      row.querySelector('[data-stat-step="-1"]').disabled=a[q]===0;
      row.querySelector('[data-stat-step="1"]').disabled=left===0;
    });
  }
  if(sum)sum.innerHTML=statSummary(i,k);
}
const stones=n=>n>0?`<span class="sts" style="--st:url(${D.stone})">${[1,2,3,4,5].map(k=>`<i class="sg ${k<=n?'on':''}"></i>`).join('')}</span>`:'';
const tsOf=t=>ANS?((ANS.trs||{})[t]||0):(((D.own||{}).trs||{})[t]||0);
const tgm=n=>n>0?`<b class="tg" style="--st:url(${D.stone})">${n}</b>`:'';
const SI=['⚔','🔥','🛡','➤'];
function statBox(i,k) {
  const h=BLD[i].h[k];if(!h)return '';
  const a=BLD[i].a[k],n=trOf(h),cap=capOf(h),left=cap-a.reduce((s,x)=>s+x,0),bs=(HM[h]||{}).bs;
  const dk=BLD[i].src&&D.rank.decks.find(x=>x.name===BLD[i].src),rec=((dk&&dk.ts||[])[k]||[]).join(' ');
  return `<div class="sbx" id="builder-stat-${i}-${k}" data-builder-stat="${i}-${k}"><div class="sbh"><b class="sbn">${esc(h)} · 스탯 배분</b><span class="m">돌 ${n}단계</span>${stones(n)}</div>
    <div class="sbt"><button type="button" class="sbtn" onclick="resetA(${i},${k})">배분 초기화</button><span class="avl">남은 포인트 <b data-stat-left class="${left===0?'full':''}" aria-live="polite">${left}</b><i> / ${cap}</i></span></div>
    ${SL.map((label,q)=>`<div class="sbr"><span class="sic" aria-hidden="true">${SI[q]}</span><label class="sl" for="builder-point-${i}-${k}-${q}">${label}</label>${rec.includes(label)?'<span class="rcm">추천</span>':''}<span class="sv" data-stat-total>${bs?'총 '+(bs[q]+a[q]):''}</span><button type="button" class="stb" ${a[q]?'':'disabled'} data-stat-step="-1" data-st="${i},${k},${q},-1" aria-label="${label} 1 감소">−</button><input id="builder-point-${i}-${k}-${q}" class="builder-stat-input" data-stat-input type="number" inputmode="numeric" min="0" max="${a[q]+left}" step="1" value="${a[q]}" onchange="setA(${i},${k},${q},this.value,false)"><button type="button" class="stb" ${left?'':'disabled'} data-stat-step="1" data-st="${i},${k},${q},1" aria-label="${label} 1 증가">＋</button></div>`).join('')}</div>`;
}
function boostOf(i,k){return (BLD[i].t[k]||[]).filter(Boolean).reduce((p,t)=>{const m=((SM[t]||{}).desc||'').match(/자신의 선공이\s*[\d.]+\s*→\s*([\d.]+)\s*포인트\s*(?:증가|상승)/);return p+(m?parseFloat(m[1]):(t==='신속전개'?30:0))},0)}
function recA(i,quiet){const u=BLD[i],dk=u.src&&D.rank.decks.find(x=>x.name===u.src);const notes=[];
  const ks=[0,1,2].filter(k=>u.h[k]);
  const info=ks.map(k=>{const h=u.h[k],bs=(HM[h]||{}).bs,txt=((dk&&dk.ts||[])[k]||[]).join(' '),uniq=[...new Set([...txt.matchAll(/무력|지력|통솔|선공/g)].map(m=>m[0]))];
    let pr=uniq.find(x=>x!=='선공')||(uniq.length?'선공':null);
    if(!pr&&bs){const m=Math.max(bs[0],bs[1],bs[2]);pr=SL[[0,1,2].find(q=>bs[q]===m)]}
    return {k,h,bs,txt,uniq,pr,cap:capOf(h)}});
  info.forEach(o=>{const a=Z4();if(o.pr){const q=SL.indexOf(o.pr);a[q]=o.cap;if(q!==3&&o.uniq.includes('선공')){const f=o.txt.match(/선공\s*\+\s*(\d+)/);const m=/보다\s*높/.test(o.txt)?0:Math.min(o.cap,f?+f[1]:Math.round(o.cap*.3));a[q]-=m;a[3]=m}}u.a[o.k]=a});
  const cons=[];
  info.forEach(o=>{const m=o.txt.match(/선공\s*([가-힣]+)\s*보다\s*높/);if(!m)return;const x=info.find(y=>y.h===m[1]||m[1].includes(y.h)||y.h.includes(m[1]));if(x&&x!==o)cons.push([o,x])});
  const rear=info.find(y=>(y.h==='황충'||y.h==='관우'))&&info.find(y=>y.h==='유비')&&info.find(y=>y.h==='장비')?info.find(y=>y.h==='황충'||y.h==='관우'):null;
  if(rear){['장비','유비'].forEach(n=>{const o=info.find(y=>y.h===n);if(o&&!cons.some(c=>c[0]===o&&c[1]===rear))cons.push([o,rear])})}
  cons.forEach(([o,x])=>{const ai=u.a[o.k],ax=u.a[x.k],bo=o.bs?o.bs[3]:null,bx=x.bs?x.bs[3]:null,bt=boostOf(i,x.k);
    let need=(bo!=null&&bx!=null)?(bx+ax[3]+bt)-(bo+ai[3])+1:20+bt;const tb=bt?` (${x.h} 전법 선공 +${bt} 반영)`:'';
    if(need<=0){notes.push(`${o.h} 선공이 이미 ${x.h}보다 높음${tb}`);return}
    const src=o.pr&&o.pr!=='선공'?SL.indexOf(o.pr):-1;let mv=0;if(src>=0){mv=Math.min(need,ai[src]);ai[src]-=mv;ai[3]+=mv;need-=mv}
    if(need>0&&ax[3]>0){const d=Math.min(need,ax[3]);ax[3]-=d;need-=d}
    notes.push(need>0?`${o.h} 선공을 ${x.h}보다 높이기엔 포인트 부족${tb}`:`${o.h} 선공 ${ai[3]} 투자 → ${x.h}보다 먼저 행동${tb}`)});
  u.rn=notes;if(!quiet){saveDraft();const y=scrollY;draw();scrollTo(0,y)}}
let SOP=null;
/* 스탯 ± 길게 누르면 빠르게 증감 */
(function(){let t1=null,t2=null;const stop=()=>{clearTimeout(t1);clearInterval(t2);t1=t2=null};
  const step=d=>{const [i,k,q,v]=d.split(',').map(Number),h=BLD[i]&&BLD[i].h[k];if(!h)return false;const a=BLD[i].a[k],before=a[q];setA(i,k,q,v,1);return BLD[i].a[k][q]!==before};
  document.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('.stb[data-st]');if(!b||b.disabled||e.button>0)return;e.preventDefault();stop();const d=b.dataset.st;if(!step(d))return;t1=setTimeout(()=>{t2=setInterval(()=>{if(!step(d))stop()},70)},380)});
  ['pointerup','pointercancel','blur'].forEach(n=>addEventListener(n,stop,true));
  document.addEventListener('contextmenu',e=>{if(e.target.closest&&e.target.closest('.stb[data-st]'))e.preventDefault()});
  document.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('.stb[data-st]')){e.preventDefault();step(e.target.dataset.st)}});
})();
function togS(i,k) {
  const key=i+'-'+k,y=scrollY;
  SOP=SOP===key?null:key;PK=null;PD=null;draw();scrollTo(0,y);
  document.querySelector(`[data-builder-sum="${key}"]`)?.focus({preventScroll:true});
}
function statSummary(i,k) {
  const h=BLD[i].h[k],a=BLD[i].a[k],bs=(HM[h]||{}).bs,cap=capOf(h);
  const left=cap-a.reduce((sum,n)=>sum+n,0);
  return `<span class="sn">${SL.map((label,q)=>`<span><i>${label}</i>${bs?bs[q]+a[q]:'+'+a[q]}</span>`).join('')}</span><span class="sm">스탯 배분 · 남은 ${left} / ${cap} ${SOP===i+'-'+k?'▴':'▾'}</span>`;
}
function statSum(i,k) {
  if(!BLD[i].h[k])return '';
  const op=SOP===i+'-'+k;
  return `<button type="button" class="sbs ${op?'op':''}" data-builder-sum="${i}-${k}" aria-expanded="${op}" ${op?`aria-controls="builder-stat-${i}-${k}"`:''} onclick="togS(${i},${k})">${statSummary(i,k)}</button>`;
}
function resetA(i,k) {
  BLD[i].a[k]=Z4();saveDraft();refreshStatBox(i,k);
}
const aTxt=a=>SL.map((l,q)=>a&&a[q]?l[0]+a[q]:'').filter(Boolean).join(' ');
function setF(i,v){BLD[i].f=v;saveDraft();draw()}
function resetUnit(i){if(!BLD[i].h.some(Boolean)||confirm(`${i+1}부대를 초기화할까요?`)){BLD[i]=T0();PK=null;saveDraft();draw()}}
// ---- 끌어서 옮기기(마우스 즉시 / 터치 길게 누르기) ----
let DR=null,SUP=0;
function drSrc(el){if(el.dataset.tu!=null)return{kind:'t',u:+el.dataset.tu,k:+el.dataset.tk,j:+el.dataset.tj};if(el.dataset.du!=null)return{kind:'h',u:+el.dataset.du,k:+el.dataset.dk}}
function drBegin(){if(!DR||DR.on)return;const s=DR.src;if(s.kind==='t'&&!BLD[s.u].t[s.k][s.j])return;if(s.kind==='h'&&!BLD[s.u].h[s.k])return;DR.on=true;PK=null;
  const g=document.createElement('div');g.className='dgh';g.textContent=s.kind==='t'?BLD[s.u].t[s.k][s.j]:BLD[s.u].h[s.k];document.body.appendChild(g);DR.g=g;DR.el.classList.add('dsrc');document.body.classList.add('dragging');if(navigator.vibrate)try{navigator.vibrate(15)}catch(e){}}
function drTarget(x,y,kind){kind=kind||(DR&&DR.src.kind);const e=document.elementFromPoint(x,y);if(!e)return null;const el=e.closest('.bs[data-tu],.bs[data-du]');if(!el)return null;const t=drSrc(el);return t&&t.kind===kind?{el,t}:null}
document.addEventListener('pointerdown',e=>{const el=e.target.closest&&e.target.closest('.bs[data-tu],.bs[data-du]');if(!el||e.target.closest('.x')||e.button>0)return;const src=drSrc(el);
  DR={el,src,x:e.clientX,y:e.clientY,touch:e.pointerType==='touch',on:false,timer:null};if(DR.touch)DR.timer=setTimeout(drBegin,280)});
document.addEventListener('pointermove',e=>{if(!DR)return;const dx=e.clientX-DR.x,dy=e.clientY-DR.y,mv=Math.hypot(dx,dy);
  if(!DR.on){if(DR.touch){if(mv>10){clearTimeout(DR.timer);DR=null}}else if(mv>6)drBegin();return}
  DR.g.style.left=e.clientX+12+'px';DR.g.style.top=e.clientY+12+'px';document.querySelectorAll('.dz').forEach(x=>x.classList.remove('dz'));const t=drTarget(e.clientX,e.clientY);if(t&&t.el!==DR.el)t.el.classList.add('dz')});
document.addEventListener('touchmove',e=>{if(DR&&DR.on)e.preventDefault()},{passive:false});
function drEnd(e,cancel){if(!DR)return;clearTimeout(DR.timer);const d=DR;DR=null;if(!d.on)return;d.g.remove();document.body.classList.remove('dragging');document.querySelectorAll('.dz,.dsrc').forEach(x=>x.classList.remove('dz','dsrc'));SUP=Date.now();if(cancel)return;
  const t=drTarget(e.clientX,e.clientY,d.src.kind);if(!t)return;const a=d.src,b=t.t;if(a.u===b.u&&a.k===b.k&&(a.kind==='h'||a.j===b.j))return;
  if(a.kind==='t'){const x=BLD[a.u].t[a.k][a.j];BLD[a.u].t[a.k][a.j]=BLD[b.u].t[b.k][b.j];BLD[b.u].t[b.k][b.j]=x}
  else{const h=BLD[a.u].h[a.k],tt=BLD[a.u].t[a.k],ss=BLD[a.u].a[a.k];BLD[a.u].h[a.k]=BLD[b.u].h[b.k];BLD[a.u].t[a.k]=BLD[b.u].t[b.k];BLD[a.u].a[a.k]=BLD[b.u].a[b.k];BLD[b.u].h[b.k]=h;BLD[b.u].t[b.k]=tt;BLD[b.u].a[b.k]=ss}
  saveDraft();draw()}
document.addEventListener('pointerup',e=>drEnd(e,false));document.addEventListener('pointercancel',e=>drEnd(e,true));
document.addEventListener('click',e=>{if(Date.now()-SUP<350){e.stopPropagation();e.preventDefault()}},true);
document.addEventListener('dragstart',e=>{if(e.target.closest&&e.target.closest('.bs'))e.preventDefault()});document.addEventListener('contextmenu',e=>{if(DR&&DR.on)e.preventDefault()});
// ---- 공유하기: 5부대를 이미지로 ----
function loadImg(b){return new Promise(r=>{if(!b)return r(null);const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=IMS(b)})}
async function shareImg(){if(!BLD.some(u=>u.h.some(Boolean))){alert('편성이 비어 있습니다');return}
  const W=1080,RH=176,H=118+5*RH+54,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');const F="'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif";
  x.fillStyle='#0f1a18';x.fillRect(0,0,W,H);const g=x.createLinearGradient(0,0,W,0);g.addColorStop(0,'#0d4c43');g.addColorStop(1,'#1f8f7a');x.fillStyle=g;x.fillRect(0,0,W,96);
  x.fillStyle='#fff';x.font=`800 38px ${F}`;x.fillText((MT.trim()||'내 5부대 편성'),30,50);x.font=`500 20px ${F}`;x.fillStyle='rgba(255,255,255,.85)';x.fillText(`${D.who} · ${SNM(D.season)} · 삼국지 천하결전 동맹 봇`,30,80);
  for(let i=0;i<5;i++){const y=108+i*RH;x.fillStyle='#16262a';rr(x,14,y,W-28,RH-10,16);x.fill();x.strokeStyle='#2b4448';x.lineWidth=2;x.stroke();
    x.fillStyle='#f0c75e';rr(x,28,y+12,74,30,15);x.fill();x.fillStyle='#2b2000';x.font=`800 18px ${F}`;x.textAlign='center';x.fillText(`${i+1}부대`,65,y+33);x.textAlign='left';
    {const lb=[BLD[i].src?BLD[i].src+' 기준':'',BLD[i].f?'진형 '+BLD[i].f:''].filter(Boolean).join(' · ');if(lb){x.fillStyle='#8fa8a3';x.font=`500 16px ${F}`;x.fillText(lb,112,y+33)}}
    for(let k=0;k<3;k++){const n=BLD[i].h[k],ox=28+k*350;if(!n){x.fillStyle='#223338';rr(x,ox,y+50,330,100,10);x.fill();continue}
      const im=await loadImg((HM[n]||{}).img2||(HM[n]||{}).img);if(im){x.save();rr(x,ox,y+48,84,106,10);x.clip();x.drawImage(im,ox,y+48,84,106);x.restore()}
      x.fillStyle='#e8efe9';x.font=`800 24px ${F}`;x.fillText(n,ox+96,y+70);const nw=x.measureText(n).width;x.fillStyle='#8fa8a3';x.font=`500 15px ${F}`;x.fillText([(HM[n]||{}).nation,(HM[n]||{}).troop,trOf(n)?'돌'+trOf(n):'',aTxt(BLD[i].a[k])].filter(Boolean).join('·'),ox+96+nw+8,y+70);
      for(let j=0;j<2;j++){const t=BLD[i].t[k][j];if(!t)continue;const ti=await loadImg((SM[t]||{}).img2||(SM[t]||{}).img),yy=y+108+j*34;if(ti){x.save();rr(x,ox+96,yy-17,28,28,6);x.clip();x.drawImage(ti,ox+96,yy-17,28,28);x.restore()}
        x.fillStyle='#5fcfb1';x.font=`600 18px ${F}`;x.fillText(t,ox+132,yy+4)}}}
  x.fillStyle='#8fa8a3';x.font=`500 16px ${F}`;x.fillText('한 번 쓴 장수·전법은 다른 부대에서 쓸 수 없음 · 무소유',30,H-20);
  const url=c.toDataURL('image/png');const m=document.createElement('div');m.className='shm';m.innerHTML=`<div class="shb"><div class="bar"><b>📷 내 5부대 편성 이미지</b><span class="sp"></span><a class="sbtn on" download="내_5부대_편성.png" href="${url}">⬇ 저장</a><button class="sbtn" onclick="this.closest('.shm').remove()">닫기</button></div><div class="m">모바일은 이미지를 길게 눌러 저장하세요</div><img src="${url}" alt="편성"></div>`;m.onclick=e=>{if(e.target===m)m.remove()};document.body.appendChild(m)}
const fmNames=f=>(f||'').split(/[\/·,]/).map(x=>({'안영진':'안형진','추행진':'추형진','기영진':'기형진','구형진':'구행진'}[x.trim()]||x.trim())).filter(x=>D.forms[x]);
async function winURL(only){const IDX=only==null?[0,1,2,3,4]:[only];
  const CW=340,GP=12,M=20,CH=268,W=M*2+IDX.length*CW+(IDX.length-1)*GP,H=96+66+3*CH+2*8+M+30,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');const F="'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif";
  x.fillStyle='#0f1a18';x.fillRect(0,0,W,H);const g=x.createLinearGradient(0,0,W,0);g.addColorStop(0,'#0d4c43');g.addColorStop(1,'#1f8f7a');x.fillStyle=g;x.fillRect(0,0,W,80);
  x.fillStyle='#fff';x.font=`800 32px ${F}`;x.fillText(only==null?(MT.trim()||'내 5군 편성')+' · 창모드':`${only+1}군 편성`,M,48);x.font=`500 17px ${F}`;x.fillStyle='rgba(255,255,255,.85)';x.fillText(only==null?`${D.who} · ${SNM(D.season)} · 게임 편성 화면 순서대로 따라 하세요`:`시즌${D.season} · 창모드`,M,70);
  for(const [ci,i] of IDX.entries()){const ox=M+ci*(CW+GP),u=BLD[i];x.fillStyle='#f0c75e';rr(x,ox,92,CW,56,10);x.fill();x.fillStyle='#2b2000';x.font=`800 26px ${F}`;x.fillText(`${i+1}군`,ox+14,118);
    {const fn=fmNames(u.f)[0];x.font=`800 19px ${F}`;x.fillText(fn?'진형 '+fn:'진형 미정',ox+14,142);if(fn){const gr=D.forms[fn];for(let r=0;r<2;r++)for(let q=0;q<3;q++){x.fillStyle=gr[r][q]?'#7a1f12':'rgba(43,32,0,.18)';rr(x,ox+CW-82+q*24,98+r*22,20,18,4);x.fill()}x.fillStyle='#2b2000';x.font=`600 10px ${F}`;x.textAlign='right';x.fillText('전열',ox+CW-88,110);x.fillText('후열',ox+CW-88,132);x.textAlign='left'}}
    for(let k=0;k<3;k++){const y=158+k*(CH+8),n=u.h[k];x.fillStyle='#16262a';rr(x,ox,y,CW,CH,12);x.fill();x.strokeStyle='#2b4448';x.lineWidth=2;x.stroke();if(!n){x.fillStyle='#51666a';x.font=`500 16px ${F}`;x.fillText('(비어 있음)',ox+16,y+40);continue}
      const im=await loadImg((HM[n]||{}).img2||(HM[n]||{}).img);if(im){x.save();rr(x,ox+10,y+10,92,118,10);x.clip();x.drawImage(im,ox+10,y+10,92,118);x.restore()}
      const h=HM[n]||{};x.fillStyle='#e8efe9';x.font=`800 30px ${F}`;x.fillText(n,ox+112,y+38);x.fillStyle='#8fa8a3';x.font=`600 17px ${F}`;x.fillText([h.nation,h.troop,trOf(n)?'돌'+trOf(n):''].filter(Boolean).join(' · '),ox+112,y+64);
      const a=u.a[k]||[0,0,0,0],bs=h.bs;SL.forEach((l,q)=>{const xx=ox+112+(q%2)*108,yy=y+94+Math.floor(q/2)*30;x.fillStyle='#8fa8a3';x.font=`600 16px ${F}`;x.fillText(l,xx,yy);x.fillStyle='#e8efe9';x.font=`800 20px ${F}`;const bt=String(bs?bs[q]:0);x.fillText(bt,xx+38,yy);if(a[q]){x.fillStyle='#f0c75e';x.font=`800 16px ${F}`;x.fillText('+'+a[q],xx+38+x.measureText(bt).width+3,yy)}});
      for(let j=0;j<2;j++){const t=u.t[k][j],yy=y+150+j*54;x.fillStyle='#101c1f';rr(x,ox+10,yy,CW-20,46,8);x.fill();x.strokeStyle='#3a5a5f';x.lineWidth=1;x.stroke();if(!t)continue;const ti=await loadImg((SM[t]||{}).img2||(SM[t]||{}).img);if(ti){x.save();rr(x,ox+14,yy+3,40,40,8);x.clip();x.drawImage(ti,ox+14,yy+3,40,40);x.restore()}
        x.fillStyle='#ffb86b';x.font=`800 23px ${F}`;x.fillText(t,ox+64,yy+31)}}}
  x.fillStyle='#8fa8a3';x.font=`600 17px ${F}`;x.fillText(only==null?'한 번 쓴 장수·전법은 다른 군에서 쓸 수 없음 · 스탯은 기본 + 추가(노랑) · 진형 칸 빨강=피격':'스탯: 기본 + 추가(노랑)',M,H-14);
  return c.toDataURL('image/png')}
const WINURL=()=>location.origin+location.pathname+`?t=${encodeURIComponent(D.t)}&s=${D.season}&win=1`;
function shareWin(){if(!BLD.some(u=>u.h.some(Boolean))){alert('편성이 비어 있습니다');return}
  clearTimeout(SVT);fetch('/api/reco',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({t:D.t,acct:D.acct||'',season:D.season,op:'draft',units:BLD.map(ser)})}).catch(()=>{});
  const u=WINURL(),m=document.createElement('div');m.className='shm';m.innerHTML=`<div class="shb" style="max-width:420px"><div class="bar"><b>🖥 창모드로 열기</b><span class="sp"></span><button class="sbtn" onclick="this.closest('.shm').remove()">닫기</button></div><div class="m" style="line-height:1.6">디스코드 안에서는 창을 따로 띄울 수 없어요. 아래 버튼으로 <b>인터넷 창(브라우저)</b>에서 열면, 게임 옆에 띄워 놓고 보면서 따라 할 수 있는 가로 화면이 나옵니다.</div><div class="bar"><a class="sbtn on" href="${esc(u)}" target="_blank" rel="noopener">🌐 인터넷 창에서 열기</a><button class="sbtn" onclick="popWin()">🪟 팝업으로 열기</button><button class="sbtn" onclick="copyWin(this)">🔗 링크 복사</button></div><div class="m" style="word-break:break-all;user-select:all">${esc(u)}</div><div class="m">링크가 열리지 않으면 복사해서 크롬·사파리 등에 붙여넣으세요. 링크는 내 전용이니 남에게 보내지 마세요.</div></div>`;m.onclick=e=>{if(e.target===m)m.remove()};document.body.appendChild(m)}
function popWin(){const w=window.open(WINURL()+'&pop=1','samgukwin','popup=yes,width=1180,height=640,resizable=yes,scrollbars=yes');if(!w)alert('팝업이 차단되었습니다. 주소창의 팝업 허용을 켜거나 "인터넷 창에서 열기"를 눌러 주세요')}
function copyWin(b){const u=WINURL();(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(()=>{b.textContent='✓ 복사됨'}).catch(()=>{const t=document.createElement('textarea');t.value=u;document.body.appendChild(t);t.select();try{document.execCommand('copy');b.textContent='✓ 복사됨'}catch(e){b.textContent='길게 눌러 복사'}t.remove()})}
async function pipWin(){const img=document.getElementById('wimg');if(!img||!img.src){alert('편성 이미지가 아직 없습니다');return}
  const msg=t=>{const m=document.getElementById('wmsg');if(m)m.textContent=t};
  try{if(window.documentPictureInPicture){const w=await documentPictureInPicture.requestWindow({width:Math.min(1100,screen.availWidth-80),height:Math.round(Math.min(1100,screen.availWidth-80)*img.naturalHeight/img.naturalWidth)});
      w.document.body.style.cssText='margin:0;background:#0f1a18';const im=w.document.createElement('img');im.src=img.src;im.style.cssText='width:100%;display:block';w.document.body.appendChild(im);msg('📌 다른 창 위에 항상 떠 있는 창으로 열렸습니다. 게임 옆에 놓고 크기를 조절하세요.');return}
    const cv=document.createElement('canvas');cv.width=img.naturalWidth;cv.height=img.naturalHeight;cv.getContext('2d').drawImage(img,0,0);const v=document.createElement('video');v.muted=true;v.srcObject=cv.captureStream(1);await v.play();
    if(v.requestPictureInPicture){await v.requestPictureInPicture();msg('📌 항상 위 창(영상 방식)으로 열렸습니다.');return}
  }catch(e){}
  alert('이 브라우저는 항상 위 창을 지원하지 않습니다. 크롬·엣지 최신 버전에서 열거나 🪟 팝업으로 띄우기를 이용해 주세요.')}
async function drawWin(){$('#app').innerHTML=`<div class="bar"><b>🖥 ${esc(D.who)} · 5군 편성 창모드</b><span class="sp"></span><button class="sbtn" onclick="location.reload()">🔄 새로고침</button><button class="sbtn on" onclick="pipWin()">📌 항상 위에 띄우기</button>${POPWIN?'':`<button class="sbtn" onclick="popWin()">🪟 팝업으로 띄우기</button>`}<a class="sbtn on" id="wsave" download="5군_편성_창모드.png">⬇ 저장</a></div><div class="m" id="wmsg">그리는 중…</div><img id="wimg" style="width:100%;max-width:1700px;display:block;border-radius:10px">`;
  if(!BLD.some(u=>u.h.some(Boolean))){$('#wmsg').textContent='저장된 편성이 없습니다. 디스코드의 편성기에서 장수를 넣은 뒤 다시 열어 주세요. (편성은 자동 저장됩니다)';return}
  const url=await winURL();$('#wimg').src=url;$('#wsave').href=url;$('#wmsg').textContent='게임 옆에 띄워 놓고 따라 하세요. 편성기에서 바꿨다면 새로고침을 누르세요.'}
function rr(x,a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
let BUILDER_UNIT=0,BUILDER_ALL=false;
function selectBuilderUnit(i) {
  BUILDER_UNIT=i;BUILDER_ALL=false;PK=null;PD=null;draw();
  document.querySelector(`[data-builder-unit="${i}"]`)?.focus({preventScroll:true});
}
function toggleBuilderAll() {
  BUILDER_ALL=!BUILDER_ALL;PK=null;PD=null;draw();
  document.getElementById('builder-all')?.focus({preventScroll:true});
}
function buildUnit(u,i,decks) {
  const source=D.rank.decks.find(deck=>deck.name===u.src);
  const slots=[0,1,2].map(k=>`<div class="builder-card">${slotH(i,k)}<div class="builder-skills">${slotT(i,k,0)}${slotT(i,k,1)}</div>${statSum(i,k)}</div>
    ${PK?.u===i&&PK.k===k?picker():''}${SOP===i+'-'+k&&u.h[k]?`<div class="builder-editor">${statBox(i,k)}</div>`:''}`).join('');
  return `<section class="unit builder-unit" aria-labelledby="builder-unit-${i}"><div class="uh"><h3 id="builder-unit-${i}">${i+1}부대 편집</h3>${u.src?`<span class="m">${esc(source?.tier||'')} <b>${esc(u.src)}</b> 기준</span>`:''}</div>
    <div class="bar builder-tools"><label class="builder-form"><span class="m">티어덱</span><select class="sq" onchange="if(this.value){fillTier(${i},this.value);}this.value=''"><option value="">불러오기…</option>${decks.map(d=>`<option value="${esc(d.name)}">${esc(d.tier)} ${esc(d.name)}</option>`).join('')}</select></label><button type="button" class="sbtn" onclick="recA(${i})">추천 속성치</button><button type="button" class="sbtn" onclick="resetUnit(${i})">부대 초기화</button></div>
    <div class="fmr"><label class="builder-form"><span class="m">진형</span><select class="sq" onchange="setF(${i},this.value)"><option value="">선택…</option>${Object.keys(D.forms).map(name=>`<option ${u.f===name?'selected':''}>${esc(name)}</option>`).join('')}</select></label>${u.f?fm(u.f):''}</div>
    ${(u.rn||[]).length?`<p class="m rn">${u.rn.map(esc).join(' · ')}</p>`:''}
    <div class="builder-slots">${slots}</div></section>`;
}
function build() {
  const decks=D.rank.decks.slice().sort((a,b)=>a.idx-b.idx);
  const board=BLD.map((u,i)=>{
    const heroes=u.h.filter(Boolean).length,tactics=u.t.flat().filter(Boolean).length;
    const selected=!BUILDER_ALL&&i===BUILDER_UNIT;
    return `<button type="button" class="sbtn ${selected?'on':''}" data-builder-unit="${i}" aria-pressed="${selected}" onclick="selectBuilderUnit(${i})"><b>${i+1}부대</b><small>${heroes===3&&tactics===6?'편성 완료':`장수 ${heroes}/3 · 전법 ${tactics}/6`}</small></button>`;
  }).join('');
  const units=BUILDER_ALL?BLD.map((u,i)=>buildUnit(u,i,decks)).join(''):buildUnit(BLD[BUILDER_UNIT],BUILDER_UNIT,decks);
  const n=BLD.flatMap(u=>u.h).filter(Boolean).length;
  return `<section class="builder-hero"><div><span class="builder-kicker">SAMGUKBOT · 시즌 ${D.season}</span><h2>5부대 편성기</h2><p>보유 장수·전법으로 편성 · 자동 저장</p></div><button type="button" class="sbtn on" onclick="if(confirm('보유 장수·전법에 맞춰 티어 순서대로 5부대를 자동 편성합니다. 지금 편성은 덮어씁니다.'))autoCompose()">자동 편성</button></section>
    ${ANS?`<div class="unit ansb"><div class="uh"><b>✍ 의뢰 답변 작성 중</b><span class="m">‘${esc(ANS.title)}’ · 의뢰자 <b>${esc(ANS.by)}</b>의 보유 장수 ${ANS.h.size}명·전법 ${ANS.s.size}개로만 편성할 수 있습니다</span></div></div>`:''}
    <div class="builder-board" role="group" aria-label="편성할 부대">${board}</div>
    <div class="bar builder-tools"><button id="builder-all" type="button" class="sbtn" aria-pressed="${BUILDER_ALL}" onclick="toggleBuilderAll()">전체 보기</button>${ANS?'':`<button type="button" class="sbtn on" onclick="saveDeck()">💾 저장하기</button><button type="button" class="sbtn" onclick="MKT='req';setTab('market')">편성대요청</button>`}<button type="button" class="sbtn" onclick="shareWin()">창모드</button><span class="m">${BUILDER_ALL?'부대 간 이동은 끌어서 놓기 · 모바일은 길게 누르기':'장수·전법은 5부대에서 각각 한 번만 사용'}</span></div>
    ${ANS||!(D.saved||[]).length?'':`<div class="unit"><div class="uh"><b>💾 저장한 편성</b><span class="m">시뮬레이션에서 불러올 수 있어요</span></div><div class="bar">${D.saved.map(x=>`<span class="chip">${esc(x.name)} <a style="cursor:pointer" onclick="delSaved('${esc(x.id)}')" title="삭제">✕</a></span>`).join(' ')}</div></div>`}${units}${ANS?`<div class="unit"><div class="uh"><b>답변 제출</b><span class="m">장수 ${n}명 · 다시 제출하면 내 답변이 교체됩니다</span></div>
    <div class="bar"><input class="sq" style="flex:1;min-width:180px" maxlength="120" placeholder="한 줄 설명 (선택: 이 편성의 포인트)" value="${esc(AN)}" oninput="AN=this.value;saveAnsDraft()"></div>
    <div class="bar"><button class="sbtn on" onclick="submitAns()">✍ 답변 올리기</button><button class="sbtn" onclick="endAns()">취소(내 편성기로 복귀)</button></div></div>`:''}`;
}
async function postMk(){if(!BLD.some(u=>u.h.some(Boolean))){alert('장수를 한 명 이상 넣어 주세요');return}if(!MT.trim()){alert('제목을 입력해 주세요');return}
  if(await mpost({op:'mk_post',title:MT,note:MN,units:BLD.map(ser)})){MT='';MN='';alert('완성 편성 공유에 올렸습니다');setTab('market')}}
async function disMk(id){if(await mpost({op:'mk_dis',id})){const y=scrollY;draw();scrollTo(0,y)}}
async function likeMk(id){if(await mpost({op:'mk_like',id})){const y=scrollY;draw();scrollTo(0,y)}}
async function delMk(id){if(!confirm('이 편성을 삭제할까요? (받은 추천도 사라집니다)'))return;if(await mpost({op:'mk_del',id}))draw()}
function mkStat(p){const oh=ownH(),os=ownS();let a=0,b=0;p.units.forEach(u=>u.h.forEach((h,k)=>{if(h){b++;if(oh.has(h))a++;(u.t[k]||[]).forEach(t=>{b++;if(os.has(t))a++})}}));return[a,b]}
function unitsHtml(units,own){const oh=ownH(),os=ownS();return units.map((u,i)=>{
  const cells=[0,1,2].map(k=>{const h=u.h[k];if(!h)return `<div class="gi r1 c${k}"><div class="bs empty">-</div></div>`;
    const hv=own?true:oh.has(h),a=(u.a||[])[k]||[0,0,0,0],bs=(HM[h]||{}).bs,n=(u.n||[])[k]||0;
    const hero=`<div class="gi r1 c${k}"><div class="bs ro ${hv?'':'no'}">${imj((HM[h]||{}).img,'th')}<b>${esc(h)}</b>${hv?'':'<i class="x1">미보유</i>'}</div></div>`;
    const sum=`<div class="gi r2 c${k}"><div class="sbs ro"><span class="sn">${SL.map((l,q)=>`<span><i>${l[0]}</i>${bs?bs[q]+(a[q]||0):(a[q]||0)}${a[q]&&bs?`<em>+${a[q]}</em>`:''}</span>`).join('')}</span><span class="sm">${stones(n)||'돌 0'}</span></div></div>`;
    const tac=[0,1].map(j=>{const t=((u.t||[])[k]||[])[j];return `<div class="gi r${3+j} c${k}">${t?`<div class="bs t ro ${own||os.has(t)?'':'no'}" data-tip="${esc(tipHtml(t))}">${imj((SM[t]||{}).img,'ts')}<span>${esc(t)}</span>${tgm((((u.tn||[])[k]||[])[j])|0)}${own||os.has(t)?'':'<i class="x1">✗</i>'}</div>`:'<div class="bs empty">-</div>'}</div>`}).join('');
    return hero+sum+tac}).join('');
  return `<div class="unit mkv"><div class="uh"><span class="badge">${i+1}부대</span>${u.f?`<span class="m">진형</span>${fm(u.f)}`:''}</div><div class="hcols">${cells}</div></div>`}).join('')}
function loadFrom(units){if(!confirm('내 편성기에 가져옵니다. 보유하지 않은 장수·전법은 빈 칸이 되며 지금 편성은 덮어씁니다. 계속할까요?'))return;
  const oh=ownH(),os=ownS(),uh=new Set(),us=new Set();BLD=units.map(u=>{const o=T0();o.f=u.f||'';[0,1,2].forEach(k=>{const h=u.h[k];if(h&&oh.has(h)&&!uh.has(h)){o.h[k]=h;o.a[k]=((u.a||[])[k]||Z4()).slice();uh.add(h);(u.t[k]||[]).slice(0,2).forEach((t,j)=>{if(os.has(t)&&!us.has(t)){o.t[k][j]=t;us.add(t)}})}});return o});while(BLD.length<5)BLD.push(T0());BLD.forEach(fixA);saveDraft();setTab('build')}
function loadMk(id){const p=D.mk.posts.find(x=>x.id===id);if(p)loadFrom(p.units)}
function loadAns(rid,aid){const r=D.mk.reqs.find(x=>x.id===rid),a=r&&r.ans.find(x=>x.id===aid);if(a)loadFrom(a.units)}
const sb=p=>p.strat?' <span class="strat">🧠 지략가</span>':'';
function mkTabs(){return `<div class="bar"><button class="sbtn ${MKT==='req'?'on':''}" onclick="MKT='req';draw()">🙋 편성 의뢰 <span class="m">(${D.mk.reqs.filter(r=>r.season===D.season).length})</span></button><button class="sbtn ${MKT==='done'?'on':''}" onclick="MKT='done';draw()">🛒 완성 편성 공유 <span class="m">(${D.mk.posts.filter(p=>p.season===D.season).length})</span></button></div>`}
async function postReq(){if(await mpost({op:'rq_post',title:RT,note:RN})){RT='';RN='';saveRq();alert('의뢰를 올렸습니다. 다른 동맹원들이 내 보유 장수·전법으로 5부대를 짜 줍니다');draw()}}
async function delReq(id){if(!confirm('이 의뢰와 달린 답변을 모두 삭제할까요?'))return;if(await mpost({op:'rq_del',id}))draw()}
async function delAns(id){if(!confirm('내 답변을 삭제할까요?'))return;if(await mpost({op:'ans_del',id}))draw()}
async function adopt(rid,aid){if(await mpost({op:'rq_adopt',rid,aid})){const y=scrollY;draw();scrollTo(0,y)}}
function togReq(id){EXP.has(id)?EXP.delete(id):EXP.add(id);const y=scrollY;draw();scrollTo(0,y)}
function startAns(rid){const r=D.mk.reqs.find(x=>x.id===rid);if(!r)return;MY=BLD;const old=r.ans.find(a=>a.mine);
  ANS={rid,title:r.title,by:r.by,h:new Set(r.own.h),s:new Set(r.own.s),tr:r.own.tr||{},trs:r.own.trs||{}};BLD=(old?old.units:[]).map(mkU);while(BLD.length<5)BLD.push(T0());const dr=lsGet('ans:'+rid);if(dr&&dr.u){BLD=dr.u.map(mkU);while(BLD.length<5)BLD.push(T0());AN=dr.n||''}
  BLD.forEach(fixA);if(!dr)AN=old?old.note:'';PK=null;setTab('build');if(dr)setTimeout(()=>{const e=document.createElement('div');e.textContent='임시저장된 작성 내용을 불러왔습니다';e.style.cssText='position:fixed;left:12px;right:12px;bottom:80px;z-index:99;background:#1b2b1d;color:#fff;padding:10px 14px;border-radius:12px;text-align:center';document.body.appendChild(e);setTimeout(()=>e.remove(),2200)},50)}
function endAns(){if(ANS)lsSet('ans:'+ANS.rid,null);ANS=null;BLD=MY||BLD;MY=null;PK=null;draw()}
async function submitAns(){if(!BLD.some(u=>u.h.some(Boolean))){alert('장수를 한 명 이상 넣어 주세요');return}
  if(await mpost({op:'ans_post',rid:ANS.rid,note:AN,units:BLD.map(ser)})){alert('답변을 올렸습니다. 의뢰자가 추천·채택하면 지략가 점수가 올라갑니다');lsSet('ans:'+ANS.rid,null);AN='';ANS=null;BLD=MY||BLD;MY=null;MKT='req';setTab('market')}}
function reqCard(r){const open=EXP.has(r.id),n=r.ans.length,hs=r.own.h.map(h=>`<span class="hchip" data-tip="${esc(h)}${(r.own.tr||{})[h]?' · 돌 '+r.own.tr[h]:''}">${imj((HM[h]||{}).img,'th')}${(r.own.tr||{})[h]?`<i class="ct">${r.own.tr[h]}</i>`:''}</span>`).join('');
  return `<div class="unit mk ${r.done?'done':''}"><div class="uh"><span class="nm">${r.done?'✅ ':''}${esc(r.title)}</span><span class="m">의뢰 <b>${esc(r.by)}</b>${sb(r)}</span>
    <div class="votes"><span class="m">보유 장수 ${r.own.h.length} · 전법 ${r.own.s.length} · 답변 ${n}</span>${r.mine?`<button class="vb d" onclick="delReq('${r.id}')">삭제</button>`:''}${r.done?'':`<button class="sbtn on" onclick="startAns('${r.id}')">✍ ${r.ans.some(a=>a.mine)?'내 답변 수정':(r.mine?'내가 직접 편성':'편성해주기')}</button>`}<button class="sbtn" onclick="togReq('${r.id}')">${open?'접기 ▴':`답변 보기 ▾`}</button></div></div>
    ${r.note?`<div class="m" style="margin-bottom:6px">${esc(r.note)}</div>`:''}<div class="hchips">${hs}</div>
    ${open?(n?r.ans.map(a=>`<div class="ans ${a.adopted?'ad':''}"><div class="uh"><span class="m">${a.adopted?'<b class="ownt">✅ 채택된 편성</b> · ':''}${a.mine?'<b>내 답변</b>':`편성 <b>${esc(a.by)}</b>`}${sb(a)}${a.note?' · '+esc(a.note):''}</span>
      <div class="votes"><button class="vb u ${a.liked?'on':''}" ${a.mine?'disabled':''} onclick="likeMk('${a.id}')">👍 ${a.likes}</button><button class="vb d ${a.disliked?'on':''}" ${a.mine?'disabled':''} onclick="disMk('${a.id}')">👎 ${a.dis||0}</button>${r.mine?`<button class="sbtn ${a.adopted?'on':''}" onclick="adopt('${r.id}','${a.id}')">${a.adopted?'채택 취소':'✔ 채택'}</button><button class="sbtn" onclick="loadAns('${r.id}','${a.id}')">내 편성기로 가져오기</button>`:''}${a.mine&&!a.adopted?`<button class="vb d" onclick="delAns('${a.id}')">삭제</button>`:''}</div></div>${unitsHtml(a.units,true)}</div>`).join(''):'<div class="m" style="margin-top:8px">아직 답변이 없습니다.</div>'):''}</div>`}
let BT='',BB='',BX=new Set(),BC={},BI='',BCI={};
function shrink(file){return new Promise((ok,no)=>{const r=new FileReader();r.onerror=()=>no();r.onload=()=>{const im=new Image();im.onerror=()=>no();im.onload=()=>{const M=800,k=Math.min(1,M/Math.max(im.width,im.height)),c=document.createElement('canvas');c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,0,0,c.width,c.height);let q=.78,u=c.toDataURL('image/jpeg',q);while(u.length*0.75>110000&&q>.3){q-=.08;u=c.toDataURL('image/jpeg',q)}u.length*0.75>115000?no():ok(u.split(',')[1])};im.src=r.result};r.readAsDataURL(file)})}
async function pickImg(inp,pid){const f=inp.files&&inp.files[0];if(!f)return;try{const b=await shrink(f);if(pid)BCI[pid]=b;else BI=b;const y=scrollY;draw();scrollTo(0,y)}catch(e){alert('이미지를 불러오지 못했거나 너무 큽니다. 다른 이미지를 선택해 주세요.')}}
function noImg(pid){if(pid)delete BCI[pid];else BI='';draw()}
const imgTag=(id,u)=>id?`<a href="/bimg/${id}" target="_blank"><img class="bimg" loading="lazy" src="/bimg/${id}"></a>`:''
const prevTag=(b,pid)=>b?`<div class="bprev"><img class="bimg" src="${IMS(b)}"><button class="sbtn" onclick="noImg(${pid?`'${pid}'`:''})">✕ 이미지 빼기</button></div>`:''
const ago=t=>{const s=Math.max(0,Date.now()/1000-t);return s<60?'방금':s<3600?Math.floor(s/60)+'분 전':s<86400?Math.floor(s/3600)+'시간 전':Math.floor(s/86400)+'일 전'};
async function postBd(){if(await mpost({op:'bd_post',title:BT,body:BB,img:BI})){BT='';BB='';BI='';draw()}}
async function delBd(id){if(!confirm('이 글과 댓글을 삭제할까요?'))return;if(await mpost({op:'bd_del',id}))draw()}
async function comBd(pid){const v=(BC[pid]||'').trim();if(!v&&!BCI[pid])return;if(await mpost({op:'bd_com',pid,body:v,img:BCI[pid]||''})){BC[pid]='';delete BCI[pid];const y=scrollY;draw();scrollTo(0,y)}}
async function delCom(id){if(await mpost({op:'bd_cdel',id})){const y=scrollY;draw();scrollTo(0,y)}}
function togBd(id){BX.has(id)?BX.delete(id):BX.add(id);const y=scrollY;draw();scrollTo(0,y)}
function board(){const l=D.mk.board||[];
  return `<div class="m" style="margin-bottom:8px">자유롭게 이야기하는 게시판입니다. 작성자는 <b>익명</b>(형용사+명사)으로 표시되고, <b>같은 서버 동맹원</b>에게는 <b>[서버명 동맹이름] 닉네임</b>으로 보입니다. 모든 서버가 함께 봅니다.</div>
  <div class="unit"><div class="uh"><b>✏ 글쓰기</b><span class="m">하루 10개 · 댓글 50개</span></div>
  <div class="bar"><input class="sq" style="flex:1;min-width:200px" maxlength="30" placeholder="제목" value="${esc(BT)}" oninput="BT=this.value"></div>
  <textarea class="sq" style="width:100%;min-height:80px;box-sizing:border-box;font:inherit" maxlength="1000" placeholder="내용 (최대 1000자, 욕설·비방·개인정보는 삼가 주세요)" oninput="BB=this.value">${esc(BB)}</textarea>
  ${prevTag(BI,'')}<div class="bar"><label class="sbtn" style="cursor:pointer">🖼 이미지 추가<input type="file" accept="image/*" style="display:none" onchange="pickImg(this,'')"></label><button class="sbtn on" onclick="postBd()">올리기</button><span class="m">이미지는 자동으로 줄여서 올라가며 하루 5장까지</span></div></div>
  ${l.map(p=>{const open=!BX.has(p.id);return `<div class="unit"><div class="uh"><span class="nm">${esc(p.title)}</span><span class="m"><b>${esc(p.by)}</b>${sb(p)} · ${ago(p.ts)}</span>
    <div class="votes"><button class="vb u ${p.liked?'on':''}" ${p.mine?'disabled':''} onclick="likeMk('${p.id}')">👍 ${p.likes}</button><button class="vb d ${p.disliked?'on':''}" ${p.mine?'disabled':''} onclick="disMk('${p.id}')">👎 ${p.dis}</button><button class="sbtn" onclick="togBd('${p.id}')">💬 ${p.com.length} ${open?'▴':'▾'}</button>${p.mine?`<button class="vb d" onclick="delBd('${p.id}')">삭제</button>`:''}</div></div>
    ${p.body?`<div class="bdb">${esc(p.body)}</div>`:''}${imgTag(p.img)}
    ${open?`<div class="bcs">${p.com.map(c=>`<div class="bc"><b>${esc(c.by)}</b> <span class="m">${ago(c.ts)}</span>${c.mine?` <a class="m" style="cursor:pointer" onclick="delCom('${c.id}')">삭제</a>`:''}${c.body?`<div>${esc(c.body)}</div>`:''}${imgTag(c.img)}</div>`).join('')||'<div class="m">첫 댓글을 남겨 보세요.</div>'}
      <div class="bar"><input class="sq" style="flex:1;min-width:160px" maxlength="200" placeholder="댓글" value="${esc(BC[p.id]||'')}" oninput="BC['${p.id}']=this.value" onkeydown="if(event.key==='Enter'&&!event.isComposing){comBd('${p.id}')}"><label class="sbtn" style="cursor:pointer">🖼<input type="file" accept="image/*" style="display:none" onchange="pickImg(this,'${p.id}')"></label><button class="sbtn on" onclick="comBd('${p.id}')">등록</button></div>${prevTag(BCI[p.id],p.id)}</div>`:''}</div>`}).join('')||'<div class="m">아직 글이 없습니다. 첫 글을 남겨 보세요!</div>'}`}
function market(){const body=MKT==='req'?reqView():doneView();return `<div class="m" style="margin-bottom:8px">덱을 짜기 어려우면 <b>내 보유 장수·전법을 올려 의뢰</b>하세요. 다른 동맹원이 그 보유로만 5부대를 짜 주고, 의뢰자가 <b>👍·채택</b>하면 짜 준 사람이 <b>🧠 지략가</b> 점수를 얻습니다(모든 서버 공유).</div>${mkTabs()}${body}`}
function reqView(){const l=D.mk.reqs.filter(r=>r.season===D.season);const mine=l.some(r=>r.mine&&!r.done);
  return `<div class="unit"><div class="uh"><b>🙋 내 보유로 편성 의뢰하기</b><span class="m">내 보유 장수 ${D.own.h.length}명 · 전법 ${D.own.s.length}개(돌 포함)가 자동 첨부됩니다 · ${SNM(D.season)}</span></div>
  <div class="bar"><input class="sq" style="flex:1;min-width:140px" maxlength="24" placeholder="제목 (예: PvP 5부대 짜 주세요)" value="${esc(RT)}" oninput="RT=this.value;saveRq()"><input class="sq" style="flex:2;min-width:180px" maxlength="160" placeholder="요청 사항 (선택: 도트딜 위주, 병기 싫음 등)" value="${esc(RN)}" oninput="RN=this.value;saveRq()"><button class="sbtn on" onclick="postReq()">🙋 의뢰 올리기</button></div>
  <div class="m">보유 목록·돌을 바꾸고 싶으면 <b>장수 도감</b>·<b>전법 도감</b> 탭에서 먼저 수정하세요. 의뢰를 올린 시점의 보유가 첨부됩니다.</div></div>
  ${l.map(reqCard).join('')||'<div class="m">아직 올라온 의뢰가 없습니다.</div>'}`}
function doneView(){let l=D.mk.posts.filter(p=>p.season===D.season);if(MF)l=l.filter(p=>{const[a,b]=mkStat(p);return a===b});l=l.slice().sort((a,b)=>MS==='like'?((b.likes-(b.dis||0))-(a.likes-(a.dis||0))||b.ts-a.ts):(b.ts-a.ts));
  const card=p=>{const[a,b]=mkStat(p);return `<div class="unit mk"><div class="uh"><span class="nm">${esc(p.title)}</span><span class="m">by <b>${esc(p.by)}</b>${sb(p)}</span>
    <div class="votes"><span class="m">내 보유 ${a}/${b}</span><button class="vb u ${p.liked?'on':''}" ${p.mine?'disabled title="내 글"':''} onclick="likeMk('${p.id}')">👍 ${p.likes}</button><button class="vb d ${p.disliked?'on':''}" ${p.mine?'disabled':''} onclick="disMk('${p.id}')">👎 ${p.dis||0}</button><button class="sbtn" onclick="loadMk('${p.id}')">내 편성기로 가져오기</button>${p.mine?`<button class="vb d" onclick="delMk('${p.id}')">삭제</button>`:''}</div></div>
    ${p.note?`<div class="m" style="margin-bottom:6px">${esc(p.note)}</div>`:''}${unitsHtml(p.units,false)}</div>`};
  return `<div class="m" style="margin-bottom:8px">직접 짠 5부대를 공유하는 곳입니다. <b>✓</b>는 내가 보유한 것, <b>✗</b>는 없는 것. 편성기의 <b>완성 편성 공유하기</b>로 올립니다.</div>
  <div class="bar"><button class="sbtn ${MS==='like'?'on':''}" onclick="MS='like';draw()">추천순</button><button class="sbtn ${MS==='new'?'on':''}" onclick="MS='new';draw()">최신순</button><button class="sbtn ${MF?'on':''}" onclick="MF=!MF;draw()">내가 전부 보유한 것만</button><span class="sp"></span><button class="sbtn" onclick="setTab('build')">＋ 내 편성 올리기</button></div>
  ${l.map(card).join('')||'<div class="m">아직 올라온 편성이 없습니다.</div>'}`}
function strat(){const r=D.mk.rank;const md=['🥇','🥈','🥉'];
  return `<div class="m" style="margin-bottom:8px"><b>점수 = 받은 👍 + 채택×${D.mk.adopt_bonus}</b> 순위입니다(의뢰에 짜 준 편성·공유한 편성 모두 포함). <b>TOP3는 🧠 지략가</b>가 되어 마켓에 배지가 붙고, 디스코드 서버에서 <b>지략가 역할</b>을 받습니다(순위가 바뀌면 자동 회수·부여).</div>
  <table><tr><th>#</th><th>유저</th><th>점수</th><th>받은 👍</th><th>채택</th><th>공유 편성</th><th></th></tr>${r.map((x,i)=>`<tr ${x.me?'style="background:var(--card2)"':''}><td>${md[i]||i+1}</td><td><b>${esc(x.by)}</b>${x.me?' <span class="m">(나)</span>':''}</td><td><b>${x.score}</b></td><td>${x.likes}</td><td>${x.adopt}</td><td>${x.posts}</td><td>${x.strat?'<span class="strat">🧠 지략가</span>':''}</td></tr>`).join('')||'<tr><td colspan="7" class="m">아직 순위가 없습니다</td></tr>'}</table>`}
/* ===== 전투 시뮬레이터 (BETA) 엔진 ===== */
const SIM={K:1.0,KB:1.35,KT:1.6,CRIT:1.5,TURNS:8,BASE_CRIT:0.05,NORM:1.0,OUT:0.15,TP:0.48,CHASE:2,A:76,B:0.91,DT:1300,DB:100,DR:200,ROUNDS:3,TM:0,PM:3,CB:0,SGB:0,SGK:800,RR:1,LOSS:0.43};
/* LOSS: 받은 피해 중 '손실'(죽은 병사)이 되는 비율. 나머지는 부상병이라 다음 라운드(다음 전투)에 돌아온다.
   다음 라운드는 각 장수가 (처음 병력 - 지금까지 손실)로 다시 시작(두배님 12-31). 0.43은 전투 결과 화면 2장의 손실/피해 비율(46.9%·39.2%·43.6%) 평균 근사. */
function simParse(name,type,rate,desc){
  const s={name,type,rate:(parseFloat(rate)||100)/100,dmg:[],crit:0,dr:0,drAll:false,heal:0,heal1:false,grow:null,pierce:false,rep:1,guard:null,leech:0,react:null,ketsa:null};
  desc=(desc||'').replace(/\s+/g,' ');
  const re=/([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의?\s*((?:병기|책략)(?:[와과] (?:병기|책략))?)\s*(?:추격 )?피해/g;let m,last=0;
  while((m=re.exec(desc))){
    const pre=desc.slice(Math.max(last,m.index-45),m.index);last=m.index+m[0].length;
    let n=1;const nm=pre.match(/적군\s*(\d)명(?![^]*적군\s*\d명)/);
    if(/적군 전체|전체 적군|적군 전체에게/.test(pre))n=3;else if(nm)n=+nm[1];
    const kinds=/[와과]/.test(m[3])?['병기','책략']:[m[3]];
    const best=/가장 높은/.test(pre),self=/자신에게/.test(pre);
    kinds.forEach(k=>s.dmg.push({k,c:+m[2]/100,n:self?1:n,self,best,pierce:/무시/.test(pre)}));
  }
  const rp=desc.match(/턴마다 최대 (\d)회/);if(rp)s.rep=Math.max(1,Math.round(+rp[1]*0.55));
  const cm=desc.match(/회심 확률이 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(cm)s.crit=+cm[2]/100;
  if(!cm&&(type==='패시브'||type==='지휘')){const c1=desc.match(/^[^.]*?자신의 회심 확률이 ([\d.]+)\s*% 증가/);if(c1&&!/턴 동안/.test(c1[0]))s.crit=+c1[1]/100}   /* 요새 함락 "자신의 회심 확률이 20% 증가"(화살표 없음, 전투기록 12-31: 마초 회심 +20%) */
  if(/회심 피해를 준 후/.test(desc)){const c5=desc.match(/매 턴 (\d+)회/);const b5=desc.match(/디버프 상태를 보유한 경우,?\s*\S+\s*피해가\s*([\d.]+)\s*%/);s.cc={cap:c5?+c5[1]:1,nocr:/회심 발동 불가/.test(desc),bd:b5?+b5[1]/100:/디버프 상태를 보유한 경우/.test(desc)?.2:0}}   /* 기병 돌격(게임 설명 01-01): 회심 1번에 척살 1번, 턴마다 5번, 목표가 디버프면 척살 피해 20% 증가, 척살은 회심 불가 */
  {const l2=desc.match(/(\d)턴 동안 자신의 회유(?:이\(가\)|와\(과\)[^.]*?확률이)\s*(?:[\d.]+\s*%?\s*(?:→|->)\s*)?([\d.]+)\s*% 증가/);if(l2&&type!=='패시브')s.lcSelf={t:+l2[1],v:+l2[2]/100};   /* 찬란한 위명·괴술: 발동 시 N턴 회유 증가(전투기록 12-31: 마초 회유 +30%) */
   const l3=!l2&&desc.match(/^[^.]*?자신의 회유이\(가\)\s*(?:[\d.]+\s*%?\s*(?:→|->)\s*)?([\d.]+)\s*% 증가/);if(l3&&!/턴 동안/.test(l3[0]))s.lcOwn=+l3[1]/100}   /* 용맹한 삼군: 상시 회유 */
  const dm=desc.match(/(전체 아군이?|자신이?) 받는 피해가 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%\s*감소/);if(dm){s.dr=+dm[3]/100;s.drAll=dm[1][0]==='전'}
  const gd=desc.match(/(\d)턴 동안 전체 아군이 피해를 받기 직전 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로.*?방어/);if(gd)s.guard={t:+gd[1],p:+gd[3]/100};
  const lc=desc.match(/([\d.]+)\s*%\s*(?:→|->)\s*([\d.]+)\s*%의 회유/);if(lc)s.leech=+lc[2]/100;
  const rc=desc.match(/피해를 받을 때마다 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로 자신도 병력을 회복한다 \(치유율 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(rc)s.react={p:+rc[2]/100,h:+rc[4]/100};
  const kc=desc.match(/행동 전, 자신의 병력을 회복하며\(치유율 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(kc){s.ketsa={h:+kc[2]/100,jd:/다짐/.test(desc)};const kb=desc.match(/결사:.*?받는 병기 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소/);if(kb)s.ketsa.bd=+kb[1]/100;s.dmg=[]}
  const hm=desc.match(/치유율 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(hm&&type==='액티브'){s.heal=+hm[2]/100;s.heal1=/가장 낮은/.test(desc)}
  const gm=desc.match(/(무력|지력)이 ([\d.]+)\s*(?:→|->)\s*([\d.]+)\s*포인트 증가.*?최\s*대\s*(\d+)회/);if(gm)s.grow={st:gm[1],v:+gm[3],max:+gm[4]};
  /* 턴 시작·종료 시 발동형(광풍의 분노/음과 양), 포석(매의 응시), 준비 후 다회 시전(청천벽력) */
  const ts1=desc.match(/홀수 턴 시작 시, ([\d.]+)\s*% 확률로 (전체 적군|랜덤 적군 단일 목표)에게 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략/),ts2=desc.match(/짝수 턴 시작 시, [\d.]+\s*% 확률로 (전체 적군|랜덤 적군 단일 목표)에게 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략/);
  if(ts1&&ts2){s.ts={p:+ts1[1]/100,odd:{c:+ts1[3]/100,n:ts1[2][0]==='전'?3:1},even:{c:+ts2[2]/100,n:ts2[1][0]==='전'?3:1}};s.dmg=[]}
  const yy=desc.match(/턴 시작 시, ([\d.]+)\s*% 확률로 랜덤 아군 (\d)명의 병력을 회복.*?치유율 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%.*?턴 종료 시, ([\d.]+)\s*% 확률로 랜덤 적군 (\d)명에게 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략/);
  if(yy){s.yy={ph:+yy[1]/100,nh:+yy[2],h:+yy[3]/100,pd:+yy[4]/100,nd:+yy[5],c:+yy[6]/100};s.dmg=[]}
  const po=desc.match(/([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로\(지력의 영향 받음\) 1회 재포석.*?적군 (\d)명에게 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략 피해.*?계수가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가.*?(\d)회까지/);
  if(po){s.pos={re:+po[2]/100,n:+po[3],c:+po[4]/100,inc:+po[5]/100,max:+po[6]};s.dmg=[]}
  const pr=desc.match(/(\d)턴 동안 준비 후.*?총 (\d)회 시전/);if(pr&&s.dmg.length){s.prep=+pr[1];s.rep=+pr[2];const fb=desc.match(/홍수 상태인 목표를 명중할 때마다 해당 피해가 ([\d.]+)\s*% 증가/);if(fb)s.floodB=+fb[1]/100}
  if(/자신을 제외한 전체 적군과 아군에게/.test(desc)&&s.dmg.length)s.ff=true;   /* 재해 이용 등: 자기 편(자신 제외)도 맞는다 */
  if(!s.prep&&s.dmg.length&&/액티브/.test(type||'')){const p1=desc.match(/(\d)턴 동안 준비 후/);if(p1)s.prep=+p1[1]}   /* 준비형 액티브: 발동한 턴에는 준비만 하고 N턴 뒤에 시전(두배님 12-31 결과가 너무 높아 확인: 기문둔갑 등이 바로 터지고 있었음) */
  if(/지속되는 홍수을\(를\) 부여/.test(desc))s.flood=true;
  const dbl=desc.match(/회복 효과가 ([\d.]+)\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로.*?2배/);if(dbl)s.dbl=+dbl[2]/100;
  if(/기지는 턴마다 최대 4회/.test(desc))s.casts=[4,4,1.5,2,.5,1.5,2,1.5];   /* 기지 발동 횟수: 전투기록 관측(턴 1·2에 4회, 이후 1~2회) 근사 */
  const yd=desc.match(/용담 발동: 랜덤 적군 (\d)명에게 즉시 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 병기 피해.*?계수가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소.*?매 턴 (\d)회/);if(yd){s.yd={n:+yd[1],c:+yd[2]/100,dec:+yd[3]/100,max:+yd[4]};   /* 용담 계수는 매번 10%p씩 준다: 90→80→70%(게임 설명·전투기록 01-01) */s.dmg=[];if(cm){s.dodSelf=+cm[2]/100;s.crit=0}}   /* 전투기록: 이 효과의 %는 회심이 아니라 피신 증가로 적용됨 */   /* 피신 성공 후 반격(용담) */
  if(/매 턴 행동 종료 시마다/.test(desc)&&s.dmg.length)s.eoa=true;                                                                  /* 행동 종료 시마다 발동(요새 함락) */
  const fy=desc.match(/이번 턴에 \S+에게 피해를 준 목표에게 통솔을 무시하는 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 병기 피해/);if(fy){s.fy={c:+fy[1]/100};s.dmg=[];const fb=desc.match(/병기 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가/);if(fb)s.fy.b=+fb[1]/100}   /* 폐월 */
  const mw=desc.match(/홀수 턴 시작 시, 전체 아군이 주는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가.*?짝수 턴 시작 시, 전체 아군이 병력을 회복한다\(치유율 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(mw)s.mw={d:+mw[1]/100,h:+mw[2]/100}   /* 목우유마 */
  const hs=desc.match(/매 턴 시작 시, [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로.*?피신율이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가.*?매 턴 종료시, 랜덤 아군 (\d)명의 병력을 회복시킨다\(치유율 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(hs)s.hs={p:+hs[1]/100,d:+hs[2]/100,n:+hs[3],h:+hs[4]/100}   /* 황심의 가호 */
  const ax=desc.match(/매 턴 행동 시, 자신과 랜덤 우군 1명의 병력을 회복한다\(치유율 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(ax)s.ax={h:+ax[1]/100}   /* 일심협력 */
  const rb=desc.match(/화공 상태를 보유한 적군 목표에게.*?연소 상태를 1스택 부여하며, [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략 피해.*?([\d.]+)\s*% 확률로/);if(rb){s.rb={c:+rb[1]/100,p:+rb[2]/100};s.dmg=[]}   /* 화소연영: 화공 보유자에게 연소 스택+책략 */
  if(/전체 적군에게 \d턴 동안 지속되는 화공/.test(desc))s.fireAll=true;
  else if(/지속되는 화공을\(를\) 부여/.test(desc)&&s.dmg.length)s.fire=true;   /* 고육지계 등: 맞은 목표에게 화공(지력 -15, 재해 이용 혼란 조건) */
  const qj=desc.match(/무력\/지력\/선공이 가장 높은 아군 단일 목표가.*?각각 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 병기와 책략/);if(qj){s.qj=+qj[1]/100;s.dmg=[]}   /* 군웅 집결 */
  const ds=desc.match(/매 턴 시작 시, 자신이 주는 책략 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가/);if(ds)s.ds=+ds[1]/100   /* 도광양회 */
  const dsr=desc.match(/고유 액티브 전법 발동률이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가/);if(dsr)s.dsR=+dsr[1]/100
  const stl=desc.match(/지력과 통솔[^을]*을\s*([\d.]+)\s*(?:→|->)\s*([\d.]+)\s*포인트 탈취/);if(stl)s.steal=+stl[2]
  const yt=desc.match(/전투 시작 후 (\d)턴 동안 전체 아군의 연타 확률이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가/);if(yt)s.yt={t:+yt[1],p:+yt[2]/100,dis:/자신이 무장 해제/.test(desc)}   /* 정의의 희생 */
  const ct=desc.match(/(\d)턴 동안 우군 (\d)명의 연타 확률이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(ct){s.ct={t:+ct[1],n:+ct[2],p:+ct[3]/100};const cl2=desc.match(/회유이\(가\) ([\d.]+)\s*% 증가/);if(cl2)s.ct.lc=+cl2[1]/100}   /* 강철의 의지 */
  const sg=desc.match(/일반 공격 후 (\d)턴 동안 자신의 선공이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*포인트 증가.*?선공의 영향/);if(sg)s.sg={t:+sg[1],v:+sg[2]}   /* 신속 전개: 선공 증가 + 선공 비례 피해 */
  const zk=desc.match(/무력이 가장 높은 아군 단일 목표가 1턴 동안 종계를 획득.*?추격 전법 발동 후, 랜덤 적군 단일 목표에게 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 책략/);if(zk){s.zk={c:+zk[1]/100};s.dmg=[]}   /* 지략전: 종계 보유자의 추격 전법 후 책략 피해 */
  const jw=desc.match(/자신이 피해를 받기 직전, ([\d.]+)\s*% 확률로 우군 (\d)명의 병력을 회복시킨다\(치유율 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(jw)s.jw={p:+jw[1]/100,n:+jw[2],h:+jw[3]/100}   /* 전력 지원 */
  const mu=desc.match(/전체 적군과 서로 1회의 일반 공격.*?추가로 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%의 병기 피해/);if(mu){s.mu={c:+mu[1]/100};s.dmg=[]}   /* 무쌍의 용사 */
  if(/(폭풍을\(를\) 부여|폭풍 상태를 부여|요술와\(과\) 폭풍)/.test(desc))s.stm=true;                       /* 폭풍 부여 */
  if(/2번째와 4번째 턴 시작 시, 전체 적군과 아군이 2턴 동안 폭풍/.test(desc))s.stAll=true;
  const cl=desc.match(/목표가 폭풍 상태면 2턴 동안 자신이 주는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%/);if(cl)s.cl={b:+cl[1]/100,d:.10};   /* 구름과 바람 */
  if(/적군 목표가 폭풍 상태면 40% 확률로 1턴 동안 지속되는 침묵/.test(desc))s.jh=true;                          /* 재해 이용 */
  if(/목표가 요술 상태면 이번 피해가 35% 증가/.test(desc))s.yao=.35;
  const gs=desc.match(/턴 시작 시, 전체 아군이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 확률로 1스택의 방어.*?매 턴 확률이 ([\d.]+)\s*% 감소/);if(gs)s.gs={p:+gs[1]/100,dec:+gs[2]/100}   /* 금성의 철벽 */
  const gw=desc.match(/일반 공격 후, 랜덤 아군 (\d)명에게 1스택의 방어.*?받는 피해를 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소/);if(gw)s.gw={n:+gw[1],dr:+gw[2]/100}   /* 경무장 */
  const hj=desc.match(/전투 시작 후 (\d)턴 동안 자신과 랜덤 우군 (?:단일 목표|(\d)명)가? 받는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소/);if(hj)s.hj={t:+hj[1],n:+(hj[2]||1),v:+hj[3]/100}   /* 허점 공략(전투기록 12-30: 노숙·손권 받는 피해 감소) */
  const gh=desc.match(/액티브 전법을 학습할 때마다 전체 아군의 액티브 전법 발동률이 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가하고, 받는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소/);if(gh)s.gh={r:+gh[1]/100,d:+gh[2]/100}   /* 강동호거: 학습한 액티브 전법 1개마다(전투기록 12-30: 받는 '병기' 피해로 적용) */
  const sd=desc.match(/자신과 랜덤 우군 (\d)명[^.]*?선등을 획득.*?선공이 [\d.]+\s*(?:→|->)\s*([\d.]+)\s*포인트 증가.*?주는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가.*?받는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 감소/);if(sd)s.sd={n:+sd[1],v:+sd[2],o:+sd[3]/100,d:+sd[4]/100}   /* 선봉 정신(선등) */
  const sp=desc.match(/자신의 관통이\(가\) [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*%, 주는 피해가 [\d.]+\s*%?\s*(?:→|->)\s*([\d.]+)\s*% 증가/);if(sp)s.sp={pi:+sp[1]/100,out:+sp[2]/100}   /* 예리한 통찰 */
  return s;
}
const SIM_EXH={무쌍:'여포',숙고:'사마의',천기:'제갈량',무성:'관우',인덕:'유비',간계:'가후',간웅:'조조',풍운:'주유',계승:'강유',효희:'손상향',혈투:'하후돈',깃털:'태사자',선술:'좌자',묘책:'위연',설한:'왕이',황천:'장각'};
const SIM_TSUB={장창병:'창병',단창병:'창병',경기병:'기병',중기병:'기병',중방패병:'방패병',검방패병:'방패병',장궁병:'궁병',석궁병:'궁병'};   /* 장궁병·석궁병: 두배님 12-31 게임 화면 */
/* ===== 열전(인연)·금인장 병법 (구글 시트 → sam_game_yeoljeon·sam_game_byeongbeop / game_data) =====
   효과 문장에서 조건 없는 고정 수치(스탯 포인트·%, 받는 피해 감소, 피해 증가, 관통·간파·피신·회심·회유·발동률 등)만 계산에 넣는다.
   턴·확률·발동 후·특정 대상이 붙은 구절은 아래 SIM_COND 규칙으로 전투 중에 계산한다(엔진에 없는 상태는 설명만). */
var GREF=(typeof D!=='undefined'&&D&&D.gref)||{yj:[],gbf:[]};
var SIM_SEASON=(typeof D!=='undefined'&&D&&+D.season)||0;   /* 병종 특화(장창병·경기병 등)는 시즌2에만 있다(두배님 12-31). 0 = 모름(그대로 계산) */
const simNk=s=>String(s||'').replace(/\s+/g,'').replace(/^sp/i,'SP');
const SIM_BF_HC=new Set(['철기령','치국론','대략','도발','상련','신용','한녀전','맹덕신서','논무','역전']);   /* 이미 simFx에 따로 넣어 둔 금인장 병법(기존 값 유지) */
const SIM_REF_COND=/턴|확률로|발동\s*후|발동\s*성공|발동\s*시|시전|매번|때[,\s]|때$|경우|이면|면,|마다|중첩|고유|전열|후열|상태|등극|대신|처음|가장|랜덤|우군|적군|기병|여성|탈취|목표|대상|반격|연타|탈주병|만큼|계수|다음|후[,\s]|후$|시[,\s]|시$|중,/;
const SIM_REF_KEYS=[ /* [공백 뺀 문장에 들어 있는 말, 받는 쪽?, 적용] — 위에서부터 찾고 구체적인 것이 있으면 일반 '피해'는 쓰지 않는다 */
  ['추격전법발동률',0,(e,v)=>e.fx.chaseR+=v],['액티브전법발동률',0,(e,v)=>e.fx.actR+=v],['고유전법발동률',0,(e,v)=>e.fx.rateOwn+=v],
  ['회심확률',0,(e,v)=>e.fx.crit+=v],['회심피해',0,(e,v)=>e.fx.critD+=v],['치유율',0,(e,v)=>e.fx.healOut+=v],['치유효과',1,(e,v)=>e.fx.healIn+=v],
  ['액티브전법피해',1,(e,v)=>e.fx.iact+=v],['추격전법피해',1,(e,v)=>e.fx.ichase+=v],['일반공격피해',1,(e,v)=>e.fx.inorm+=v],['병기피해',1,(e,v)=>e.fx.ik.병기+=v],['책략피해',1,(e,v)=>e.fx.ik.책략+=v],
  ['액티브전법피해',0,(e,v)=>e.fx.act+=v],['추격전법피해',0,(e,v)=>e.fx.chase+=v],['일반공격피해',0,(e,v)=>e.fx.norm+=v],['병기피해',0,(e,v)=>e.fx.k.병기+=v],['책략피해',0,(e,v)=>e.fx.k.책략+=v],
  ['추격전법으로가하는피해',0,(e,v)=>e.fx.chase+=v],['관통',0,(e,v)=>e.fx.pierce+=v],['간파',0,(e,v)=>e.fx.ganpa+=v],['피신',0,(e,v)=>e.fx.dodge+=v],['회유',0,(e,v)=>e.fx.leechK.병기+=v],['심리공격',0,(e,v)=>e.fx.leechK.책략+=v]];
const simRefE=()=>({fx:{k:{병기:0,책략:0},ik:{병기:0,책략:0},leechK:{병기:0,책략:0},norm:0,inorm:0,act:0,chase:0,iact:0,ichase:0,dr:0,crit:0,critD:0,pierce:0,ganpa:0,dodge:0,healIn:0,healOut:0,outS:0,actR:0,chaseR:0,rateOwn:0},st:{무력:0,지력:0,통솔:0,선공:0},pct:{무력:0,지력:0,통솔:0,선공:0},hi:0,team:false,ok:[],no:[]});
function simRefParse(text,cnt){   /* 효과 문장 → 수치. cnt: 인연 무장 수(1명당 효과) */
  const e=simRefE();let verb='';
  const cl=[];String(text||'').replace(/\([^)]*\)/g,'').split(/(?:하며|하고|이며|며)?,\s*|\.\s*/).map(s=>s.trim()).filter(Boolean)
    .forEach(c=>{const p=cl.length?cl[cl.length-1]:null;if(p!==null&&!/\d\s*(%|포인트)/.test(p)&&/(시|후|때|면|경우|중|에|에게|동안)$/.test(p))cl[cl.length-1]=p+', '+c;else cl.push(c)});   /* '…시작 시, …'·'…발동 후, …'처럼 조건이 앞 구절에 있으면 한 구절로 본다 */
  for(let i=cl.length-1;i>=0;i--){const m=cl[i].match(/(증가|감소|획득)/);if(m)verb=m[1];else if(/\d\s*(%|포인트)/.test(cl[i])&&verb)cl[i]+=' '+verb}   /* '회심 확률이 6%, 회심피해가 10% 증가' */
  cl.forEach(c0=>{let c=c0,mul=1;
    if(!/\d\s*(%|포인트)/.test(c))return;
    const per=c.match(/1명\s*(?:당|있을 때마다)\s*/);if(per){mul=cnt||1;c=c.slice(per.index+per[0].length)}
    const z=c.replace(/\s+/g,'');
    if(SIM_REF_COND.test(c)&&!/^고유전법발동률이/.test(z)){e.no.push(c0);return}
    const nm=c.match(/([\d.]+)\s*(%|포인트)/),v=+nm[1]*mul,pt=nm[2]==='포인트',dn=/감소/.test(c)?-1:1,inc=/받는/.test(c);
    const team=/^(전체 아군|아군 전체)/.test(c.replace(/^(부대 내 인연 무장[의이가]?\s*)/,''));let hit=false;
    if(pt){['무력','지력','통솔','선공'].forEach(k=>{if(c.includes(k)){e.st[k]+=v*dn;hit=true}});if(/최고\s*속성/.test(c)){e.hi+=v*dn;hit=true}}
    else if(/(무력|지력|통솔|선공)/.test(c)&&!/피해|확률|발동률/.test(c)){['무력','지력','통솔','선공'].forEach(k=>{if(c.includes(k)){e.pct[k]+=v/100*dn;hit=true}})}
    else{const f=v/100;const sp=SIM_REF_KEYS.filter(([w,r])=>z.includes(w)&&r===(inc?1:0));
      const used=new Set();sp.forEach(([w,r,fn])=>{if(used.has(w)||w==='추격전법피해'&&used.has('추격전법으로가하는피해'))return;used.add(w);fn(e,inc&&w!=='치유효과'?f*-dn:f*dn);hit=true});
      if(!hit&&/받는피해/.test(z)){e.fx.dr+=f*-dn;hit=true}
      else if(!hit&&/주는피해/.test(z)){e.fx.outS+=f*dn;hit=true}}
    if(hit){e.ok.push(c0);if(team)e.team=true}else e.no.push(c0)});
  if(!e.ok.length&&!e.no.length&&text)e.no.push(String(text).trim());   /* 수치 없는 효과(방어 스택·디버프 제거 등) */
  return e}
function simRefFind(b,hero){   /* 선택한 병법 이름 → 시트 항목(같은 장수 우선) */
  const g=GREF.gbf||[],n=simNk(b),h=simNk(hero);
  const ex=g.filter(x=>simNk(x.n)===n),bs=g.filter(x=>simNk(x.b)===n);
  const pick=a=>a.find(x=>simNk(x.h)===h)||a[0];
  return ex.length?pick(ex):bs.length?pick(bs):null}
function simRefAdd(h,e,keepSt){   /* 계산된 수치를 장수에 더한다(최종 스탯을 직접 지정했으면 스탯은 건드리지 않음) */
  const F=h.fx,G=e.fx;['k','ik','leechK'].forEach(k=>{F[k].병기+=G[k].병기;F[k].책략+=G[k].책략});
  ['norm','inorm','act','chase','iact','ichase','crit','critD','pierce','ganpa','dodge','healIn','healOut','outS','actR','chaseR','rateOwn'].forEach(k=>F[k]=(F[k]||0)+G[k]);
  if(G.dr){F.dr+=G.dr;h.dr+=G.dr}
  if(!keepSt){Object.keys(e.st).forEach(k=>h.b[k]+=e.st[k]);Object.keys(e.pct).forEach(k=>h.b[k]*=1+e.pct[k]);
    if(e.hi){const k=['무력','지력','통솔','선공'].sort((x,y)=>h.b[y]-h.b[x])[0];h.b[k]+=e.hi}}}
function simRefApply(hs,side){   /* simBuild 결과에 열전·금인장 병법을 더하고, 무엇을 반영했는지 hs.ref 에 남긴다 */
  const ref=[],nm=hs.map(h=>simNk(h.name)),fixed=i=>!!(((side[i]||{}).x||{}).fs);
  (GREF.yj||[]).forEach(y=>{const w=new Set((y.h||[]).map(simNk)),mem=hs.map((h,i)=>i).filter(i=>w.has(nm[i]));
    if(y.need<2||mem.length<Math.max(2,y.need))return;
    const e=simRefParse(y.e,mem.length);mem.forEach(i=>simRefAdd(hs[i],e,fixed(i)));
    const r=SIM_COND[y.n];if(r&&r.d)mem.forEach(i=>(hs[i].cr=hs[i].cr||[]).push(y.n));
    ref.push({k:'열전',n:y.n,who:mem.map(i=>hs[i].name),e:y.e,ok:e.ok,no:e.no,c:(r&&r.d)||'',x:(r&&r.x)||''})});
  hs.forEach((h,i)=>(h.fx.bf||[]).forEach(b=>{if(SIM_BF_HC.has(b))return;const g=simRefFind(b,h.name);if(!g)return;
    const e=simRefParse(g.e,1);(e.team?hs.map((x,j)=>j):[i]).forEach(j=>simRefAdd(hs[j],e,fixed(j)));
    const ck=simCondKey('병법',g),r=SIM_COND[ck];if(r&&r.d)(h.cr=h.cr||[]).push(ck);
    ref.push({k:'병법',n:b,who:[h.name],e:g.e,ok:e.ok,no:e.no,c:(r&&r.d)||'',x:(r&&r.x)||''})}));
  hs.ref=ref;return hs}
/* 조건부 효과(턴·확률·발동 후 등) — 효과마다 전투 엔진의 해당 시점에 끼워 넣는다.
   키: 열전 이름, 병법은 '장수 병법이름'(시트 그대로). d: 계산하는 내용, x: 엔진에 없는 상태라 계산하지 않는 부분.
   o: 효과를 가진 장수(열전이면 인연 무장 각각). C: 전투 상태(turn, rnd, S, alive, targets, top, buff, hit, clean …).
   훅 — init 라운드 시작 / ts 턴 시작 / te 턴 종료 / oB 주는 피해(+증가) / iB 받는 피해(+감소) / cp 회심·묘책 확률 / act 액티브 발동률 / cha 추격 발동률
        coef 전법 계수(+증가) / prep 준비 단축 확률 / hit 피해 후 / dodge 피신 후 / acted 액티브 발동 후 / chased 추격 발동 후 / miss 추격 실패 후
        heal 회복 후 / st 상태 부여 후 / blk 상태 막기 / nAtk 일반 공격 직전
   버프(C.buff): 장수.cx 에 {f~t턴, k, v}. k: dr(받는 피해 감소) in·in.병기·in.책략·in.액티브(받는 피해, +감소) out·out.병기·out.책략·out.추격(주는 피해) crit actR chaseR yt(연타율) pierce ganpa healOut st.무력 등(스탯 포인트) */
const SIM_COND={
  /* ── 열전 ── */
  '무황과 선후':{d:'1~3턴 받는 책략 피해 15% 감소',init:(o,C)=>C.buff(o,'',1,3,'in.책략',.15)},
  '난세의 미인':{d:'전투 시작 시 방어 2스택',ts:(o,C)=>{if(C.turn===1)o.guard=Math.max(o.guard||0,2)}},
  '도원결의':{d:'3턴 행동 전 자신의 디버프 제거',ts:(o,C)=>{if(C.turn===3)C.clean(o)}},
  '우아한 자태':{d:'피해를 받으면 35% 확률로 공격자의 최고 속성 5 감소',hit:(o,a,d,dm,k,ty,C)=>{if(d===o&&dm>0&&a.team!==o.team&&C.rnd()<.35)C.buff(a,'',C.turn,99,'st.'+C.hi(a),-5)}},
  '훌륭한 모범':{d:'1~3턴 받는 병기 피해 15% 감소',init:(o,C)=>C.buff(o,'',1,3,'in.병기',.15)},
  '괄목상대':{d:'3턴부터 받는 액티브 전법 피해 12% 감소',init:(o,C)=>C.buff(o,'',3,99,'in.액티브',.12)},
  '조정의 기둥':{d:'이상 상태인 목표에게 주는 피해 8% 증가',oB:(o,a,d,k,ty,C)=>a===o&&C.bad(d)?.08:0},
  '천상천하':{d:'1~3턴 받는 피해 12% 감소',init:(o,C)=>C.buff(o,'',1,3,'dr',.12)},
  '황건봉기':{d:'1~2턴 액티브 전법 발동률 8% 증가',init:(o,C)=>C.buff(o,'',1,2,'actR',.08)},
  '자연의 도법':{d:'1~3턴 준비 전법 20% 확률로 준비 1턴 단축',prep:(o,a,s,C)=>a===o&&C.turn<=3?.2:0},
  '위국의 왕':{x:'진영 보너스'},'소열제':{x:'진영 보너스'},'위업 계승':{x:'진영 보너스'},'의기투합':{x:'포진 상태'},'전장의 동지':{x:'위협 상태'},'고육지계':{x:'우군에게 받는 피해'},
  /* ── 금인장 병법 ── */
  '조조 맹덕신서(하권)':{d:'아군 일반 공격 직전마다 최고 속성 8 증가(턴당 3회)',nAtk:(o,a,C)=>{if(a.team!==o.team)return;if(a.cs.mdT!==C.turn){a.cs.mdT=C.turn;a.cs.md=0}if(a.cs.md<3){a.cs.md++;C.buff(a,'',C.turn,C.turn,'st.'+C.hi(a),8)}}},
  '등애 제하론':{d:'매 턴 시작 시 우군 2명 관통·간파 3% 증가(누적)',ts:(o,C)=>C.pick(C.alive(o.team).filter(x=>x!==o),2).forEach(x=>{C.buff(x,'',C.turn,99,'pierce',.03);C.buff(x,'',C.turn,99,'ganpa',.03)})},
  '견희 낙신부(상권)':{d:'회복 효과 10% 증가(낙수의 여신 대신 전체 회복으로 계산)',init:(o,C)=>C.buff(o,'',1,99,'healOut',.10)},
  '견희 낙신부(하권)':{d:'회복 효과 10% 증가(낙수의 여신 대신 전체 회복으로 계산)',init:(o,C)=>C.buff(o,'',1,99,'healOut',.10)},
  '허저 전서':{d:'1~3턴 회심 확률 15% 증가',init:(o,C)=>C.buff(o,'',1,3,'crit',.15)},
  '전위 절무':{x:'반격 피해'},
  '전위 어전':{d:'매 턴 첫 책략 피해를 받은 후 30% 확률로 반격',hit:(o,a,d,dm,k,ty,C)=>{if(d!==o||k!=='책략'||dm<=0||a.team===o.team||o.cs.ejT===C.turn)return;o.cs.ejT=C.turn;if(C.rnd()<.3&&o.hp>0&&a.hp>0)C.hit(o,a,C.NORM,'병기',false,'어전(반격)')}},
  '우금 지군':{d:'무장 해제를 건 목표가 1턴 동안 주는 피해 10% 감소',st:(o,src,d,kind,C)=>{if(src===o&&kind==='dis')C.buff(d,'jg',C.turn,C.turn+1,'out',-.10)}},
  '정욱 지용':{x:'탈주병'},'서황 장구':{x:'고유 전법 침묵 지속'},
  '유비 국지한서':{d:'우군이 이상 상태를 걸 때마다 그 우군이 주는 피해 4% 증가',st:(o,src,d,kind,C)=>{if(src&&src.team===o.team)C.buff(src,'',C.turn,99,'out',.04)}},
  '장비 신정후도명':{d:'고유 전법 발동률 2배, 병기 피해 계수 35% 감소',x:'공포 확률',act:(o,a,s)=>a===o&&s.own?s.rate:0,coef:(o,a,s,k)=>a===o&&s.own&&k==='병기'?-.35:0},
  '장비 충소':{x:'공포 상태'},
  '관우 왕예':{d:'책략 피해를 받은 후 50% 확률로 2턴 동안 액티브 발동률 4% 증가',hit:(o,a,d,dm,k,ty,C)=>{if(d===o&&k==='책략'&&dm>0&&C.rnd()<.5)C.buff(o,'wy',C.turn,C.turn+2,'actR',.04)}},
  '관우 오상':{d:'병력이 자신보다 많은 목표에게 주는 피해 10% 증가',x:'탈주병',oB:(o,a,d)=>a===o&&d.hp>o.hp?.10:0},
  '제갈량 출사표':{d:'홀수 턴 적군 2명 받는 피해 12% 증가, 짝수 턴 아군 2명 받는 피해 12% 감소',ts:(o,C)=>{const odd=C.turn%2===1;C.pick(C.alive(odd?1-o.team:o.team),2).forEach(x=>C.buff(x,'',C.turn,C.turn,'in',odd?-.12:.12))}},
  '제갈량 융중대':{d:'전열이면 받는 피해 12% 감소',init:(o,C)=>{if(o.front)C.buff(o,'',1,99,'dr',.12)}},
  '방통 책략':{x:'전달 효과'},
  '서서 장검행':{d:'무력이 지력의 25%만큼 증가, 책략 피해를 준 뒤 다음 병기 피해 40% 증가',init:(o,C)=>{o.cs.jg=0;C.buff(o,'',1,99,'st.무력',.25*o.b.지력)},
    oB:(o,a,d,k)=>a===o&&k==='병기'&&o.cs.jg?.40:0,hit:(o,a,d,dm,k)=>{if(a!==o)return;if(k==='병기')o.cs.jg=0;else if(k==='책략'&&dm>0)o.cs.jg=1}},
  '서서 문공':{x:'고유 전법 피해 종류 변환'},
  '황충 궁술':{d:'턴에 일반 공격이 2회 미만이면 다음 턴 추격 발동률·피해 25% 증가',te:(o,C)=>{if((o.naT===C.turn?o.naN:0)<2){C.buff(o,'',C.turn+1,C.turn+1,'chaseR',.25);C.buff(o,'',C.turn+1,C.turn+1,'out.추격',.25)}}},
  '황월영 기관술':{d:'매 턴 시작 시 통솔이 가장 높은 우군이 35% 확률로 적군 전체 조롱',ts:(o,C)=>{const t=C.top(o.team,'통솔');if(t&&C.rnd()<.35)C.alive(1-o.team).forEach(x=>{if(x.fx.tr!=='정신')x.taunt={by:t,t:C.turn}})}},
  '황월영 천공비록':{d:'홀수 턴 지력이 가장 높은 우군이 첫 피해를 받은 후 100% 책략 반격',hit:(o,a,d,dm,k,ty,C)=>{if(C.turn%2!==1||dm<=0||d.team!==o.team||a.team===o.team||o.cs.tgT===C.turn||d!==C.top(o.team,'지력'))return;o.cs.tgT=C.turn;if(d.hp>0&&a.hp>0)C.hit(d,a,1.0,'책략',false,'천공비록')}},
  '마초 마술':{x:'척살 피해'},
  '법정 문도':{d:'1~4턴 적군 전체 병기 피해 10% 감소',init:(o,C)=>C.T[1-o.team].forEach(x=>C.buff(x,'',1,4,'out.병기',-.10))},
  '법정 시책':{x:'도사 효과'},'관평 용음':{x:'위협 상태'},'주창 충렬':{x:'고유 전법 상태 확률'},
  '서성 의성':{d:'홍수 상태인 적에게 받는 피해 8% 감소',iB:(o,d,a,k,ty,C)=>d.team===o.team&&a.floodT>=C.turn?.08:0},
  '손책 패왕전':{d:'액티브 발동 후 65% 확률로 자신의 디버프 제거',acted:(o,a,s,C)=>{if(a===o&&C.rnd()<.65)C.clean(o)}},
  '손책 무구':{x:'위협 상태'},
  '손상향 무녀전':{d:'연타율 12% 증가',init:(o,C)=>C.buff(o,'',1,99,'yt',.12)},
  '소교 관문':{x:'여성 무장 구분'},
  '소교 공근신':{d:'고유 전법 발동률 15% 증가, 회복 효과 50% 감소',act:(o,a,s)=>a===o&&s.own?.15:0,init:(o,C)=>C.buff(o,'',1,99,'healOut',-.5)},
  '대교 상사문부':{x:'고유 전법 대상 변경'},
  '노숙 탑상책':{d:'아군이 턴 첫 액티브 발동 후 랜덤 적군 1명이 받는 책략 피해 4% 증가(1턴)',acted:(o,a,s,C)=>{if(a.team!==o.team||a.cs.tsT===C.turn)return;a.cs.tsT=C.turn;C.pick(C.alive(1-o.team),1).forEach(x=>C.buff(x,'',C.turn,C.turn+1,'in.책략',-.04))}},
  '여몽 권학':{d:'3턴 종료 후 지력 30 증가',te:(o,C)=>{if(C.turn===3)C.buff(o,'',4,99,'st.지력',30)}},
  '태사자 축력':{d:'짝수 턴 추격 발동률 15% 증가',cha:(o,a,C)=>a===o&&C.turn%2===0?.15:0},
  '태사자 이현':{d:'추격이 확률로 실패하면 그 턴 추격 발동률·피해 10% 증가(3스택)',miss:(o,a,s,C)=>{if(a!==o)return;if(o.cs.ihT!==C.turn){o.cs.ihT=C.turn;o.cs.ih=0}o.cs.ih=Math.min(3,o.cs.ih+1)},
    cha:(o,a,C)=>a===o&&o.cs.ihT===C.turn?.1*o.cs.ih:0,oB:(o,a,d,k,ty,C)=>a===o&&ty==='추격'&&o.cs.ihT===C.turn?.1*o.cs.ih:0},
  '황개 견결':{x:'우군에게 받는 피해'},
  '주태 불굴':{d:'자신과 랜덤 우군 1명이 받는 병기 피해 6% 감소',init:(o,C)=>[o,...C.pick(C.T[o.team].filter(x=>x!==o),1)].forEach(x=>C.buff(x,'',1,99,'in.병기',.06))},
  '장소 사국':{d:'고유 전법 발동률 10% 증가',act:(o,a,s)=>a===o&&s.own?.10:0},
  '주유 화계':{x:'기지 효과'},
  '채문희 호가십팔박':{d:'고유 전법 발동률 10% 증가, 발동 후 랜덤 적군 2명 지력 30 감소(1턴), 회복 20% 감소',act:(o,a,s)=>a===o&&s.own?.10:0,
    acted:(o,a,s,C)=>{if(a===o&&s.own)C.pick(C.alive(1-o.team),2).forEach(x=>C.buff(x,'',C.turn,C.turn+1,'st.지력',-30))},init:(o,C)=>C.buff(o,'',1,99,'healOut',-.2)},
  '여포 무쌍':{x:'반격률'},'원소 세가':{x:'진영 보너스'},
  '이유 비호':{d:'우군 2명 회유·심리 공격 6% 증가',init:(o,C)=>C.pick(C.T[o.team].filter(x=>x!==o),2).forEach(x=>{x.au.leech.병기+=.06;x.au.leech.책략+=.06})},
  '장각 태평도법':{d:'액티브 발동 후 묘책 확률·책략 피해 4% 증가(6스택)',acted:(o,a,s)=>{if(a===o)o.cs.tp=Math.min(6,(o.cs.tp||0)+1)},
    cp:(o,a,k)=>a===o&&k==='책략'?.04*(o.cs.tp||0):0,oB:(o,a,d,k)=>a===o&&k==='책략'?.04*(o.cs.tp||0):0},
  '장각 대현양사':{d:'요술 상태인 목표에게 피해를 주면 지력 10 탈취(턴·목표당 1회)',hit:(o,a,d,dm,k,ty,C)=>{if(a!==o||dm<=0||!(d.yaoT>=C.turn)||d.cs.dxT===C.turn)return;d.cs.dxT=C.turn;C.buff(d,'',C.turn,99,'st.지력',-10);C.buff(o,'',C.turn,99,'st.지력',10)}},
  '진궁 논무':{x:'(기존 보정값으로 계산)'},'진궁 지지':{x:'고유 전법 대상 변경'},
  '화웅 신무':{d:'추격 발동 후 16% 확률로 2턴 동안 침묵 면역',chased:(o,a,s,C)=>{if(a===o&&C.rnd()<.16)o.cs.smT=C.turn+2},blk:(o,d,kind,C)=>d===o&&kind==='sil'&&o.cs.smT>=C.turn?1:0},
  '안량 무·상':{d:'자신과 무력이 가장 높은 우군의 추격 전법 피해 10% 증가',init:(o,C)=>[...new Set([o,C.top(o.team,'무력')])].forEach(x=>x&&C.buff(x,'',1,99,'out.추격',.10))},
  '문추 무·하':{d:'자신과 무력이 가장 높은 우군이 추격 발동 후 2턴 동안 받는 피해 7% 감소',chased:(o,a,s,C)=>{if(a===o||a===C.top(o.team,'무력'))C.buff(a,'mh',C.turn,C.turn+2,'dr',.07)}},
  '화타 청낭경':{d:'회복을 받은 목표가 2턴 동안 주는 피해 6% 증가(2스택)',heal:(o,src,t,C)=>{if(src!==o)return;t.cs.cqN=t.cs.cqT>=C.turn?Math.min(2,t.cs.cqN+1):1;t.cs.cqT=C.turn+2},
    oB:(o,a,d,k,ty,C)=>a.team===o.team&&a.cs.cqT>=C.turn?.06*a.cs.cqN:0},
  '화타 오금희':{d:'4턴부터 매 턴 시작 시 아군 전체 25% 확률로 방어 1스택',ts:(o,C)=>{if(C.turn>=4)C.alive(o.team).forEach(x=>{if(C.rnd()<.25)x.guard=Math.min(2,(x.guard||0)+1)})}},
  '공손찬 백마의종':{d:'피신할 때마다 무력·지력이 선공의 2%만큼 증가(8회)',dodge:(o,d,a,C)=>{if(d!==o||(o.cs.bm||0)>=8)return;o.cs.bm=(o.cs.bm||0)+1;const v=.02*C.S(o,'선공');C.buff(o,'',C.turn,99,'st.무력',v);C.buff(o,'',C.turn,99,'st.지력',v)}},
  '초선 화수':{d:'매 턴 종료 시 무력이 가장 높은 우군의 연타율 30% 증가(1턴)',te:(o,C)=>{const t=C.top(o.team,'무력');if(t)C.buff(t,'hs',C.turn+1,C.turn+1,'yt',.30)}},
  '방덕 초기':{x:'고유 전법 발동 턴 고정'},
  '방덕 상마':{d:'아군 기병의 무력·선공 20 증가',init:(o,C)=>C.T[o.team].filter(x=>x.fx.tbase==='기병').forEach(x=>{C.buff(x,'',1,99,'st.무력',20);C.buff(x,'',1,99,'st.선공',20)})},
  '추씨 세속':{d:'회복 효과 20% 증가',init:(o,C)=>C.buff(o,'',1,99,'healOut',.20)},
  '장량 태평도법':{x:'고유 전법 확률·침묵'},
  '장보 태평도법':{d:'요술 상태인 적군이 받는 액티브 전법 피해 10% 증가',iB:(o,d,a,k,ty,C)=>d.team!==o.team&&ty==='액티브'&&d.yaoT>=C.turn?-.10:0}};
/* 티어덱에 자주 나오는데 계산에 없던 지휘·패시브 전법(두배님 12-31: 결과 승률이 너무 높음 → 상대 티어덱의 방어·회복 전법이 빠져 있었음).
   키 '전법:이름'(고유 전법도 같은 방식). 지력·통솔 영향은 최대값(→ 뒤 수치)으로 넣는다. */
Object.assign(SIM_COND,{
  '전법:침략방어':{d:'첫 3턴 랜덤 아군 2명 받는 피해 13.3% 감소, 4턴 시작 시 아군 전체 회복(치유율 200%, 지력)',
    init:(o,C)=>C.pick(C.alive(o.team),2).forEach(x=>C.buff(x,'',1,3,'dr',.133)),
    ts:(o,C)=>{if(C.turn===4)C.alive(o.team).forEach(x=>C.heal(o,x,2.0*C.S(o,'지력')*1.07,'침략방어'))}},
  '전법:기선제압':{d:'첫 3턴 무력 최고 적 병기 피해·지력 최고 적 책략 피해 13.8% 감소',
    init:(o,C)=>{const e=1-o.team,a=C.top(e,'무력'),b=C.top(e,'지력');if(a)C.buff(a,'',1,3,'out.병기',-.138);if(b)C.buff(b,'',1,3,'out.책략',-.138)}},
  '전법:보보위영':{d:'매 턴 시작 60%(턴마다 +5.5%)로 자신·랜덤 아군 1명 받는 피해 13.3% 감소, 1턴',
    ts:(o,C)=>{const p=Math.min(1,.6+.055*(C.turn-1)),al=C.alive(o.team).filter(x=>x!==o);[o].concat(C.pick(al,1)).forEach(x=>{if(C.rnd()<p)C.buff(x,'',C.turn,C.turn,'dr',.133)})}},
  '전법:성운 대열':{d:'아군 전체 받는 책략 피해 10% 감소(자신 13%)',x:'진형 보너스 증가·기국 버프',
    init:(o,C)=>C.alive(o.team).forEach(x=>C.buff(x,'sy|'+o.name,1,99,'in.책략',x===o?.13:.10))},
  '전법:백성과의함께':{d:'전투 시작 아군 전체 통솔 +18, 매 턴 끝 아군 전체 회복(치유율 100%, 지력), 병력 가장 낮은 아군 디버프 1개 제거·추가 회복(90%)',
    init:(o,C)=>C.alive(o.team).forEach(x=>C.buff(x,'bs|'+o.name,1,99,'st.통솔',18)),
    te:(o,C)=>{const al=C.alive(o.team);al.forEach(x=>C.heal(o,x,1.0*C.S(o,'지력')*1.07,'백성과의함께'));const lo=al.slice().sort((x,y)=>x.hp/x.mx-y.hp/y.mx)[0];if(lo){C.clean(lo);C.heal(o,lo,.9*C.S(o,'지력')*1.07,'백성과의함께')}}},
  '전법:백전불태':{d:'통솔·지력·무력 최고 아군이 피해를 받으면 60%로 그 능력치 +7(8회)',
    hit:(o,a,d,dm,k,ty,C)=>{if(d.team!==o.team||dm<=0||d.hp<=0)return;['통솔','지력','무력'].forEach(q=>{if(C.top(o.team,q)===d&&(d['bj'+q]||0)<8&&C.rnd()<.6){d['bj'+q]=(d['bj'+q]||0)+1;C.buff(d,'',1,99,'st.'+q,7)}})}},
  '전법:군자의 복수':{d:'첫 3턴 피해를 받으면 60%로 때린 적 무력·지력 −50(3번까지, 그 턴 끝까지)',
    hit:(o,a,d,dm,k,ty,C)=>{if(d!==o||a.team===o.team||C.turn>3||dm<=0)return;const key='gj'+C.turn;if((a[key]||0)<3&&C.rnd()<.6){a[key]=(a[key]||0)+1;C.buff(a,'',C.turn,C.turn,'st.무력',-50);C.buff(a,'',C.turn,C.turn,'st.지력',-50)}}},
  '전법:결사 돌진':{d:'피해를 받으면 55%로 무력 +5(15번), 턴당 4번',x:'위협·받는 피해 증가',
    hit:(o,a,d,dm,k,ty,C)=>{if(d!==o||dm<=0)return;if(o.gsT!==C.turn){o.gsT=C.turn;o.gsN=0}if(o.gsN<4&&(o.gsA||0)<15&&C.rnd()<.55){o.gsN++;o.gsA=(o.gsA||0)+1;C.buff(o,'',1,99,'st.무력',5)}}},
  '전법:난공불락':{d:'자신의 통솔 20% 증가',x:'조롱',init:(o,C)=>C.buff(o,'ng|'+o.name,1,99,'st.통솔',.2*(o.b.통솔||0))},
  '전법:서량 웅거':{d:'첫 3턴 우군 2명 추격 전법 피해 20% 증가',x:'턴 끝 추가 일반 공격',
    init:(o,C)=>C.pick(C.alive(o.team).filter(x=>x!==o),2).forEach(x=>C.buff(x,'',1,3,'out.추격',.20))},
  /* ===== 발동 시점(트리거) 규칙(두배님 01-01) =====
     지휘: 턴 시작(ts)에 실행, '전투 시작 시'는 init. 문장에 '행동 시'가 있으면 그 장수 턴.
     패시브: 장수 턴이 오면 가장 먼저(act0), 그리고 문장의 조건이 맞을 때(hit·nAtk·dodge·te 등).
     액티브: 발동률 판정에 성공해 발동할 때(acted). 아래는 문장 틀로 못 읽던 전법을 트리거로 넣은 것 */
  '전법:신의 가호':{d:'패시브: 액티브 발동률 +8%, 액티브 전법 피해 +15%',init:(o,C)=>{C.buff(o,'',1,99,'actR',.08);C.buff(o,'',1,99,'out.액티브',.15)}},
  '전법:고요한 제압':{d:'패시브(턴 시작): 홀수 턴 자신 일반 공격 불가, 자신·우군 1명 받는 병기·일반·추격 피해 20%↓ / 짝수 턴 액티브 불가, 받는 책략·액티브 피해 20%↓',
    ts:(o,C)=>{const t=C.turn,odd=t%2===1,ws=[o].concat(C.pick(C.alive(o.team).filter(x=>x!==o),1));if(odd)o.noAtkT=t;else o.noActT=t;
      ws.forEach(x=>(odd?['in.병기','in.일반','in.추격']:['in.책략','in.액티브']).forEach(k=>C.buff(x,'',t,t,k,.20)))}},
  '전법:평화의 기운':{d:'패시브(턴 종료): 전열 아군 전체 회복(치유율 90%, 지력)',te:(o,C)=>{C.alive(o.team).filter(x=>x.front).forEach(x=>C.heal(o,x,.9*C.S(o,'지력')*1.07,'평화의 기운'))}},
  '전법:전쟁 종식':{d:'지휘(턴 시작): 1~3턴 전체 아군 65%로 방어 1스택',ts:(o,C)=>{if(C.turn<=3)C.alive(o.team).forEach(x=>{if(C.rnd()<.65)C.guard(x)})}},
  '전법:충신의 기재':{d:'패시브: 묘책 확률 +24%, 책략 피해 후 50%로 2턴 지력 +10(4회)',init:(o,C)=>{C.buff(o,'cjgc',1,99,'crit.책략',.24)},
    hit:(o,a,d,dm,k,ty,C)=>{if(a!==o||k!=='책략'||dm<=0||C.rnd()>=.5)return;o.cs.zq=(o.cs.zq||0)%4+1;C.buff(o,'zq'+o.cs.zq,C.turn,C.turn+1,'st.지력',10)}},
  '전법:적군 굴복':{d:'액티브: 적 2명 무장 해제 1턴, 이미 무장 해제면 2턴 주는 피해 15%↓',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='적군 굴복')return;C.pick(C.alive(1-o.team),2).forEach(x=>{if(x.disT>=C.turn)C.buff(x,'',C.turn,C.turn+1,'out',-.15);C.st(x,'dis')})}},
  '전법:전략 계획':{d:'액티브: 적 2명 2턴 무력·지력·통솔·선공 -25(2회)',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='전략 계획')return;C.pick(C.alive(1-o.team),2).forEach(x=>{x.cs=x.cs||{};const q=(x.cs.jg=(x.cs.jg||0)%2+1);['무력','지력','통솔','선공'].forEach(k=>C.buff(x,'jg'+q+k,C.turn,C.turn+1,'st.'+k,-25))})}},
  '전법:유현정책':{d:'액티브: 아군 2명 2턴 주는 피해 +15%, 통솔 +25',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='유현정책')return;C.pick(C.alive(o.team),2).forEach(x=>{C.buff(x,'',C.turn,C.turn+1,'out',.15);C.buff(x,'',C.turn,C.turn+1,'st.통솔',25)})}},
  '전법:지혜의 바람':{d:'패시브(장수 턴 처음): 자신 회복(치유율 140%, 지력·통솔)',act0:(o,a,C)=>{if(a===o)C.heal(o,o,1.4*(C.S(o,'지력')+C.S(o,'통솔'))/2*1.5,'지혜의 바람')}},
  '전법:적재적소':{d:'액티브: 지력 최고 아군 2턴 받는 피해 25%↓ + 방어 1스택',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='적재적소')return;const t=C.top(o.team,'지력');if(t){C.buff(t,'',C.turn,C.turn+1,'dr',.25);C.guard(t)}}},
  '전법:지략운용':{d:'패시브: 일반 공격 후 책략 피해 +3.8%(5회), 책략 피해 후 27.7%로 랜덤 적 일반 공격(턴 1회)',
    nAtk:(o,a,C)=>{if(a!==o)return;o.cs.jl=Math.min(5,(o.cs.jl||0)+1);C.buff(o,'jl',1,99,'out.책략',.038*o.cs.jl)},
    hit:(o,a,d,dm,k,ty,C)=>{if(a!==o||k!=='책략'||dm<=0||o.cs.jlT===C.turn||C.rnd()>=.277)return;o.cs.jlT=C.turn;const e=C.pick(C.alive(1-o.team),1)[0];if(e)C.natk(o,e)}},
  '전법:공성계':{d:'지휘: 1~3턴 양쪽 전체 액티브 발동률 -7.7%, 4턴 시작 시 지력 최고 아군 책략 피해 +8.8%·지력 최저 아군 받는 책략 피해 8.8%↓',
    init:(o,C)=>{C.alive(0).concat(C.alive(1)).forEach(x=>C.buff(x,'',1,3,'actR',-.077))},
    ts:(o,C)=>{if(C.turn!==4)return;const al=C.alive(o.team).slice().sort((x,y)=>C.S(y,'지력')-C.S(x,'지력'));if(!al.length)return;C.buff(al[0],'',4,99,'out.책략',.088);C.buff(al[al.length-1],'',4,99,'in.책략',.088)}},
  '전법:병력 강화':{d:'패시브: 반격 확률 +50%, 일반 공격 성공 후 2턴 받는 병기 피해 5%↓(6회)',init:(o,C)=>{C.buff(o,'ctr:병력 강화',1,99,'ctr',.5)},
    hit:(o,a,d,dm,k,ty,C)=>{if(a!==o||dm<=0||!/^일반 공격/.test(C.tag||''))return;o.cs.bg=(o.cs.bg||0)%6+1;C.buff(o,'bg'+o.cs.bg,C.turn,C.turn+1,'in.병기',.05)}},
  '전법:위기의 결전':{d:'패시브: 반격 확률 +40%(받는 일반 공격 피해 감소는 문장 틀로 읽음)',init:(o,C)=>{C.buff(o,'ctr:위기의 결전',1,99,'ctr',.4)}},
  '전법:고대의 악래':{d:'패시브: 반격 확률 +60%, 피해를 받은 후 2턴 반격 피해 +20%·통솔 +20(5회)',init:(o,C)=>{C.buff(o,'ctr:고대의 악래',1,99,'ctr',.6)},
    hit:(o,a,d,dm,k,ty,C)=>{if(d!==o||dm<=0||a.team===o.team)return;o.cs.gd=(o.cs.gd||0)%5+1;C.buff(o,'gdc'+o.cs.gd,C.turn,C.turn+1,'ctrD',.2);C.buff(o,'gdt'+o.cs.gd,C.turn,C.turn+1,'st.통솔',20)}},
  '전법:신체개조':{d:'패시브: 턴 시작마다 주는 피해 +5.5%(3회), 장수 턴 처음 55%로 회복(111.1%, 최고 속성)·55%로 1턴 받는 피해 11.1%↓',
    ts:(o,C)=>{o.cs.sc=Math.min(3,(o.cs.sc||0)+1);C.buff(o,'sc',1,99,'out',.055*o.cs.sc)},
    act0:(o,a,C)=>{if(a!==o)return;if(C.rnd()<.55)C.heal(o,o,1.111*C.S(o,C.hi(o))*1.07,'신체개조');if(C.rnd()<.55)C.buff(o,'',C.turn,C.turn,'dr',.111)}},
  '전법:패잔병 척결':{d:'패시브: 책략 피해 후 60%로 랜덤 적 일반 공격(턴 1회)',
    hit:(o,a,d,dm,k,ty,C)=>{if(a!==o||k!=='책략'||dm<=0||o.cs.pjT===C.turn||C.rnd()>=.6)return;o.cs.pjT=C.turn;const e=C.pick(C.alive(1-o.team),1)[0];if(e)C.natk(o,e)}},
  '전법:준비 완료':{d:'지휘(턴 시작): 우군 2명 주는 피해 +7%(전투 끝까지 중첩)',ts:(o,C)=>{C.pick(C.alive(o.team).filter(x=>x!==o),2).forEach(x=>C.buff(x,'',C.turn,99,'out',.07))}},
  '전법:심연의 잠룡':{d:'지휘: 1~3턴 자신 일반 공격 불가, 4·6·8턴 끝 75%로 적 전체 340·380·420%(무력·지력 중 높은 쪽)',
    ts:(o,C)=>{if(C.turn<=3)o.noAtkT=C.turn},
    te:(o,C)=>{const c={4:3.4,6:3.8,8:4.2}[C.turn];if(!c||C.rnd()>=.75)return;const k=C.S(o,'무력')>=C.S(o,'지력')?'병기':'책략';C.alive(1-o.team).forEach(e=>C.hit(o,e,c,k,false,'심연의 잠룡'))}},
  '전법:음양 조화':{d:'지휘: 자신·랜덤 아군 1명이 피해를 받으면 35%로 그 종류 받는 피해 3%↓(2턴, 10회)·회복 25%(지력), 턴 3회',
    init:(o,C)=>{o.cs.yp=C.pick(C.alive(o.team).filter(x=>x!==o),1)[0]||null},
    hit:(o,a,d,dm,k,ty,C)=>{if((d!==o&&d!==o.cs.yp)||dm<=0||a.team===o.team)return;if(o.cs.yT!==C.turn){o.cs.yT=C.turn;o.cs.yN=0}if(o.cs.yN>=3||C.rnd()>=.35)return;o.cs.yN++;
      o.cs.yq=(o.cs.yq||0)%10+1;C.buff(d,'yy'+o.name+o.cs.yq,C.turn,C.turn+1,'in.'+k,.03);C.heal(o,d,.25*C.S(o,'지력')*1.07,'음양 조화')}},
  '전법:천군돌파':{d:'패시브: 관통 +15%, 턴 종료 시 적 전체 50%(무력·지력 중 높은 쪽), 그 턴 피신할 때마다 +10%(최대 +50%)',
    init:(o,C)=>{C.buff(o,'',1,99,'pierce',.15)},
    dodge:(o,d,a,C)=>{if(d!==o)return;if(o.cs.cgT!==C.turn){o.cs.cgT=C.turn;o.cs.cgN=0}o.cs.cgN++},
    te:(o,C)=>{const n=o.cs.cgT===C.turn?o.cs.cgN:0,k=C.S(o,'무력')>=C.S(o,'지력')?'병기':'책략';C.alive(1-o.team).forEach(e=>C.hit(o,e,.5+Math.min(.5,.1*n),k,false,'천군돌파'))}},
  '전법:적시의 행동':{d:'액티브: 자신 2턴 병기 피해 +20% 뒤 랜덤 적 2명 160% 병기, 능력치가 깎인 적이면 계수 +30%',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='적시의 행동')return;C.buff(o,'',C.turn,C.turn+1,'out.병기',.2);C.pick(C.alive(1-o.team),2).forEach(e=>C.hit(o,e,1.6*(C.cut(e)?1.3:1),'병기',false,'적시의 행동'))}},
  '전법:끝없는 대응':{d:'패시브: 고유 전법으로 피해를 주면 60%로 그 턴 책략 피해 +10%(중첩)·랜덤 적 1명 60% 책략, 턴 4회',
    hit:(o,a,d,dm,k,ty,C)=>{const own=o.sk.find(q=>q.own);if(a!==o||dm<=0||!own||C.tag!==own.name)return;if(o.cs.edT!==C.turn){o.cs.edT=C.turn;o.cs.edN=0}if(o.cs.edN>=4||C.rnd()>=.6)return;o.cs.edN++;
      C.buff(o,'',C.turn,C.turn,'out.책략',.1);const e=C.pick(C.alive(1-o.team),1)[0];if(e)C.hit(o,e,.6,'책략',false,'끝없는 대응')}},
  '전법:선봉의 사수':{d:'발동 시 1턴 동안 자신·랜덤 우군 1명 받는 피해 20% 감소, 자신이 전열이면 자기 회복(치유율 120%, 지력·선공)',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='선봉의 사수')return;[o].concat(C.pick(C.alive(o.team).filter(x=>x!==o),1)).forEach(x=>C.buff(x,'',C.turn,C.turn,'dr',.20));
      if(o.front)C.heal(o,o,1.2*(C.S(o,'지력')+C.S(o,'선공'))/2*1.07,'선봉의 사수')}},
  '전법:형주 분할':{d:'발동 시 적·아군 전체 중 랜덤 4명 무장 해제 1턴, 아군은 받는 피해 20% 감소·적군은 20% 증가(1턴)',
    acted:(o,a,s,C)=>{if(a!==o||s.name!=='형주 분할')return;C.pick(C.alive(0).concat(C.alive(1)),4).forEach(x=>{C.st(x,'dis');C.buff(x,'',C.turn,C.turn,x.team===o.team?'dr':'in',x.team===o.team?.20:-.20)})}},
  '전법:우천의 흑운':{d:'자신이 받는 피해 20%→ 운신 스택이 줄며 감소(평균 15%로 계산)',x:'우군 액티브 재판정',
    init:(o,C)=>C.buff(o,'uc|'+o.name,1,99,'in',.15)}
});
const SIM_CHK=['act0','ts','te','init','oB','iB','cp','act','cha','coef','prep','hit','dodge','acted','chased','miss','heal','st','blk','nAtk'];
const simCondKey=(k,g)=>k==='열전'?g.n:simNk(g.h)+' '+simNk(g.n);
var SIM_REFV=simHashRef(JSON.stringify(GREF)+'|cond1');
function simHashRef(s){let h=0;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619)>>>0;return h.toString(36)}
const SIM_BASE=['책정','의지','무외','지혜','선방','패기','신궁','호위','극복','신위','무형','침착','지원','궤술','비공'];
const SIM_EXC=['무쌍','숙고','완벽','천기','반석','무성','인덕','간계','간웅','풍운','계승','효희','혈투','깃털','선술','묘책','설한','황천','근학'];
const SIM_EFF=['연마','영광','결단','궁지','극기','수심','단홍','신봉','유합','견갑','철벽','정숙','진정','불굴','고무','우직','파로'];
const SBF={'기동':'액티브 전법 발동률 3% 증가','귀모':'액티브 전법 피해 8% 증가','여심':'전투 시작 후 3턴 동안 액티브 전법 발동률 5% 증가','임시':'액티브 전법 발동 후, 2턴 동안 자신이 받는 피해 5.5% 감소','피험':'받는 피해 4.5% 감소','병정':'전투 시작 후 4턴 동안 받는 피해 6% 감소','수세':'자신이 후열이면 받는 피해 5% 감소','수토':'자신이 전열이면 받는 피해 5% 감소','기예':'피신 4.5% 증가','금고':'전투 시작 후 4턴 동안 피신 6% 증가','승민':'자신이 전열이면 피신 5% 증가','합전':'받는 병기 피해 5.5% 감소','선전':'전투 시작 후 4턴 동안 받는 병기 피해 9% 감소','모전':'받는 책략 피해 5.5% 감소','연지':'짝수 턴에 받는 책략 피해 9% 감소','근선':'전체 아군이 회복 효과를 받은 후, 1턴 동안 통솔 10 증가','병교':'아군 병종이 전부 다르면 전군이 받는 피해 5% 감소','적용':'전체 아군이 병기 피해를 준 후, 목표가 받는 피해 1% 증가(최대 4회 중첩)','적모':'아군 전체가 책략 피해를 받은 후, 받는 피해 1.2% 감소(최대 4회 중첩)','합모':'지력이 가장 높은 아군 단일 목표가 주는 피해 5% 증가','선용':'무력이 가장 높은 아군 단일 목표가 주는 피해 5% 증가','위수':'통솔이 가장 높은 아군 단일 목표가 받는 피해 4.5% 감소','임봉':'전열 랜덤 아군 단일 목표가 받는 피해 5% 감소','대파':'후열 랜덤 아군 단일 목표가 주는 피해 5.5% 증가','절봉':'전체 아군이 일반 공격을 받은 후, 주는 피해 1% 증가(최대 4회 중첩)','선위':'우군 2명의 회유 3.5% 증가','선지':'우군 2명의 심리 공격 3.5% 증가','비전':'우군 2명의 병기 피해 3.5% 증가','정시':'우군 2명의 책략 피해 3.5% 증가','피용':'우군 2명이 받는 병기 피해 3.5% 감소','겁지':'우군 2명이 받는 책략 피해 3.5% 감소','연사':'통솔 15포인트 증가'};
/* 장비·병법·병종 기본값: 티어덱 칸(병종·병종 특화·장비 특성·장비 특기·병법)에서 뽑고, 장비 칸이 비면 장수 성향+전법 종류로 추천 장비를 쓴다.
   새 추천 화면(reco_gc/eng.js)·예전 추천 페이지의 추천 계산·덱 전수 분석(deck_optimizer_sim.cjs)이 같은 규칙을 쓴다(두배님 12-31: 장비·병법도 넣기). */
const SIM_CBX=['기임','호세','병령','구전','돌투','질전','질투','탈계','승전'];
const SIM_BFHAS=['겁지','구전','근선','금고','기임','논무','돌투','동관한기','병령','병정','비전','선위','선전','선지','승민','역전','연지','임시','적모','적용','절봉','정시','질전','질투','탈계','피용','호세','기동','귀모','여심','피험','수세','수토','기예','합전','모전','연사','철기령','복한','치국론','대략','동등','도발','원도','작전','승전','상련','신용','한녀전','풍속통의','맹덕신서'];   /* 엔진이 계산하는 병법: 티어덱에 적혀 있으면 그 장수 금병법 표에 없어도 넣는다 */
function simBfCommon(){return Object.keys(SBF).concat(SIM_CBX.filter(b=>!SBF[b]))}
function simBfGold(n){return ((GREF&&GREF.gbf)||[]).filter(g=>n&&simNk(g.h)===simNk(n))}
function simBfMatch(t,n){if(!t)return '';const C=simBfCommon();if(C.includes(t)||SIM_BFHAS.includes(t))return t;
  const near=(a,b)=>{if(a.length!==b.length)return false;let d=0;for(let i=0;i<a.length;i++)if(a[i]!==b[i])d++;return d===1};
  const G=simBfGold(n),g=G.find(z=>z.n===t)||G.find(z=>z.b===t&&G.filter(y=>y.b===t).length===1)||G.find(z=>(z.part&&z.part===t)||z.n.includes('('+t+')'))
   ||G.find(z=>t.length>=2&&z.n.indexOf(t)===0)||G.find(z=>t.length>=3&&near(z.n,t));return g?g.n:''}
function simBfFix(n,raw){const cells=Array.isArray(raw)?raw:(raw?[raw]:[]),out=[],drop=[],swap=[];
  cells.forEach(c=>{const toks=String(c||'').split(/[\/,\s]+/).map(t=>t.replace(/^금[·・.]/,'').replace(/\(.*?\)$/,'').trim()).filter(Boolean);let pick='';
    toks.forEach(t=>{const m=simBfMatch(t,n);if(m&&!pick&&!out.includes(m)){pick=m;if(m!==t)swap.push(t+'→'+m)}else if(!m&&t!=='금')drop.push(t)});
    if(pick)out.push(pick)});
  return {bs:out.concat(['','','']).slice(0,3),drop:drop.filter((t,i)=>drop.indexOf(t)===i),swap}}
function simEqRec(n,tacs,HD,SKD){const s=((HD[n]||{}).style)||'',r=s.includes('병기')?'병기딜러':s.includes('책략')?'책략딜러':(s.includes('문무')&&!s.includes('보조'))?'병기딜러':s.includes('방어')?'탱커':'서포터';
  const ty=(tacs||[]).map(t=>((SKD[t]||{}).type)||''),act=ty.some(x=>x.includes('액티브')),pur=ty.some(x=>x.includes('추격'));
  if(r==='병기딜러')return {trait:'무외',effects:['연마',act?'결단':pur?'궁지':'단홍']};if(r==='책략딜러')return {trait:'지혜',effects:['영광',act?'결단':pur?'궁지':'극기']};
  if(r==='탱커')return {trait:'선방',effects:['철벽','진정']};return {trait:'지원',effects:['유합','극기']}}
function simTroopOf(t){t=(Array.isArray(t)?t.join(' '):(t||'')).trim();if(!t)return '';const sub=Object.keys(SIM_TSUB).find(k=>t.includes(k));if(sub)return sub;
  const m=t.match(/(창병|기병|방패병|궁병)\s*(?:으로|로)\s*전환/);if(m)return m[1];return ['창병','기병','방패병','궁병'].find(b=>t.includes(b))||''}
/* ti: 그 장수 칸 {병종, 병종 특화, 장비 특성, 장비 특기, 병법} · eq: 추천 장비 {trait,effects}(없으면 성향으로 만든다) → x에 넣을 {troop,tr,sw,ef,bs,src} */
function simGear(n,ti,tacs,HD,SKD,eq,cur){ti=ti||{};const src={},o={};const cell=v=>(Array.isArray(v)?v.join(' '):(v||'')).trim();
  const t=simTroopOf(ti['병종 특화'])||simTroopOf(ti['병종']),c0=cur||((HD[n]||{}).troop)||'';
  if(t){const base=SIM_TSUB[t]||t;o.troop=SIM_TSUB[t]?t:(SIM_TSUB[c0]===base?c0:base);src.troop='티어덱'}else{o.troop=c0;if(c0)src.troop='장수 기본'}
  if(SIM_SEASON&&SIM_SEASON!==2&&SIM_TSUB[o.troop])o.troop=SIM_TSUB[o.troop];   /* 병종 특화는 시즌2에만 */
  const okTr=tr=>!SIM_EXH[tr]||SIM_EXH[tr]===n;let tr='',ef=[];
  [ti['장비 특성'],ti['장비 특기']].forEach(c=>cell(c).split(/\s+/).map(g=>g.split('/')[0].trim()).filter(Boolean).forEach(w=>{
    if(!tr&&(SIM_BASE.includes(w)||(SIM_EXC.includes(w)&&okTr(w))))tr=w;else if(SIM_EFF.includes(w)&&ef.length<2&&!ef.includes(w))ef.push(w)}));
  let es='티어덱';
  if(!tr&&!ef.length){const q=eq||simEqRec(n,tacs,HD,SKD);tr=q.trait&&okTr(q.trait)?q.trait:'';ef=(q.effects||[]).filter(e=>SIM_EFF.includes(e)).slice(0,2);es='추천 장비'}
  o.tr=tr;o.sw=SIM_EXC.includes(tr);o.ef=ef.length?ef:[''];src.eq=(tr||ef.length)?es:'';
  const f=simBfFix(n,ti['병법']);o.bs=f.bs;src.bfDrop=f.drop;src.bfSwap=f.swap;o.src=src;return o}
function simFx(X,n,slot,troop,front){if(front===undefined)front=slot===0;
  const K2=()=>({병기:0,책략:0});
  const f={k:K2(),ik:K2(),critK:K2(),critDK:K2(),leechK:K2(),vs:{},norm:0,inorm:0,act:0,chase:0,iact:0,ichase:0,dr:0,crit:0,critD:0,stat:0,pierce:0,ganpa:0,dodge:0,healIn:0,healOut:0,outS:0,rateAll:0,rate3:0,rateOwn:0,actR:0,chaseR:0,ownDyn:0,tsub:'',tbase:'',tr:'',bf:(X.bs||[]).filter(Boolean),sunbang:false};
  const tr=X.tr||'';f.tr=(!SIM_EXH[tr]||SIM_EXH[tr]===n)?tr:'';
  (X.ef||[]).forEach(e=>{switch(e){
    case'연마':f.k.병기+=.03;break;case'영광':f.k.책략+=.03;break;case'결단':f.act+=.03;break;case'궁지':f.chase+=.03;break;
    case'극기':f.crit+=.03;break;case'수심':f.critD+=.05;break;case'단홍':f.pierce+=.02;f.ganpa+=.02;break;case'신봉':f.norm+=.05;break;
    case'유합':f.healIn+=.04;break;case'견갑':f.ik.병기+=.03;break;case'철벽':f.dr+=.02;break;case'정숙':f.ichase+=.05;break;
    case'진정':f.iact+=.05;break;case'불굴':f.inorm+=.08;break;case'고무':f.leechK.병기+=.03;f.leechK.책략+=.03;break;case'우직':f.stat+=6;break}});
  if(f.tr==='선방')f.sunbang=true;
  if(f.tr==='무쌍')f.ownDyn=.15;
  if(f.tr==='풍운')f.critK.책략+=.10;
  f.bf.forEach(b=>{switch(b){
    case'기동':f.rateAll+=.03;break;case'귀모':f.act+=.08;break;case'여심':f.rate3+=.05;break;case'피험':f.dr+=.045;break;
    case'수세':if(!front)f.dr+=.05;break;case'수토':if(front)f.dr+=.05;break;case'기예':f.dodge+=.045;break;
    case'승민':if(front)f.dodge+=.05;break;case'합전':f.ik.병기+=.055;break;case'모전':f.ik.책략+=.055;break;case'연사':f.stat+=15;break;
    case'철기령':f.crit+=.06;f.critD+=.10;break;case'복한':f.critK.책략+=.06;f.critDK.책략+=.10;break;
    case'치국론':f.dr+=.045;break;case'대략':f.dr+=.046;break;case'동등':f.ik.책략+=.06;break;case'도발':f.ik.병기+=.07;break;case'원도':f.dr+=.03;break;
    case'작전':f.k.병기+=.065;break;case'승전':f.k.병기+=.05;break;case'상련':f.pierce+=.09;break;
    case'신용':f.dodge+=.032;f.leechK.병기+=.05;f.leechK.책략+=.05;break;case'한녀전':f.dodge+=.14;break;
    case'풍속통의':f.stat+=17;break;case'맹덕신서':f.stat+=12;break}});
  const sub0=Object.keys(SIM_TSUB).find(t=>troop&&troop.includes(t))||'',sub=(SIM_SEASON&&SIM_SEASON!==2)?'':sub0,base=sub0?SIM_TSUB[sub0]:(['창병','기병','방패병','궁병'].find(t=>troop&&troop.includes(t))||'');
  f.tsub=sub;f.tbase=base;const tj=!SIM_SEASON||SIM_SEASON===2;f.tj=tj;   /* 병종 정통·특화는 시즌2에만(두배님 12-31). 병종 상성·같은 병종 보너스는 모든 시즌 */
  if(tj&&base==='창병'){f.ichase+=.08;f.pierce+=.04;f.norm+=.08;f.vs.기병=.08}
  if(tj&&base==='기병'){f.rateOwn+=.05;f.critDK.병기+=.08;f.ik.책략+=.06;f.vs.방패병=.08}
  if(tj&&base==='방패병'){f.ik.병기+=.06;f.healOut+=.10;f.act+=.06;f.vs.궁병=.08}
  if(tj&&base==='궁병'){f.chase3=(f.chase3||0)+.05;f.critDK.책략+=.08;f.vs.창병=.08;f.iact+=.08}   /* 궁병 정통(두배님 12-31): 완벽한 사격·빗발치는 화살·날카로운 화살·공수 겸비. 치밀한 계획은 giveSt */
  if(sub==='단창병'){f.dr+=.06;f.outS+=.03}
  if(sub==='중기병')f.stat+=10;
  return f}
const SIM_TB=t=>t?(['창병','기병','궁병','방패병'].find(x=>t.includes(x))||''):'';
const SIM_WIN={창병:'기병',기병:'방패병',방패병:'궁병',궁병:'창병'};   /* 상성: 앞이 뒤를 이김(창>기>방패>궁>창) */
const SIM_BONUS={창병:{2:{o:.021,d:.014},3:{o:.03,d:.02}},기병:{2:{o:.014,d:.021},3:{o:.02,d:.03}},방패병:{2:{o:0,d:.035},3:{o:0,d:.05}},궁병:{2:{o:.035,d:0},3:{o:.05,d:0}}};   /* 같은 병종 2명·3명(게임 설명 12-31) */   /* 궁병: 전투기록 12-30(궁병 3명) 주는 피해 5%, 받는 피해 변화 없음 */
const simTroopMul=(a,d)=>{const x=SIM_TB(a),y=SIM_TB(d);if(!x||!y||x===y)return 1;return SIM_WIN[x]===y?1+SIM.TM:SIM_WIN[y]===x?1/(1+SIM.TM):1};   /* 병종 상성 배율(로그 승률로 보정) */
/* ===== 스탯 포인트 자동 배분 =====
   레벨 10마다 10포인트(50레벨 50포인트) + 돌 1개당 10포인트 → 장수마다 50+10×돌 포인트를 무력·지력·통솔·선공에 나눈다.
   배분을 넣지 않은 장수(투자 합 0)는 티어덱 '스탯' 칸 글(x.plan)을 따라 자동으로 나눈다.
   예: "선공" → 전부 선공, "무력(선공 225)" → 선공을 225까지 올리고 나머지 무력, "선공 +30 후 지력" → 선공 30·나머지 지력,
   "선공 1위" → 팀에서 선공이 가장 높아지게 주 스탯 포인트를 옮김, "지력을 강유보다 18 높게" → 강유 지력+18까지.
   목표 수치(225 등)는 기본 능력치+투자(진영 % 전) 기준. 글이 없으면 무력·지력·통솔 중 가장 높은 능력치에 전부. */
const SIM_STN=['무력','지력','통솔','선공'];
function simPlanParse(txt){
  let s=' '+String(txt||'').replace(/속도/g,'선공').replace(/스텟/g,'스탯').replace(/\b[Aa]ll\b/g,'전부').replace(/\s+/g,' ')+' ';
  const P={abs:[],inc:[],top:[],gt:[],half:null,main:-1},W='(무력|지력|통솔|선공)',ix=w=>SIM_STN.indexOf(w);
  const cut=(re,f)=>{s=s.replace(re,(...m)=>{f(m);return ' '})};
  const sp=s.split(' / ');if(sp.length===2&&new RegExp('^\\s*'+W+'\\s*$').test(sp[0])){P.main=ix(sp[0].trim());s=' '+sp[1]+' '}   /* 시즌3 표기 "주 스탯 / 순위" */
  {const m=s.match(new RegExp('(?:나머지|남는 스탯은|이후|후|전부|찍고)\\s*'+W));if(P.main<0&&m)P.main=ix(m[1])}
  cut(new RegExp(W+'\\s*[·,\\/]\\s*'+W+'\\s*반반','g'),m=>{P.half=[ix(m[1]),ix(m[2])]});
  cut(new RegExp('(?:'+W+'(?:을|를|은|는)?\\s*)?([가-힣A-Za-z]+?)보다\\s*(?:'+W+'\\s*)?(\\d+)?\\s*(?:이상\\s*)?(높게|낮게)','g'),m=>{const k=ix(m[1]||m[3]);if(k>=0&&m[5]==='높게')P.gt.push({s:k,who:m[2],d:+m[4]||1})});
  cut(new RegExp('혹은\\s*'+W,'g'),()=>{});
  cut(new RegExp('((?:'+W+'\\s*[\\/·]?\\s*)+)\\(?\\s*(?:팀\\s*)?(?:(\\d)\\s*위|(최고)|(최하|최저|꼴찌))','g'),m=>{if(m[3]==='1'||m[4])(m[1].match(new RegExp(W,'g'))||[]).forEach(w=>P.top.push(ix(w)))});
  cut(new RegExp(W+'\\s+([1-3])(?=\\s*[·,()]|\\s*$)','g'),m=>{if(m[2]==='1')P.top.push(ix(m[1]))});   /* "선공 1 · 통솔 1" = 1위 */
  cut(new RegExp(W+'\\s*(?:최소\\s*)?(\\+)?\\s*(\\d+)(?:\\s*~\\s*(\\d+))?(?:\\s*이상)?','g'),m=>{const a=+m[3],b=m[4]?+m[4]:a,v=Math.round((a+b)/2),k=ix(m[1]);if(!m[2]&&v>=100)P.abs.push({s:k,v});else P.inc.push({s:k,v})});
  if(P.main<0){const m=s.match(new RegExp(W));if(m)P.main=ix(m[1])}
  return P}
function simAutoAdd(hs,HD){
  /* hs: [{n, x}] → 장수마다 [무력,지력,통솔,선공] 투자 또는 null(직접 넣은 배분·최종 스탯 지정이 있음) */
  const T=hs.map(x=>{const X=x.x||{},h=HD[x.n]||{},base=(h.st||[]).slice(0,4).map(v=>parseFloat(v)||0);while(base.length<4)base.push(0);
    const own=(X.add||[]).some(v=>+v),pts=50+10*Math.max(0,Math.min(5,+X.stone||0));
    return {n:x.n,base,pts,skip:own||!!X.fs||X.auto===0,P:simPlanParse(X.plan||''),add:[0,0,0,0]}});
  T.forEach(t=>{if(t.skip)return;const P=t.P,a=t.add;let left=t.pts;const give=(k,v)=>{v=Math.max(0,Math.min(left,Math.ceil(v)));a[k]+=v;left-=v};
    if(P.main<0)P.main=[0,1,2].reduce((b,k)=>t.base[k]>t.base[b]?k:b,0);
    if(P.half){give(P.half[0],left/2);give(P.half[1],left);return}
    P.abs.forEach(q=>give(q.s,q.v-t.base[q.s]-a[q.s]));P.inc.forEach(q=>give(q.s,q.v));give(P.main,left)});
  const cur=(t,k)=>t.base[k]+t.add[k],sameN=(a,b)=>a===b||a.replace(/^SP/,'')===b.replace(/^SP/,'');
  const move=(t,k,need)=>{need=Math.ceil(need);const m=t.P.main;if(need<=0||m===k||t.add[m]<need)return;t.add[m]-=need;t.add[k]+=need};
  for(let pass=0;pass<2;pass++)T.forEach(t=>{if(t.skip)return;
    t.P.top.forEach(k=>{const o=T.filter(x=>x!==t);if(o.length)move(t,k,Math.floor(Math.max(...o.map(x=>cur(x,k))))+1-cur(t,k))});
    t.P.gt.forEach(g=>{const o=T.find(x=>x!==t&&sameN(x.n,g.who));if(o)move(t,g.s,cur(o,g.s)+g.d-cur(t,g.s))})});
  return T.map(t=>t.skip?null:t.add)}
/* 진형 칸: 위 줄 전열, 아래 줄 후열. 장수는 왼쪽 칸부터(같은 칸이면 전열 먼저) 순서대로 선다(전투기록 12-30 안형진: 1번 후열·2·3번 전열, 12-31 기형진: 1번 전열·2·3번 후열) */
const SIM_FGRID={일자진:[[1,1,1],[0,0,0]],기형진:[[0,1,0],[0,1,1]],안형진:[[0,1,1],[1,0,0]],방원진:[[1,1,0],[0,0,1]],추형진:[[0,1,0],[1,0,1]],어린진:[[1,0,0],[0,1,1]],구행진:[[0,1,0],[1,0,1]],언월진:[[1,0,1],[0,1,0]]};
function simFront(form){const g=SIM_FGRID[form];if(!g)return[true,false,false];const o=[];for(let c=0;c<3;c++)for(let r=0;r<2;r++)if(g[r][c])o.push(r===0);return o}
function simDef(v,k){return k?Math.max(.2,1-v/k):1}
/* 병기 방어: (1+200/100)/(1+통솔/100). 통솔 200이면 1, 높을수록 크게 준다. '통솔을 무시하는' 피해는 이 값 없이 PM배(전투기록 01-01: 마초 기병 돌격 척살 60%가 일반 공격의 3.4배, 조운 용담이 통솔 479 주태에게 통솔 286 원소의 0.52배) */
function simDefB(v){return SIM.DB?(1+SIM.DR/SIM.DB)/(1+Math.max(0,v)/SIM.DB):1}
const SIM_FORM={일자진:{전:{dr:.08}},기형진:{전:{dr:.06},후:{out:.12}},안형진:{후:{out:.15}},방원진:{전:{dr:.05},후:{yt:.40}},추형진:{전:{out:.16},후:{dr:.05}},어린진:{전:{dod:.12},후:{cr:.08}},구행진:{전:{dr:.08},후:{yt:.25}},언월진:{전:{out:.14},후:{dr:.05}}};
function simBuild(side,HD,SKD,opt,form){
  const hs=side.filter(x=>x&&x.n&&HD[x.n]),AA=simAutoAdd(hs,HD);
  const cnt={};hs.forEach(x=>{const n=HD[x.n].nation;cnt[n]=(cnt[n]||0)+1});
  const mx=Math.max(0,...Object.values(cnt)),kinds=Object.keys(cnt).length;
  const realm=hs.length<3?0:mx===3?0.10:mx===2?0.05:0;   /* 진영 보너스: 같은 진영 2명 5%, 3명 10%(게임 설명 12-31). 위·촉·오 혼성 보너스는 없음 */   /* 진영 강화: 같은 진영 3명·위촉오 3국 혼성 10%, 2명 5%. 군이 섞인 혼성은 없음(전투기록 12-31: 마초·원소·주태 진영 효과 없음) */
  const FR=simFront(form);
  const r=hs.map((x,i)=>{
    const h=HD[x.n],st=(h.st||[]).map(v=>parseFloat(v)||0);while(st.length<4)st.push(0);
    const mul=(1+opt.up/100)*(1+realm);
    const sk=[];if(h.sk){const o=simParse(h.sk,h.sktype,h.rate,h.desc);o.own=true;sk.push(o)}
    (x.sk||[]).forEach(n=>{const d=SKD[n];if(d)sk.push(simParse(n,d.type,d.rate,d.desc))});
    const X=x.x||{},ad=AA[i]||(X.add||[0,0,0,0]).map(v=>+v||0),tro=X.troop||h.troop||'',fx=simFx(X,x.n,i,tro,!!FR[i]);
    const fl=form==='안형진'&&FR[i]?20:0;   /* 안형진 부장 통솔 +20은 진영 % 전에 더한다(전투기록 12-30: 진궁 (245.7+20)×1.05=278.98) */
    const b={무력:(st[0]+ad[0])*mul+20,지력:(st[1]+ad[1])*mul+20,통솔:(st[2]+ad[2]+fl)*mul+20+fx.stat,선공:(st[3]+ad[3])*mul+20};   /* 진영 %는 기본+투자 능력치에 곱하고, 건물 기술 4스탯 +20은 그 뒤에 더한다(전투기록 12-30) */
    if(X.fs){b.무력=+X.fs[0];b.지력=+X.fs[1];b.통솔=+X.fs[2];b.선공=+X.fs[3]}   /* 전투기록 최종 스탯 직접 지정 */
    let out=0.05+0.02,dr=0.05+0.019;   /* 건물 기술 ±5%, 장비·말. 병종 보너스는 initRound에서 팀 병종 기준으로 한 번만 더한다(전투기록 12-30: 병종 보너스는 한 번만 나옴) */
    /* 진형: 전열·후열은 SIM_FGRID 칸 순서로 정한다 */
    const fe=((SIM_FORM[form]||{})[FR[i]?'전':'후'])||{};dr+=fe.dr||0;out+=fe.out||0;
    return{name:x.n,troop:tro,slot:i,front:!!FR[i],b,sk,mx:opt.troops,out,dr:dr+fx.dr,fx,ad,auto:!!AA[i],fyt:fe.yt||0,fdod:fe.dod||0,fcr:fe.cr||0};
  });
  const R2=simRefApply(r,hs);
  R2.forEach(h=>h.sk.forEach(q=>{const k='전법:'+q.name;if(SIM_COND[k]&&!(h.cr||[]).includes(k))(h.cr=h.cr||[]).push(k)}));   /* 전법 조건부 효과 */
  return R2;
}
function simOnce(A,B,opt,logOn){
  const rnd=opt.random||Math.random,L=[];
  const mk=(t,h)=>({...h,dr0:h.dr,out0:h.out,team:t,hp:h.mx,add:{무력:0,지력:0,통솔:0,선공:0},drT:0,stack:{},dealt:0,taken:0,healed:0,
    crit:SIM.BASE_CRIT+h.fx.crit+(h.fcr||0)+h.sk.reduce((a,s)=>a+s.crit,0)});
  const T=[A.map(h=>mk(0,h)),B.map(h=>mk(1,h))];
  let turn=0,end=false,round=0,tmHit=[0,0];
  const all=()=>T[0].concat(T[1]),alive=t=>T[t].filter(h=>h.hp>0);
  /* 조건부 효과(SIM_COND) 연결: CH[훅] = [[가진 장수, 함수]…], cx = 기간이 있는 버프 */
  const CH={};all().forEach(o=>(o.cr||[]).forEach(id=>{const r=SIM_COND[id];if(r)SIM_CHK.forEach(k=>{if(r[k])(CH[k]=CH[k]||[]).push([o,r[k]])})}));
  const hk=(k,...x)=>{const L=CH[k];if(L)for(const[o,f]of L)if(o.hp>0)f(o,...x,C)};
  const hv=(k,...x)=>{const L=CH[k];if(!L)return 0;let v=0;for(const[o,f]of L)if(o.hp>0)v+=f(o,...x,C)||0;return v};
  const cxv=(h,k)=>{const X=h.cx;let v=0;if(X)for(let i=0;i<X.length;i++){const e=X[i];if(e.k===k&&e.f<=turn&&turn<=e.t)v+=e.v}return v};
  const has=(h,b)=>h.fx.bf.includes(b);
  const S=(h,k)=>{let v=h.b[k]+h.add[k]+(h.pb?h.pb[k]:0);if(k==='선공'&&h.sgT>=turn)v+=h.sgV;
    if(k==='무력'){v+=h.shin||0;if(h.fx.tr==='혈투'&&turn>=3)v*=1.14}
    if(k==='통솔'){if(h.fx.tr==='반석'&&turn<=2)v+=35;if(h.leadDebT>=turn)v-=6;if(h.leadBufT>=turn)v+=10}
    if(h.mod&&(k==='지력'||k==='통솔'))h.mod.forEach(m=>{if(m.t>=turn&&m.k===k)v+=m.v});if(h.cx)v+=cxv(h,'st.'+k);v*=h.sm||1;if(h.smT>=turn&&k===h.smK)v*=.92;return v};
  const nSt=h=>(h.disT>=turn?1:0)+(h.silT>=turn?1:0)+(h.taunt&&h.taunt.t>=turn?1:0);
  const C={turn:0,cur:null,rnd,S:(h,k)=>S(h,k),alive,T,NORM:SIM.NORM,
    top:(t,k)=>alive(t).sort((x,y)=>S(y,k)-S(x,k))[0],hi:h=>['무력','지력','통솔','선공'].sort((x,y)=>S(h,y)-S(h,x))[0],
    pick:(a,n)=>{a=a.slice();const r=[];while(r.length<n&&a.length)r.push(a.splice(Math.floor(rnd()*a.length),1)[0]);return r},
    buff:(h,id,f,t,k,v)=>{h.cx=h.cx||[];if(id)h.cx=h.cx.filter(e=>e.id!==id);h.cx.push({id,f,t,k,v})},
    hit:(a,d,c,kind,p,tag)=>hit(a,d,c,kind,p,tag,a),heal:(src,t,v,tag)=>healTo(src,t,v,tag),st:(d,k)=>giveSt(d,k),clean:h=>{h.disT=-1;h.silT=-1;h.taunt=null;h.dbT=-1;h.smT=-1;h.leadDebT=-1},
    natk:(a,d,tg)=>normalAtk(a,d,tg||'일반 공격'),guard:h=>{h.guard=Math.min(2,(h.guard||0)+1)},cut:d=>!!(d.mod&&d.mod.some(m=>m.t>=turn&&m.v<0))||!!(d.cx&&d.cx.some(e=>/^st\./.test(e.k)&&e.v<0&&e.f<=turn&&turn<=e.t))||d.smT>=turn,
    bad:d=>nSt(d)>0||d.fireT>=turn||d.floodT>=turn||d.stormT>=turn||d.yaoT>=turn||(d.bnT>=turn&&d.bn>0)};
  const tyOf=(a,tag)=>{if(tag==='일반 공격')return'일반';if(/\(추격\)$/.test(tag))return'추격';const s=a.sk.find(x=>x.name===tag);return s?s.type:''};
  const oB=(a,d,kind,ty)=>{const f=a.fx;let v=(f.k[kind]||0)+f.outS+(a.au.outAll||0)+(a.au.out[kind]||0)+.01*(T[a.team].jb||0)+(f.vs[d.fx.tbase]||0);
    if(ty==='일반')v+=f.norm;if(ty==='액티브')v+=f.act;if(ty==='추격')v+=f.chase+.04*(a.feather||0);
    const ts=f.tsub;
    if(ts==='단창병'&&turn>=4)v+=.08;
    if(ts==='경기병'){if(turn<=3)v+=.05;if(d.hp/d.mx<.5)v+=.06}
    if(ts==='검방패병'&&a.bloodT>=turn)v+=.04*a.blood;
    if(ts==='석궁병'){v+=.05+.01*Math.min(3,nSt(d));if(!d.front)v+=.05}   /* 후방 와해: 후열 적군에게 주는 피해 5% */   /* 강노: 주는 피해 5%, 목표의 이상 상태 1개당 1% 더(3회까지) */
    if(f.tr==='혈투'&&turn>=3)v+=.14;if(f.tr==='효희'&&turn<=3&&!d.front)v+=.05;
    if(a.dbT>=turn)v-=.06;v+=cxv(a,'out')+cxv(a,'out.'+kind)+cxv(a,'out.'+ty)+hv('oB',a,d,kind,ty);return v};
  const iB=(d,a,kind,ty)=>{const f=d.fx;let v=(f.ik[kind]||0)+(d.au.inAll||0)+(d.au.in[kind]||0);
    if(ty==='일반')v+=f.inorm;if(ty==='추격')v+=f.ichase;if(ty==='액티브')v+=f.iact;
    if(has(d,'병정')&&turn<=4)v+=.06;if(has(d,'선전')&&kind==='병기'&&turn<=4)v+=.09;if(has(d,'연지')&&kind==='책략'&&turn%2===0)v+=.09;
    if(d.imsiT>=turn)v+=.055;
    if(T[d.team].some(x=>has(x,'적모')))v+=.012*(T[d.team].jm||0);
    if(f.tsub==='중방패병')v+=d.fk||0;
    if(f.tsub==='장창병'&&d.taoT>=turn)v+=.04*d.tao;
    if(f.tsub==='중기병'){if(nSt(d)>0)v+=.05;if(d.front&&!a.front)v+=.06}
    if(f.tj&&f.tbase==='방패병'&&S(a,'통솔')<S(d,'통솔'))v+=.04;
    v-=.01*(d.jy||0);
    if(d.pohuiT>=turn)v-=.035*d.pohui;
    if(d.gvT>=turn)v-=.05;   /* 장궁병 통찰: 1턴 동안 받는 피해 5% 증가 */
    if(d.insT===turn)v-=.05;
    if(kind==='책략'){if(d.tianqi)v-=.12;if(d.hwT>=turn)v-=.08*d.hw}
    v+=cxv(d,'in')+cxv(d,'in.'+kind)+cxv(d,'in.'+ty)+hv('iB',d,a,kind,ty);
    return Math.max(-1,Math.min(.85,v))};
  const healTo=(src,t,v,tag)=>{if(src.sk.some(q=>q.dbl&&rnd()<q.dbl+(src.pcr||0)*0))v*=2;v=Math.min((t.cap||t.mx)-t.hp,Math.round(v*(1+(src.fx.healOut||0)+cxv(src,'healOut'))*(1+(t.fx.healIn||0))));if(v>0){t.hp+=v;src.healed+=v;hk('heal',src,t);if(logOn)L.push({k:'heal',r:round,t:turn,a:src.name,at:src.team,d:t.name,tag,v,hp:t.hp,mx:t.mx})}
    if(v>0&&src.fx&&src.fx.tsub==='장궁병'&&t.team===src.team&&tag!=='전우 동심'&&t.hp>0){if(src.wdT!==turn){src.wdT=turn;src.wdN=0}if(src.wdN<2&&rnd()<.6){src.wdN++;healTo(src,t,.5*S(src,'지력')*1.5,'전우 동심')}}};   /* 전우 동심 */
  const giveSt=(d,kind)=>{
    if(CH.blk&&hv('blk',d,kind)>0)return;
    if(kind==='dis'&&((d.fx.tr==='무외'&&turn===1)))return;
    if(kind==='sil'&&((d.fx.tr==='지혜'&&turn===3)||d.fx.tr==='무성'))return;
    if(d.jzT>=turn)return;   /* 검방패병 정신 집중으로 얻은 정신 회복 */
    if(kind==='dis')d.disT=turn;else if(kind==='sil'){d.silT=turn;d.prepT={}}
    if(d.fx.tsub==='검방패병'&&!d.jzU){d.jzU=1;if(rnd()<.55){d.jzT=turn;d.disT=-1;d.silT=-1}}   /* 정신 집중: 처음 제어 상태를 받으면 55%로 1턴 정신 회복(제어 풀림) */
    if(logOn)L.push({k:'st',r:round,t:turn,d:d.name,dt:d.team,tag:kind==='dis'?'무장 해제':'침묵'});hk('st',C.cur,d,kind);
    if(C.cur&&C.cur.team!==d.team&&C.cur.fx.tj&&C.cur.fx.tbase==='궁병'&&rnd()<.65){d.mod=d.mod||[];d.mod.push({k:'지력',v:-10,t:turn},{k:'통솔',v:-10,t:turn})}   /* 치밀한 계획 */
    if(d.fx.tsub==='검방패병'&&rnd()<.65){d.blood=Math.min(2,(d.bloodT>=turn?d.blood:0)+1);d.bloodT=turn+1}};
  const hit=(a,d,coef,kind,pierce,tag,cr0,nocr)=>{
    if(d.hp<=0)return 0;const own=cr0||a,ty=tyOf(own,tag);
    const atk=(SIM.A+SIM.B*S(a,kind==='병기'?'무력':'지력'))*(pierce&&tag!=='연소'?1:kind==='병기'?simDefB(S(d,'통솔')):simDef(S(d,'지력'),SIM.DT));   /* 방어: 책략은 1-목표 지력/1300(전투기록 맹렬한 화염·예측의 신), 병기는 simDefB(목표 통솔). 무시하는 피해는 방어 없음 */
    const dp=d.fx.dodge+(d.fdod||0)+(d.stormT>=turn&&d.sk.some(q=>q.cl)?.10:0)+d.sk.reduce((t,q)=>t+(q.dodSelf||0),0)+(d.dodT>=turn?d.dodX:0)+(has(d,'금고')&&turn<=4?.06:0)+(has(d,'승민')?0:0)+(d.fx.tsub==='경기병'&&turn<=3?.03:0)-(a.fx.ganpa+(a.pgan||0))-cxv(a,'ganpa');
    if(dp>0&&rnd()<dp){if(d.fx.tj&&d.fx.tbase==='기병'&&(d.yc||0)<2&&d.hp>0){d.yc=(d.yc||0)+1;healTo(d,d,.55*S(d,'통솔')*1.5,'여유만만')}
      if(logOn)L.push({k:'dodge',r:round,t:turn,a:a.name,at:a.team,d:d.name,tag});hk('dodge',d,a);if(d.hp>0)d.sk.forEach(q=>{if(q.yd)yong(d,q)});return 0}
    const drE=Math.max(0,Math.min(.9,d.dr+(d.drT>0?d.drX:0)+(d.gwT>=turn?d.gwX:0)+cxv(d,'dr')-a.fx.pierce-cxv(a,'pierce')-a.sk.reduce((t,q)=>t+(q.sp?q.sp.pi:0),0)+(kind==='책략'&&d.zkT===turn?d.zkR||0:0))),tq=d.tianqi;
    let dm=coef*atk*(kind==='병기'?SIM.KB:SIM.KT)*(1+a.out+a.sk.reduce((t,q)=>t+(q.sp?q.sp.out:0),0)+(a.mwT===turn?a.mwV:0)+(kind==='책략'?a.sk.reduce((t,q)=>t+(q.ds?q.ds*turn:0),0)+a.tg:a.gj)+(a.yjT===turn?.2:0)+(a.sbT>=turn?.15*a.sbN:0))*Math.pow(Math.max(0.005,a.hp/a.mx),SIM.TP)*(1-drE)*(pierce&&tag!=='연소'?SIM.PM:1)*(1+oB(a,d,kind,ty))*(1-iB(d,a,kind,ty))*simTroopMul(a.troop,d.troop);
    const cp=a.crit+(a.pcr||0)+(a.fx.critK[kind]||0)+cxv(a,'crit')+cxv(a,'crit.'+kind)+hv('cp',a,kind)+(a.fx.tr==='책정'&&turn>=7?.12:0)+(a.fx.tr==='숙고'&&turn>=4&&kind==='책략'?.15:0)+(a.fx.tr==='효희'&&turn<=3&&kind==='병기'?.15:0);
    const cr=!nocr&&cp>rnd();if(cr)dm*=SIM.CRIT*(1+a.fx.critD+(a.fx.critDK[kind]||0)+(a.fx.tr==='숙고'&&turn>=4&&kind==='책략'?.15:0));
    T[d.team].forEach(g=>{if(g.hp>0)g.sk.forEach(s=>{if(s.guard&&turn<=s.guard.t&&rnd()<s.guard.p)d.guard=Math.min(2,(d.guard||0)+1)})});
    if(d.guard>0){d.guard--;dm*=1-(0.7+rnd()*0.2)}
    dm=Math.max(1,Math.round(dm*(0.9+rnd()*0.2)));dm=Math.min(dm,d.hp);
    if(d.fx.tr==='완벽'&&dm>d.hp*.05&&(d.wcnt||0)<2&&rnd()<.55){d.wcnt=(d.wcnt||0)+1;dm=0}
    d.sk.forEach(q=>{if(q.jw&&d.hp>0&&rnd()<q.jw.p){const o=alive(d.team).filter(x=>x!==d).slice();for(let z=0;z<q.jw.n&&o.length;z++){const t=o.splice(Math.floor(rnd()*o.length),1)[0];healTo(d,t,q.jw.h*(S(d,'지력')+S(d,'통솔'))/2*1.5,q.name)}}});
    if(has(d,'동관한기')&&turn<=2)dm*=1-.034;
    if(dm>0){if(kind==='병기'&&has(a,'구전'))a.gj=Math.min(.25,a.gj+.018);if(kind==='책략'&&has(a,'탈계'))a.tg=Math.min(.2,a.tg+.01)}
    d.hp-=dm;d.taken+=dm;own.dealt+=dm;(own.tags=own.tags||{})[tag]=((own.tags||{})[tag]||0)+dm;if(dm>0)tmHit[a.team]++;C.tag=tag;hk('hit',a,d,dm,kind,ty);
    /* 반격: 일반 공격을 받은 뒤 반격 확률(병력 강화·위기의 결전·고대의 악래)만큼 공격자에게 일반 공격 1회. 무장 해제·일반 공격 불가면 못 함(전투기록 01-01) */
    const ctr=cxv(d,'ctr');if(ctr>0&&/^일반 공격/.test(tag)&&tag!=='일반 공격(반격)'&&d.hp>0&&a.hp>0&&a.team!==d.team&&!(d.disT>=turn)&&d.noAtkT!==turn&&rnd()<ctr)hit(d,a,SIM.NORM*(1+cxv(d,'ctrD')),'병기',false,'일반 공격(반격)');
    const lv=cxv(a,'leech.'+kind)+(a.leech||0)+(kind==='책략'?(a.pleech||0):0)+(a.fx.leechK[kind]||0)+(a.au.leech[kind]||0)+(a.fx.tr==='극복'&&turn>=4&&turn<=5?.09:0);
    if(lv>0&&a.hp>0)healTo(a,a,dm*lv,kind==='병기'?'회유':'심리 공격');
    /* 피해 후 효과 */
    if(tq&&kind==='책략')d.tianqi=false;
    if(a.fx.tr==='패기'&&kind==='책략'&&rnd()<.3)d.leadDebT=turn;
    if(a.fx.tr==='신위'&&kind==='병기')a.shin=Math.min(10,(a.shin||0)+1);
    if(a.fx.tr==='천기'&&own.sk[0]&&own.sk[0].own&&tag===own.sk[0].name)d.tianqi=true;
    if(dm>0&&a.fx.tsub==='장궁병'&&a.gtT!==turn){a.gtT=turn;d.gvT=turn}   /* 통찰: 매 턴 처음 피해를 준 목표 */
    if(ty==='일반'&&a.fx.tsub==='장창병'&&rnd()<.65){d.pohui=d.pohuiT>=turn?Math.min(2,d.pohui+1):1;d.pohuiT=turn+1}
    if(dm>0&&d.fx.tsub==='장창병'&&rnd()<.5){d.tao=d.taoT>=turn?Math.min(2,d.tao+1):1;d.taoT=turn+1}
    if(kind==='병기'&&T[a.team].some(x=>has(x,'적용')))d.jy=Math.min(4,(d.jy||0)+1);
    if(kind==='책략'&&T[d.team].some(x=>has(x,'적모')))T[d.team].jm=Math.min(4,(T[d.team].jm||0)+1);
    if(ty==='일반'&&T[d.team].some(x=>has(x,'절봉')))T[d.team].jb=Math.min(4,(T[d.team].jb||0)+1);
    if(dm>0&&d.hp>0&&d.fx.tsub==='중방패병'&&(d.gc||0)<2&&rnd()<.5){d.gc=(d.gc||0)+1;healTo(d,d,.4*S(d,'통솔')*1.5,'굳건한 태세')}
    if(d.hp>0){const al=T[d.team].filter(x=>x.hp>0),top=al.slice().sort((x,y)=>S(y,'통솔')-S(x,'통솔'))[0];
      al.forEach(c=>c.sk.forEach(q=>{if(q.react&&(top===d||c===d)&&rnd()<q.react.p)healTo(c,c,q.react.h*S(c,'지력')*1.5,q.name)}))}
    if(dm>0&&d.hp>0&&d.sk.some(q=>q.fy)){if(d.fyT!==turn){d.fyT=turn;d.fyL=[]}if(!d.fyL.includes(a))d.fyL.push(a)}
    if(logOn)L.push({k:'hit',r:round,t:turn,a:a.name,at:a.team,d:d.name,tag,dm,cr:cr?(kind==='병기'?'회심':'묘책'):'',kind,hp:d.hp,mx:d.mx,gd:d.guard>=0&&dm===0?1:0});
    return cr?2:1;
  };
  const yong=(d,q)=>{if(d.ydT!==turn){d.ydT=turn;d.ydN=0}if(d.ydN>=q.yd.max)return;d.ydN++;targets(d,q.yd.n).forEach(t=>hit(d,t,Math.max(0,q.yd.c-q.yd.dec*(d.ydN-1)),'병기',false,'용담',d))};
  const targets=(a,n)=>{const e=alive(1-a.team).slice();const r=[];while(r.length<n&&e.length)r.push(e.splice(Math.floor(rnd()*e.length),1)[0]);return r};
  const grow=(a,kind)=>a.sk.forEach(s=>{if(s.grow&&((s.grow.st==='무력')===(kind==='병기'))){a.stack[s.name]=Math.min(s.grow.max,(a.stack[s.name]||0)+1);}
    a.add.무력=a.sk.reduce((t,x)=>t+(x.grow&&x.grow.st==='무력'?(a.stack[x.name]||0)*x.grow.v:0),0);a.add.지력=a.sk.reduce((t,x)=>t+(x.grow&&x.grow.st==='지력'?(a.stack[x.name]||0)*x.grow.v:0),0)});
  const critChase=(src,d)=>src.sk.forEach(c=>{if(c.type!=='패시브'||!c.dmg.length||!c.crit||c.eoa||d.hp<=0)return;
    if(c.cc){const k=round*100+turn;if(src.ccK!==k){src.ccK=k;src.ccN=0}if(src.ccN>=c.cc.cap)return;src.ccN++;const bm=C.bad(d)?1+(c.cc.bd||0):1;c.dmg.forEach(q=>hit(src,d,q.c*bm,q.k,q.pierce,c.name+'(추격)',null,c.cc.nocr));return}   /* 기병 돌격: 회심 1번에 1번, 턴마다 cap번, 디버프 목표면 피해 +bd */
    for(let z=0;z<SIM.CHASE;z++)c.dmg.forEach(q=>hit(src,d,q.c,q.k,q.pierce,c.name+'(추격)'))});
  const dealSkill=(a,s,tag)=>{if(s.lcSelf)C.buff(a,'lc|'+s.name,turn,turn+s.lcSelf.t-1,'leech.병기',s.lcSelf.v);if(s.sg){a.sgT=turn+s.sg.t-1;a.sgV=s.sg.v}if(s.type==='추격'&&a.zkT===turn&&a.zkS&&a.zkS.hp>0){const z=a.zkS.sk.find(q=>q.zk),en=alive(1-a.team);if(z&&en.length)hit(a.zkS,en[Math.floor(rnd()*en.length)],z.zk.c,'책략',false,'지략전',a.zkS)}const bmu=s.type==='추격'?1+.02*a.nm+(has(a,'질전')&&turn<=4?.09:0):1;if(s.type==='추격'){const nh=alive(a.team).find(x=>has(x,'논무'));if(nh&&alive(a.team).filter(x=>x!==nh).sort((x,y)=>S(y,'무력')-S(x,'무력'))[0]===a)a.nm=Math.min(10,a.nm+1)}   /* 논무: 가진 장수가 아니라 무력 최고 우군이 쌓는다, 최대 10회(전투기록 12-30: 진궁의 논무가 여포에게 쌓임) */const sgm=s.sg?1+Math.max(0,S(a,'선공')-SIM.SGB)/SIM.SGK:1;if(s.fireAll)alive(1-a.team).forEach(d=>{d.fireT=turn+1});const reps=s.casts?Math.floor(s.casts[Math.min(turn,8)-1]+rnd()):s.rep;for(let q=0;q<reps;q++)s.dmg.forEach(g=>{let src=a;if(g.best){const al=alive(a.team);const key=g.k==='병기'?'무력':'지력';src=al.slice().sort((x,y)=>S(y,key)-S(x,key))[0]||a}
    (g.self?[a]:targets(a,g.n).concat(s.ff?alive(a.team).filter(x=>x!==a):[])).forEach(d=>{if(s.steal&&!g.self){const am=s.steal+.032*S(a,'지력');a.mod=a.mod||[];d.mod=d.mod||[];['지력','통솔'].forEach(k=>{d.mod.push({k,t:turn+1,v:-am});a.mod.push({k,t:turn+1,v:am})})}
    const r=hit(src,d,g.c*(CH.coef?1+hv('coef',a,s,g.k):1)*sgm*bmu*(s.yao&&d.yaoT>=turn?1+s.yao:1)*(s.floodB&&d.floodT>=turn?1+s.floodB:1),g.k,g.pierce,tag,a);if(s.flood)d.floodT=turn+1;if(s.fire&&r&&d.team!==a.team){if(d.fireT<turn){d.mod=d.mod||[];d.mod.push({k:'지력',v:-15,t:turn+1})}d.fireT=turn+1}if(s.stm){d.stormT=turn+1;d.yaoT=turn+1}if(s.cl&&d.stormT>=turn){a.sbT=turn+1;a.sbN=Math.min(2,(a.sbT-1===turn&&a.sbN?a.sbN:0)+1)}if(s.jh&&r&&d.team!==a.team&&d.hp>0){if(d.fireT>=turn&&rnd()<.4&&d.jzT<turn){d.confT=turn;if(logOn)L.push({k:'st',r:round,t:turn,d:d.name,dt:d.team,tag:'혼란'})}if(d.floodT>=turn&&rnd()<.4)giveSt(d,'dis');if(d.stormT>=turn&&rnd()<.4)giveSt(d,'sil')}   /* 재해 이용: 적군 목표만(전투기록 01-02: 폭풍인 아군 제갈량·황월영은 침묵 없음), 화공→혼란·홍수→무장 해제·폭풍→침묵 */if(r){grow(src,g.k);
    if(r===2&&g.k==='병기')critChase(src,d)}})})};
  const normalAtk=(a,dd,tg)=>{if(a.naT!==turn){a.naT=turn;a.naN=0}a.naN++;hk('nAtk',a);const r=hit(a,dd,SIM.NORM,'병기',false,tg);if(r)grow(a,'병기');
    if(a.fx.tr==='깃털')a.feather=Math.min(4,(a.feather||0)+1);
    if(r===2)critChase(a,dd);
    const chK=round*100+turn,chOk=tg==='일반 공격'&&a.chT!==chK;if(chOk)a.chT=chK;   /* 추격 전법은 그 턴의 일반 공격 한 번에만(연타·무쌍 등 추가 일반 공격에는 안 붙음, 두배님 12-31) */
    a.sk.filter(s=>{if(!chOk||s.type!=='추격'||!s.dmg.length)return false;const pr=Math.min(1,s.rate+a.fx.chase+(a.fx.chaseR||0)+(turn<=3?a.fx.chase3||0:0)+a.fx.rateAll+SIM.CB+(has(a,'질투')&&turn<=4?.05:0)+(has(a,'돌투')?.035:0)+cxv(a,'chaseR')+hv('cha',a));
      const nr=1+(s.rr!=null?s.rr:SIM.RR);for(let i=0;i<nr;i++)if(rnd()<pr)return true;hk('miss',a,s);return false}).forEach(s=>{dealSkill(a,s,s.name);hk('chased',a,s)});
    a.sk.forEach(s=>{if(s.gw){const al=alive(a.team).slice();for(let q=0;q<s.gw.n&&al.length;q++){const t=al.splice(Math.floor(rnd()*al.length),1)[0];t.guard=Math.max(t.guard||0,1);t.gwT=turn+1;t.gwX=s.gw.dr}}});
    if(a.dajim&&rnd()<0.5){const t2=targets(a,1)[0];if(t2)hit(a,t2,1.0,'병기',false,'다짐')}return r};
  const initRound=()=>{
    T.forEach(tm=>{tm.jb=0;tm.jm=0;tm.forEach(h=>{Object.assign(h,{add:{무력:0,지력:0,통솔:0,선공:0},stack:{},drT:0,drX:0,guard:0,dr:h.dr0,out:h.out0,leech:0,ketsa:0,dajim:false,
      shin:0,feather:0,wcnt:0,pohui:0,pohuiT:-1,gtT:-1,gvT:-1,jzT:-1,jzU:0,tao:0,taoT:-1,jy:0,hw:0,hwT:-1,tianqi:false,insT:-1,tcT:-1,disT:-1,silT:-1,taunt:null,dbT:-1,smT:-1,smK:'',leadDebT:-1,leadBufT:-1,
      gwT:-1,gwX:0,bn:0,bnT:-1,bnS:null,fireT:-1,ytT:-1,ytP:0,sgT:-1,sgV:0,zkT:-1,zkS:null,stormT:-1,yaoT:-1,confT:-1,sbT:-1,sbN:0,nm:0,gj:0,tg:0,yjT:-1,dodT:-1,dodX:0,mwT:-1,mwV:0,fyT:-1,fyL:[],ydT:-1,ydN:0,pb:{무력:0,지력:0,통솔:0,선공:0},pcr:0,pgan:0,pleech:0,pos:0,pool:null,prepT:{},cs:{},cx:[],noAtkT:-1,noActT:-1,naT:-1,naN:0,floodT:-1,blood:0,bloodT:-1,ownDyn:h.fx.ownDyn,fk:0,imsiT:-1,yc:0,gc:0,gx:0,sm:1,au:{outAll:0,out:{병기:0,책략:0},inAll:0,in:{병기:0,책략:0},leech:{병기:0,책략:0}}})})});
    T.forEach(tm=>{const c={};tm.forEach(h=>{const b=SIM_TB(h.troop);if(b)c[b]=(c[b]||0)+1});const mb=Object.keys(c).find(b=>c[b]>=2),B=mb&&SIM_BONUS[mb][Math.min(3,c[mb])];   /* 병종 보너스: 같은 병종 2명 이상(전투기록 관측) */
      if(B)tm.forEach(h=>{h.out+=B.o;h.dr+=B.d})});   /* 주는·받는 피해는 진형·병종·건물·전법이 한 값에 합산된다(전투기록 12-30: 노숙 받는 피해 -6-5-1.78-6.10=-18.88%) */
    T.forEach(tm=>tm.forEach(h=>h.sk.forEach(s=>{if(s.drAll&&s.type!=='액티브')tm.forEach(a=>a.dr+=s.dr);else if(s.dr&&s.type!=='액티브'&&!s.drAll)h.dr+=s.dr})));
    T.forEach(tm=>tm.forEach(h=>h.sk.forEach(s=>{if(s.leech)tm.forEach(a=>a.leech=Math.max(a.leech||0,s.leech));if(s.lcOwn)h.au.leech.병기+=s.lcOwn;
      if(s.ketsa){const al=tm.filter(x=>true);const tg=al[Math.floor(rnd()*al.length)];tg.ketsa=s.ketsa.h;if(s.ketsa.bd)C.buff(tg,'ketsa',1,99,'in.병기',s.ketsa.bd);if(s.ketsa.jd){const m=tm.slice().sort((x,y)=>y.b.무력-x.b.무력)[0];m.dajim=true}}
      const pk=n=>{const o=tm.filter(x=>x!==h),r=[h];for(let q=0;q<n&&o.length;q++)r.push(o.splice(Math.floor(rnd()*o.length),1)[0]);return r};
      if(s.hj)pk(s.hj.n).forEach(t=>C.buff(t,'hj:'+h.name,1,s.hj.t,'dr',s.hj.v));
      if(s.sd)pk(s.sd.n).forEach(t=>{t.out+=s.sd.o;t.dr+=s.sd.d;C.buff(t,'sd:'+h.name,1,99,'st.선공',s.sd.v)});
      if(s.gh){const na=h.sk.filter(q=>q.type==='액티브'&&!q.own).length;if(na)tm.forEach(t=>{C.buff(t,'gh:'+h.name,1,99,'actR',s.gh.r*na);C.buff(t,'ghd:'+h.name,1,99,'in.병기',s.gh.d*na)})}})));
    T.forEach(tm=>{const hv=b=>tm.filter(h=>has(h,b)),top=k=>tm.slice().sort((x,y)=>S(y,k)-S(x,k))[0];
      if(tm.length===3&&hv('병교').length&&new Set(tm.map(h=>h.fx.tbase||h.troop)).size===3)tm.forEach(h=>h.au.inAll+=.05);
      if(hv('합모').length)top('지력').au.outAll+=.05;
      if(hv('선용').length)top('무력').au.outAll+=.05;
      if(hv('위수').length)top('통솔').au.inAll+=.045;
      if(hv('임봉').length)(tm.find(h=>h.slot===0)||tm[0]).au.inAll+=.05;
      if(hv('대파').length){const r=tm.filter(h=>h.slot>=1);if(r.length)r[Math.floor(rnd()*r.length)].au.outAll+=.055}
      tm.forEach(h=>{const o=tm.filter(x=>x!==h);
        if(has(h,'선위'))o.forEach(x=>x.au.leech.병기+=.035);
        if(has(h,'선지'))o.forEach(x=>x.au.leech.책략+=.035);
        if(has(h,'비전'))o.forEach(x=>x.au.out.병기+=.035);
        if(has(h,'정시'))o.forEach(x=>x.au.out.책략+=.035);
        if(has(h,'피용'))o.forEach(x=>x.au.in.병기+=.035);
        if(has(h,'겁지'))o.forEach(x=>x.au.in.책략+=.035);
        if(h.fx.tr==='인덕')o.forEach(x=>x.sm*=1.03)})});
    C.turn=0;C.cur=null;hk('init');
  };
  all().forEach(h=>{h.lost=0;h.tk0=0});
  const settle=()=>all().forEach(h=>{h.lost=Math.min(h.mx,h.lost+Math.round((h.taken-h.tk0)*SIM.LOSS));h.tk0=h.taken});   /* 라운드 끝: 받은 피해의 LOSS만큼 손실 */
  for(round=1;round<=SIM.ROUNDS&&!end;round++){
    if(round>1){settle();all().forEach(h=>{h.hp=Math.max(0,h.mx-h.lost);h.cap=h.hp});   /* 회복은 그 라운드 시작 병력까지만(손실 병력은 돌아오지 않음, 두배님 12-31) */   /* 부상병은 돌아오고 손실만 빼고 다시 싸운다 */
      if(logOn)L.push({k:'rnd',r:round,h:all().map(h=>({n:h.name,tm:h.team,hp:h.hp,mx:h.mx,lost:h.lost}))})}
    initRound();
    
    for(turn=1;turn<=SIM.TURNS&&!end;turn++){
    
    tmHit=[0,0];C.turn=turn;C.cur=null;
    all().forEach(h=>{if(h.drT>0)h.drT--;h.feather=0;h.yc=0;h.gc=0;h.gx=0;if(h.fx.tsub==='중방패병')h.fk=.08});
    all().forEach(h=>{if(h.hp>0&&h.fx.sunbang&&turn===2)h.guard=Math.min(2,(h.guard||0)+1)});
    if(turn===1)all().forEach(h=>{if(h.hp<=0)return;const al=alive(h.team).filter(x=>x!==h),en=alive(1-h.team);
      if(has(h,'병령')){const p=al.slice();for(let q=0;q<2&&p.length;q++){const t=p.splice(Math.floor(rnd()*p.length),1)[0];t.guard=Math.max(t.guard||0,1)}}
      if(has(h,'호세')){h.disT=turn;if(en.length)giveSt(en[Math.floor(rnd()*en.length)],'dis')}
      if(has(h,'기임'))en.forEach(x=>{if(x.fx.tr!=='정신'&&!(x.spT>=turn))x.taunt={by:h,t:turn}})});
    all().forEach(h=>{if(h.hp<=0)return;h.sk.forEach(s=>{
      if(s.mw){if(turn%2)T[h.team].forEach(x=>{x.mwT=turn;x.mwV=s.mw.d});else alive(h.team).forEach(t=>healTo(h,t,s.mw.h*S(h,'지력')*1.07,s.name))}
      if(s.stAll&&(turn===2||turn===4))all().forEach(x=>{x.stormT=turn+1});
      if(has(h,'역전')){T[h.team].forEach(x=>{if(x!==h)x.yjT=turn})}
      if(s.zk){const t=alive(h.team).slice().sort((x,y)=>S(y,'무력')-S(x,'무력'))[0];if(t){t.zkT=turn;t.zkS=h;t.zkR=.15*(1+S(h,'지력')/952)}}
      if(s.yt&&turn===1){T[h.team].forEach(x=>{x.ytT=s.yt.t;x.ytP=Math.max(x.ytP,s.yt.p)});if(s.yt.dis)h.disT=Math.max(h.disT,s.yt.t)}
      if(s.gs){const p=Math.max(0,s.gs.p-s.gs.dec*(turn-1));alive(h.team).forEach(t=>{if(rnd()<p)t.guard=Math.max(t.guard||0,1)})}
      if(s.hs&&rnd()<s.hs.p){const al=alive(h.team).slice(),n=2+(rnd()<.5?1:0);for(let q=0;q<n&&al.length;q++){const t=al.splice(Math.floor(rnd()*al.length),1)[0];t.dodT=turn+1;t.dodX=s.hs.d}}})});
    all().forEach(h=>{if(h.hp<=0)return;const f=h.fx,en=alive(1-h.team),al=alive(h.team);
      if(f.tr==='무형'&&turn===2&&en.length)hit(h,en.slice().sort((x,y)=>x.hp-y.hp)[0],.3,'병기',false,'무형');
      if(f.tr==='지원'&&turn===2&&al.length)healTo(h,al[Math.floor(rnd()*al.length)],.6*S(h,'지력')*1.07,'지원');
      if(f.tr==='호위'&&turn===3&&en.length)en[Math.floor(rnd()*en.length)].taunt={by:h,t:3};
      if(f.tr==='궤술'&&turn===4&&en.length)giveSt(en[Math.floor(rnd()*en.length)],rnd()<.5?'dis':'sil');
      if(f.tr==='비공'&&turn===2&&en.length)en[Math.floor(rnd()*en.length)].dbT=3;
      if(f.tr==='간웅'&&turn===1)targets(h,2).forEach(t=>{t.smT=2;t.smK=['무력','지력','통솔','선공'].sort((x,y)=>t.b[y]-t.b[x])[0]});
    });
    all().forEach(h=>{if(h.hp<=0)return;h.sk.forEach(s=>{
      if(s.ts&&alive(1-h.team).length&&rnd()<s.ts.p){const g=turn%2?s.ts.odd:s.ts.even;targets(h,g.n).forEach(d=>hit(h,d,g.c,'책략',false,s.name,h))}
      if(s.yy&&turn>=2&&rnd()<s.yy.ph){const al=alive(h.team).slice(),r=[];while(r.length<s.yy.nh&&al.length)r.push(al.splice(Math.floor(rnd()*al.length),1)[0]);r.forEach(t=>healTo(h,t,s.yy.h*S(h,'지력')*1.07,s.name))}})});
    hk('ts');
    const ord=all().filter(h=>h.hp>0).map(h=>[h,S(h,'선공')*(1+(rnd()-.5)*0.08)]).sort((x,y)=>y[1]-x[1]).map(x=>x[0]);
    for(const a of ord){
      if(a.hp<=0)continue;C.cur=a;if(!alive(1-a.team).length){end=true;break}
      if(a.bn>0&&a.bnT>=turn&&a.bnS&&a.bnS.hp>0)hit(a.bnS,a,0.6*a.bn,'책략',true,'연소',a.bnS);
      if(a.hp<=0)continue;
      hk('act0',a);   /* 패시브 발동 시점: 장수 턴이 오면 가장 먼저(두배님 01-01) */
      if(a.hp<=0)continue;
      if(a.fx.tj&&a.fx.tbase==='창병'&&rnd()<.4)a.guard=Math.min(2,(a.guard||0)+1);
      if(a.ketsa)healTo(a,a,a.ketsa*(S(a,'지력')+S(a,'통솔'))/2*1.5,'결사');
      a.sk.filter(s=>s.type==='지휘'&&s.dmg.length).forEach(s=>dealSkill(a,s,s.name));
      a.sk.forEach(s=>{if(!s.qj)return;['무력','지력','선공'].forEach((st,qi)=>{const al=alive(a.team),en=alive(1-a.team);if(!al.length||!en.length)return;
        const src=al.reduce((m,x)=>S(x,st)>S(m,st)?x:m,al[0]),tg=en.reduce((m,x)=>S(x,st)<S(m,st)?x:m,en[0]);
        const kd=st==='지력'?'책략':(st==='무력'?'병기':(S(src,'무력')>=S(src,'지력')?'병기':'책략'));
        hit(src,tg,s.qj,kd,false,'군웅 집결',a)})});
      a.sk.forEach(s=>{if(s.prep&&a.prepT[s.name]===turn){delete a.prepT[s.name];if(a.silT<turn&&alive(1-a.team).length)dealSkill(a,s,s.name)}});
      a.sk.filter(s=>s.type==='액티브').forEach(s=>{
        if(a.silT>=turn||a.noActT===turn)return;
        if(s.prep&&a.prepT[s.name]>turn)return;
        let rt=s.rate+a.fx.rateAll+(turn<=3?a.fx.rate3:0)+(a.fx.actR||0)+cxv(a,'actR')+hv('act',a,s);
        if(s.own)rt+=a.sk.reduce((t,q)=>t+(q.dsR?q.dsR*(1+S(a,'지력')/306):0),0)+a.fx.rateOwn+(a.ownDyn||0)+(a.fx.tr==='무성'&&turn===1?.08:0);
        if(rnd()>=Math.min(1,rt)){return}
        if(s.own&&a.ownDyn)a.ownDyn=0;
        hk('acted',a,s);
        if(s.prep){const sk=CH.prep&&rnd()<hv('prep',a,s)?1:0;if(s.prep-sk<=0)dealSkill(a,s,s.name);else a.prepT[s.name]=turn+s.prep-sk;return}
        if(s.rb){const en=alive(1-a.team);if(en.length)en[Math.floor(rnd()*en.length)].fireT=turn+1;
          alive(1-a.team).filter(d=>d.fireT>=turn).forEach(d=>{if(d.bnT<turn)d.bn=0;d.bn=Math.min(5,d.bn+1+(rnd()<s.rb.p?1:0));d.bnT=turn+1;d.bnS=a;hit(a,d,s.rb.c,'책략',false,s.name,a)});return}
        if(s.pos){const P=s.pos,add=1+(rnd()<P.re?1:0);
          for(let q=0;q<add&&a.pos<P.max;q++){a.pos++;if(!a.pool)a.pool=[0,1,2,3,4,5,6,7];const k=a.pool.splice(Math.floor(rnd()*a.pool.length),1)[0];
            if(k===0)a.pb.지력+=20;else if(k===1)a.pb.통솔+=20;else if(k===2)a.pcr+=.15;else if(k===3)a.pgan+=.20;else if(k===4)a.pleech+=.10;else if(k===5)a.au.out.책략+=.08;else if(k===6)a.pb.선공+=20;else a.pb.무력+=20;a.au.outAll+=.01}
          targets(a,P.n).forEach(d=>{hit(a,d,P.c+P.inc*a.pos,'책략',false,s.name,a)});return}
        if(has(a,'임시'))a.imsiT=turn+1;
        if(s.own&&a.fx.tr==='황천')alive(1-a.team).forEach(d=>{d.hw=d.hwT>=turn?Math.min(2,d.hw+1):1;d.hwT=turn+1});
        if(s.mu){alive(1-a.team).slice().forEach(e=>{if(a.hp<=0||e.hp<=0)return;normalAtk(a,e,'일반 공격(무쌍)');if(e.hp>0&&a.hp>0&&!(e.disT>=turn))hit(e,a,SIM.NORM,'병기',false,'일반 공격(반격)');if(e.hp>0&&a.hp>0&&S(a,'무력')>S(e,'무력'))hit(a,e,s.mu.c,'병기',false,s.name,a)});return}
        if(s.ct){const al=alive(a.team).filter(x=>x!==a);for(let q=0;q<s.ct.n&&al.length;q++){const t=al.splice(Math.floor(rnd()*al.length),1)[0];C.buff(t,'ct:'+s.name,turn,turn+s.ct.t-1,'yt',s.ct.p);if(s.ct.lc)C.buff(t,'ctl:'+s.name,turn,turn+s.ct.t-1,'leech.병기',s.ct.lc)}}   /* 전투기록 12-30: 우군 2명=자신 제외, 정의의 희생 연타율과 합산(30+46.35=76.35%), 회유 +20% */
        if(s.dr&&!s.drAll){a.drX=s.dr;a.drT=2}
        if(s.dmg.length){dealSkill(a,s,s.name);if(s.own&&a.fx.tr==='계승'&&tmHit[a.team]>=9&&rnd()<.25)dealSkill(a,s,s.name+'')}
        if(s.heal){const al=alive(a.team).slice().sort((x,y)=>x.hp/x.mx-y.hp/y.mx);const tg=s.heal1?[al[0]]:al;
          tg.forEach(t=>{if(!t)return;const h=Math.min((t.cap||t.mx)-t.hp,Math.round(s.heal*S(a,'지력')*1.07*(1+a.fx.healOut+cxv(a,'healOut'))*(1+t.fx.healIn)));if(h>0){t.hp+=h;a.healed+=h;hk('heal',a,t);if(logOn)L.push({k:'heal',r:round,t:turn,a:a.name,at:a.team,d:t.name,tag:s.name,v:h,hp:t.hp,mx:t.mx})}
            if(T[a.team].some(x=>has(x,'근선')))t.leadBufT=turn;})}
      });
      /* 액티브 전법이 먼저, 그다음 일반 공격(두배님 12-31: 액티브가 평타보다 먼저) */
      if(a.hp>0&&alive(1-a.team).length){
        const tt=a.taunt&&a.taunt.t>=turn&&a.taunt.by.hp>0?a.taunt.by:null;
        const cf=a.confT>=turn?alive(a.team).filter(x=>x!==a).concat(alive(1-a.team)):null;   /* 혼란: 자신 외 전체(아군 포함)에서 랜덤 목표 */
        const d0=a.disT>=turn||a.noAtkT===turn?null:(cf?cf[Math.floor(rnd()*cf.length)]:(tt||targets(a,1)[0]));
        if(d0){let k=0,dd=d0,tg='일반 공격';
          for(;;){normalAtk(a,dd,tg);
            const yp=(a.ytT>=turn?a.ytP:0)+cxv(a,'yt')+(a.fyt||0);if(k<1&&yp>0&&a.hp>0&&alive(1-a.team).length&&rnd()<yp){k++;dd=targets(a,1)[0];tg='일반 공격(연타)'}else break}}
      }
      a.sk.forEach(s=>{if(s.eoa&&alive(1-a.team).length&&a.hp>0)dealSkill(a,s,s.name);if(s.ax&&a.hp>0){const o=alive(a.team).filter(x=>x!==a),t2=o.length?o[Math.floor(rnd()*o.length)]:null,v=s.ax.h*(S(a,'지력')+S(a,'통솔'))/2*1.5;healTo(a,a,v,s.name);if(t2)healTo(a,t2,v,s.name)}});
      if(a.fx.tsub==='중방패병')a.fk=.04;
    }
    all().forEach(h=>{if(h.hp<=0)return;h.sk.forEach(s=>{
      if(s.fy){if(turn===1&&s.fy.b){const t=alive(h.team).slice().sort((x,y)=>S(y,'무력')-S(x,'무력'))[0];if(t)t.au.out.병기+=s.fy.b}
        if(h.fyT===turn){const src=alive(h.team).slice().sort((x,y)=>S(y,'무력')-S(x,'무력'))[0]||h;h.fyL.forEach(t=>{if(t.hp>0)hit(src,t,s.fy.c,'병기',true,s.name,h)})}}
      if(s.hs){const al=alive(h.team).slice();for(let q=0;q<s.hs.n&&al.length;q++){const t=al.splice(Math.floor(rnd()*al.length),1)[0];healTo(h,t,s.hs.h*S(h,'지력')*1.07,s.name)}}})});
    all().forEach(h=>{if(h.hp>0&&turn>=2)h.sk.forEach(s=>{if(s.yy&&rnd()<s.yy.pd&&alive(1-h.team).length)targets(h,s.yy.nd).forEach(d=>hit(h,d,s.yy.c,'책략',false,s.name,h))})});
    all().forEach(h=>{if(h.hp>0&&h.fx.tr==='선술'&&turn<=3){const t=alive(h.team).sort((x,y)=>x.hp-y.hp)[0];if(t)t.guard=Math.min(2,(t.guard||0)+1)}});
    all().forEach(h=>{if(h.sk.some(q=>q.gs)||T[h.team].some(x=>x.sk.some(q=>q.gs||q.gw)))h.guard=0});
    C.cur=null;hk('te');
    if(logOn)L.push({k:'snap',r:round,t:turn,h:all().map(h=>({n:h.name,tm:h.team,hp:h.hp,mx:h.mx}))});
    if(!alive(0).length||!alive(1).length)end=true;
      }
    if(!alive(0).length||!alive(1).length)end=true;
  }
  settle();
  const r0=alive(0).reduce((t,h)=>t+h.hp,0),r1=alive(1).reduce((t,h)=>t+h.hp,0);
  const w=!alive(1).length&&alive(0).length?0:!alive(0).length&&alive(1).length?1:(r0===r1?2:r0>r1?0:1);
  return{w,turns:(round-1>0?(round-2)*SIM.TURNS:0)+Math.min(turn,SIM.TURNS),r:[r0,r1],H:all().map(h=>({tags:h.tags||{},n:h.name,t:h.team,dealt:h.dealt,taken:h.taken,healed:h.healed,hp:h.hp,mx:h.mx,lost:h.lost})),log:L};
}
function simRun(side0,side1,HD,SKD,opt,runs){
  const A=simBuild(side0,HD,SKD,opt,opt.f0),B=simBuild(side1,HD,SKD,opt,opt.f1);
  const out={runs,win:0,loss:0,draw:0,turns:0,rem:[0,0],hero:{},sample:null,ref:[A.ref||[],B.ref||[]],stats:[A,B].map(T=>T.map(h=>({n:h.name,add:h.ad,auto:h.auto,b:SIM_STN.map(k=>Math.round(h.b[k]*10)/10)})))};
  for(let i=0;i<runs;i++){const r=simOnce(A,B,opt,i===0);if(i===0)out.sample=r;
    if(r.w===0)out.win++;else if(r.w===1)out.loss++;else out.draw++;out.turns+=r.turns;out.rem[0]+=r.r[0];out.rem[1]+=r.r[1];
    r.H.forEach((h,j)=>{const o=out.hero[j]||(out.hero[j]={n:h.n,t:h.t,dealt:0,taken:0,healed:0,surv:0,lost:0});o.lost+=h.lost||0;o.dealt+=h.dealt;o.tags=o.tags||{};for(const k in h.tags)o.tags[k]=(o.tags[k]||0)+h.tags[k];o.taken+=h.taken;o.healed+=h.healed;o.surv+=h.hp>0?1:0})}
  out.turns/=runs;out.rem=out.rem.map(x=>x/runs);Object.values(out.hero).forEach(o=>{o.dealt/=runs;for(const k in (o.tags||{}))o.tags[k]/=runs;o.taken/=runs;o.healed/=runs;o.lost/=runs;o.surv/=runs});
  return out;
}



/* ===== 편성 저장 (이름 붙여 보관 → 시뮬레이션에서 불러오기) ===== */
D.saved=D.saved||[];
async function saveDeck(){
  const u=BLD[BUILDER_UNIT];if(!u||!u.h.some(Boolean)){alert('장수를 한 명 이상 넣어 주세요');return}
  const def=(u.src||u.h.filter(Boolean).join(' ')||'내 편성').slice(0,20);
  const name=prompt('저장할 이름 (같은 이름이면 덮어씁니다)',def);if(name===null)return;
  if(await mpost({op:'dsave',name,unit:ser(u)})){alert('저장했습니다. 시뮬레이션의 "저장한 편성"에서 불러올 수 있어요.');draw()}}
async function delSaved(id){if(!confirm('저장한 편성을 삭제할까요?'))return;if(await mpost({op:'ddel',id})){draw()}}
/* ===== 시뮬레이션 (좌: 내 덱·티어덱 불러오기 / 우: 티어덱 + 전법 수정, 50회 고정) ===== */
const SIMRUNS=100;
const SHD=Object.fromEntries(D.all.h.map(h=>[h.n,{nation:h.nation,troop:h.troop,style:h.style||'',st:h.st&&h.st.length?h.st:(h.bs||[]),sk:h.sk||'',sktype:h.sktype||'',rate:h.rate||'',desc:h.sdesc||'',season:h.season}]));
const SSKD=Object.fromEntries(D.all.s.map(s=>[s.n,{type:s.type,rate:s.rate||'',desc:s.sdesc||s.desc||'',season:s.season}]));
const normForm=s=>(s||'').split(/[\/·,]/).map(x=>({'안영진':'안형진','추행진':'추형진','기영진':'기형진','구형진':'구행진'}[x.trim()]||x.trim())).find(x=>D.forms[x])||'';
const TRBASE={'궁병':['완벽한 사격: 전투 시작 후 최초 3턴 동안 추격 전법 발동률 5% 증가','빗발치는 화살: 묘책 피해 8% 증가','날카로운 화살: 창병에게 주는 피해 8% 증가','공수 겸비: 받는 액티브 전법 피해 8% 감소','치밀한 계획: 적군에게 제어 상태 부여 시 65% 확률로 목표의 지력·통솔 10포인트 추가 감소, 1턴 지속'],'창병':['창벽: 받는 추격 전법 피해 8% 감소','적진 제압: 관통 4% 증가','초지일관: 턴 행동 시마다 40% 확률(이미 손실된 병력 영향)로 방어 1스택 획득','예리한 공격: 일반 공격 피해 8% 증가','장창거마: 기병에게 주는 피해 8% 증가'],'기병':['용맹한 용사: 고유 액티브 전법 발동률 5% 증가','기병 돌진: 회심 피해 8% 증가','적진 돌격: 받는 책략 피해 6% 감소','여유만만: 피신 발동 후, 자신의 병력 회복(치유율 55%, 통솔 영향), 매 턴 최대 2회','방패 파괴: 방패병에게 주는 피해 8% 증가'],'방패병':['철벽 방어: 받는 병기 피해 6% 감소','확고한 정비: 주는 치유 효과 10% 증가','백전백승: 액티브 전법 피해 6% 증가','보보위영: 통솔이 자신보다 낮은 적군으로부터 받는 피해 4% 감소','포진 대기: 궁병에게 주는 피해 8% 증가']};
const TRSUB={'장궁병':['궁병','통찰: 매 턴 최초 피해를 준 후, 1턴 동안 목표가 받는 피해 5% 증가','전우 동심: 아군에게 치유 효과 부여 시 60% 확률로 목표의 병력 추가 회복(치유율 50%, 지력 영향), 매 턴 최대 2회'],'석궁병':['궁병','강노: 목표에게 주는 피해 5% 증가, 목표가 보유한 이상 상태 1개당 추가로 1% 증가(3회까지)','후방 와해: 후열 적군에게 주는 피해 5% 증가'],'장창병':['창병','파훼: 일반 공격 후, 65% 확률로 2턴 동안 목표의 받는 피해 3.5% 증가, 2회까지 중첩','타오르는 투지: 피해를 받을 때마다 50% 확률로 자신이 받는 피해 4% 감소, 2턴 지속, 최대 2회 중첩'],'단창병':['창병','격전: 받는 피해 3% 감소. 4번째 턴부터 전투 종료까지 주는 피해 8% 증가','완전 무장: 주는 피해 3% 증가, 받는 피해 3% 감소'],'경기병':['기병','질주: 전투 시작 초반 3턴까지, 피신 확률 3%, 피해 5% 증가','승세추격: 병력이 50% 미만인 적군에게 주는 피해 6% 증가'],'중기병':['기병','강인: 통솔 10포인트 증가. 자신이 이상 상태일 때, 받는 피해 5% 감소','철마금과: 전열 무장일 때, 후열 적군에게 받는 피해 6% 감소'],'중방패병':['방패병','불굴: 턴이 시작될 때마다 1턴 동안 자신의 받는 피해 8% 감소. 자신의 행동이 끝나면 4%까지 감소','굳건한 태세: 자신이 피해를 받을 때마다 50% 확률로 병력 회복(치유율 40%, 통솔 영향), 턴마다 최대 2회'],'검방패병':['방패병','정신 집중: 제어 상태를 처음 받으면 55% 확률로 1턴 동안 자신이 정신 회복 효과 획득','핏빛 전투: 자신에게 이상 상태가 부여되면 65% 확률로 자신이 주는 피해 4% 증가, 2턴 지속, 2회까지 중첩']};
const trInfo=t=>{const sub=Object.keys(TRSUB).find(k=>t&&t.includes(k)),base=sub?TRSUB[sub][0]:Object.keys(TRBASE).find(k=>t&&t.includes(k));if(!base)return '';const r=[];if(sub)r.push(`<b>${esc(sub)}</b> 고급 특성 · ${esc(TRSUB[sub][1])}`,`<b>${esc(sub)}</b> 특수 정통 · ${esc(TRSUB[sub][2])}`);r.push(`<b>${esc(base)}</b> 기본 · `+TRBASE[base].map(esc).join(' / '));return `<div class="m" style="font-size:11px;line-height:1.5">${r.join('<br>')}</div>`};
const EXD={'무쌍':'방천극 전용 특기, 여포가 장착 시 고유 전법 발동률 15% 증가. 발동 성공 후 사라진다.','숙고':'여장군 갑옷 전용 특기, 사마의가 장착 시 4번째 턴 시작 후 묘책 확률과 묘책 피해 15% 증가.','완벽':'화씨벽 전용 특기, 자신이 현재 병력의 5%를 초과하는 피해를 받으면 55% 확률로 이번 피해를 면역. 최대 2회 발동.','천기':'칠성등 전용 특기, 제갈량이 장착 시 자신이 고유 전법으로 피해를 준 후 목표가 다음에 받는 책략 피해 12% 증가.','반석':'황금중갑 전용 특기, 전투 시작 후 첫 2턴 동안 자신의 통솔 35포인트 증가.','무성':'청룡언월도 전용 특기, 관우가 장착 시 전투 1번째 턴에 고유 전법 발동률 8% 증가, 침묵 면역.','인덕':'자웅쌍고검 전용 특기, 유비가 장착 시 전투 시작 시 우군 2명의 전체 속성 3% 증가.','간계':'상아 바둑돌 전용 특기, 가후가 장착 시 적군 전체가 자신들의 우군에게 주는 피해 30% 증가.','간웅':'청강검 전용 특기, 조조가 장착 시 전투 1번째 턴에 랜덤 적군 2명의 최고 속성이 2턴 동안 8% 감소.','풍운':'공작털 부채 전용 특기, 주유가 장착 시 묘책 확률 10% 증가.','계승':'기린 갑옷 전용 특기, 강유가 장착 시 고유 전법 발동 시 해당 턴에 아군 전체가 이미 9회 피해를 입혔다면 25% 확률로 토벌을 1회 추가 발동.','효희':'홍란궁 전용 특기, 손상향이 장착 시 전투 시작 후 3턴 동안 회심 확률 15% 증가, 후열에게 주는 피해 5% 증가.','혈투':'현철 건갑 전용 특기, 하후돈이 장착 시 3번째 턴부터 주는 피해와 무력 14% 증가.','깃털':'천운궁 전용 특기, 태사자가 장착 시 일반 공격 후 추격 전법 피해 4% 증가. 최대 4회 중첩, 턴 종료 시까지 지속.','묘책':'자오의 칼 전용 특기, 위연이 장착 시 첫 턴 시작 후 랜덤 적군 2명에게 3턴 동안 지속되는 위협을 부여한다.','설한':'황금 지팡이 전용 특기, 왕이가 장착 시 이성에게 주는 피해 10% 증가, 연타율 10% 증가.','황천':'구원자의 도포 전용 특기, 장각이 장착 시 고유 전법을 발동할 경우 전체 적군이 받는 책략 피해 8% 2턴 동안 증가. 2회 중첩 가능.','근학':'영웅 장비의 전용 특기, 토지 수비군과 교전 시 전체 부대의 획득 경험치 3% 증가. 효과 중첩 가능.','선술':'둔갑천서 전용 특기, 좌자가 장착 시 전투 시작 후 3턴 동안 턴 종료 시마다 병력이 가장 낮은 아군 단일 목표가 방어 1스택 획득.'};
const BSD={'책정':'전투 7번째 턴에 회심과 묘책 확률 12% 증가, 전투 종료까지 지속.','의지':'전투 4번째 턴에 자신이 턴 종료 시까지 지속되는 정신 회복 상태를 획득.','무외':'전투 1번째 턴에 1턴 동안 자신이 무장 해제 상태로부터 면역.','지혜':'전투 3번째 턴에 자신이 1턴 동안 침묵 상태로부터 면역.','선방':'전투 2번째 턴에 자신이 방어 1스택을 획득.','패기':'책략 피해를 준 후, 30% 확률로 목표의 통솔 1턴 동안 6포인트 감소.','신궁':'전투 4번째 턴에 자신이 턴 종료 시까지 지속되는 백발백중 상태를 획득.','호위':'전투 3번째 턴에 랜덤 적군 단일 목표를 1턴 동안 조롱.','극복':'전투 4번째 턴에 회유와 심리 공격 2턴 동안 9% 증가.','신위':'누적 병기 피해를 준 뒤 자신의 무력 1포인트 증가. 최대 10회 중첩, 전투 종료까지 지속.','무형':'전투 2번째 턴에 병력이 가장 낮은 적군에게 30%의 병기 피해를 준다.','침착':'전투 1번째 턴에 1턴 동안 자신이 혼란 상태로부터 면역.','지원':'전투 2번째 턴에 랜덤 우군 단일 목표의 병력 회복(치유율 60%).','궤술':'전투 4번째 턴에 랜덤 적군 단일 목표에게 1턴 동안 지속되는 무장 해제 또는 침묵을 부여.','비공':'전투 2번째 턴에 랜덤 적군 단일 목표의 주는 피해 2턴 동안 6% 감소.'};
const EFD={'연마':'주는 병기 피해 3% 증가','영광':'주는 책략 피해 3% 증가','결단':'액티브 전법 피해 3% 증가','궁지':'추격 전법 피해 3% 증가','극기':'회심과 묘책 확률 3% 증가','수심':'회심과 묘책 피해 5% 증가','단홍':'관통과 간파 2% 증가','신봉':'일반 공격 피해 5% 증가','유합':'받는 치유 효과 4% 증가','견갑':'받는 병기 피해 3% 감소','철벽':'받는 피해 2% 감소','정숙':'받는 추격 전법 피해 5% 감소','진정':'받는 액티브 전법 피해 5% 감소','불굴':'받는 일반 공격 피해 8% 감소','고무':'회유와 심리 공격 3% 증가','우직':'통솔 6포인트 증가','파로':'토지 수비군에게 주는 피해 7% 증가'};
const bfNames=t=>(Array.isArray(t)?t.join(' '):(t||'')).split(/[>\/·,\s]+/).filter(Boolean);
const LEGBF=()=>{const o=new Set();(D.rank.decks||[]).forEach(d=>d.cards.forEach(c=>bfNames(c.bf).forEach(n=>o.add(n))));US().forEach(u=>u&&u.heroes.forEach(h=>bfNames((h.ti||{})['병법']).forEach(n=>o.add(n))));return [...o].filter(n=>!SBF[n])};
const bfOpts=(x,n)=>[...new Set([...(GREF.gbf||[]).filter(g=>n&&simNk(g.h)===simNk(n)).map(g=>g.n),...Object.keys(SBF),...LEGBF(),...x.bs.filter(Boolean)])];
const simBfDesc=(b,n)=>{if(SBF[b])return SBF[b];const g=simRefFind(b,n);if(!g)return '시트에 없는 병법 · 계산하지 않음';
  if(SIM_BF_HC.has(b))return `금인장 · ${g.e} · 시뮬 반영(기존 보정값)`;const e=simRefParse(g.e,1),r=SIM_COND[simCondKey('병법',g)]||{};
  const on=[...e.ok,...(r.d?['조건부: '+r.d]:[])];
  return `금인장 · ${g.e} · ${on.length?(r.x||(e.no.length&&!r.d)?'시뮬 일부 반영: '+on.join(', ')+(r.x?' (계산 안 함: '+r.x+')':''):'시뮬 반영'):'엔진에 없는 효과라 설명만 표시'+(r.x?' ('+r.x+')':'')}`};
function simStatView(st){if(!st)return '';const SN=['무','지','통','선'];   /* 전투 시작 능력치와 스탯 포인트(자동 배분이면 표시) */
  return `<div class="m" style="font-size:11px;margin:6px 0 2px"><b>전투 시작 능력치</b> (레벨 50 = 50포인트 + 돌 1개당 10포인트, 배분이 없으면 티어덱 스탯 칸대로 자동)</div>`+st.map((T,t)=>T.map(h=>`<div class="m" style="font-size:11px;margin:1px 0">${t?'적':'아'} · <b>${esc(h.n)}</b> ${SN.map((l,q)=>l+' '+Math.round(h.b[q])).join(' · ')}${(h.add||[]).some(Boolean)?' — '+SN.map((l,q)=>h.add[q]?l+'+'+h.add[q]:'').filter(Boolean).join(' ')+(h.auto?' (자동)':''):''}</div>`).join('')).join('')}
function simRefView(ref){if(!ref)return '';const row=(t,x)=>`<div class="m" style="font-size:11px;margin:2px 0">${t} · <b>${esc(x.k)} ${esc(x.n)}</b> (${esc(x.who.join(', '))}) — ${[x.ok.length?esc(x.ok.join(', ')):'',x.c?'조건부: '+esc(x.c):''].filter(Boolean).join(' · ')||'<i>계산 안 함</i>'}${x.x?` <i>(계산 안 함: ${esc(x.x)})</i>`:x.ok.length&&x.no.length&&!x.c?' <i>(조건부 부분은 계산 안 함)</i>':''}</div>`;
  const h=[...ref[0].map(x=>row('좌',x)),...ref[1].map(x=>row('우',x))];return h.length?`<h5 style="margin:8px 0 2px">열전·금인장 병법</h5>${h.join('')}`:''}
const SX0=(n,o={})=>({troop:(SHD[n]||{}).troop||'',bf:'',bs:[...bfNames(o.bf),'','',''].slice(0,3),sw:false,tr:'',ef:[''],stone:o.stone||0,add:(o.add||[0,0,0,0]).slice(0,4).map(v=>+v||0),plan:o.plan!=null?o.plan:planOf(n,o.deck)});
const ownSt=n=>+((TRS||D.own.tr||{})[n])||0;
const mineX=(n,o={})=>{const st=o.stone||ownSt(n);let a=(o.add||[]).slice(0,4).map(v=>+v||0);if(!a.some(Boolean))a=((D.own.tra||{})[n]||[]).slice(0,4).map(v=>+v||0);
  while(a.length<4)a.push(0);let c=50+10*st;a=a.map(v=>{v=Math.max(0,Math.min(v,c));c-=v;return v});return SX0(n,{...o,stone:st,add:a})};
let SIMU={L:{src:'',f:'',h:['','',''],t:[[],[],[]],x:[SX0(''),SX0(''),SX0('')]},R:{src:'',f:'',h:['','',''],t:[[],[],[]],x:[SX0(''),SX0(''),SX0('')]},up:0,runs:100,res:null,op:new Set()};
function simFrom(val){
  const [k,v]=[val.slice(0,1),val.slice(2)];
  if(k==='m'){const u=US()[+v];if(!u)return null;return {src:val,f:normForm(u.form),h:u.heroes.map(x=>x.n||''),t:u.heroes.map(x=>(x.tac||[]).slice(0,2).map(t=>t.n)),x:u.heroes.map(x=>mineX(x.n||'',{add:x.add,stone:x.tr,bf:(x.ti||{})['병법']||[]}))}}
  if(k==='s'){const x=(D.saved||[]).find(y=>y.id===v);if(!x)return null;const q=x.u;return {src:val,f:q.f||'',h:[...q.h],t:q.t.map(a=>[...a]),x:q.h.map((n,k)=>mineX(n,{add:(q.a||[])[k]}))}}
  if(k==='b'){const u=BLD[+v];if(!u)return null;return {src:val,f:u.f||'',h:[...u.h],t:u.t.map(a=>a.filter(Boolean)),x:u.h.map((n,k)=>mineX(n,{add:(u.a||[])[k]}))}}
  if(k==='o'){const o=oppList()[+v];if(!o)return null;const d=oppBase(o.base);return {src:val,f:o.f,h:[...o.h],t:o.t.map(a=>(a||[]).filter(Boolean)),x:o.h.map(n=>{const c=d&&(d.cards||[]).find(c=>c.n===n);return SX0(n,{bf:c?c.bf||[]:[],deck:o.base})})}}
  if(k==='t'){const d=D.rank.decks.find(x=>x.name===v);if(!d)return null;return {src:val,f:normForm(d.form),h:d.cards.map(c=>c.n||''),t:d.cards.map(c=>(c.tac||[]).slice(0,2).map(t=>t.n)),x:d.cards.map(c=>SX0(c.n||'',{bf:c.bf||[],deck:d.name}))}}
  return null}
function simPick(side,val){const u=val?simFrom(val):null;if(u){while(u.h.length<3)u.h.push('');while(u.t.length<3)u.t.push([]);while(u.x.length<3)u.x.push(SX0(''));SIMU[side]=u}SIMU.res=null;draw()}
function simX(side,k,key,v,i){const x=SIMU[side].x[k];if(key==='add'){x.add[i]=Math.max(0,Math.min(99,+v||0))}else if(key==='ef'){x.ef[i]=v}else if(key==='bs'){x.bs[i]=v}else if(key==='stone'){x.stone=+v||0}else if(key==='sw'){x.sw=!!v;x.tr=''}else x[key]=v;SIMU.res=null;const y=scrollY;draw();scrollTo(0,y)}
function simTog(id,o){o?SIMU.op.add(id):SIMU.op.delete(id)}
function simSk(k,j,v){const t=SIMU.R.t[k]=SIMU.R.t[k]||[];t[j]=v;SIMU.res=null;const y=scrollY;draw();scrollTo(0,y)}
function simGo(){
  const mk=u=>u.h.map((n,k)=>n?{n,sk:(u.t[k]||[]).filter(Boolean),x:u.x[k]}:null).filter(Boolean);
  const a=mk(SIMU.L),b=mk(SIMU.R);if(!a.length||!b.length){alert('좌·우 모두 덱을 불러오세요');return}
  SIMU.up=Math.max(0,Math.min(200,+document.getElementById('simup')?.value||0));
  SIMU.runs=SIMRUNS;
  SIMU.res=simRun(a,b,SHD,SSKD,{up:SIMU.up,troops:10000,f0:SIMU.L.f,f1:SIMU.R.f},SIMU.runs);
  const y=scrollY;draw();scrollTo(0,y)}

let SLOG={f:'all',r:0,open:new Set()};
function slogSet(k,v){SLOG[k]=v;SLOG.open=new Set(SLOG.open);const y=scrollY;draw();scrollTo(0,y)}
function slogTog(id,o){o?SLOG.open.add(id):SLOG.open.delete(id)}
function simLogView(log){
  const rs=[...new Set(log.map(e=>e.r))].filter(x=>x);if(!rs.length)return '';
  const rr=SLOG.r&&rs.includes(SLOG.r)?SLOG.r:rs[0],F=SLOG.f,tm=n=>n?'e':'a';
  const bar=(hp,mx)=>{const p=Math.max(0,Math.min(100,hp/mx*100));return `<span class="lgb"><i style="width:${p}%"></i></span>`};
  const chip=(k,l)=>`<button class="sbtn ${F===k?'on':''}" onclick="slogSet('f','${k}')">${l}</button>`;
  const ev=e=>{
    const who=`<span class="lg-${e.at?'e':'a'}">${esc(e.a||'')}</span>`,to=`<span class="lg-${(e.k==='hit'||e.k==='dodge')?(e.at?'a':'e'):(e.at?'e':'a')}">${esc(e.d||'')}</span>`;
    if(e.k==='hit'){if(F!=='all'&&F!=='dmg')return '';
      return `<div class="lgr"><span>${who} → ${to} <span class="lgt">${esc(e.tag)}</span>${e.cr?` <b class="lgc">★${e.cr}</b>`:''}</span><span class="lgd">-${e.dm.toLocaleString()}</span>${bar(e.hp,e.mx)}</div>`}
    if(e.k==='heal'){if(F!=='all'&&F!=='heal')return '';
      return `<div class="lgr"><span>${who} → ${to} <span class="lgt">${esc(e.tag)}</span></span><span class="lgh">+${e.v.toLocaleString()}</span>${bar(e.hp,e.mx)}</div>`}
    if(e.k==='dodge'){if(F!=='all'&&F!=='dmg')return '';return `<div class="lgr"><span>${who} → ${to} <span class="lgt">${esc(e.tag)}</span></span><span class="lgs">피신</span></div>`}
    if(e.k==='st'){if(F!=='all'&&F!=='st')return '';return `<div class="lgr"><span><span class="lg-${e.dt?'e':'a'}">${esc(e.d)}</span> <span class="lgt">${esc(e.tag)}</span></span><span class="lgs">상태</span></div>`}
    return ''};
  const turns=[...new Set(log.filter(e=>e.r===rr).map(e=>e.t))];
  const body=turns.map(t=>{
    const es=log.filter(e=>e.r===rr&&e.t===t),snap=es.find(e=>e.k==='snap');
    const sum=[0,0].map((_,i)=>es.filter(e=>e.k==='hit'&&e.at===i).reduce((a,e)=>a+e.dm,0));
    const id=`${rr}-${t}`,rows=es.map(ev).join('');
    return `<details ${SLOG.open.has(id)?'open':''} ontoggle="slogTog('${id}',this.open)" class="lgturn"><summary><b>${t}턴</b> <span class="lg-a">아군 ${sum[0].toLocaleString()}</span> <span class="m">·</span> <span class="lg-e">적군 ${sum[1].toLocaleString()}</span></summary>${rows||'<div class="m">표시할 항목이 없습니다</div>'}${snap?`<div class="lgsnap">${snap.h.map(h=>`<div class="lg-${h.tm?'e':'a'}"><span>${esc(h.n)}</span>${bar(h.hp,h.mx)}<span class="m">${h.hp.toLocaleString()}</span></div>`).join('')}</div>`:''}</details>`}).join('');
  return `<div class="lgwrap"><div class="bar" style="margin:8px 0 4px"><b>📜 첫 전투 로그</b></div>
  <div class="bar" style="margin:4px 0">${rs.map(x=>`<button class="sbtn ${rr===x?'on':''}" onclick="slogSet('r',${x})">${x}라운드</button>`).join('')}</div>
  <div class="bar" style="margin:4px 0">${chip('all','전체')}${chip('dmg','피해')}${chip('heal','회복')}${chip('st','상태')}<button class="sbtn" onclick="document.querySelectorAll('.lgturn').forEach(d=>d.open=true)">모두 펼치기</button></div>${body}</div>`}
function simDetail(side,k){
  const x=SIMU[side].x[k],id=side+k,cap=50+10*x.stone,sum=x.add.reduce((a,b)=>a+b,0);
  const troops=[...new Set([...Object.keys(TRSUB),...Object.keys(TRBASE),...D.all.h.map(h=>h.troop).filter(Boolean)])];
  const sel=(opts,v,fn,ph)=>`<select class="sq" style="min-width:0;max-width:100%;font-size:12px" onchange="${fn}"><option value="">${ph}</option>${opts.map(o=>`<option ${o===v?'selected':''}>${esc(o)}</option>`).join('')}</select>`;
  const L=['무력','지력','통솔','선공'];
  return `<details style="grid-column:1/-1" ${SIMU.op.has(id)?'open':''} ontoggle="simTog('${id}',this.open)"><summary class="m">병종·병법·장비·스탯</summary>
    <div class="bar" style="gap:4px;flex-wrap:wrap"><span class="m">병종</span>${sel(troops,x.troop,`simX('${side}',${k},'troop',this.value)`,'병종')}</div>${trInfo(x.troop)}
    <div class="bar" style="gap:4px;flex-wrap:wrap"><span class="m">병법</span>${[0,1,2].map(i=>sel(bfOpts(x,SIMU[side].h[k]),x.bs[i],`simX('${side}',${k},'bs',this.value,${i})`,'병법 없음')).join('')}</div>${x.bs.filter(Boolean).map(b=>`<div class="m" style="font-size:11px">&lt;${esc(b)}&gt; ${esc(simBfDesc(b,SIMU[side].h[k]))}</div>`).join('')}
    <div class="bar" style="gap:4px"><label class="m"><input type="checkbox" ${x.sw?'checked':''} onchange="simX('${side}',${k},'sw',this.checked)"> 절세무기</label></div>
    <div class="bar" style="gap:4px"><span class="m">특기</span>${sel(x.sw?SIM_EXC:SIM_BASE,x.tr,`simX('${side}',${k},'tr',this.value)`,x.sw?'전용 옵션 없음':'기본 옵션 없음')}</div>${x.tr&&(x.sw?EXD:BSD)[x.tr]?`<div class="m" style="font-size:11px">&lt;${esc(x.tr)}&gt; ${esc((x.sw?EXD:BSD)[x.tr])}</div>`:''}
    <div class="bar" style="gap:4px"><span class="m">이펙트</span>${sel(SIM_EFF,x.ef[0],`simX('${side}',${k},'ef',this.value,0)`,'이펙트 없음')}</div>${x.ef[0]&&EFD[x.ef[0]]?`<div class="m" style="font-size:11px">&lt;${esc(x.ef[0])}&gt; ${esc(EFD[x.ef[0]])}</div>`:''}
    <div class="bar" style="gap:4px"><span class="m">돌</span>${sel(['1','2','3','4','5'],x.stone?String(x.stone):'',`simX('${side}',${k},'stone',this.value)`,'0단계')}<span class="m" style="color:${sum>cap?'#c0392b':'inherit'}">투자 ${sum}/${cap}</span></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px;margin:4px 0">${L.map((l,i)=>`<label class="m" style="display:flex;align-items:center;gap:3px;min-width:0;white-space:nowrap">${l}<input class="sq" type="number" min="0" max="99" value="${x.add[i]}" style="width:100%;min-width:0;box-sizing:border-box" onchange="simX('${side}',${k},'add',this.value,${i})"></label>`).join('')}</div></details>`}
function simSide(side){
  const u=SIMU[side],R=side==='R';
  const sks=D.all.s.filter(s=>(s.season||1)<=D.season).map(s=>s.n).sort((x,y)=>x.localeCompare(y,'ko'));
  const mine=US().map((x,i)=>x&&x.heroes.some(h=>h.n)?`<option value="m:${i}" ${u.src===`m:${i}`?'selected':''}>${i+1}부대 · ${esc(x.name||'자유 편성')}</option>`:'').join('');
  const bld=BLD.map((x,i)=>x.h.some(Boolean)?`<option value="b:${i}" ${u.src===`b:${i}`?'selected':''}>${i+1}부대 · ${esc(x.h.filter(Boolean).join(' '))}</option>`:'').join('');
  const sv=(D.saved||[]).map(x=>`<option value="s:${esc(x.id)}" ${u.src==='s:'+x.id?'selected':''}>${esc(x.name)}</option>`).join('');
  const td=[...D.rank.decks].sort((a,b)=>tierNum(a.tier)-tierNum(b.tier)||a.idx-b.idx).map(d=>`<option value="t:${esc(d.name)}" ${u.src==='t:'+d.name?'selected':''}>${esc(d.tier)} ${esc(d.name)}</option>`).join('');
  const op=oppList().map((o,i)=>!o.base||oppEdited(o)?`<option value="o:${i}" ${u.src===`o:${i}`?'selected':''}>${esc(o.name)}${o.base?' (수정함)':''}</option>`:'').join('');
  const sel=`<select class="sq" style="width:100%" onchange="simPick('${side}',this.value)"><option value="">${R?'티어덱 선택…':'내 덱 · 티어덱 선택…'}</option>${R?'':`<optgroup label="내 추천 (${MODE==='pvp'?'PvP':'개척'})">${mine}</optgroup><optgroup label="내 편성기">${bld}</optgroup><optgroup label="저장한 편성">${sv}</optgroup>`}${op?`<optgroup label="내가 고친 상대 티어덱">${op}</optgroup>`:''}<optgroup label="티어덱">${td}</optgroup></select>`;
  const cards=[0,1,2].map(k=>{const n=u.h[k],h=HM[n]||{};
    const sk=[0,1].map(j=>{const v=(u.t[k]||[])[j]||'';
      return R?`<select class="sq" style="width:100%;min-width:0;max-width:100%;box-sizing:border-box;margin-top:3px;font-size:12px" onchange="simSk(${k},${j},this.value)"><option value="">전법 ${j+1}</option>${sks.map(s=>`<option ${s===v?'selected':''}>${esc(s)}</option>`).join('')}</select>`
        :`<div class="bs t ${v?'':'empty'}" style="margin-top:3px">${v?imj((SM[v]||{}).img,'ts')+'<span>'+esc(v)+'</span>':'-'}</div>`}).join('');
    return `<div class="builder-card">${n?`<div class="bs builder-hero-slot">${imj(h.img2||h.img,'th')}<b>${esc(n)}</b></div>`:'<div class="bs empty">빈 슬롯</div>'}<div class="builder-skills">${n?sk:''}</div>${n?simDetail(side,k):''}</div>`}).join('');
  return `<div class="unit" style="flex:1;min-width:260px"><div class="uh"><b>${R?'우 (상대) · 티어덱 + 전법 수정':'좌 (내 덱)'}</b>${u.f?fm(u.f):''}</div>${sel}<div class="builder-slots" style="margin-top:8px">${cards}</div></div>`}
function sim(){
  if(!RECOMMEND[MODE].status)loadRecommendation(MODE);
  const r=SIMU.res,pc=x=>Math.round(x*1000)/10;
  const rs=r?`<div class="unit"><div class="uh"><b>결과</b><span class="m">${r.runs}회 고정</span></div>
    <p style="font-size:22px;margin:6px 0"><b>좌 ${pc(r.win/r.runs)}%</b> · 우 ${pc(r.loss/r.runs)}%${r.draw?` · 무 ${pc(r.draw/r.runs)}%`:''}</p>
    <p class="m">평균 ${r.turns.toFixed(1)}턴 · 생존 병력 좌 ${Math.round(r.rem[0]).toLocaleString()} / 우 ${Math.round(r.rem[1]).toLocaleString()}</p>
    <table><tr><th>진영</th><th>장수</th><th>준 피해</th><th>받은 피해</th><th>회복</th><th>생존률</th></tr>${Object.values(r.hero).map(o=>`<tr><td>${o.t?'우':'좌'}</td><td>${esc(o.n)}</td><td>${Math.round(o.dealt).toLocaleString()}</td><td>${Math.round(o.taken).toLocaleString()}</td><td>${Math.round(o.healed).toLocaleString()}</td><td>${Math.round(o.surv*100)}%</td></tr>`).join('')}</table>
    ${simStatView(r.stats)}${simRefView(r.ref)}${simLogView(r.sample.log||[])}</div>`:'';
  return `<div class="m" style="margin-bottom:8px">왼쪽은 <b>내 추천·내 편성기·티어덱</b>을 골라 불러오고, 오른쪽은 <b>티어덱</b>을 불러온 뒤 <b>전법을 조금씩 바꿔</b> 비교합니다. 횟수는 <b>100회 고정</b>입니다. 피해 공식은 실제 게임과 완전히 같지 않은 근사치라 승률은 참고용입니다(BETA).</div>
  <div style="display:flex;gap:10px;flex-wrap:wrap">${simSide('L')}${simSide('R')}</div>
  <div class="bar"><label class="m">스탯 보정 + <input id="simup" class="sq" type="number" min="0" max="200" value="${SIMU.up}" style="width:70px">%</label><button class="sbtn on" onclick="simGo()">⚔ 시뮬레이션 실행 (${SIMRUNS}회)</button></div><p class="m">계산에 반영: 스탯 투자, 병종(기본·고급 특성·특수 정통), 병법(금인장 병법의 턴·확률·발동 후 효과 포함), 열전 인연(같은 부대에 필요한 수만큼 있을 때, 조건부 효과 포함), 이펙트, 특기(기본 옵션·절세무기 전용 옵션). 전열은 1번 장수, 후열은 2·3번 장수로 계산하고, 피신은 공격을 완전히 피하는 것으로 봅니다. 아직 계산하지 않는 것: 간계·설한·묘책(위협) 전용 옵션, 의지·신궁·침착, 정신 집중·치밀한 계획·완벽한 사격, 병종 간 상성 배율, 열전·금인장 병법 중 엔진에 없는 상태(위협·공포·포진·진영 보너스·반격 등)를 쓰는 효과, 돌 단계 능력치(효과 수치·규칙을 알려주시면 추가합니다). 근학·파로는 전투와 무관한 효과입니다.</p>${rs}`}

function dexView(){const b=(k,l)=>`<button type="button" class="sbtn ${DEXV===k?'on':''}" aria-pressed="${DEXV===k}" onclick="DEXV='${k}';draw()">${l}</button>`;return `<div class="bar" role="group" aria-label="도감 종류">${b('dogam','🧑 장수 도감')}${b('skdex','📜 전법 도감')}</div>${frame(DEXV)}`}
function mineBar(){const b=(k,l)=>`<button type="button" class="sbtn ${TAB===k?'on':''}" aria-pressed="${TAB===k}" onclick="setTab('${k}')">${l}</button>`;return `<div class="bar" role="group" aria-label="내 추천 메뉴">${b('mine','🃏 추천')}${b('build','🧩 편성기')}${b('market','🙋 편성대요청')}<span class="sp"></span><button type="button" class="sbtn" onclick="setTab('sim')">⚔ 시뮬레이션</button></div>`}
function draw(){
  if(WINMODE&&!ERR){drawWin();return}
  if(ERR){$('#app').innerHTML=`<div class="err"><h1>추천덱</h1><p>${esc(ERR)}</p></div>`;return}
  const q=s=>`?t=${encodeURIComponent(D.t)}&s=${s}`;
  const tb=(k,l,c)=>`<button class="tab ${c||''} ${TAB===k?'on':''}" onclick="setTab('${k}')">${l}</button>`;
  const NAME={dex:'도감',sim:'시뮬레이션',mine:'내 추천',board:'자유게시판',rank:'티어덱',build:'편성기',market:'편성대요청',strat:'지략가',equip:'장비',...FR};
  const NAV=[['mine','🃏','내 추천'],['rank','📊','티어덱'],['sim','⚔','시뮬레이션']],GRP=['mine','build','market'];
  const MORE=[['dex','📖 도감'],['board','💬 자유게시판'],['strat','🧠 지략가'],['equip','장비'],['chart','상성 차트'],['mx','상성표'],['ym','⚔ 연무'],['devg','개척 가이드']];
  const MICON={dex:'📖',board:'💬',strat:'🧠',equip:'🛡️',chart:'⚔️',mx:'🔢',ym:'🪖',devg:'🌱',sim:'🧪'};
  const inMore=MORE.some(m=>m[0]===TAB);
  const nav=`<nav class="mb">${NAV.map(n=>`<button class="${(n[0]==='mine'?GRP.includes(TAB):TAB===n[0])?'on':''}" onclick="MENU=false;setTab('${n[0]}')"><i>${n[1]}</i>${n[2]}</button>`).join('')}${MORE.map(m=>`<button class="x ${TAB===m[0]?'on':''}" onclick="MENU=false;setTab('${m[0]}')"><i>${MICON[m[0]]||'•'}</i>${m[1].replace(/^[^\s가-힣A-Za-z]+\s*/,'')}</button>`).join('')}<button class="mo ${inMore||MENU?'on':''}" onclick="toggleMenu()"><i>⋯</i>더보기</button></nav>`;
  const sheet=MENU?`<div class="mbg" onclick="if(event.target===this)toggleMenu()"><div class="msh"><h4>더보기</h4>${MORE.map(m=>`<button class="${TAB===m[0]?'on':''}" onclick="MENU=false;setTab('${m[0]}')">${m[1]}</button>`).join('')}</div></div>`:'';
  if(GCSKIN){const sl={3:'W1',5:'W2'}[D.season]||('시즌'+D.season),tool=GC_TOOLS.find(x=>x[0]===TAB),bk=gcBack();
    const chips=GC_TOOLS.map(x=>`<button type="button" class="${TAB===x[0]?'on':''}" aria-pressed="${TAB===x[0]}" onclick="MENU=false;setTab('${x[0]}')">${x[1]}</button>`).join('');
    const body=TAB==='dex'?dexView():TAB==='sim'?sim():TAB==='mine'?mine():TAB==='board'?board():TAB==='build'?`<div class="bwrap">${build()}</div>`:TAB==='market'?market():TAB==='strat'?strat():TAB==='rank'?rank():TAB==='equip'?equip():FR[TAB]?frame(TAB):rank();
    $('#app').innerHTML=`<header class="gc-top"><div class="gc-r1"><a class="gc-logo" href="${esc(bk)}"><b>덱 검색기</b><small>${esc(sl)}</small></a><span class="sp"></span>${acctSel()}<a class="gc-back" href="${esc(gcBack('#s7'))}">← 추천 페이지</a></div><nav class="gc-chips" aria-label="도구">${chips}</nav></header>
    <div class="gc-head"><div class="no">CHAPTER 07 · 도구</div><h2>${esc(TAB==='build'?'5부대 편성기':(tool?tool[1]:NAME[TAB]||''))}</h2><div class="orn"><span></span></div><p>${esc(tool?tool[2]:'')}</p></div>
    ${body}<footer class="gc-foot">덱 검색기 · ${esc(sl)} · <a href="${esc(bk)}">추천 페이지로 돌아가기</a></footer>`;return}
  $('#app').innerHTML=`<div class="ttl"><h1 title="${esc((D.who||'')+' 덱검색')}"><span class="ttn">${esc(D.who||'')}</span><span class="tts">덱검색</span></h1>${acctSel()}<button class="sbtn on dbtn" onclick="showDon()">☕ 후원</button></div>
  <div class="sbar"><span class="m">현재: <b>${esc(NAME[TAB]||'')}</b></span><span class="sp"></span>
  <a class="sbtn ${D.season===1?'on':''}" href="${q(1)}">시즌1</a><a class="sbtn ${D.season===2?'on':''}" href="${q(2)}">시즌2</a><a class="sbtn ${D.season===3?'on':''}" href="${q(3)}">W1</a></div>
  ${GRP.includes(TAB)?mineBar():''}${TAB==='dex'?dexView():TAB==='sim'?sim():TAB==='mine'?mine():TAB==='board'?board():TAB==='build'?`<div class="bwrap">${build()}</div>`:TAB==='market'?market():TAB==='strat'?strat():TAB==='rank'?rank():TAB==='equip'?equip():FR[TAB]?frame(TAB):rank()}${nav}${sheet}`}
{const qp=(location.search.match(/[?&]put=([^&]*)/)||[])[1];if(qp){try{const n=decodeURIComponent(qp.replace(/\+/g,' '));history.replaceState(null,'',location.pathname+location.search.replace(/[?&]put=[^&]*/,'').replace(/^&/,'?')+location.hash);if(((D.rank||{}).decks||[]).some(d=>d.name===n)){tierPut(n)}}catch(e){}}}      // 새 화면 티어덱의 '편성기에 담기'(?tab=build&put=덱 이름)
draw();
</script>
<link rel="stylesheet" href="/pg/pageguide.css"><script src="/pg/guides.js"></script><script src="/pg/pageguide.js" data-page="recotools" defer></script>
</body></html>'''


def render(data, err=None):
    """data(dict) 또는 err(문장)로 완성된 HTML 문자열을 만든다."""
    j = json.dumps(data or {"units": [], "rank": {"decks": [], "tacs": [], "syn": []}, "t": "", "season": 1, "who": "", "stone": ""}, ensure_ascii=False).replace("</", "<\\/")
    return TPL.replace("__DATA__", j).replace("__ERR__", json.dumps(err, ensure_ascii=False))
