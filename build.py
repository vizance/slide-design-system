#!/usr/bin/env python3
"""把 modules.json、themes.json、slides/*.html、slides.css、site.css、site.js 組成 index.html。用法：python3 build.py"""
import collections, json, re, html, pathlib
R = pathlib.Path(__file__).parent
D = json.loads((R / "modules.json").read_text())
TH = json.loads((R / "themes.json").read_text())
COURSE, LINE = [t for t in TH if t["id"] != "line"], next(t for t in TH if t["id"] == "line")   # 課程簡報的配色、講 YouTube 影片的極簡線條
E = html.escape

def scope(css):
    """投影片樣式只作用在 .sl 裡，不影響文件頁"""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip()
        if sel == ":root": out.append(f":root{{{body}}}"); continue
        names = [".sl" if s.strip() == "body" else ".sl .s" if s.strip() == "section" else ".sl .s" + s.strip() if s.strip() in (".cover", ".chap", ".ln") else ".sl " + s.strip() for s in sel.split(",")]
        out.append(",".join(names) + "{" + body + "}")
    return "\n".join(out)

key = lambda code: code.replace(" ", "")   # 檔名和網址用的編號：步驟 5A → 步驟5A

def slide(code):
    """Slides 的原始碼 → 網頁看得到的縮圖"""
    h = (R / "slides" / f"{key(code)}.html").read_text().strip()
    def poly(m):
        return 'style="clip-path:polygon(' + ",".join(f"{x}% {y}%" for x, y in re.findall(r"[ML](\S+) (\S+)", m.group(1))) + ')"'
    h = re.sub(r'outline="([^"]+)"', poly, h)
    h = re.sub(r'style="([^"]*)"([^>]*?) style="([^"]*)"', r'style="\1;\3"\2', h)   # 本來就有 style 的形狀，合併成一個
    h = re.sub(r'(stroke|fill)="#007A78"', r'style="\1:var(--main)"', h).replace("#007A78", "var(--main)")   # 圖裡寫死的主色也跟著配色換
    h = re.sub(r'<img class="([^"]+)" alt="([^"]*)">', r'<div class="\1 ph"><span>\2</span></div>', h)
    h = re.sub(r"<section([^>]*?)>", lambda m: '<div class="s ' + (re.search(r'class="([^"]*)"', m.group(1)) or ["", ""])[1] + '">', h).replace("</section>", "</div>")
    h = re.sub(r"<(/?)h[1-3]\b", r"<\1div", h)
    h = re.sub(r' (data-[a-z]+(="[^"]*")?|lang="[^"]*")', "", h).replace(" fragment", "")
    return f'<div class="sl" aria-hidden="true">{h}</div>'

M = {m["name"]: m for m in D["types"]}
VS = lambda m: [v for c in m["sets"] for v in c["items"]]
n_var = sum(len(VS(m)) for m in M.values())
num = lambda c: re.match(r"\d", c["name"])[0]   # 「5 步」→ 5

# 左邊的選單：外層是大類，大類裡用空白隔成幾小群。一群最多 4 個，再多就會看不完
MENU = [(g["name"], g["sets"]) for g in D["groups"]]
LINES = [i for g in D["groups"] if g.get("style") == "line" for c in g["sets"] for i in c]   # 極簡線條的類型。這幾頁有自己的選單和首頁
n_line = sum(len(VS(M[i])) for i in LINES)
BIG = {i: n for n, cs in MENU for c in cs for i in c}   # 搜尋「互動法」也找得到
RULES = [("theme", "配色總覽"), ("standard", "重點層級"), ("align", "版面位置"), ("spec", "字級級距")]
LINE_RULES = [("lines", "線和顏色的意思"), ("camera", "人像和字級")]
for name, items in [(n, c) for n, cs in MENU for c in cs] + [(f'{m["name"]} {c["name"]}', c["items"]) for m in M.values() for c in m["sets"]]:
    if len(items) > 4: raise SystemExit(f"「{name}」有一群放了 {len(items)} 個，最多 4 個，請再分一群")
if sorted(M) != sorted(i for _, cs in MENU for c in cs for i in c): raise SystemExit("有類型沒有分到大類，或分了兩次")
for m in M.values():
    for c in m["sets"]:
        for v in c["items"]:
            if m.get("count") and v["code"][0] != num(c): raise SystemExit(f'{m["name"]} {v["code"]} 放在「{c["name"]}」，編號的數字對不上')
ALL = [f'{m["name"]} {v["code"]}' for m in M.values() for v in VS(m) + m.get("states", [])]
if len(ALL) != len(set(ALL)): raise SystemExit("有編號重複了")

