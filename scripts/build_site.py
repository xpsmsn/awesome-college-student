#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_site.py — 把 handbook/ 的 30 篇 Markdown 一键渲染成静态网站（输出到 docs/）
技术栈：Python 3 + markdown 库；零后端、零外链依赖；GitHub Pages 直接可用。
用法：python scripts/build_site.py
"""
import os, re, json, shutil, html
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HB = os.path.join(ROOT, "handbook")
OUT = os.path.join(ROOT, "docs")

# 阅读顺序（与 README 一致）
ORDER = ["00-代序", "11-大学第一课-重新认识自己", "12-我不喜欢我的专业", "13-住在一个屋檐下",
         "18-大学要不要谈恋爱", "19-考完就忘这门课给你留下了什么", "20-别再问老师在你吗",
         "24-心理咨询不影响评优评先但硬扛影响一切", "14-大学生活本质是一次精力管理", "10-入党",
         "15-AI都能搜了还学信息检索吗", "16-想保研从推免倒推校园规划", "17-大一就聊找工作是不是想太早了",
         "21-这份手册建议你在出事前翻一次", "22-挂科了我是不是完了", "23-该拿的资助大大方方拿",
         "25-休学这一年会影响找工作吗",
         "AI-00-先摸底", "AI-01-先立心", "AI-02-什么是AI", "AI-03-领弹药",
         "AI-04-为什么别人AI做得好", "AI-11-收藏了100条提示词还是用不好AI", "AI-12-看不进去书让AI提问你",
         "AI-09-边界", "AI-05-用AI学一门课", "AI-06-用AI写论文作业", "AI-07-用AI做竞赛项目",
         "AI-08-用AI找工作", "AI-10-你的第一个项目"]

GROUPS = [("人际 · 心态", ["11-大学第一课-重新认识自己", "13-住在一个屋檐下", "18-大学要不要谈恋爱",
                            "20-别再问老师在你吗", "24-心理咨询不影响评优评先但硬扛影响一切"]),
          ("学业 · 路径", ["12-我不喜欢我的专业", "14-大学生活本质是一次精力管理",
                            "19-考完就忘这门课给你留下了什么", "22-挂科了我是不是完了",
                            "16-想保研从推免倒推校园规划", "17-大一就聊找工作是不是想太早了",
                            "10-入党", "15-AI都能搜了还学信息检索吗"]),
          ("制度 · 事务", ["21-这份手册建议你在出事前翻一次", "23-该拿的资助大大方方拿",
                            "25-休学这一年会影响找工作吗"])]
AI_MODES = [("模式一 · 起点", ["AI-00-先摸底", "AI-01-先立心", "AI-02-什么是AI", "AI-03-领弹药"]),
            ("模式二 · 提问", ["AI-04-为什么别人AI做得好", "AI-11-收藏了100条提示词还是用不好AI",
                                "AI-12-看不进去书让AI提问你"]),
            ("模式三 · 边界", ["AI-09-边界"]),
            ("模式四 · 场景协同", ["AI-05-用AI学一门课", "AI-06-用AI写论文作业",
                                     "AI-07-用AI做竞赛项目", "AI-08-用AI找工作"]),
            ("模式五 · 造工具与沉淀", ["AI-10-你的第一个项目"])]
DIAN3 = ["21-这份手册建议你在出事前翻一次", "23-该拿的资助大大方方拿", "25-休学这一年会影响找工作吗"]

CSS = """
:root{--bg:#FAF7F0;--ink:#1E293B;--muted:#64748B;--amber:#F59E0B;--line:#E2E8F0;--card:#FFFDF9;--mark:#FEF3C7}
[data-theme=dark]{--bg:#0F172A;--ink:#E2E8F0;--muted:#94A3B8;--amber:#FBBF24;--line:#334155;--card:#1E293B;--mark:#3B3119}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.8 "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif}
a{color:inherit;text-decoration:none;border-bottom:1px solid var(--amber)}
a:hover{background:var(--amber);color:#0B1220}
.wrap{max-width:760px;margin:0 auto;padding:0 22px}
.topbar{display:flex;align-items:center;gap:14px;padding:14px 22px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--bg);z-index:9}
.topbar .logo{font-family:"Noto Serif SC","Source Han Serif SC","SimSun",serif;font-weight:700;font-size:19px}
.topbar form{flex:1;display:flex}.topbar input{flex:1;max-width:340px;padding:7px 12px;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:2px;font-size:15px}
.topbar button{background:none;border:1px solid var(--line);color:var(--ink);padding:6px 10px;border-radius:2px;cursor:pointer}
h1{font-family:"Noto Serif SC","Source Han Serif SC","SimSun",serif;font-size:30px;line-height:1.4;margin:34px 0 6px}
h2{font-family:"Noto Serif SC",serif;font-size:22px;margin:44px 0 14px;padding-left:12px;border-left:4px solid var(--amber)}
h3{font-size:19px;margin:30px 0 10px}
.meta{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 4px}
.badge{font-size:13px;background:var(--card);border:1px solid var(--line);padding:2px 10px;border-radius:2px;color:var(--muted)}
.tldr{border-left:3px solid var(--amber);background:var(--card);padding:12px 16px;margin:18px 0;font-size:16px}
.tablewrap{overflow-x:auto;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:15.5px;min-width:520px}
th,td{border:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}th{background:var(--card)}
code{font-family:"JetBrains Mono",Consolas,monospace;font-size:14px;background:var(--card);border:1px solid var(--line);padding:1px 6px;border-radius:2px}
pre{background:var(--card);border:1px solid var(--line);padding:14px;overflow-x:auto}pre code{border:none;background:none;padding:0}
blockquote{margin:22px 0;padding:4px 18px;border-left:3px solid var(--line);color:var(--muted)}
blockquote em{color:var(--ink)}
.sitenote{font-size:14px;color:var(--muted);border-top:1px dashed var(--line);margin-top:40px;padding-top:14px}
.footer{border-top:1px solid var(--line);margin-top:56px;padding:26px 22px 60px;font-size:15px;color:var(--muted)}
.footer .hot{color:var(--amber)}
.footer navline,.navline{font-size:14.5px;margin:26px 0 4px}
.pagefoot{max-width:760px;margin:0 auto;padding:0 22px 40px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin:22px 0}
.card{border:1px solid var(--line);border-left:3px solid var(--amber);background:var(--card);padding:14px 16px;border-radius:2px}
.card a{border:none;font-weight:700}.card p{margin:6px 0 0;font-size:14.5px;color:var(--muted)}
.kw{font-size:15px;margin:10px 0 26px;color:var(--muted)}.kw b{color:var(--ink)}
.mode{margin:30px 0 8px;font-family:"Noto Serif SC",serif;font-size:19px;font-weight:700;color:var(--amber)}
.imgfull{width:100%;border:1px solid var(--line);margin:14px 0}
"""


def strip_nav(text):
    lines = text.split("\n")
    out = [ln for ln in lines if not ln.startswith("[← 上一篇")]
    return "\n".join(out)


def parse_article(path):
    raw = open(path, encoding="utf-8").read()
    raw = strip_nav(raw)
    lines = raw.split("\n")
    title = lines[0].lstrip("# ").strip()
    rest = "\n".join(lines[1:])
    # 头部引用块（> 开头）抽出为 TL;DR 与 meta
    m = re.search(r"^>\s*(Awesome[^\n]*)\n((?:^>[^\n]*\n?)*)", rest, re.M)
    tldr, meta_date = "", ""
    if m:
        block = m.group(0)
        rest = rest.replace(block, "", 1)
        dm = re.search(r"最近核验：(\d{4}-\d{2}-\d{2})", block)
        if dm:
            meta_date = dm.group(1)
        lm = re.search(r"读完你能拿走：([^\n]*)", block)
        if lm:
            tldr = lm.group(1).strip()
    # 正文内首段引用块（ Awesome 行之外的 > 块）保留
    body = markdown.markdown(rest, extensions=["tables", "fenced_code"])
    return title, meta_date, tldr, body, raw


def clean_text(md_text):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md_text)
    t = re.sub(r"[|#>*`\\\[\]()！？：；（）—]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def read_file(stem):
    return open(os.path.join(HB, stem + ".md"), encoding="utf-8").read()


def page_html(title, content, rel="", date="", prev=None, next=None, extra_head=""):
    nav_prev = f'<a class="navline-a" href="{rel}articles/{prev}.html">← 上一篇：{TITLES[prev]}</a>' if prev else ""
    nav_next = f'<a class="navline-a" href="{rel}articles/{next}.html">下一篇：{TITLES[next]} →</a>' if next else ""
    sep = " ｜ " if prev and next else ""
    navline = f'<p class="navline">{nav_prev}{sep}{nav_next}</p>' if (prev or next) else ""
    hot = ('<span class="hot">想找人聊聊 → <a href="tel:12356">12356</a>（全国心理援助热线）</span>')
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · Awesome College Student</title>
<style>{CSS}</style>{extra_head}</head>
<body data-theme="">
<div class="topbar"><a class="logo" href="{rel}index.html">成长手册</a>
<form action="{rel}search.html"><input name="q" placeholder="搜：挂科 / 资助 / 休学 / 提问…"></form>
<button onclick="t()">◐</button></div>
<div class="wrap"><h1>{html.escape(title)}</h1>
<p class="meta"><span class="badge">核验 {date or "见文内"}</span><span class="badge">辅导员写的 · 不灌鸡汤</span></p>
{content}
<p class="sitenote">本文属于开源项目 Awesome College Student · 成长手册（<a href="https://github.com/xpsmsn/awesome-college-student">GitHub</a>）· 内容不构成专业建议 · 转载遵循 CC BY-NC-SA 4.0</p>
</div>
<div class="footer"><div class="wrap"><p>{hot} ｜ 想帮忙改进？去仓库提 <a href="https://github.com/xpsmsn/awesome-college-student/issues">Issue</a></p>
{navline}</div></div>
<script>
function t(){{var h=document.documentElement;var v=h.getAttribute('data-theme')==='dark'?'':'dark';h.setAttribute('data-theme',v);localStorage.setItem('theme',v);}}
(function(){{var v=localStorage.getItem('theme');if(v)h=document.documentElement.setAttribute('data-theme',v);}})();
</script>
</body></html>"""


TITLES = {}
DATES = {}
TLDRS = {}
BODIES = {}

for stem in ORDER:
    title, date, tldr, body, raw = parse_article(os.path.join(HB, stem + ".md"))
    TITLES[stem], DATES[stem], TLDRS[stem], BODIES[stem] = title, date, tldr, body

# —— 文章页 ——
os.makedirs(os.path.join(OUT, "articles"), exist_ok=True)
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
idx = ORDER.index
for i, stem in enumerate(ORDER):
    prev = ORDER[i - 1] if i > 0 else None
    nxt = ORDER[i + 1] if i < len(ORDER) - 1 else None
    tldr_card = f'<div class="tldr">读完你能拿走：{TLDRS[stem]}</div>' if TLDRS[stem] else ""
    content = f"{tldr_card}{BODIES[stem]}"
    html_out = page_html(TITLES[stem], content, "", DATES[stem], prev, nxt)
    open(os.path.join(OUT, "articles", stem + ".html"), "w", encoding="utf-8").write(html_out)

# —— 静态资源 ——
for a in ["banner.svg", "overview.svg"]:
    src = os.path.join(ROOT, "assets", a)
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, "assets", a))

