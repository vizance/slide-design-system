#!/usr/bin/env python3
"""把 modules.json、themes.json、slides/*.html、slides.css、site.css 組成 index.html。用法：python3 build.py"""
import json, re, html, pathlib
R = pathlib.Path(__file__).parent
D = json.loads((R / "modules.json").read_text())
TH = json.loads((R / "themes.json").read_text())
E = html.escape

def scope(css):
    """投影片樣式只作用在 .sl 裡，不影響文件頁"""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip()
        if sel == ":root": out.append(f":root{{{body}}}"); continue
        names = [".sl" if s.strip() == "body" else ".sl .s" if s.strip() == "section" else ".sl .s" + s.strip() if s.strip() in (".cover", ".chap") else ".sl " + s.strip() for s in sel.split(",")]
        out.append(",".join(names) + "{" + body + "}")
    return "\n".join(out)

def slide(code):
    """Slides 的原始碼 → 網頁看得到的縮圖"""
    h = (R / "slides" / f"{code}.html").read_text().strip()
    def poly(m):
        return 'style="clip-path:polygon(' + ",".join(f"{x}% {y}%" for x, y in re.findall(r"[ML](\S+) (\S+)", m.group(1))) + ')"'
    h = re.sub(r'outline="([^"]+)"', poly, h)
    h = re.sub(r'(stroke|fill)="#007A78"', r'style="\1:var(--main)"', h).replace("#007A78", "var(--main)")   # 圖裡寫死的主色也跟著配色換
    h = re.sub(r'<img class="([^"]+)" alt="([^"]*)">', r'<div class="\1 ph"><span>\2</span></div>', h)
    h = re.sub(r"<section([^>]*?)>", lambda m: '<div class="s ' + (re.search(r'class="([^"]*)"', m.group(1)) or ["", ""])[1] + '">', h).replace("</section>", "</div>")
    h = re.sub(r"<(/?)h[1-3]\b", r"<\1div", h)
    h = re.sub(r' (data-[a-z]+(="[^"]*")?|lang="[^"]*")', "", h).replace(" fragment", "")
    return f'<div class="sl" aria-hidden="true">{h}</div>'

def fig(code, name, body, extra=""):
    return f'''<figure class="v" id="{code}">
<div class="pic">{slide(code)}<button type="button" data-zoom="{code}" aria-label="放大 {code} {E(name)}"></button></div>
<figcaption><p class="v-t"><b>{code}</b>{E(name)}{extra}</p>{body}</figcaption></figure>'''

M = {m["id"]: m for m in D["modules"]}
VS = lambda m: [v for c in m["clusters"] for v in c["variants"]]
n_var = sum(len(VS(m)) for m in D["modules"])
links = lambda cls: "".join((f"<p>{E(g['name'])}</p>" if cls else "") + "".join(f'<a{cls} href="#{i}"><b>{i}</b>{E(M[i]["name"])}</a>' for i in g["modules"]) for g in D["groups"])
head = [("find", "我想要……"), ("all", "全部版型"), ("theme", "三套配色")]
tail = [("standard", "搶眼的標準"), ("align", "對齊的標準"), ("spec", "顏色和字級")]
rule = lambda t: "".join(f'<a class="i" href="#{a}">{b}</a>' for a, b in t)
flat = lambda t: "".join(f'<a href="#{a}">{b}</a>' for a, b in t)

def module(m):
    i = m["id"]
    body = "\n".join(f'<h3 class="clu">{E(c["name"])}</h3>\n<div class="grid">' + "\n".join(fig(f'{i}.{v["id"]}', v["name"], f'<p>{E(v["when"])}</p><p class="hint2">{E(v["tip"])}</p>', '<span class="n">提案</span>' if v.get("draft") else "") for v in c["variants"]) + "</div>" for c in m["clusters"])
    return f'''<section class="b" id="{i}">
<div class="mod-h"><b>{i}</b><h2>{E(m["name"])} <small>{m["en"]}，變形代號 {m["letter"]}</small></h2></div>
<dl class="mod-d"><div><dt>做什麼</dt><dd>{E(m["what"])}</dd></div><div><dt>什麼時候用</dt><dd>{E(m["when"])}</dd></div><div><dt>什麼時候換別的</dt><dd>{E(m["avoid"])}</dd></div></dl>
{body}</section>'''