item = lambda i, n, c="": f'<li><a href="#{i}">{E(n)}' + (f"<small>{c}</small>" if c else "") + "</a></li>"
rule_items, line_items = "".join(item(*x) for x in RULES), "".join(item(*x) for x in LINE_RULES)
def menu(line):
    """左邊的選單有兩份，照現在看的是課程簡報還是極簡線條換"""
    top, rules = ("line", line_items) if line else ("home", rule_items)
    return f'<div data-side="{"line" if line else "course"}"><ul><li><a href="#{top}">全部版型</a></li></ul>' + "".join(f"<h2>{E(n)}</h2>" + "".join("<ul>" + "".join(item(i, i) for i in c) + "</ul>" for c in cs) for n, cs in MENU if (cs[0][0] in LINES) == line) + f"<h2>設計規則</h2><ul>{rules}</ul></div>"
side = menu(False) + menu(True)

def fig(m, v):
    """一個版型：圖、編號、什麼時候用。製作時注意的事，放大才看得到"""
    code = f'{m["name"]} {v["code"]}'; draft = '<span class="n">提案</span>' if v.get("draft") else ""
    return f'''<figure class="v" id="{key(code)}"><div class="pic">{slide(code)}<button type="button" data-zoom aria-label="放大 {code} {E(v["name"])}"></button></div>
<figcaption><p class="v-t"><b>{code}</b>{E(v["name"])}{draft}</p><p>{E(v["when"])}</p><p hidden>{E(v["tip"])}</p></figcaption></figure>'''

NAMES = "|".join(M)
def link(t):
    """說明裡提到的「重點」和「重點 3A」變成連結"""
    t = re.sub(rf"(?<!「)({NAMES}) (\d?[A-Z])( 進度| 回顧)?", lambda x: f'<a href="#{key(x[0])}">{x[0]}</a>', E(t))
    return re.sub(rf"「({NAMES})」", r'「<a href="#\1">\1</a>」', t)

def module(m):
    """一個類型的全部版型放在同一頁。要數的類型照「有幾個」分段，其他類型超過 4 個才分小標題"""
    i, cs, count = m["name"], m["sets"], m.get("count")
    figs = lambda vs: "\n".join(fig(m, v) for v in vs)
    sub = lambda c: f'<h3 id="{i}{num(c)}">{E(c["name"])}</h3>' if count else f'<h3>{E(c["name"])}</h3>'
    body = "".join(f'{sub(c)}<div class="grid {"four" if count or max(len(x["items"]) for x in cs) > 3 else "three"}">{figs(c["items"])}</div>' for c in cs) if count or len(VS(m)) > 4 else f'<div class="grid">{figs(VS(m))}</div>'
    if m.get("states"): body += f'<h3 id="{i}進度">講到第幾個、講完回顧</h3><p class="sub">同一款版型換個樣子，編號後面加「進度」或「回顧」。</p><div class="grid four">{figs(m["states"])}</div>'
    jump = f'<nav class="jump" aria-label="跳到數量"><span>有幾{re.sub(r"[0-9 ]|以上", "", cs[0]["name"])}？</span>' + "".join(f'<a href="#{i}{num(c)}">{E(c["name"])}</a>' for c in cs) + (f'<a href="#{i}進度">進度、回顧</a>' if m.get("states") else "") + "</nav>" if count else ""
    return f'''<section class="view mod" id="{i}"{' data-style="line"' if i in LINES else ""}><h2>{E(i)}</h2>
<dl class="fit"><div><dt>適合</dt><dd>{link(m["when"])}</dd></div><div><dt>不適合</dt><dd>{link(m["avoid"])}</dd></div></dl>
{jump}{body}</section>'''

span = lambda m: f'{num(m["sets"][0])} 到 {num(m["sets"][-1])} {re.sub(r"[0-9 ]|以上", "", m["sets"][0]["name"])}' if m.get("count") else ""
tile = lambda i: f'<a class="tile" href="#{i}"><span class="pic">{slide(f"""{i} {M[i]["thumb"]}""")}</span><span class="tile-n">{i}<small>{span(M[i])}</small></span></a>'
home = "".join(f'<section class="set n{sum(map(len, cs))}"><h2>{E(n)}</h2><div class="tiles">{"".join(tile(i) for c in cs for i in c)}</div></section>' for n, cs in MENU if cs[0][0] not in LINES)
line_home = "".join(tile(i) for i in LINES)
mods = "\n".join(module(m) for m in M.values())

