#!/usr/bin/env python3
"""「GIP만 하는 일 20가지」 아래 '더보기 → 32개 홈 전체 상품 → 접기' 블록 생성.
출처: baroapp-kr/ops/growth24/products.py(각 홈 페이지 공개 가격 표기) + gipax-kr/pay/products.js(결제 센터 상품).
사용: python3 build.py <index.html> [...]  (GIP_ROOT 기본 /home/claude)"""
import os, re, sys, json, html, subprocess
ROOT = os.environ.get('GIP_ROOT', '/home/claude')
src = open(f'{ROOT}/baroapp-kr/ops/growth24/products.py', encoding='utf-8').read()
i = src.index('P = ['); ns = {}; exec(src[:src.index('\n]\n', i) + 3], ns); P = ns['P']
sh = open(f'{ROOT}/baroapp-kr/shared/gip-shared.js', encoding='utf-8').read()
j = sh.index('var FAM = '); FAM = json.loads(sh[j + 10:sh.index('];', j) + 1])
PAY = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.GIPAX_PAY.groups))", f'{ROOT}/gipax-kr/pay/products.js']))
MAP = {'GIP 지주': 0, '인텔코어': 1, '큐렌즈': 2, 'ALL-ACCESS': 3, '뉴스엔진': 4, '마이이북스토어': 5, '바로앱': 6, '핀게임': 7, '키즈머니': 8, '보조24': 9,
       '정책자금': 10, '나홀로사장': 11, '비즈오토': 12, 'GIP-AITX': 13, '에이전트빌드': 14, '콘텐츠팩토리': 15, '크리에이터스쿨': 16, 'K-메디투어': 17,
       '삶의 신호': 18, '뷰티수출관': 19, '다국어 영상': 20, '맡김AI': 21, 'GIP 보안관': 22, 'AI 웹스튜디오': 23}
PAYMAP = {'law': 25, 'tax': 26, 'insa': 27, 'baddon': 28, 'jodal': 29, 'safety': 31, 'guard': 22, 'mtg': 21}
def clean(t):
    t = t.replace('(신상품)', '').replace('24곳', '32곳')
    def par(m):
        cl = [c for c in m.group(1).split(', ') if not c.strip().startswith('모델은')]
        return '(' + ', '.join(cl) + ')' if cl else ''
    t = re.sub(r'\(([^()]*)\)', par, t)
    t = re.sub(r'\s*—\s*모델은.*$', '', t)
    return re.sub(r'\s{2,}', ' ', t).strip(' ,—')
groups = {k: [] for k in range(len(FAM))}
for home, name, kind, bill, price, label, memo in P:
    k = MAP.get(home)
    if k is None: continue
    groups[k].append((clean(name), clean(label), FAM[k][0]))
won = lambda n: format(n, ',') + '원'
for g in PAY:
    k = PAYMAP.get(g['id'])
    if k is None: continue
    if g['id'] == 'mtg': groups[k] = [x for x in groups[k] if '충전권' not in x[0]]
    for it in g['items']:
        groups[k].append((it['name'], '결제 ' + won(it['price']) + ('(부가세 포함)' if g['id'] in ('tax', 'insa', 'baddon', 'jodal', 'safety', 'guard') else ''), 'https://www.gipax.kr/pay/#' + it['id']))
total = sum(len(v) for v in groups.values())
e = html.escape
cards = []
for k, m in enumerate(FAM):
    rows = groups[k]
    body = ''.join(f'<li><a href="{e(u)}">{e(n)}</a><span>{e(l)}</span></li>' for n, l, u in rows) if rows else '<li class="free"><a href="' + e(m[0]) + '">무료로 이용</a><span>유료 상품 준비 중</span></li>'
    cards.append(f'<div class="pa-h"><h3><a href="{e(m[0])}">{e(m[3])}</a><small>{(str(len(rows)) + "개") if rows else "무료"}</small></h3><ul>{body}</ul></div>')