mods = [module(M[i]) for g in D["groups"] for i in g["modules"]]
index = "".join(f'<h3 class="clu">{E(g["name"])}</h3><div class="idx">' + "".join(f'<div class="idx-m"><a class="idx-h" href="#{i}"><b>{i}</b>{E(M[i]["name"])}</a><dl>' + "".join(f'<dt>{E(c["name"])}</dt><dd>' + "".join(f'<a href="#{i}.{v["id"]}"><b>{v["id"]}</b>{E(v["name"])}</a>' for v in c["variants"]) + "</dd>" for c in M[i]["clusters"]) + "</dl></div>" for i in g["modules"]) + "</div>" for g in D["groups"])
intents = "".join(f'<a href="#{c}"><span>{E(t)}</span><b>{c}</b></a>' for t, c in D["intents"])
swap = lambda cls: f'<div class="swap {cls}" role="group" aria-label="切換配色">' + "".join(f'<button type="button" data-c="{t["id"]}" aria-pressed="false"><i style="background:{t["main"]}"></i>{E(t["for"])}</button>' for t in TH) + "</div>"
demo = lambda t, c: slide(c).replace("這裡放課程名稱", t["title"]).replace("副標題或上課時間", t["sub"]).replace("課程名稱｜", t["title"] + "｜")
trio = "".join(f'<div class="trio-c" data-theme="{t["id"]}"><h3><i></i>{E(t["for"])}<small>{t["name"]}</small></h3><p>{E(t["topics"])}</p>' + "".join(f'<figure><div class="pic">{demo(t, c)}<button type="button" data-zoom="{c}" aria-label="放大{t["name"]}的 {c}"></button></div><figcaption class="v-t" hidden><b>{c}</b>{t["name"]}</figcaption></figure>' for c in ("M11.T1", "M01.S2", "M02.L2", "M04.V1", "M11.T3")) + "</div>" for t in TH)
chip = lambda t, s: f'<span class="chip" style="{s}">{t}</span>'
L2 = slide("M02.L2")
FIVE = re.sub(r'<div class="rows">.*?</div>\n</div>', '<div class="rows five">' + "".join(f'<div class="row"><p class="num">{i}</p><p class="lab">{t}</p></div>' for i, t in enumerate(["先定目標", "寄出會議通知和資料", "開會", "整理會議紀錄", "追蹤待辦"], 1)) + "</div>", slide("M02.L1"), flags=re.S).replace("一場好的會議，有", "開一場會，要做").replace("3 個條件", "5 件事")
LINE = FIVE.replace('<p class="foot">', '<i class="guide" style="left:%spx"></i><p class="foot">')
SW = [("var(--main)", "主色 main", "綠、紫、藍其中一種。外框、標題重點字、現在講的這一項"), ("var(--tint)", "淺色 tint", "整份材料的底色：原文、指令、表格、範例"), ("var(--main-soft)", "中間色 main-soft", "表格標題列、課程大綱的連接線、照片空位"), ("#F3C000", "黃 yellow", "這一頁最要看的地方，只當底色，配黑字"), ("#111111", "黑 ink", "文字、圖示、外框、箭頭，還有整組一樣重要時的編號"), ("#5F5F5F", "深灰 gray-text", "副標、補充說明、頁尾"), ("#E6E6E6", "淺灰 off", "退後的編號和框"), ("#767676", "中灰 off-text", "退後的文字")]
HEX = "".join(f'<tr data-theme="{t["id"]}"><td>{E(t["for"])}</td>' + "".join(f'<td><i class="dot" style="background:{t[k]}"></i>{t[k]}</td>' for k in ("main", "soft", "tint")) + "</tr>" for t in TH)
TY = [(132, "大字", "封面、提問、換你練習"), (104, "章節", "章節頁、過場句"), (72, "標題", "每頁標題，一行寫完"), (52, "內文", "清單、卡片、表格"), (44, "說明", "卡片裡的第二行"), (36, "標籤", "時間、代號"), (32, "小字", "只有課程大綱的兩行說明"), (24, "頁尾", "左下角課程名稱")]