# 搜尋用的資料：編號、名稱、使用時機、其他說明、也算編號的寫法（沒空格的、舊的）。最前面放類型和「5 步」這種，讓人先到那一頁
say = {}
for t, c in D["intents"]: say.setdefault(c, []).append(t)
if set(say) - set(ALL): raise SystemExit(f"intents 裡有找不到的編號：{set(say) - set(ALL)}")
find = [[i, "全部版型", m["what"], "", ""] for i, m in M.items()]
find += [[f"{i} {num(c)}", c["name"], "、".join(v["name"] for v in c["items"]), "", key(f'{i}{num(c)} {c["name"]}') + " " + key(c["name"])] for i, m in M.items() if m.get("count") for c in m["sets"]]
find += [[f'{i} {v["code"]}', v["name"], v["when"], " ".join([c["name"], BIG[i], v["tip"], *say.get(f'{i} {v["code"]}', [])]), f'{i}{key(v["code"])} {key(c["name"])} {v.get("old", "")}'] for i, m in M.items() for c in m["sets"] + [{"name": "", "items": m.get("states", [])}] for v in c["items"]]
old = {v["old"]: key(f'{i} {v["code"]}') for i, m in M.items() for v in VS(m) + m.get("states", []) if "old" in v}   # 以前的網址 #M02.L2 也要到得了
for a in sorted({k[:3] for k in old}): old[a] = collections.Counter(re.match(NAMES, x)[0] for k, x in old.items() if k[:4] == a + ".").most_common(1)[0][0]
data = json.dumps({"find": find, "old": old}, ensure_ascii=False).replace("</", "<\\/")

