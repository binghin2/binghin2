"""README의 BLOG-POSTS 표시 사이를 블로그 RSS 최신 글 5개로 바꾼다. 표준 라이브러리만 쓴다.

  python .github/scripts/blog_posts.py [RSS URL 또는 파일 경로]
"""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED = sys.argv[1] if len(sys.argv) > 1 else "https://binghin2.github.io/rss.xml"
N = 5
START, END = "<!-- BLOG-POSTS:START -->", "<!-- BLOG-POSTS:END -->"
README = Path("README.md")

try:
    raw = Path(FEED).read_bytes() if Path(FEED).exists() else urllib.request.urlopen(FEED, timeout=30).read()
except Exception as e:  # 블로그가 아직 배포 전이거나 잠깐 안 열리면 README를 건드리지 않는다
    print(f"::warning::RSS를 못 읽음 ({FEED}): {e}")
    sys.exit(0)

items = []
for it in ET.fromstring(raw).iter("item"):
    date = parsedate_to_datetime(it.findtext("pubDate")).date() if it.findtext("pubDate") else None
    items.append((date, it.findtext("title").strip(), it.findtext("link").strip()))
items.sort(key=lambda x: x[0] or 0, reverse=True)
lines = [f"- [{t}]({u})" + (f" · {d:%Y-%m-%d}" if d else "") for d, t, u in items[:N]] or ["- (아직 글이 없습니다)"]

text = README.read_text()
assert START in text and END in text, "README에 BLOG-POSTS 표시가 없음"
new = re.sub(f"{re.escape(START)}.*?{re.escape(END)}", f"{START}\n" + "\n".join(lines) + f"\n{END}", text, flags=re.S)
if new != text:
    README.write_text(new)
    print("README 갱신:", *lines, sep="\n")
else:
    print("변경 없음")
