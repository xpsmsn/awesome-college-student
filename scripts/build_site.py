#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_site.py — 把 handbook/ 的 31 篇 Markdown 渲染成面向大学生的静态站（输出 docs/）
设计系统：校园编辑部印刷小册子 × 手账贴纸 × 小红书式瀑布流（三专家定稿）
用法：python scripts/build_site.py
"""
import os, re, json, shutil, html, hashlib
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HB = os.path.join(ROOT, "handbook")
OUT = os.path.join(ROOT, "docs")

ORDER = ["00-代序", "02-大学第一课-重新认识自己", "03-我不喜欢我的专业", "04-住在一个屋檐下",
         "09-大学要不要谈恋爱", "10-考完就忘这门课给你留下了什么", "11-别再问老师在你吗",
         "15-心理咨询不影响评优评先但硬扛影响一切", "05-大学生活本质是一次精力管理", "01-入党",
         "06-AI都能搜了还学信息检索吗", "07-想保研从推免倒推校园规划", "08-大一就聊找工作是不是想太早了",
         "12-这份手册建议你在出事前翻一次", "13-挂科了我是不是完了", "14-该拿的资助大大方方拿",
         "16-休学这一年会影响找工作吗", "17-医保和学平险先报哪一个",
         "AI-00-先摸底", "AI-01-先立心", "AI-02-什么是AI", "AI-03-领弹药",
         "AI-04-为什么别人AI做得好", "AI-11-收藏了100条提示词还是用不好AI", "AI-12-看不进去书让AI提问你",
         "AI-09-边界", "AI-05-用AI学一门课", "AI-06-用AI写论文作业", "AI-07-用AI做竞赛项目",
         "AI-08-用AI找工作", "AI-10-你的第一个项目"]

EMOJI = {"00-代序": "🧭", "02-大学第一课-重新认识自己": "🪞", "03-我不喜欢我的专业": "🔀",
         "04-住在一个屋檐下": "🏠", "05-大学生活本质是一次精力管理": "⚖️", "01-入党": "✒️",
         "06-AI都能搜了还学信息检索吗": "🔍", "07-想保研从推免倒推校园规划": "🎓",
         "08-大一就聊找工作是不是想太早了": "💼", "09-大学要不要谈恋爱": "💘",
         "10-考完就忘这门课给你留下了什么": "📖", "11-别再问老师在你吗": "🙋",
         "12-这份手册建议你在出事前翻一次": "📋", "13-挂科了我是不是完了": "📉",
         "14-该拿的资助大大方方拿": "🛡️", "15-心理咨询不影响评优评先但硬扛影响一切": "☔",
         "16-休学这一年会影响找工作吗": "⏸️", "17-医保和学平险先报哪一个": "🩺", "AI-00-先摸底": "🧪", "AI-01-先立心": "🧱",
         "AI-02-什么是AI": "👥", "AI-03-领弹药": "🎁", "AI-04-为什么别人AI做得好": "🎯",
         "AI-05-用AI学一门课": "📚", "AI-06-用AI写论文作业": "📝", "AI-07-用AI做竞赛项目": "🏆",
         "AI-08-用AI找工作": "💼", "AI-09-边界": "🚧", "AI-10-你的第一个项目": "🛠️",
         "AI-11-收藏了100条提示词还是用不好AI": "💬", "AI-12-看不进去书让AI提问你": "❓"}

QUOTES = {"00-代序": "大学四年该主动抓什么，先把地图铺开",
          "02-大学第一课-重新认识自己": "你不是变弱了，是尺子换了",
          "03-我不喜欢我的专业": "不喜欢是真的，但别让它替你做决定",
          "04-住在一个屋檐下": "说清边界，说不动就找辅导员",
          "05-大学生活本质是一次精力管理": "大学生活，本质是一次精力管理",
          "01-入党": "写申请书不丢人，想清楚为什么写才是开始",
          "06-AI都能搜了还学信息检索吗": "会提问、会找源头、会核实——差距只剩这些",
          "07-想保研从推免倒推校园规划": "规则都是公开的",
          "08-大一就聊找工作是不是想太早了": "越早看市场，纠偏的成本越低",
          "09-大学要不要谈恋爱": "不劝你谈，也不替你担保结果",
          "10-考完就忘这门课给你留下了什么": "先兜住六成，再学剩下的四成",
          "11-别再问老师在你吗": "不需要讨好任何人，靠谱就是你的底气",
          "12-这份手册建议你在出事前翻一次": "出了什么事，翻哪一章",
          "13-挂科了我是不是完了": "别把一次 59 分，过成四年的阴影",
          "14-该拿的资助大大方方拿": "该拿的资助，大大方方拿",
          "15-心理咨询不影响评优评先但硬扛影响一切": "求助是正常的路，不用等撑不住",
          "16-休学这一年会影响找工作吗": "学籍在，暂停仍有制度通道，复学时限以本校规定为准",
          "17-医保和学平险先报哪一个": "医保先报，剩下的再拿去学平险问",
          "AI-00-先摸底": "地图不是考试，位置会随使用变化",
          "AI-01-先立心": "工具一直在换，动机从来没换过",
          "AI-02-什么是AI": "AI 是新来的同事，不是神",
          "AI-03-领弹药": "免费额度够用，别急着充钱",
          "AI-04-为什么别人AI做得好": "聊完之后，你手里要剩下什么",
          "AI-05-用AI学一门课": "主动测试产生的，才是真能力",
          "AI-06-用AI写论文作业": "先确认课程允许，用了就说明",
          "AI-07-用AI做竞赛项目": "AI 替不了你说：这个数据是我自己测的",
          "AI-08-用AI找工作": "摆出来的每一样，都得是真的",
          "AI-09-边界": "AI 是副驾驶，你是司机",
          "AI-10-你的第一个项目": "反复出现的麻烦，就是你的第一个项目",
          "AI-11-收藏了100条提示词还是用不好AI": "告诉我答案，不如给我启示",
          "AI-12-看不进去书让AI提问你": "答不上来的那三个，就是你要学的全部"}

RELATED = {"02-大学第一课-重新认识自己": ["03-我不喜欢我的专业", "10-考完就忘这门课给你留下了什么"],
           "03-我不喜欢我的专业": ["07-想保研从推免倒推校园规划", "16-休学这一年会影响找工作吗"],
           "04-住在一个屋檐下": ["11-别再问老师在你吗", "15-心理咨询不影响评优评先但硬扛影响一切"],
           "09-大学要不要谈恋爱": ["15-心理咨询不影响评优评先但硬扛影响一切", "04-住在一个屋檐下"],
           "10-考完就忘这门课给你留下了什么": ["13-挂科了我是不是完了", "06-AI都能搜了还学信息检索吗"],
           "11-别再问老师在你吗": ["12-这份手册建议你在出事前翻一次", "06-AI都能搜了还学信息检索吗"],
           "15-心理咨询不影响评优评先但硬扛影响一切": ["16-休学这一年会影响找工作吗", "04-住在一个屋檐下"],
           "05-大学生活本质是一次精力管理": ["07-想保研从推免倒推校园规划", "11-别再问老师在你吗"],
           "01-入党": ["12-这份手册建议你在出事前翻一次", "11-别再问老师在你吗"],
           "06-AI都能搜了还学信息检索吗": ["AI-04-为什么别人AI做得好", "07-想保研从推免倒推校园规划"],
           "07-想保研从推免倒推校园规划": ["10-考完就忘这门课给你留下了什么", "08-大一就聊找工作是不是想太早了"],
           "08-大一就聊找工作是不是想太早了": ["14-该拿的资助大大方方拿", "11-别再问老师在你吗"],
           "12-这份手册建议你在出事前翻一次": ["16-休学这一年会影响找工作吗", "15-心理咨询不影响评优评先但硬扛影响一切"],
           "13-挂科了我是不是完了": ["14-该拿的资助大大方方拿", "07-想保研从推免倒推校园规划"],
           "14-该拿的资助大大方方拿": ["12-这份手册建议你在出事前翻一次", "08-大一就聊找工作是不是想太早了"],
           "15-心理咨询不影响评优评先但硬扛影响一切": ["16-休学这一年会影响找工作吗", "04-住在一个屋檐下"],
           "16-休学这一年会影响找工作吗": ["15-心理咨询不影响评优评先但硬扛影响一切", "07-想保研从推免倒推校园规划"],
           "17-医保和学平险先报哪一个": ["12-这份手册建议你在出事前翻一次", "14-该拿的资助大大方方拿"],
           "AI-00-先摸底": ["AI-04-为什么别人AI做得好", "AI-10-你的第一个项目"],
           "AI-04-为什么别人AI做得好": ["AI-12-看不进去书让AI提问你", "AI-05-用AI学一门课"],
           "AI-11-收藏了100条提示词还是用不好AI": ["AI-04-为什么别人AI做得好", "AI-12-看不进去书让AI提问你"],
           "AI-12-看不进去书让AI提问你": ["AI-04-为什么别人AI做得好", "AI-05-用AI学一门课"],
           "AI-09-边界": ["AI-05-用AI学一门课", "AI-06-用AI写论文作业"]}

SITUATIONS = [
    (["室友", "阴阳", "被孤立", "宿舍矛盾", "睡不着"], "04-住在一个屋檐下"),
    (["挂科", "重修", "补考", "绩点"], "13-挂科了我是不是完了"),
    (["撑不住", "睡不好", "心慌", "心理", "咨询"], "15-心理咨询不影响评优评先但硬扛影响一切"),
    (["休学", "延毕", "退学", "学籍", "留级"], "16-休学这一年会影响找工作吗"),
    (["医保", "报销", "校医院", "转诊", "异地就医", "学平险"], "17-医保和学平险先报哪一个"),
    (["资助", "助学金", "贷款", "钱不够", "生活费"], "14-该拿的资助大大方方拿"),
    (["保研", "推免", "读研"], "07-想保研从推免倒推校园规划"),
    (["求职", "实习", "秋招", "简历", "面试", "找工作"], "08-大一就聊找工作是不是想太早了"),
    (["恋爱", "表白", "分手", "脱单"], "09-大学要不要谈恋爱"),
    (["转专业", "不喜欢专业"], "03-我不喜欢我的专业"),
    (["入党", "党员"], "01-入党"),
    (["班委", "学生会"], "05-大学生活本质是一次精力管理"),
    (["提问", "在吗", "问老师", "问问题"], "11-别再问老师在你吗"),
    (["信息差", "搜不到", "资料"], "06-AI都能搜了还学信息检索吗"),
    (["处分", "申诉", "手册"], "12-这份手册建议你在出事前翻一次"),
    (["学 AI", "AI 入门", "AI 怎么上手"], "AI-00-先摸底"),
]

GROUPS = [("人际 · 心态", "🫂", ["02-大学第一课-重新认识自己", "04-住在一个屋檐下",
                                  "09-大学要不要谈恋爱", "11-别再问老师在你吗",
                                  "15-心理咨询不影响评优评先但硬扛影响一切"]),
          ("学业 · 路径", "📚", ["03-我不喜欢我的专业", "05-大学生活本质是一次精力管理",
                                  "10-考完就忘这门课给你留下了什么", "13-挂科了我是不是完了",
                                  "07-想保研从推免倒推校园规划", "08-大一就聊找工作是不是想太早了",
                                  "01-入党", "06-AI都能搜了还学信息检索吗"]),
          ("制度 · 事务", "📋", ["12-这份手册建议你在出事前翻一次", "14-该拿的资助大大方方拿",
                                  "16-休学这一年会影响找工作吗", "17-医保和学平险先报哪一个"])]
GROUP_NAME = {}
for _n, _i, _s in GROUPS:
    for _x in _s:
        GROUP_NAME[_x] = _n
AI_MODES = [("模式一 · 起点", "🌱", ["AI-00-先摸底", "AI-01-先立心", "AI-02-什么是AI", "AI-03-领弹药"]),
            ("模式二 · 提问", "💬", ["AI-04-为什么别人AI做得好", "AI-11-收藏了100条提示词还是用不好AI",
                                      "AI-12-看不进去书让AI提问你"]),
            ("模式三 · 边界", "🚧", ["AI-09-边界"]),
            ("模式四 · 场景协同", "🎬", ["AI-05-用AI学一门课", "AI-06-用AI写论文作业",
                                          "AI-07-用AI做竞赛项目", "AI-08-用AI找工作"]),
            ("模式五 · 造工具与沉淀", "🛠️", ["AI-10-你的第一个项目"])]
for _n, _i, _s in AI_MODES:
    for _x in _s:
        GROUP_NAME[_x] = _n

CSS = """
:root{--paper:#FAF7F0;--ink:#1E293B;--amber:#F59E0B;--amber-d:#D97706;--line:#E7E0D3;
--card:#FFFDF8;--muted:#64748B;--note:#FEF3C7;--ok:#DCFCE7;--warn:#FEE2E2;--tape:rgba(244,208,111,.65)}
[data-theme=dark]{--paper:#0F172A;--ink:#E2E8F0;--amber:#FBBF24;--amber-d:#D97706;--line:#334155;
--card:#1E293B;--muted:#94A3B8;--note:#3B3119;--ok:#12321F;--warn:#3B1D1D;--tape:rgba(244,208,111,.35)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);
font:16px/1.8 "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif}
a{color:inherit;text-decoration:none}a:hover{color:var(--amber-d)}
#bar{position:fixed;top:0;left:0;height:3px;width:0;background:var(--amber);z-index:99}
.topbar{display:flex;align-items:center;gap:12px;padding:12px 20px;border-bottom:1px solid var(--line);
position:sticky;top:0;background:var(--paper);z-index:20}
.logo{font-family:"Noto Serif SC","SimSun",serif;font-weight:700;font-size:19px;flex-shrink:0}
.spacer{flex:1}
.btn{display:inline-block;background:var(--amber);color:#0B1220;padding:8px 14px;border-radius:2px;
font-weight:700;font-size:14.5px;border:none;cursor:pointer}
.btn:hover{background:var(--amber-d);color:#fff}
.ghost{background:none;border:1px solid var(--line);color:var(--ink);padding:6px 10px;border-radius:2px;cursor:pointer}
.wrap{max-width:860px;margin:0 auto;padding:0 20px}
h1{font-family:"Noto Serif SC","SimSun",serif;font-size:32px;line-height:1.35;margin:30px 0 4px}
h2{font-family:"Noto Serif SC",serif;font-size:23px;margin:46px 0 14px;padding-left:12px;border-left:4px solid var(--amber)}
h3{font-size:19px;margin:28px 0 10px;font-weight:700}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0 6px}
.badge{font-size:13px;background:var(--card);border:1px solid var(--line);padding:2px 10px;border-radius:2px;color:var(--muted)}
.tldr{border-left:3px solid var(--amber);background:var(--card);padding:12px 16px;margin:18px 0;font-size:16px}
.tablewrap{overflow-x:auto;margin:20px 0}
table{border-collapse:collapse;width:100%;font-size:15px;min-width:480px}
th,td{border:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}th{background:var(--card)}
code{font-family:Consolas,"JetBrains Mono",monospace;font-size:14px;background:var(--card);border:1px solid var(--line);padding:1px 6px}
pre{background:var(--card);border:1px solid var(--line);padding:14px;overflow-x:auto}pre code{border:none;background:none;padding:0}
blockquote{margin:22px 0;padding:4px 18px;border-left:3px solid var(--line);color:var(--muted)}
blockquote em{color:var(--ink)}
.note{font-size:14px;color:var(--muted);border-top:1px dashed var(--line);margin-top:36px;padding-top:12px}
.footer{border-top:1px solid var(--line);margin-top:52px;padding:24px 20px 56px;font-size:15px;color:var(--muted)}
.footer .hot{color:var(--amber-d)}
[data-theme=dark] .footer .hot{color:var(--amber)}
.navline{font-size:14.5px;margin:24px 0 2px}
.kw{font-size:15px;margin:12px 0 30px;color:var(--muted)}
.imgfull{width:100%;display:block;border:1px solid var(--line);margin:14px 0 22px}
.lead{font-size:17px;line-height:1.7;margin:14px 0 18px}
.startbtn{display:inline-block;border:1px solid var(--amber);background:var(--note);color:var(--ink);
padding:9px 16px;border-radius:2px;font-weight:700;font-size:15px;margin:2px 0 22px}
.startbtn:hover{background:var(--amber);color:#0B1220}
details.map{margin:22px 0 30px;border:1px solid var(--line);background:var(--card);padding:12px 16px}
details.map summary{cursor:pointer;font-weight:700;font-size:15.5px;color:var(--amber-d)}
[data-theme=dark] details.map summary{color:var(--amber)}
details.map .imgfull{margin:12px 0 0}
mark{background:var(--note);color:inherit;padding:0 2px}
.waterfall{columns:1;column-gap:16px}@media(min-width:640px){.waterfall{columns:2}}
.wcard{break-inside:avoid;background:var(--card);border:1px solid var(--line);border-radius:2px;
padding:16px;margin:0 0 16px;position:relative;transition:transform .12s cubic-bezier(.2,.8,.2,1),box-shadow .12s}
.wcard:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(30,41,59,.08)}
.wcard.read{border-left:3px solid var(--amber)}
.cover{position:relative;height:60px;display:flex;align-items:center;justify-content:center;font-size:30px;
margin:-16px -16px 12px;border-radius:2px 2px 0 0;border-bottom:1px solid var(--line)}
.c0{background:var(--note)}.c1{background:var(--ok)}.c2{background:var(--warn)}
.clabel{position:absolute;left:12px;bottom:8px;font-size:11.5px;line-height:1.2;color:var(--ink);
background:var(--card);border:1px solid var(--line);padding:2px 7px;border-radius:2px}
.wcard h4{margin:4px 0 6px;font-size:16.5px}.wcard p{margin:0;font-size:14px;color:var(--muted)}
.readmark{display:none;margin-top:10px;font-size:12px;color:var(--amber-d);line-height:1.4}
.wcard.read .readmark{display:block}
[data-theme=dark] .readmark{color:var(--amber)}
/* 搜索结果：紧凑列表行，与首页瀑布流卡片区分 */
.sresult{padding:14px 0;border-bottom:1px dashed var(--line)}
.sresult:first-child{border-top:1px dashed var(--line)}
.sresult a{font-size:17px;font-weight:700;font-family:"Noto Serif SC","SimSun",serif}
.sresult p{margin:4px 0 0;font-size:14px;color:var(--muted);line-height:1.6}
.sresult .sdate{font-size:12px;color:var(--muted);margin-left:8px;font-weight:400;font-family:sans-serif}
.sresult.direct{background:var(--note);padding:14px 16px;border:1px solid var(--line);border-radius:2px;margin:0 0 12px}
.sresult.direct a{color:var(--amber-d)}
.sticker{position:absolute;width:64px;right:6px;top:-10px;transform:rotate(6deg);opacity:.92}
.qchips{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 30px}
.qchip{background:var(--card);border:1px solid var(--line);padding:7px 14px;border-radius:2px;font-size:14.5px;cursor:pointer}
.qchip:hover{border-color:var(--amber);color:var(--amber-d)}
.rel{display:flex;gap:12px;overflow-x:auto;padding:6px 0 12px}
.rel a{flex:0 0 220px;border:1px solid var(--line);background:var(--card);padding:10px 14px;font-size:14.5px;border-radius:2px}
.mode{margin:34px 0 10px;font-family:"Noto Serif SC",serif;font-size:20px;font-weight:700;color:var(--amber-d)}
[data-theme=dark] .mode{color:var(--amber)}
.sign{border:1px solid var(--line);background:var(--card);padding:16px;margin:18px 0}
.sign img{width:100%;max-width:360px;display:none;border:1px solid var(--line)}
.hero{position:relative;padding-top:8px}
.hero .tape{position:absolute;width:120px;left:38%;top:2px;transform:rotate(-3deg)}
.grid2{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px;margin:22px 0}
.dice{position:fixed;right:18px;bottom:76px;width:46px;height:46px;font-size:24px;border-radius:2px;
border:1px solid var(--line);background:var(--card);cursor:pointer;box-shadow:0 4px 14px rgba(30,41,59,.14)}
.totop{position:fixed;right:18px;bottom:20px;width:46px;height:46px;font-size:20px;border-radius:2px;
border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;box-shadow:0 4px 14px rgba(30,41,59,.14)}
.dice:hover{animation:spin .6s cubic-bezier(.3,0,.2,1)}@keyframes spin{to{transform:rotate(720deg)}}
details.toc{margin:14px 0 6px;border:1px solid var(--line);background:var(--card);padding:8px 14px}
details.toc summary{cursor:pointer;font-size:14.5px;font-weight:700;color:var(--muted)}
details.toc ol{margin:8px 0 4px;padding-left:20px;font-size:14.5px;line-height:1.9}
.readbar{display:inline-block;margin-left:12px;font-size:13.5px;color:var(--muted);vertical-align:middle}
.fade{animation:fin .2s cubic-bezier(.2,.8,.2,1)}@keyframes fin{from{opacity:0;transform:translateY(8px)}}
@media(max-width:639px){.sticker{display:none}h1{font-size:26px}}
"""


def strip_nav(text):
    return "\n".join(ln for ln in text.split("\n") if not ln.startswith("[← 上一篇"))


def parse_article(path):
    raw = strip_nav(open(path, encoding="utf-8").read())
    lines = raw.split("\n")
    title = lines[0].lstrip("# ").strip()
    rest = "\n".join(lines[1:])
    m = re.search(r"^>\s*([^\n]*Awesome[^\n]*)\n((?:^>[^\n]*\n?)*)", rest, re.M)
    tldr, date = "", ""
    if m:
        block = m.group(0)
        rest = rest.replace(block, "", 1)
        dm = re.search(r"最近核验：(\d{4}-\d{2}-\d{2})", block)
        date = dm.group(1) if dm else ""
        lm = re.search(r"读完你能拿走：([^\n]*)", block)
        if lm:
            tldr = lm.group(1).strip()
        else:
            bl = [l.lstrip("> ").strip() for l in block.split("\n") if l.startswith(">")]
            tldr = re.sub(r"[*]", "", bl[1]).strip() if len(bl) > 1 else ""
    body = markdown.markdown(rest, extensions=["tables", "fenced_code"])
    return title, date, tldr, body


def clean_text(md_text):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", md_text)
    t = re.sub(r"[|#>*`\\\[\]()！？：；（）—]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def read_file(stem):
    return open(os.path.join(HB, stem + ".md"), encoding="utf-8").read()


TITLES, DATES, TLDRS, BODIES, HASH = {}, {}, {}, {}, {}
for stem in ORDER:
    t, d, tl, b = parse_article(os.path.join(HB, stem + ".md"))
    TITLES[stem], DATES[stem], TLDRS[stem], BODIES[stem] = t, d, tl, b
    HASH[stem] = int(hashlib.md5(stem.encode()).hexdigest(), 16)

os.makedirs(os.path.join(OUT, "articles"), exist_ok=True)
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
for a in ["banner.svg", "banner-mobile.svg", "overview.svg"]:
    shutil.copy(os.path.join(ROOT, "assets", a), os.path.join(OUT, "assets", a))

TAPE = ('<svg class="tape" viewBox="0 0 120 28"><rect width="120" height="28" fill="rgba(244,208,111,.65)"'
        ' transform="rotate(-2 60 14)"/></svg>')
ARROW = ('<svg viewBox="0 0 60 40" width="46"><path d="M6 8 C 24 2, 40 14, 50 30" stroke="#F59E0B" '
         'stroke-width="2.5" fill="none" stroke-linecap="round"/><path d="M42 26 L50 30 L44 36" '
         'stroke="#F59E0B" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>')
NOTE = ('<svg viewBox="0 0 60 60" width="52"><rect x="4" y="4" width="52" height="52" fill="#FEF3C7" '
        'stroke="#E7E0D3"/><path d="M4 4 L14 14 M56 4 L46 14 M4 56 L14 46" stroke="#FDE68A" stroke-width="2"/></svg>')


def page(title, body, rel="", date="", prev=None, nxt=None, is_article=False, stem=""):
    pre = "" if is_article else "articles/"
    pv = f'<a class="navline-a" href="{pre}{prev}.html">← {TITLES[prev]}</a>' if prev else ""
    nx = f'<a class="navline-a" href="{pre}{nxt}.html">{TITLES[nxt]} →</a>' if nxt else ""
    sep = " ｜ " if prev and nxt else ""
    navline = f'<p class="navline">{pv}{sep}{nx}</p>' if (prev or nxt) else ""
    head = ""
    if is_article:
        ico = EMOJI.get(stem, "📄")
        grp = GROUP_NAME.get(stem, "代序 · 全书入口")
        tldr = f'<div class="tldr">📌 读完你能拿走：{TLDRS[stem]}</div>' if TLDRS.get(stem) else ""
        toc = '<details class="toc"><summary>本篇目录</summary><div id="toclist"></div></details>' if "<h2>" in BODIES.get(stem, "") else ""
        head = (f'<h1>{ico} {html.escape(title)}</h1>'
                f'<div class="meta"><span class="badge">{html.escape(grp)}</span>'
                f'<span class="badge">核验 {date}</span></div>{tldr}{toc}')
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="辅导员写的成长手册 · 每篇一个真问题 · 开源">
<title>{html.escape(title)} · 成长手册</title><style>{CSS}</style></head>
<body data-theme=""><div id="bar"></div>
<div class="topbar"><a class="logo" href="{rel}index.html">📖 成长手册</a><span class="spacer"></span>
<form action="{rel}search.html" style="flex:1;display:flex"><input name="q" placeholder="输入问题：挂科 / 休学 / 资助…" style="flex:1;max-width:320px;padding:7px 12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:14.5px"></form>
<button class="ghost" onclick="cycleTheme()" id="tbtn" title="切换主题">🌓</button></div>
<div class="wrap">
{head}
{body}
</div>
<div class="footer"><div class="wrap">
<p><span class="hot">想找人聊聊 → <a href="tel:12356">12356</a></span>（全国心理援助热线；即时自伤/伤人危险先拨 <a href="tel:120">120</a>/<a href="tel:110">110</a>，不等热线排线）｜ 校园内：辅导员 / 心理中心 ｜ 想帮忙改进 → <a href="https://github.com/xpsmsn/awesome-college-student/issues">提 Issue</a></p>
<p style="font-size:13px">核验 {date or "2027-01-01"} · 开源 CC BY-NC-SA 4.0 · 辅导员写的，不灌鸡汤</p>
{navline}</div></div>
<button class="dice" onclick="diceGo()" title="随手翻一篇">🎲</button>
<button class="totop" onclick="toTop()" title="回到顶部">↑</button>
<script>
var STEMS={json.dumps(ORDER, ensure_ascii=False)};
window.toTop=function(){{window.scrollTo({{top:0,behavior:'smooth'}});}};
window.diceGo=function(){{var p='{rel}'==='../'?'':'articles/';location.href=p+STEMS[Math.floor(Math.random()*STEMS.length)]+'.html';}};
{(
"var ol=document.getElementById('toclist');if(ol){var hs=document.querySelectorAll('.wrap h2');"
"if(hs.length){var s='<ol>';hs.forEach(function(h,i){var id='s'+i;h.id=id;"
"s+='<li><a href=\"#'+id+'\">'+h.textContent+'</a></li>';});"
"ol.innerHTML=s+'</ol>';}}"
) if is_article else ""}

(function(){{var s=localStorage.getItem('theme')||'auto';apply(s);
window.cycleTheme=function(){{var cur=localStorage.getItem('theme')||'auto';
var seq=['auto','light','dark'],v=seq[(seq.indexOf(cur)+1)%3];localStorage.setItem('theme',v);apply(v);}};
function apply(v){{var dark=v==='dark'||(v==='auto'&&window.matchMedia('(prefers-color-scheme: dark)').matches);
document.documentElement.setAttribute('data-theme',dark?'dark':'light');
document.getElementById('tbtn').textContent=v==='auto'?'🌓':(v==='dark'?'🌙':'☀️');}}
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change',function(){{if((localStorage.getItem('theme')||'auto')==='auto')apply('auto');}});
window.markRead=function(id){{var r=JSON.parse(localStorage.getItem('readIds')||'[]');if(r.indexOf(id)<0){{r.push(id);localStorage.setItem('readIds',JSON.stringify(r));}}}};
window.addEventListener('scroll',function(){{var h=document.documentElement;var p=h.scrollTop/(h.scrollHeight-h.clientHeight)*100;
document.getElementById('bar').style.width=p+'%';}});
{f'window.markRead("{stem}");' if is_article else ""}
}})();
</script></body></html>"""


def fix_links(html_body):
    """文章页在 docs/articles/ 下：把正文里的 .md 相对链接转成同目录 .html，目录链接回首页；表格包横向滚动容器。"""
    html_body = re.sub(r"<table>.*?</table>",
                       lambda m: '<div class="tablewrap">' + m.group(0) + '</div>',
                       html_body, flags=re.S)
    def _fix(m):
        u = m.group(1)
        if u == "../README.md":
            return 'href="../index.html"'
        if u.startswith("../") and not u.startswith("http"):
            return 'href="../' + u + '"'
        if ".md" in u and not u.startswith("http"):
            u = u.replace(".md", ".html", 1)
            if not u.startswith("../"):
                u = u.lstrip("./")
        return 'href="' + u + '"'
    return re.sub(r'href="([^"]+)"', _fix, html_body)


for i, stem in enumerate(ORDER):
    prev = ORDER[i - 1] if i > 0 else None
    nxt = ORDER[i + 1] if i < len(ORDER) - 1 else None
    no = str(ORDER.index(stem) + 1).zfill(2)
    sign_js = (f"function makeSign(){{var c=document.createElement('canvas');c.width=1080;c.height=1440;"
               f"var x=c.getContext('2d');x.fillStyle='#1E293B';x.fillRect(0,0,1080,1440);"
               f"x.fillStyle='#F59E0B';x.fillRect(60,60,120,10);"
               f"x.fillStyle='#F1F5F9';x.font='700 54px \"Noto Serif SC\",\"SimSun\",serif';"
               f"x.fillText('生存签 · {no}',60,170);"
               f"x.fillStyle='#FBBF24';x.font='46px \"Noto Serif SC\",\"SimSun\",serif';"
               f"var q={json.dumps(QUOTES.get(stem, TITLES[stem]), ensure_ascii=False)};"
               f"var line='',lines=[],y=380;for(var ch of q){{if(x.measureText(line+ch).width>860){{lines.push(line);line=ch;}}else line+=ch;}}lines.push(line);"
               f"lines.forEach(function(l){{x.fillText(l,60,y);y+=80;}});"
               f"x.fillStyle='#94A3B8';x.font='26px sans-serif';x.fillText('Awesome College Student · 成长手册',60,1330);"
               f"x.fillText('核验 {DATES[stem]}',60,1380);"
               f"var img=c.toDataURL('image/png');var im=document.getElementById('signimg');"
               f"im.src=img;im.style.display='block';"
               f"var dl=document.getElementById('signdl');dl.href=img;dl.style.display='inline-block';}}")
    sign_block = (f'<div class="sign"><h3>📮 生存签 · 长按保存或点击下载</h3>'
                  f'<p style="font-size:14.5px;color:var(--muted)">把这一篇的一句话，生成一张可分享的签图。</p>'
                  f'<img id="signimg" alt="生存签" style="display:none">'
                  f'<p><button class="btn" onclick="makeSign()">生成这篇的生存签</button> '
                  f'<a id="signdl" class="btn" style="display:none" download="生存签-{no}.png">下载图片</a></p></div>')
    body = fix_links(BODIES[stem]) + sign_block
    related = RELATED.get(stem, [])
    if related:
        cards = "".join(f'<a href="{r}.html">{EMOJI.get(r, "📄")} {TITLES[r]}</a>' for r in related)
        body += f'<h2>🧭 相关处境</h2><div class="rel">{cards}</div>'
    html_out = page(TITLES[stem], body, "../", DATES[stem], prev, nxt,
                    is_article=True, stem=stem) + f"<script>{sign_js}</script>"
    open(os.path.join(OUT, "articles", stem + ".html"), "w", encoding="utf-8").write(html_out)


def short(text, n=52):
    text = text.strip()
    if len(text) <= n:
        return text
    cut = text[:n]
    for sep in [" + ", "，", "、", "；", "。"]:
        p = cut.rfind(sep)
        if p >= 26:
            return cut[:p].rstrip(" +、，；。") + "…"
    return cut.rstrip(" +、，；。") + "…"


def cards_html(stems):
    out = ""
    for s in stems:
        c = HASH[s] % 3
        t = short(TLDRS.get(s) or "全书入口 · 建议先读")
        out += (f'<div class="wcard fade" data-id="{s}">'
                f'<div class="cover c{c}"><span class="cemoji">{EMOJI.get(s, "📄")}</span>'
                f'<span class="clabel">{GROUP_NAME.get(s, "")}</span></div>'
                f'<h4><a href="articles/{s}.html">{TITLES[s]}</a></h4>'
                f'<p>{t}</p>'
                f'<span class="readmark" data-read="{s}">✓ 已读</span></div>')
    return out


def group_html(name, icon, stems):
    return f'<h3 class="mode">{icon} {name}</h3><div class="waterfall">{cards_html(stems)}</div>'


TOP_CHIPS = ["室友", "挂科", "撑不住", "资助", "保研", "找工作", "问老师", "学 AI"]
chips = "".join(f'<span class="qchip" onclick=\'go("{k}")\'>{k}</span>' for k in TOP_CHIPS)
situ_js = json.dumps([{"pats": p, "id": i} for p, i in SITUATIONS], ensure_ascii=False)

modes_html = "".join(f'<h3 class="mode">{icon} {name}</h3><div class="waterfall">{cards_html(stems)}</div>'
                     for name, icon, stems in AI_MODES)

home_body = f"""
<div class="hero"><picture><source media="(max-width:639px)" srcset="assets/banner-mobile.svg"><img class="imgfull" src="assets/banner.svg" alt="成长手册"></picture></div>
<p class="lead">写给中国大学生的 31 个真问题：挂科、转专业、资助、医保、室友、保研、求职、用 AI。<b>不按章节翻，遇到什么点什么。</b></p>
<a class="startbtn" href="articles/00-代序.html">🧭 不知道先点哪？先读代序（3 分钟）</a><span class="readbar" id="readbar"></span>
<div class="qchips">{chips}</div>
<details class="map"><summary>🗺️ 想先看 31 篇全貌？点开地图</summary>
<div style="overflow-x:auto"><img class="imgfull" style="min-width:720px" src="assets/overview.svg" alt="项目全貌"></div></details>
<h2>🫱 你现在的问题是什么？</h2>
{"".join(group_html(n, i, s) for n, i, s in GROUPS)}
<h2>🤖 要用 AI 时 · 工具箱</h2>
<p style="font-size:15px;color:var(--muted)">五个模式，循序渐进，每个模式以一个落地案例收尾。先做 AI-00 自评定档。</p>
{modes_html}
<h2>🔜 点单池 · 下一批就写这些</h2>
<p style="font-size:15.5px">复学准备 ｜ 失恋了怎么办 ｜ 申诉实操 ｜ 校外租房与兼职 ｜ 秋招冲刺 ——
<a href="https://github.com/xpsmsn/awesome-college-student/issues">想催更哪个，开 Issue</a>。</p>
"""
go_js = ("var SITUATIONS=" + situ_js + ";" +
         "function go(k){" +
         "var s=SITUATIONS.find(function(x){return x.pats.indexOf(k)>=0;});" +
         "if(s)location.href='articles/'+s.id+'.html';}" +
         "var r=JSON.parse(localStorage.getItem('readIds')||'[]');" +
         "document.querySelectorAll('.wcard[data-id]').forEach(function(c){" +
         "if(r.indexOf(c.getAttribute('data-id'))>=0)c.classList.add('read');});" +
         "var rb=document.getElementById('readbar');if(rb)rb.textContent='已读 '+r.length+' / '+STEMS.length+' 篇';")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
    page("成长手册 · 首页", home_body).replace("</body>",
    "<script>" + go_js + "</script></body>"))

# —— 搜索页 ——
entries = [{"t": TITLES[s], "u": f"articles/{s}.html", "d": DATES[s],
            "s": TLDRS.get(s, ""),
            "x": re.sub(r"\s+", " ", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1",
            re.sub(r"[|#>*`]", " ", strip_nav(read_file(s)))))} for s in ORDER]
