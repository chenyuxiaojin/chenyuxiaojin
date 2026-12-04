#!/usr/bin/env python3
"""把 vibevideo README 里的「最新一期」同步到主页 README 的标记块之间。"""
import re, sys, urllib.request, pathlib

SRC = "https://raw.githubusercontent.com/chenyuxiaojin/vibevideo/main/README.md"
PAGES = "https://chenyuxiaojin.github.io/vibevideo/"
REPO = "https://github.com/chenyuxiaojin/vibevideo"
START, END = "<!-- LATEST-VIDEO:START -->", "<!-- LATEST-VIDEO:END -->"

def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")

def parse(md):
    tr = re.search(r"<tr>(.*?)</tr>", md, re.S)
    if not tr:
        raise SystemExit("源 README 里找不到 <tr>")
    row = tr.group(1)
    img = re.search(r'<img src="([^"]+)"', row).group(1)
    date = re.search(r"\*\*最新一期\*\*\s*·\s*(\d{4}-\d{2}-\d{2})", row).group(1)
    title, link = re.search(r"### \[(.+?)\]\((.+?)\)", row).groups()
    paras = [p.strip() for p in re.split(r"\n\s*\n", row.split("### ")[1].split("\n", 1)[1]) if p.strip()]
    blurb = next((p for p in paras if not p.startswith("[") and not p.startswith("<")), "")
    cover = img if img.startswith("http") else PAGES + img
    return dict(cover=cover, date=date, title=title, link=link, blurb=blurb)

def block(v):
    return f"""{START}
<table><tr>
<td width="38%"><a href="{REPO}"><img src="{v['cover']}" alt="{v['title']} 封面"></a></td>
<td>

**最新一期视频** · {v['date']}

### [{v['title']}]({REPO})

{v['blurb']}

[进仓库看这期是怎么做出来的 →]({REPO}) · [网页版]({v['link']})

</td>
</tr></table>
{END}"""

def main():
    readme = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit("主页 README 缺少 LATEST-VIDEO 标记")
    new = block(parse(fetch(SRC)))
    out = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: new, text, flags=re.S)
    if out != text:
        readme.write_text(out, encoding="utf-8"); print("updated")
    else:
        print("unchanged")

if __name__ == "__main__":
    main()