swap = '<div class="swap" role="group" aria-label="切換配色">' + "".join(f'<button type="button" data-c="{t["id"]}" aria-pressed="false"><i style="background:{t["main"]}"></i>{E(t["for"])}</button>' for t in COURSE) + f'<button type="button" data-c="line" aria-pressed="false"><i class="o"></i>{E(LINE["for"])}</button></div>'
fold = lambda t, body: f'<details class="fold"><summary>{t}</summary>{body}</details>'
demo = lambda t, c: slide(c).replace("這裡放課程名稱", t["title"]).replace("副標題或上課時間", t["sub"]).replace("課程名稱｜", t["title"] + "｜")
trio = "".join(f'<div class="trio-c" data-theme="{t["id"]}"><h3><i></i>{E(t["for"])}<small>{t["name"]}</small></h3><p>{E(t["topics"])}</p>' + "".join(f'<figure><div class="pic">{demo(t, c)}</div></figure>' for c in ("轉場 A", "重點 3B 進度")) + "</div>" for t in COURSE)
chip = lambda t, s: f'<span class="chip" style="{s}">{t}</span>'
L2 = slide("重點 3B 進度")
FIVE = re.sub(r'<div class="rows">.*?</div>\n</div>', '<div class="rows five">' + "".join(f'<div class="row"><p class="num">{i}</p><p class="lab">{t}</p></div>' for i, t in enumerate(["先定目標", "寄出會議通知和資料", "開會", "整理會議紀錄", "追蹤待辦"], 1)) + "</div>", slide("重點 3B"), flags=re.S).replace("一場好的會議，有", "開一場會，要做").replace("3 個條件", "5 件事")
LINE = FIVE.replace('<p class="foot">', '<i class="guide" style="left:%spx"></i><p class="foot">')
SW = [("var(--main)", "主色 main", "綠、紫、藍其中一種。外框、標題重點字、現在講的這一項"), ("var(--tint)", "淺色 tint", "整份材料的底色：原文、指令、表格、範例"), ("var(--main-soft)", "中間色 main-soft", "表格標題列、課程大綱的連接線、照片空位"), ("#F3C000", "黃 yellow", "這一頁最要看的地方，只當底色，配黑字"), ("#D47C00", "橘黃 time", "只有課程大綱的時間。黃色的字在白底上看不清楚，所以深一點"), ("#111111", "黑 ink", "文字、圖示、外框、箭頭，還有整組一樣重要時的編號"), ("#5F5F5F", "深灰 gray-text", "副標、補充說明、頁尾"), ("#E6E6E6", "淺灰 off", "退後的編號和框，還有大字下面的補充泡泡"), ("#767676", "中灰 off-text", "退後的文字")]
SW = '<div class="sw">' + "".join(f'<div><i style="background:{c}"></i><b>{n}</b><br>{"跟著配色換" if "var" in c else c}<br>{E(u)}</div>' for c, n, u in SW) + "</div>"
HEX = '<table class="lv hex"><thead><tr><th>主題</th><th>主色</th><th>中間色</th><th>淺色</th></tr></thead><tbody>' + "".join(f'<tr data-theme="{t["id"]}"><td>{E(t["for"])}</td>' + "".join(f'<td><i class="dot" style="background:{t[k]}"></i>{t[k]}</td>' for k in ("main", "soft", "tint")) + "</tr>" for t in TH) + "</tbody></table>"
TY = [(240, "數字", "整頁只有一個大數字時"), (132, "大字", "封面、提問、換你練習"), (104, "章節", "章節頁、過場句"), (88, "標題", "每頁最上面的結論，一行最多 18 個字"), (64, "主角", "內容裡最大的字，例如圖解中間的色塊、要輸入的指令"), (48, "內文", "清單、卡片、表格"), (40, "說明", "卡片裡的第二行"), (36, "標籤", "時間、代號"), (32, "小字", "只有課程大綱的兩行說明"), (24, "頁尾", "左下角課程名稱")]
OLD = slide("重點 3B")
# 標題的三種位置：各放一頁真的版型，左邊標出標題和內容的範圍
TWO = re.sub(r'<div class="row"><p class="num">3</p>.*?</div>', "", OLD, flags=re.S).replace("3 個條件", "2 個條件").replace("page mid", "page low")
MARK = lambda h, a, b, c, d: h.replace('<p class="foot">', f'<i class="zone-a" style="top:{a - 24}px;height:{b - a}px"></i><i class="zone-b" style="top:{c - 24}px;height:{d - c}px"></i><p class="foot">')
SPOTS = [(MARK(FIVE.replace("page mid", "page"), 96, 208, 284, 900), "內容多", "標題的框從 96 開始", "內容高過 540"), (MARK(OLD, 152, 264, 382, 814), "內容中等", "從 152 開始", "內容 301 到 540"), (MARK(TWO, 208, 320, 474, 750), "內容少", "從 208 開始", "內容 300 以下")]
SPOTS = '<div class="trio3">' + "".join(f'<figure><div class="pic">{h}</div><figcaption><b>{n}</b>：{a}<br><small>{b}</small></figcaption></figure>' for h, n, a, b in SPOTS) + "</div>"
FAR = slide("重點 2A")
KEY = lambda d: f'<svg viewBox="0 0 120 24" width="120" height="24" aria-hidden="true" fill="none" stroke="#111" stroke-width="3" stroke-linecap="round">{d}</svg>'
STROKE = [('<path d="M4 12H116"/>', "實線", "確定的，真的有", "事實、現在的路線"), ('<path d="M4 12H116" stroke-dasharray="11 10"/>', "虛線", "還沒發生、被省略，或只是推測", "還沒走的路、被 AI 跳過的步驟"), ('<path d="M4 12H116" stroke-width="5" stroke-dasharray=".5 10"/>', "點線", "自己的聯想", "突然想到的事"), ('<path d="M4 12H116" stroke="#BDBDBD"/>', "灰線", "退後，不是重點", "原本的路、還沒講到的段落"), ('<circle cx="60" cy="12" r="9" fill="#111" stroke="none"/>', "實心點", "已經有的東西", "一本書、一個想法"), ('<circle cx="60" cy="12" r="9"/>', "空心圈", "一個位置，或還空著", "終點、還沒填的答案"), ('<path d="M4 12H116" stroke="#1B64D9" stroke-width="6"/>', "藍色", "標題正在講的那一個", "一頁最多一處")]
STROKES = '<table class="lv st"><thead><tr><th>樣子</th><th>叫什麼</th><th>代表什麼</th><th>例如</th></tr></thead><tbody>' + "".join(f"<tr><td>{KEY(d)}</td><td><b>{n}</b></td><td>{m}</td><td>{e}</td></tr>" for d, n, m, e in STROKE) + "</tbody></table>"
SPOT = lambda c: slide(c).replace('<p class="ln-e">', '<i class="cam-zone"></i><p class="ln-e">')
HOW = '<section class="set how"><h2>編號怎麼看</h2><p class="how-c">步驟 5A</p><dl><dt>步驟</dt><dd>這一頁在做什麼</dd><dt>5</dt><dd>有 5 步</dd><dt>A</dt><dd>5 步的第 1 款</dd></dl><p>「指令 A」這種沒有數字的，不用數有幾個。以前的編號也搜尋得到，例如 M02.L2。</p></section>'