BLOCK = ('<!--gip-allprod-->'
 '<style>#gip-diff20 .pa-more{display:block;margin:16px auto 0;background:#1B2A6B;color:#FDE68A;border:0;border-radius:999px;padding:12px 22px;font-weight:900;font-size:15px;cursor:pointer;font-family:inherit}'
 '#gip-diff20 .pa-more:focus-visible,#gip-diff20 .pa-less:focus-visible{outline:3px solid #C2410C;outline-offset:3px}'
 '#gip-diff20 .pa-all{margin-top:18px;border-top:2px solid #1B2A6B;padding-top:16px}#gip-diff20 .pa-all[hidden]{display:none}'
 '#gip-diff20 .pa-t{margin:0 0 4px;font-size:clamp(18px,2.4vw,22px);color:#1B2A6B;font-weight:900;word-break:keep-all}#gip-diff20 .pa-s{margin:0 0 14px;font-size:13.5px;color:#64748B;line-height:1.6;word-break:keep-all}'
 '#gip-diff20 .pa-g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}#gip-diff20 .pa-h{background:#F6F8FC;border:1px solid #DCE3EE;border-left:4px solid #1B2A6B;border-radius:12px;padding:12px 14px;min-width:0}'
 '#gip-diff20 .pa-h h3{margin:0 0 8px;font-size:15.5px;display:flex;justify-content:space-between;gap:8px;align-items:baseline}#gip-diff20 .pa-h h3 a{color:#0F172A;text-decoration:none}#gip-diff20 .pa-h h3 small{font-size:12px;color:#C2410C;font-weight:800;white-space:nowrap}'
 '#gip-diff20 .pa-h ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}#gip-diff20 .pa-h li{display:flex;flex-direction:column;gap:1px;background:none;border:0;border-top:1px dashed #DCE3EE;border-radius:0;padding:6px 0 0}#gip-diff20 .pa-h li:first-child{border-top:0;padding-top:0}'
 '#gip-diff20 .pa-h li a{font-size:14px;font-weight:700;color:#1F4FD1;text-decoration:none;word-break:keep-all;overflow-wrap:anywhere}#gip-diff20 .pa-h li span{font-size:12.5px;color:#475569;line-height:1.5;overflow-wrap:anywhere}'
 '#gip-diff20 .pa-less{display:block;margin:16px auto 0;background:#fff;color:#1B2A6B;border:2px solid #1B2A6B;border-radius:999px;padding:10px 22px;font-weight:900;font-size:14.5px;cursor:pointer;font-family:inherit}'
 '@media(max-width:1000px){#gip-diff20 .pa-g{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){#gip-diff20 .pa-g{grid-template-columns:1fr}}@media print{#gip-diff20 .pa-all[hidden]{display:block}#gip-diff20 .pa-more,#gip-diff20 .pa-less{display:none}}</style>'
 f'<button type="button" class="pa-more" id="pa-more" aria-expanded="false" aria-controls="pa-all">더보기 — 32개 홈 전체 상품 {total}개</button>'
 f'<div class="pa-all" id="pa-all" hidden><p class="pa-t">GIP 32개 홈 전체 상품</p><p class="pa-s">홈 이름을 누르면 해당 홈으로, 상품 이름을 누르면 상품 안내·결제 화면으로 갑니다. 가격은 각 홈에 공개된 표기 기준이며, 결제 금액은 결제 센터 표기 기준입니다.</p>'
 f'<div class="pa-g">{"".join(cards)}</div><button type="button" class="pa-less" id="pa-less" aria-controls="pa-all">접기</button></div>'
 '<script>(function(){var m=document.getElementById("pa-more"),a=document.getElementById("pa-all"),l=document.getElementById("pa-less");if(!m||!a||!l)return;'
 'function set(o){a.hidden=!o;m.setAttribute("aria-expanded",o?"true":"false");m.textContent=o?"전체 상품 접기":"더보기 — 32개 홈 전체 상품 ' + str(total) + '개";}'
 'm.addEventListener("click",function(){set(a.hidden)});l.addEventListener("click",function(){set(false);m.scrollIntoView({block:"center"});m.focus({preventScroll:true})});})();</script>'
 '<!--/gip-allprod-->')
for p in sys.argv[1:]:
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'<!--gip-allprod-->.*?<!--/gip-allprod-->', '', s, flags=re.S)
    t = s.index('GIP만 하는 일 20가지'); a = s.rfind('<section', 0, t); sid = re.search(r'id="([^"]+)"', s[a:a + 200]).group(1)
    o = s.index('</ol>', t) + 5
    s = s[:o] + BLOCK.replace('#gip-diff20', '#' + sid) + s[o:]
    open(p, 'w', encoding='utf-8').write(s)
    print(p, 'ok', total)
