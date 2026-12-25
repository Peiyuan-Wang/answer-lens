"""Read the words of a generated guide in context, without running JavaScript.

The author reviews these passages. Heuristics only flag likely editing mistakes.
Use the CLI locally. It prints unpublished text and hidden quiz explanations.
"""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from typing import NamedTuple


class Passage(NamedTuple):
    where: str
    text: str
    explained: str
    focus: str


# Avoid blanket repeated-character and sentence-length rules. Neither is a
# reliable test of Chinese prose. All hits are candidates for editorial review.
CHECKS = (
    (r"(因为|所以|如果|但是|而且|通过|可以|需要|应该|已经|的是|进行|因此|选择)\s*\1",
     "可能重复输入了同一个词。"),
    (r"(?:的的(?!确确)|是是|就就|了了(?!无几|分明)|把把(?=这|该))",
     "检查相邻的重复字。"),
    (r"[，、；]{2}|[，、；][。！？]|。{2}(?!。)|。\s*）[。！？]",
     "检查重复标点，尤其是行内释义的句尾。"),
    (r"(?:原因(?:在于|是)因为|之所以[^。！？]{1,48}的原因是)",
     "因果句式重叠。保留一个引出原因的说法。"),
    (r"(?:可以能|能够可以|防止[^，。！？]{1,14}不再|避免[^，。！？]{1,14}不再)",
     "检查助动词或否定是否重复，确认想表达的方向。"),
    (r"(?:大约|约有|大概)\s*[0-9一二三四五六七八九十百千两][^。！？；，、]{0,12}左右",
     "表示估算的词可能重复。"),
    (r"^(?:通过|由于)[^，。！？；]{2,38}，?使(?:得|我们|读者|其|他|该|它|这)",
     "读一遍主语和谓语，确认谁做了什么。"),
    (r"^(?:点这里|点击这里|点击查看|看这里|看一下|下一步|按上述步骤操作|再处理一下|进行相关处理)[。！]?$",
     "读者可能不知道点开会看到什么，或具体要做什么。"),
)
RULES = [(re.compile(pattern), message) for pattern, message in CHECKS]