page = f'''<!doctype html>
<html lang="zh-Hant" data-theme="green">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>朱騏簡報設計系統</title>
<meta name="description" content="{n_var} 款簡報版型，附編號、使用時機和樣式。">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23007A78'/%3E%3Crect x='7' y='9' width='18' height='14' fill='%23fff'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&amp;display=swap">
<style>
{(R / "site.css").read_text()}
{scope((R / "slides.css").read_text())}
{"".join(f'[data-theme={t["id"]}]{{--main:{t["main"]};--main-soft:{t["soft"]};--tint:{t["tint"]}}}' for t in TH)}
</style>
<script>(()=>{{const k={json.dumps([t["id"] for t in COURSE])},q=new URLSearchParams(location.search).get('c');let c=q;if(!k.includes(c))try{{c=localStorage.getItem('c')}}catch(e){{}}c=k.includes(c)?c:k[0];document.documentElement.dataset.color=document.documentElement.dataset.theme=c}})()</script>
</head>
<body>
<a class="skip" href="#main">跳到內容</a>
<header class="top"><h1><a href="#home">朱騏簡報設計系統</a></h1>
<div class="seek"><input type="search" aria-label="搜尋版型" placeholder="搜尋編號或用途，例如 步驟 5A" autocomplete="off"><div class="seek-r" hidden></div></div>
{swap}</header>
<div class="shell">
<nav class="side" aria-label="版型和設計規則">{side}</nav>
<main id="main" tabindex="-1">
<a class="back" href="#home">全部版型</a>
<div class="view" id="home">{home}{HOW}
<section class="set phone"><h2>設計規則</h2><ul>{rule_items}</ul></section>
<p class="home-end">課程簡報一共 {n_var - n_line} 款版型。最近更新：{D["updated"]}</p></div>
<div class="view" id="line" data-style="line"><h2>講 YouTube 影片用的極簡線條</h2><p class="lead">一頁講一個概念，用線畫出來。字越少越好，其他的用講的。</p>
<div class="tiles three">{line_home}
<section class="how"><h2>先記這 3 件事</h2><ul class="mini">{"".join(f"<li>{KEY(STROKE[i][0])}<span>{STROKE[i][2]}</span></li>" for i in (0, 1, 6))}</ul><p><a href="#lines">看全部的線和顏色</a></p></section></div>
<section class="set phone"><h2>設計規則</h2><ul>{line_items}</ul></section>
<p class="home-end">極簡線條一共 {n_line} 款版型。標「提案」的是還在試用的版型。最近更新：{D["updated"]}</p></div>
{mods}
<section class="view rule" id="theme"><h2>配色總覽</h2><p class="lead">課程簡報的版型都一樣，只有主色跟著課程主題換。最上面的按鈕可以把整個網頁換成另一種顏色。</p>
<div class="trio3">{trio}</div>
<ol class="rules"><li>一份簡報只用一種主色，不在同一份裡混用。</li><li>主題混在一起時，看課程名稱主要在講什麼。例如「用 AI 寫電子報」的主角是 AI，就用紫色。</li><li>黃色、黑色和灰色，三套都一樣。</li><li>講 YouTube 影片時不用這三套，改用<a href="#line">極簡線條</a>。</li></ol>
{fold("三套主色的色號", HEX)}
{fold("每種顏色用在哪裡", SW)}
</section>
<section class="view rule" id="standard"><h2>重點層級</h2><p class="lead">一頁只能有一個最搶眼的地方，學員才知道眼睛要放哪裡。其他東西依重要程度分成 4 級。</p>
<table class="lv"><thead><tr><th>等級</th><th>樣子</th><th>用在哪裡</th><th>數量</th></tr></thead><tbody>
<tr><td>1. 主角</td><td>{chip("主色底白字", "background:var(--main);color:#fff")}{chip("黃底黑字", "background:#F3C000")}</td><td>現在講的這一項，或這一頁最要看的地方</td><td>一頁最多 1 個</td></tr>
<tr><td>2. 重點字</td><td>{chip("主色的字", "color:var(--main);padding-left:0")}</td><td>最關鍵的幾個字，或要學員填的地方</td><td>標題裡最多 1 段</td></tr>
<tr><td>3. 一般</td><td>{chip("白底黑框", "box-shadow:inset 0 0 0 3px #111")}{chip("整組同色的編號", "background:#111;color:#fff")}</td><td>一樣重要的內容。整組編號全黑或全主色，不混在一起</td><td>不限，但要整組一樣</td></tr>
<tr><td>4. 退後</td><td>{chip("灰框灰字", "box-shadow:inset 0 0 0 3px #E6E6E6;color:#767676")}</td><td>講過的，或還沒講到的</td><td>其他全部</td></tr>
</tbody></table>
<ol class="rules"><li>整組一樣重要時，全部用同一種樣子。</li><li>講到其中一項時，只有它有顏色，其他退成灰色。灰色的字還是要讀得到。</li><li>黑底和主色底不放在同一頁。兩個都很重，學員會不知道先看哪個。</li><li>黃色一頁最多一塊。時間長條和課程大綱例外，那裡的黃色用來看時間。</li></ol>
<details class="fold"><summary>框和底色，各代表一件事</summary>
<table class="lv"><thead><tr><th>樣子</th><th>代表什麼</th><th>用在哪裡</th></tr></thead><tbody>
<tr><td>{chip("黑框", "box-shadow:inset 0 0 0 3px #111")}</td><td>一項一項，都一樣重要</td><td>清單、步驟卡、重點卡、圖解</td></tr>
<tr><td>{chip("主色框", "box-shadow:inset 0 0 0 4px var(--main);color:var(--main)")}</td><td>現在要看，或現在要做的那一項</td><td>講到第幾步、可以照做的寫法、活動的題目</td></tr>
<tr><td>{chip("淺色底，不加框", "background:var(--tint)")}</td><td>一整份要讀的材料</td><td>原文、指令、表格、範例</td></tr>
<tr><td>{chip("灰色泡泡", "background:#E6E6E6")}</td><td>講師在旁邊補的一句話</td><td>大字提問。一頁最多一個，裡面是完整的一句話</td></tr>
</tbody></table>
<ol class="rules"><li>一項只框一次。名詞加了框，旁邊的說明就不加。</li><li>黑框一律 4px，正在講的那一項用 6px 主色框。</li><li>上下兩個框至少隔 24px，不然兩條線會黏在一起。</li></ol></details>
<details class="fold"><summary>瞇眼看，就知道哪裡最搶眼</summary>
<p class="sub">把畫面弄模糊，還看得出來的那一塊就是最搶眼的地方。上一版最黑的是 1 和 3，可是正在講的是 2。</p>
<div class="cmp">
<figure><div class="pic was">{L2}</div><figcaption><b>上一版</b>：黑色和主色一起搶</figcaption></figure>
<figure><div class="pic">{L2}</div><figcaption><b>現在</b>：只有正在講的那一項有顏色</figcaption></figure>
<figure class="blur"><div class="pic was">{L2}</div><figcaption>上一版，瞇眼看</figcaption></figure>
<figure class="blur"><div class="pic">{L2}</div><figcaption>現在，瞇眼看</figcaption></figure>
</div></details>
<details class="fold"><summary>這些標準從哪裡來</summary>
<ul class="src">
<li>正在進行的那一步要最明顯，還沒到的要最不明顯，但文字仍要看得清楚：<a href="https://designsystem.digital.gov/components/step-indicator/">美國政府設計系統的步驟元件</a></li>
<li>步驟元件只把小圖示和連接線上色，整列文字維持一樣的顏色：<a href="https://www.carbondesignsystem.com/components/progress-indicator/style">IBM Carbon</a></li>
<li>目前段落用粗黑字或色塊，其他段落用灰色，學員半秒內就要看得出來：<a href="https://ocor.ai/blog/agenda-slide-powerpoint">議程頁的做法</a></li>
<li>重點不夠明顯時，先把旁邊的東西變淡：<a href="https://dev.to/karsvaniersel/ui-ux-design-tips-emphasize-by-de-emphasizing-13b4">用變淡來強調</a></li>
<li>每個東西都強調，就等於沒有強調。可以用瞇眼的方式檢查：<a href="https://www.nngroup.com/articles/visual-hierarchy-ux-definition/">Nielsen Norman Group</a></li>
<li>一頁避免標示好幾個重點：<a href="https://primer.github.io/presentations/design-guidelines/text/">GitHub 的簡報規範</a></li>
</ul>
<p class="sub">分成 4 級、黑色和主色不同頁，是照這些做法和朱騏自己的講義訂出來的規則。</p></details>
</section>
<section class="view rule" id="align"><h2>版面位置</h2><p class="lead">標題和內容是一整組，放在畫面中間稍微偏上。內容少，標題就跟著往下。</p>
<p class="sub">左邊的紅線是標題的範圍，黑線是內容的範圍。</p>
{SPOTS}
<ol class="rules"><li>標題只有 3 種高度，看內容有多高來選。不要每一頁各放各的，連續翻頁時標題才不會跳來跳去。</li><li>四周至少留 96px，也就是畫面寬的 5%。左右目前留 128px。</li><li>外框、側邊標、頁尾和滿版照片可以更靠邊，其他東西不行。</li></ol>
<details class="fold"><summary>兩、三個東西，要隔多遠</summary>
<div class="cmp">
<figure><div class="pic far">{FAR}</div><figcaption><b>上一版</b>：兩個圓拉到畫面兩邊，像兩件不相干的事</figcaption></figure>
<figure><div class="pic">{FAR}</div><figcaption><b>現在</b>：中間隔 120px，整組放在正中間</figcaption></figure>
</div>
<ol class="rules"><li>沒有框的圖示，中間隔 120px。從比較寬的那一邊算起，可能是圖，也可能是下面的字。</li><li>有框的卡片隔 64px。框已經把東西分開了，不用再拉遠。</li><li>中間有箭頭時，箭頭兩邊各留 32px 以內，看起來才像一條路。</li></ol></details>
<details class="fold"><summary>文字怎麼對齊</summary>
<p class="sub">清單裡的每一句話長短不同。每一行都各自置中，開頭就會忽左忽右。讓開頭排在同一條線上，學員由上往下掃一眼就能讀完。</p>
<div class="cmp">
<figure><div class="pic ctr">{FIVE}</div><figcaption><b>每一行各自置中</b>：開頭的位置一直在變</figcaption></figure>
<figure><div class="pic">{LINE % 762}</div><figcaption><b>現在</b>：開頭排在同一條線，整組放在正中間</figcaption></figure>
</div>
<ol class="rules"><li>單獨一、兩行的字置中，例如標題、提問、圖示下面的字。</li><li>大字配小字時，兩個都靠左，從同一條線開始，整組再放到畫面正中間，例如 <a href="#提問A">提問 A</a>。</li><li>上下排在一起的字，從同一條線開始，例如清單、表格的每一欄，和三行以上的句子。</li><li>框跟著最長的那一句縮放，左右留一樣寬，再把整組放到畫面正中間。</li><li>活動頁、封面和章節頁整頁靠左，標題和內容都從左邊開始。</li></ol></details>
<details class="fold"><summary>這些標準從哪裡來</summary>
<ul class="src">
<li>16:9 的簡報，四周留白大約是畫面寬的 1/20，也就是 5%：<a href="https://blog.infodiagram.com/2022/07/design-ppt-tips-slide-margins-white-space.html">infoDiagram</a></li>
<li>標題的位置和樣式，整份簡報要一致，看的人才會覺得穩定：<a href="https://help.knowmoreplatform.com/en/article/avoid-jumping-slide-titles-qv2bd4/">KnowMore</a></li>
<li>靠得近的東西，看起來就是同一組：<a href="https://www.nngroup.com/articles/gestalt-proximity/">Nielsen Norman Group</a></li>
<li>東西和東西之間的空白要一樣大：<a href="https://www.brightcarbon.com/blog/presentation-whitespace/">BrightCarbon</a></li>
<li>標題和短句可以置中。一整段字置中會變難讀，因為左右兩邊都不整齊：<a href="https://practicaltypography.com/centered-text.html">Practical Typography</a></li>
<li>簡報裡的清單適合靠左，短句和標題適合置中，同一組字的對齊要一致：<a href="https://presentationload.com/blogs/blog/text-alignment-on-ppt-slides">PresentationLoad</a></li>
<li>置中的文字，每一行開頭的位置都在變，掃讀會比較吃力：<a href="https://www.k-state.edu/webservices/cms/best-practices/text-flush-left.html">堪薩斯州立大學的網頁規範</a></li>
<li>東西對齊之後，會出現一條看不見的線，把畫面上的東西連在一起：<a href="https://www.macworld.com/article/1142984/designtipsali.html">Macworld</a></li>
</ul>
<p class="sub">沒有找到「內容少的時候標題要放多低」的公開規範。3 種高度是量朱騏自己的講義訂的：內容滿的頁，標題上緣離畫面頂端大約 100 到 130px；只有兩、三項的頁，大約 155 到 180px。「框跟著最長的那一句縮放」也來自他的講義，他以前的清單框都縮得很窄。</p></details>
</section>
<section class="view rule" id="spec"><h2>字級級距</h2><p class="lead">標題是這一頁的結論，要最先被看到。所以標題用 88，內文用 48，差 1.8 倍。</p>
<div class="cmp">
<figure><div class="pic lvl">{OLD}</div><figcaption><b>上一版</b>：標題 72、內文 52，差 1.4 倍</figcaption></figure>
<figure><div class="pic">{OLD}</div><figcaption><b>現在</b>：標題 88、內文 48，差 1.8 倍</figcaption></figure>
</div>
<ol class="rules"><li>標題一行最多 18 個字。超過就在句子中間斷成兩行，不縮小字。</li><li>同一頁的內容最大用 64，不能跟標題一樣大。</li><li>字放不下就拆成兩頁，不另外加新的字級。</li></ol>
<ul class="ty">{"".join(f'<li><b>{s}</b><span style="font-size:{s * .42:.0f}px">{n}</span><small>{E(u)}</small></li>' for s, n, u in TY)}</ul>
<p class="sub">畫面是 1920 × 1080，左右各留 128px。數字除以 2，就是 PowerPoint 的字級，例如 88 是 44 pt。</p>
<details class="fold"><summary>這些標準從哪裡來</summary>
<ul class="src">
<li>現場簡報的標題用 36 到 44 pt，內文用 24 到 30 pt，標題要看得出比內文大：<a href="https://www.presentations.ai/blog/what-font-size-is-best-for-presentations">Presentations.AI</a></li>
<li>教育訓練簡報的標題建議 28 pt 以上，內文 16 pt 以上，差 1.75 倍。一頁最多用三種字級：<a href="https://www.brightcarbon.com/blog/presentation-font-size">BrightCarbon</a></li>
</ul>
<p class="sub">1.8 倍是照這些範圍和朱騏自己的講義訂的。他以前的講義，標題大約是內文的 1.7 到 2 倍。</p></details>
</section>
<section class="view rule" id="lines" data-style="line"><h2>線和顏色的意思</h2><p class="lead">同一種線，整份簡報都代表同一件事。觀眾看過幾頁就會懂，不用每一頁重新解釋。</p>
{STROKES}
<ol class="rules"><li>藍色只給標題正在講的那一個。標題講問題，藍色就放在問題上，不放在解法上。</li><li>幾樣東西一樣重要時，全部用黑色。整頁沒有藍色也可以。</li><li>一張圖只講一個概念。圖裡放不下的，拆成下一頁，或直接用講的。</li><li>箭頭的方向要和標題同一個意思。「從一個關鍵字開始」，箭頭就從關鍵字往外指。</li><li>做完先遮住標題看圖。猜不出這一頁在講什麼，就重畫。</li></ol>
<details class="fold"><summary>什麼時候用極簡線條，什麼時候用課程版型</summary>
<table class="lv"><thead><tr><th></th><th>極簡線條</th><th>課程版型</th></tr></thead><tbody>
<tr><td>用在哪裡</td><td>講解 YouTube 影片</td><td>企業內訓、線上課程</td></tr>
<tr><td>誰在看</td><td>觀眾邊聽邊看，看完就過去了</td><td>學員要照著做，會回頭翻</td></tr>
<tr><td>畫面上放什麼</td><td>一張抽象圖，加幾個名稱</td><td>步驟、範例、練習題目</td></tr>
<tr><td>人在哪裡</td><td>在畫面右邊或右下角</td><td>在投影幕旁邊</td></tr>
</tbody></table></details>
<details class="fold"><summary>這些做法從哪裡來</summary>
<ul class="src">
<li>一張圖講一個概念，用最基本的形狀和黑白兩色，把不需要的都拿掉：<a href="https://visualizevalue.com/perspectives/visual-thinking">Visualize Value</a></li>
<li>先做減法，留下來的才看得到：<a href="https://visualizevalue.com/perspectives/simplicity">Visualize Value：Simplicity</a></li>
<li>每個東西都強調，就等於沒有強調：<a href="https://www.nngroup.com/articles/visual-hierarchy-ux-definition/">Nielsen Norman Group</a></li>
</ul>
<p class="sub">每一種線代表什麼，是為這套簡報訂的。藍色和朱騏 YouTube 影片裡的解說板用同一個顏色。</p></details>
</section>
<section class="view rule" id="camera" data-style="line"><h2>人像和字級</h2><p class="lead">錄影時人會出現在畫面上，所以先把人的位置留好，圖才不會被擋住。</p>
<div class="cmp">
<figure><div class="pic">{slide("線條版面 E")}</div><figcaption><b>字比較多的頁</b>：右邊留一格放人像，灰色框只是佔位置</figcaption></figure>
<figure><div class="pic">{SPOT("線條變化 D")}</div><figcaption><b>其他頁</b>：右下角留空，可以放圓形的小人像</figcaption></figure>
</div>
<ol class="rules"><li>標題固定在左上角，最多兩行，一行最多 24 個字。有人像的頁最多 17 個字。</li><li>標題上面那一行藍色小字，寫現在講到哪一段。</li><li>圖的正中間對齊畫面正中間，不要偏一邊。</li><li>線一律 4px。最重要的那一條可以用 8px。</li></ol>
<ul class="ty">{"".join(f'<li><b>{s}</b><span style="font-size:{s * .42:.0f}px">{n}</span><small>{E(u)}</small></li>' for s, n, u in [(112, "封面", "影片標題"), (96, "換段", "這一段的名稱"), (80, "一句話", "整頁只有一句話時"), (72, "標題", "每頁左上角"), (40, "名稱", "圖上每一個東西叫什麼"), (32, "說明", "說明、出處、左上角小字")])}</ul>
<p class="sub">最小的字是 32，因為很多人用手機看影片。課程版型最小是 24。</p>
</section>
</main>
</div>
<dialog aria-label="放大版型"><div class="dlg-b"><p class="v-t"></p><button type="button">關閉</button></div><div class="dlg-s"></div><div class="dlg-d"><div><b>什麼時候用</b><p></p></div><div><b>製作時注意</b><p></p></div></div></dialog>
<script type="application/json" id="data">{data}</script>
<script>
{(R / "site.js").read_text()}</script>
</body>
</html>
'''
(R / "index.html").write_text(page)
print(f"index.html：{len(M)} 個類型、{n_var} 款版型、{len(TH)} 套配色，{len(page.encode()) // 1024} KB")