page = f'''<!doctype html>
<html lang="zh-Hant" data-theme="green">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>朱騏簡報設計系統</title>
<meta name="description" content="{len(M)} 個模組、{n_var} 種版型，附編號、使用時機和樣式。">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23007A78'/%3E%3Crect x='7' y='9' width='18' height='14' fill='%23fff'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&amp;display=swap">
<style>
{(R / "site.css").read_text()}
{scope((R / "slides.css").read_text())}
{"".join(f'[data-theme={t["id"]}]{{--main:{t["main"]};--main-soft:{t["soft"]};--tint:{t["tint"]}}}' for t in TH)}
</style>
<script>(()=>{{const k={json.dumps([t["id"] for t in TH])},q=new URLSearchParams(location.search).get('c');let c=q;if(!k.includes(c))try{{c=localStorage.getItem('c')}}catch(e){{}}document.documentElement.dataset.theme=k.includes(c)?c:k[0]}})()</script>
</head>
<body>
<a class="skip" href="#main">跳到內容</a>
<details class="menu"><summary>目錄</summary><nav aria-label="目錄">{flat(head)}{links("")}{flat(tail)}</nav></details>
<div class="app">
<nav class="toc" aria-label="目錄"><a class="toc-h" href="#main">朱騏簡報設計系統</a>{swap("side")}{rule(head)}{links(' class="i"')}<p>規則</p>{rule(tail)}</nav>
<main id="main">
<div class="hero">
<div><h1>朱騏簡報設計系統</h1><p class="lead">一共 {len(M)} 個模組、{n_var} 種版型。做簡報時先想這一頁要幫學員做到什麼，再挑一個編號。討論簡報時直接講編號就好，例如「這一頁用 M02.L2」。</p>{swap("top")}<p class="upd">最近更新：{D["updated"]}</p></div>
<div class="code"><div class="code-b" aria-label="M01.S2"><span>M01</span><i>.</i><span>S2</span></div>
<dl><dt>M01</dt><dd>模組，這一種版型在做什麼。M01 是步驟。</dd><dt>S2</dt><dd>變形，同一個模組的第 2 種樣子。字母取自模組的英文，S 是 Step，L 是 List。</dd></dl></div>
</div>
<section class="b" id="find"><h2>我想要……</h2><p class="sub">點一下就會跳到那個版型。編號給了就不會換，以後新增的變形接在最後面。</p><div class="want">{intents}</div></section>
<section class="b" id="all"><div class="mod-h"><h2>全部版型</h2></div><p class="sub">先看你在台上想做什麼，再看小類，最後挑編號。</p>{index}</section>
<section class="b" id="theme"><div class="mod-h"><h2>三套配色</h2></div><p class="sub">版型都一樣，只有主色跟著課程主題換。用目錄上面的按鈕，可以把整個網頁換成另一種顏色。</p>
<div class="trio3">{trio}</div>
<ol class="rules"><li>一份簡報只用一種主色，不在同一份裡混用。</li><li>主題混在一起時，看課程名稱主要在講什麼。例如「用 AI 寫電子報」的主角是 AI，就用紫色。</li><li>黃色、黑色和灰色，三套都一樣。</li></ol></section>
{"".join(mods)}
<section class="b" id="standard"><div class="mod-h"><h2>搶眼的標準</h2></div>
<p class="sub">一頁只能有一個最搶眼的地方，學員才知道眼睛要放哪裡。其他東西依重要程度分成 4 級。</p>
<table class="lv"><thead><tr><th>等級</th><th>樣子</th><th>用在哪裡</th><th>數量</th></tr></thead><tbody>
<tr><td>1. 主角</td><td>{chip("主色底白字", "background:var(--main);color:#fff")}{chip("黃底黑字", "background:#F3C000")}</td><td>現在講的這一項，或這一頁最要看的地方</td><td>一頁最多 1 個</td></tr>
<tr><td>2. 重點字</td><td>{chip("主色的字", "color:var(--main);padding-left:0")}</td><td>最關鍵的幾個字，或要學員填的地方</td><td>標題裡最多 1 段</td></tr>
<tr><td>3. 一般</td><td>{chip("白底黑框", "box-shadow:inset 0 0 0 3px #111")}{chip("整組同色的編號", "background:#111;color:#fff")}</td><td>一樣重要的內容。整組編號全黑或全主色，不混在一起</td><td>不限，但要整組一樣</td></tr>
<tr><td>4. 退後</td><td>{chip("灰框灰字", "box-shadow:inset 0 0 0 3px #E6E6E6;color:#767676")}</td><td>講過的，或還沒講到的</td><td>其他全部</td></tr>
</tbody></table>
<ol class="rules"><li>整組一樣重要時，全部用同一種樣子。</li><li>講到其中一項時，只有它有顏色，其他退成灰色。灰色的字還是要讀得到。</li><li>黑底和主色底不放在同一頁。兩個都很重，學員會不知道先看哪個。</li><li>黃色一頁最多一塊。時間長條和課程大綱例外，那裡的黃色用來看時間。</li></ol>
<h3 style="margin-top:48px">框和底色，各代表一件事</h3>
<table class="lv"><thead><tr><th>樣子</th><th>代表什麼</th><th>用在哪裡</th></tr></thead><tbody>
<tr><td>{chip("黑框", "box-shadow:inset 0 0 0 3px #111")}</td><td>一項一項，都一樣重要</td><td>清單、步驟卡、重點卡、圖解</td></tr>
<tr><td>{chip("主色框", "box-shadow:inset 0 0 0 4px var(--main);color:var(--main)")}</td><td>現在要看，或現在要做的那一項</td><td>講到第幾步、可以照做的寫法、活動的題目</td></tr>
<tr><td>{chip("淺色底，不加框", "background:var(--tint)")}</td><td>一整份要讀的材料</td><td>原文、指令、表格、範例</td></tr>
</tbody></table>
<ol class="rules"><li>一項只框一次。名詞加了框，旁邊的說明就不加。</li><li>黑框一律 4px，正在講的那一項用 6px 主色框。</li><li>上下兩個框至少隔 24px，不然兩條線會黏在一起。</li></ol>
<h3 style="margin-top:48px">瞇眼看，就知道哪裡最搶眼</h3>
<p class="sub">把畫面弄模糊，還看得出來的那一塊就是最搶眼的地方。上一版最黑的是 1 和 3，可是正在講的是 2。</p>
<div class="cmp">
<figure><div class="pic was">{L2}</div><figcaption><b>上一版</b>：黑色和主色一起搶</figcaption></figure>
<figure><div class="pic">{L2}</div><figcaption><b>現在</b>：只有正在講的那一項有顏色</figcaption></figure>
<figure class="blur"><div class="pic was">{L2}</div><figcaption>上一版，瞇眼看</figcaption></figure>
<figure class="blur"><div class="pic">{L2}</div><figcaption>現在，瞇眼看</figcaption></figure>
</div>
<h3 style="margin-top:48px">這些標準從哪裡來</h3>
<ul class="src">
<li>正在進行的那一步要最明顯，還沒到的要最不明顯，但文字仍要看得清楚：<a href="https://designsystem.digital.gov/components/step-indicator/">美國政府設計系統的步驟元件</a></li>
<li>步驟元件只把小圖示和連接線上色，整列文字維持一樣的顏色：<a href="https://www.carbondesignsystem.com/components/progress-indicator/style">IBM Carbon</a></li>
<li>目前段落用粗黑字或色塊，其他段落用灰色，學員半秒內就要看得出來：<a href="https://ocor.ai/blog/agenda-slide-powerpoint">議程頁的做法</a></li>
<li>重點不夠明顯時，先把旁邊的東西變淡：<a href="https://dev.to/karsvaniersel/ui-ux-design-tips-emphasize-by-de-emphasizing-13b4">用變淡來強調</a></li>
<li>每個東西都強調，就等於沒有強調。可以用瞇眼的方式檢查：<a href="https://www.nngroup.com/articles/visual-hierarchy-ux-definition/">Nielsen Norman Group</a></li>
<li>一頁避免標示好幾個重點：<a href="https://primer.github.io/presentations/design-guidelines/text/">GitHub 的簡報規範</a></li>
</ul>
<p class="sub">分成 4 級、黑色和主色不同頁，是照這些做法和朱騏自己的講義訂出來的規則。</p>
</section>
<section class="b" id="align"><div class="mod-h"><h2>對齊的標準</h2></div>
<p class="sub">清單裡的每一句話長短不同。每一行都各自置中，開頭就會忽左忽右。讓開頭排在同一條線上，學員由上往下掃一眼就能讀完。</p>
<div class="cmp">
<figure><div class="pic ctr">{FIVE}</div><figcaption><b>每一行各自置中</b>：開頭的位置一直在變</figcaption></figure>
<figure><div class="pic">{LINE % 744}</div><figcaption><b>現在</b>：開頭排在同一條線，整組放在正中間</figcaption></figure>
</div>
<ol class="rules"><li>單獨一、兩行的字置中，例如標題、提問、圖示下面的字。</li><li>上下排在一起的字，從同一條線開始，例如清單、表格的每一欄，和三行以上的句子。</li><li>框跟著最長的那一句縮放，左右留一樣寬，再把整組放到畫面正中間。</li><li>活動頁、封面和章節頁整頁靠左，標題和內容都從左邊開始。</li></ol>
<h3 style="margin-top:48px">這些標準從哪裡來</h3>
<ul class="src">
<li>標題和短句可以置中。一整段字置中會變難讀，因為左右兩邊都不整齊：<a href="https://practicaltypography.com/centered-text.html">Practical Typography</a></li>
<li>簡報裡的清單適合靠左，短句和標題適合置中，同一組字的對齊要一致：<a href="https://presentationload.com/blogs/blog/text-alignment-on-ppt-slides">PresentationLoad</a></li>
<li>置中的文字，每一行開頭的位置都在變，掃讀會比較吃力：<a href="https://www.k-state.edu/webservices/cms/best-practices/text-flush-left.html">堪薩斯州立大學的網頁規範</a></li>
<li>東西對齊之後，會出現一條看不見的線，把畫面上的東西連在一起：<a href="https://www.macworld.com/article/1142984/designtipsali.html">Macworld</a></li>
</ul>
<p class="sub">「框跟著最長的那一句縮放」來自朱騏自己的講義，他以前的清單框都縮得很窄。</p>
</section>
<section class="b" id="spec"><div class="mod-h"><h2>顏色和字級</h2></div>
<p class="sub">畫面是 1920 × 1080。左右各留 128px，標題固定在同一個高度，內容都放在標題下面同一塊區域。</p>
<div class="sw">{"".join(f'<div><i style="background:{c}"></i><b>{n}</b><br>{"跟著配色換" if "var" in c else c}<br>{E(u)}</div>' for c, n, u in SW)}</div>
<h3 style="margin-top:48px">三套主色的色號</h3>
<table class="lv hex"><thead><tr><th>主題</th><th>主色</th><th>中間色</th><th>淺色</th></tr></thead><tbody>{HEX}</tbody></table>
<h3 style="margin-top:48px">字級只有 8 種，放不下就拆頁</h3>
<ul class="ty">{"".join(f'<li><b>{s}</b><span style="font-size:{s * .42:.0f}px">{n}</span><small>{E(u)}</small></li>' for s, n, u in TY)}</ul>
</section>
</main></div>
<dialog aria-label="放大版型"><div class="dlg-b"><p></p><button type="button">關閉</button></div><div class="dlg-s"></div></dialog>
<script>
const ro=new ResizeObserver(es=>es.forEach(e=>e.target.style.setProperty('--k',e.contentRect.width/1920)));
document.querySelectorAll('.sl').forEach(e=>ro.observe(e));
const d=document.querySelector('dialog'),ds=d.querySelector('.dlg-s');
document.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>{{const f=b.closest('figure');ds.replaceChildren(f.querySelector('.sl').cloneNode(true));d.dataset.theme=b.closest('[data-theme]').dataset.theme;ro.observe(ds.firstChild);d.querySelector('p').innerHTML=f.querySelector('.v-t').innerHTML;d.showModal()}});
d.querySelector('button').onclick=()=>d.close();
d.onclick=e=>{{if(e.target===d)d.close()}};
const io=new IntersectionObserver(es=>es.forEach(e=>{{if(e.isIntersecting){{document.querySelectorAll('.toc [aria-current]').forEach(a=>a.removeAttribute('aria-current'));const a=document.querySelector('.toc a.i[href="#'+e.target.id+'"]');if(a)a.setAttribute('aria-current','true')}}}}),{{rootMargin:'-10% 0px -80% 0px'}});
document.querySelectorAll('main section.b').forEach(s=>io.observe(s));
const root=document.documentElement,sw=document.querySelectorAll('[data-c]'),paint=()=>sw.forEach(b=>b.setAttribute('aria-pressed',b.dataset.c===root.dataset.theme));
sw.forEach(b=>b.onclick=()=>{{root.dataset.theme=b.dataset.c;paint();try{{localStorage.setItem('c',b.dataset.c)}}catch(e){{}}const u=new URL(location);u.searchParams.set('c',b.dataset.c);history.replaceState(null,'',u)}});paint();
document.querySelectorAll('.menu a').forEach(a=>a.onclick=()=>a.closest('details').open=false);
</script>
</body>
</html>
'''
(R / "index.html").write_text(page)
print(f"index.html：{len(M)} 個模組、{n_var} 種版型、{len(TH)} 套配色，{len(page.encode()) // 1024} KB")