# —— 首页 ——
def group_html(name, stems):
    cards = "".join(
        f'<div class="card"><a href="articles/{s}.html">{TITLES[s]}</a><p>{(TLDRS[s] or " ")[:60]}</p></div>'
        for s in stems)
    return f'<h3 class="mode">{name}</h3><div class="grid">{cards}</div>'

sections = ""
for name, stems in GROUPS:
    sections += group_html(name, stems)
sections += '<h2 style="border:none;font-size:24px">要用 AI 时 · 工具箱（13 篇 · 五模式）</h2>'
for name, stems in AI_MODES:
    sections += group_html(name, stems)

home = page_html("成长手册 · 首页", f"""
<p class="kw"><b>三秒版</b>：挂科 ｜ 转专业 ｜ 资助 ｜ 保研 ｜ 求职 ｜ 恋爱 ｜ 宿舍 ｜ 入党 ｜ 信息检索 ｜ 出事先翻哪 —— 下面点卡片，直达。</p>
<img class="imgfull" src="assets/overview.svg" alt="项目全貌">
<h2>你现在的问题是什么？</h2>
{sections}
<p class="kw">**还没有的题**：申诉实操 ｜ 医保报销 ｜ 校外租房与兼职 ｜ 失恋自救 ｜ 秋招冲刺 —— <a href="https://github.com/xpsmsn/awesome-college-student/issues">开个 Issue 点单</a>。</p>
""", date="2027-01-01")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(home)