SITU_JSON = json.dumps([{"pats": pats, "id": sid} for pats, sid in SITUATIONS], ensure_ascii=False)
search_html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>搜索 · 成长手册</title><style>{CSS}</style></head><body data-theme="">
<div class="topbar"><a class="logo" href="index.html">📖 成长手册</a><span class="spacer"></span>
<button class="ghost" onclick="cycleTheme()" id="tbtn" title="切换主题">🌓</button></div>
<div class="wrap"><h1>🔍 搜索</h1>
<p><input id="q" placeholder="输入问题：挂科 / 休学 / 资助 / 室友…" style="width:100%;padding:12px;font-size:16.5px;border:1px solid var(--line);background:var(--card);color:var(--ink)"></p>
<p class="kw">先给最贴的一篇，再列全文命中的篇目。</p>
<div id="r"></div></div>
<script>
const IDX={json.dumps(entries, ensure_ascii=False)};
const SITU={SITU_JSON};
const EMOJI={json.dumps(EMOJI, ensure_ascii=False)};
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
var seen={{}};
function render(){{var q=document.getElementById('q').value.trim().toLowerCase();
if(!q){{document.getElementById('r').innerHTML='';return;}}
var direct=SITU.filter(function(s){{return s.pats.some(function(p){{return q.indexOf(p)>=0;}});}});
var hits=IDX.filter(function(e){{return q.split(/\\s+/).every(function(t){{return (e.t+e.s+e.x).toLowerCase().indexOf(t)>=0;}});}});
function score(e){{var t0=q.split(/\\s+/)[0],v=0;
if(e.t.toLowerCase().indexOf(t0)>=0)v+=100;
if(e.s.toLowerCase().indexOf(t0)>=0)v+=40;
var p=e.x.toLowerCase().indexOf(t0);if(p>=0)v+=Math.max(0,30-p/100);
return v;}}
hits.sort(function(a,b){{return score(b)-score(a);}});
var out='';seen={{}};
direct.forEach(function(s){{var hp=s.pats.find(function(p){{return q.indexOf(p)>=0;}});
var e=IDX.find(function(x){{return x.u.indexOf(s.id)>=0;}});
if(e&&!seen[e.u]){{seen[e.u]=1;out+='<div class="sresult direct"><a href="'+e.u+'">→ 处境直达：'+esc(e.t)+'</a><p>关键词「'+esc(hp)+'」对应这一篇</p></div>';}}}});
hits.forEach(function(e){{if(seen[e.u])return;seen[e.u]=1;
var k=e.u.replace('articles/','').replace('.html','');
var t0=q.split(/\\s+/)[0],src=e.s+' '+e.x,pos=src.toLowerCase().indexOf(t0);
var snip=pos>28?src.slice(Math.max(0,pos-22),pos+72):src.slice(0,90);
var hi=esc(snip);
if(t0){{var tk=esc(t0),i=hi.toLowerCase().indexOf(tk.toLowerCase());
if(i>=0)hi=hi.slice(0,i)+'<mark>'+hi.slice(i,i+tk.length)+'</mark>'+hi.slice(i+tk.length);}}
out+='<div class="sresult"><a href="'+e.u+'">'+(EMOJI[k]||'📄')+' '+esc(e.t)+'<span class="sdate">核验 '+e.d+'</span></a><p>'+hi+'…</p></div>';}});
document.getElementById('r').innerHTML=out||'<p>没有命中——换个说法，或去 <a href="https://github.com/xpsmsn/awesome-college-student/issues">Issue 点单</a>。</p>';}}
var m=location.search.match(/[?&]q=([^&]*)/);
if(m){{document.getElementById('q').value=decodeURIComponent(m[1].replace(/\\+/g,' '));}}
document.getElementById('q').addEventListener('input',render);render();
(function(){{var s=localStorage.getItem('theme')||'auto';apply(s);
window.cycleTheme=function(){{var cur=localStorage.getItem('theme')||'auto';
var seq=['auto','light','dark'],v=seq[(seq.indexOf(cur)+1)%3];localStorage.setItem('theme',v);apply(v);}};
function apply(v){{var dark=v==='dark'||(v==='auto'&&window.matchMedia('(prefers-color-scheme: dark)').matches);
document.documentElement.setAttribute('data-theme',dark?'dark':'light');
document.getElementById('tbtn').textContent=v==='auto'?'🌓':(v==='dark'?'🌙':'☀️');}}}})();
</script></body></html>"""
open(os.path.join(OUT, "search.html"), "w", encoding="utf-8").write(search_html)

print("done:", len(ORDER), "articles ->", OUT)