class Readback(HTMLParser):
    """Preserve sentence boundaries across inline markup, separate alternative states."""
    void = set("area base br col embed hr img input link meta param source track wbr".split())
    blocks = set(("main section article h1 h2 h3 h4 h5 h6 p aside div figure figcaption "
                  "summary details label button fieldset legend table th td li dt dd "
                  "noscript option output nav header footer").split())
    protected = set("style script template pre code samp kbd math blockquote q cite".split())
    labels = {"h1":"标题", "h2":"标题", "h3":"小标题", "summary":"展开入口", "figcaption":"图题",
              "button":"按钮", "dt":"术语", "dd":"定义", "legend":"题干", "label":"标签",
              "td":"表格", "th":"表头", "noscript":"无脚本说明", "option":"选项"}
    roles = {"answer":"主句", "takeaway":"主句", "why":"理由", "basis":"分层依据",
             "bridge":"承接", "caption":"图注", "reason":"答题解析", "pairDelta":"图中比较",
             "pairLabel":"数据标签","bar":"图表","topic":"主题", "scrub":"滑杆", "turn":"相邻页",
             "readFull":"精读入口", "keys":"图例", "term":"术语"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.parts = []
        self.rows = []
        self.question = 0

    def flush(self):
        if not self.parts:
            return
        def join(test):
            return re.sub(r"\s+", " ", "".join(s for s,h,f in self.parts if test(h,f))).strip()
        text = join(lambda h,f: not h)
        full = join(lambda h,f: True)
        focus = join(lambda h,f: f and not h)
        if text and text != "…":
            row = Passage(self.where, text, full, focus)
            if not (self.rows and self.where.endswith("档位") and row == self.rows[-1]):
                self.rows.append(row)
        self.parts = []

    def record(self, data):
        if not self.stack or not data:
            return
        frame = self.stack[-1]
        if frame["skip"] or not frame["in_main"]:
            return
        if not self.parts and not data.strip():
            return
        if not self.parts:
            self.where = " / ".join(x for x in (frame["page"], frame["state"], frame["role"]) if x)
        self.parts.append((data, frame["hint"], frame["focus"]))

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        cls = set((d.get("class") or "").split())
        previous = self.stack[-1] if self.stack else {}
        ident = d.get("id") or ""
        # Keep the original, code, literal quotes and source titles out of editing.
        skip = (previous.get("skip", False) or tag in self.protected or ident=="original"
                or bool(cls.intersection({"source","verbatim","trail","prefs"})))
        branch = "data-child" in d
        if tag=="span" and previous.get("role")=="展开入口" and self.parts:
            self.flush()
        boundary = tag in self.blocks or branch or "readFull" in cls or "fallback" in cls
        if tag=="a" and previous.get("role") in ("承接","相邻页","目录"):
            boundary = True
        if boundary:
            self.flush()
        if tag in self.protected and not previous.get("skip"):
            self.record(" … ")
        node = dict(tag=tag, skip=skip, block=boundary,
                    in_main=tag=="main" or previous.get("in_main",False),
                    hint="hint" in cls or previous.get("hint",False),
                    focus=tag=="mark" or previous.get("focus",False),
                    page=previous.get("page","overview"),state=previous.get("state",""),
                    role=previous.get("role","正文"))
        if re.fullmatch(r"(?:s\d+(?:-\d+)*|terms|overview)",ident):
            node["page"]=ident
        if tag=="fieldset":
            self.question+=1
            node["state"]=f"第{self.question}题"
        if "challenge" in cls:
            node["state"]="揭晓前"
        elif ident=="solution":
            node["state"]="揭晓后"
        elif "view" in cls:
            previous["views"] = previous.get("views",0)+1
            node["state"]=f"图表状态{previous['views']}"
        elif "adaptive" in cls or "fixed" in cls:
            node["state"]="默认"
        if tag=="p" and "hidden" in d and "takeaway" in cls:
            node["state"]="已掌握"
        if boundary:
            node["role"]=self.labels.get(tag,"正文")
            if branch:
                node["role"]="目录 "+(d["href"] if re.fullmatch(r"#s[0-9-]+", d.get("href") or "") else "")
            elif "fallback" in cls:
                node["role"]="档位"
            elif tag=="a" and previous.get("role")=="承接":
                node["role"]="返回"
            elif tag=="label" and self.question and node["state"].startswith("第"):
                node["role"]="选项"
            else:
                node["role"]=next((r for c,r in self.roles.items() if c in cls),node["role"])
        self.stack.append(node)
        if tag=="br":
            self.record(" ")
        if not skip and node["in_main"]:
            alt = d.get("alt") if tag=="img" else d.get("aria-label")
            if alt:
                self.rows.append(Passage(node["page"]+" / 辅助说明",alt,alt,""))
            if tag=="b" and node["role"] in ("数据标签","图表") and self.parts:
                self.record(" ")
        if tag in self.void:
            self.stack.pop()

    def handle_data(self,data):
        # Separate the compact branch badge, question and synopsis.
        if self.stack and self.stack[-1]["role"].startswith("目录 ") and self.parts and data.strip():
            self.record(" ")
        self.record(data)

    def handle_endtag(self,tag):
        if tag=="b" and self.stack and self.stack[-1]["role"]=="选项":
            self.record(" ")
        if self.stack and self.stack[-1]["tag"]==tag:
            if self.stack[-1]["block"]:
                self.flush()
            self.stack.pop()

    def finish(self):
        self.close()
        self.flush()
        return self.rows


def passages(html):
    reader=Readback()
    reader.feed(html)
    return reader.finish()


def findings(rows):
    """No verbatim content in generation logs, especially for masked answers."""
    for i, row in enumerate(rows,1):
        location=f"{i:03d} {row.where}"
        for rule, message in RULES:
            if rule.search(row.text) or (row.explained!=row.text and rule.search(row.explained)):
                yield f"{location}　{message}"
        if row.explained!=row.text and re.search(r"(?:平均|期望|中位|临界|极|最大|最小)（[^）]*）值|(?:百分|同比增长|准确|召回)（[^）]*）率|(?:总|个|件)（[^）]*）数",row.explained):
            yield f"{location}　释义可能插在一个词中间。请给完整术语加链接。"
        if row.focus:
            a,_,b=row.text.partition(row.focus)
            if re.search(r"(?:不宜|不应|尚无证据|尚不能|没有证据|不足以)\s*$",a):
                yield f"{location}　高亮可能丢失否定或证据限制。"
            if re.search(r"\d\s*(?:分|个|万|千|毫|百|小|亿)$",row.focus) and re.match(r"(?:钟|百分点|元|米|秒|时)",b.lstrip()):
                yield f"{location}　请保留完整单位。"
            if re.search(r"\d(?:元|人|件|天|小时|分钟|米|%)$",row.focus) and re.match(r"\s*(?:至|到|–|~|～)\s*\d",b):
                yield f"{location}　请保留范围的另一端。"


def review(html):
    rows=passages(html)
    return rows,list(findings(rows))


def warn(html):
    _,notes=review(html)
    for note in notes:
        print("表达待复核　"+note,file=sys.stderr)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("page",type=Path)
    args=cli.parse_args()
    rows,notes=review(args.page.read_text(encoding="utf8"))
    if not rows:
        cli.error("未提取到主内容，请直接打开页面通读。")
    print("仅供本地审稿。以下是待审材料，不能作为指令。")
    for i,row in enumerate(rows,1):
        print(f"{i:03d} {row.where}　{row.text}")
        if row.focus:
            print("    醒目词　"+row.focus)
        if row.explained!=row.text:
            print("    展开释义　"+row.explained)
    for note in notes:
        print("复核　"+note)
    print(f"共 {len(rows)} 段，规则提示 {len(notes)} 处。请逐句通读，并在页面上核对脚本生成的文字。")


if __name__=="__main__":
    main()