# —— 搜索页（内联索引，file:// 也能用）——
entries = []
SYN = {"挂科": ["补考", "重修", "学业预警"], "休学": ["延毕", "退学", "复学", "保留学籍"],
       "资助": ["奖学金", "助学金", "贷款"], "恋爱": ["谈恋爱"], "找工作": ["求职", "校招", "秋招", "简历"],
       "提问": ["求助", "沟通"], "心理": ["心理咨询", "情绪", "抑郁", "焦虑"]}
for stem in ORDER:
    raw = read_file(stem)
    txt = clean_text(raw)
    entries.append({"t": TITLES[stem], "u": f"articles/{stem}.html", "d": DATES[stem], "x": txt[:1400]})
idx_js = json.dumps(entries, ensure_ascii=False)
syn_js = json.dumps(SYN, ensure_ascii=False)
search_html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>搜索 · 成长手册</title><style>{CSS}</style></head>
<body data-theme="">
<div class="topbar"><a class="logo" href="index.html">成长手册</a></div>
<div class="wrap"><h1>搜索</h1>
<p><input id="q" placeholder="试试：挂科、休学、资助、提问…" style="width:100%;padding:12px;font-size:17px"></p>
<div id="r"></div></div>
<script>
const IDX={idx_js};const SYN={syn_js};
function norm(s){{return s.toLowerCase();}}
function render(){{const raw=norm(document.getElementById('q').value.trim());if(!raw){{document.getElementById('r').innerHTML='';return;}}
let terms=raw.split(/\\s+/);terms=terms.concat(SYN[raw]||[]);for(const t of Object.keys(SYN)){{if(raw.includes(t))terms=terms.concat(SYN[t]);}}
const hits=IDX.filter(e=>{{const hay=norm(e.t+' '+e.x);return terms.every(t=>hay.includes(t));}});
document.getElementById('r').innerHTML=hits.length?hits.map(e=>'<div class="card" style="margin-bottom:14px"><a href="'+e.u+'">'+e.t+'</a><p>核验 '+e.d+'</p></div>').join(''):'<p>没有命中——换个说法，或去 <a href="https://github.com/xpsmsn/awesome-college-student/issues">Issue 点单</a>。</p>';}}
document.getElementById('q').addEventListener('input',render);
</script></body></html>"""
open(os.path.join(OUT, "search.html"), "w", encoding="utf-8").write(search_html)

print("done:", len(ORDER), "articles ->", OUT)
