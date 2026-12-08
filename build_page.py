"""Build page.html (a one-file, searchable view of polyphones.md) for publishing.
usage: python build_page.py"""
import html, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
version = io.open(os.path.join(HERE, "VERSION"), encoding="utf-8").read().strip()
rows = []
for r in io.open(os.path.join(HERE, "polyphones.md"), encoding="utf-8").read().splitlines():
    if r.startswith("|") and not r.startswith("| 詞") and not r.startswith("|---"):
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        rows.append(c + [""] * (4 - len(c)))


def kind(c):
    py = c[1]
    if " zhe" in py or py.endswith("zhe"):
        return "輕聲"
    if "變二聲" in py or "連讀" in py:
        return "三聲連讀"
    return "多音字"


body = "\n".join(
    f'<tr data-k="{html.escape(c[0] + " " + c[1] + " " + c[3])}"><td class="w">{html.escape(c[0])}</td><td class="ok">{html.escape(c[1])}</td>'
    f'<td class="ng">{html.escape(c[2])}</td><td class="kind">{kind(c)}</td><td class="src">{html.escape(c[3])}</td></tr>' for c in rows)

page = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>繁體中文多音字對照表</title>
<style>
:root{{--bg:#f7f6f2;--card:#fff;--ink:#1d1f23;--mute:#5d636e;--line:#dedbd2;--accent:#b85c00;--soft:#fbf1e3;--ok:#0b6b57;--ng:#a13a2c}}
@media (prefers-color-scheme:dark){{:root{{--bg:#15171a;--card:#1e2126;--ink:#e9e8e4;--mute:#a3a8b1;--line:#32363d;--accent:#ff9a2e;--soft:#2c2418;--ok:#5fc9ad;--ng:#ee8f80}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif}}
main{{max-width:980px;margin:0 auto;padding:36px 20px 60px}}
h1{{font-size:28px;line-height:1.3;margin:0 0 8px}}
.ver{{display:inline-block;background:var(--accent);color:#fff;font-weight:700;border-radius:999px;padding:3px 14px;font-size:14px;margin-right:8px}}
.sub{{color:var(--mute);margin:6px 0 22px;font-size:15px}}
h2{{font-size:18px;margin:30px 0 10px;padding-left:10px;border-left:4px solid var(--accent)}}
a{{color:var(--accent)}}
.lead{{background:var(--soft);border-radius:10px;padding:14px 16px}}
ul{{margin:8px 0;padding-left:22px}}
li{{margin:4px 0}}
.wrap{{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px}}
table{{border-collapse:collapse;width:100%;min-width:720px;font-size:15px}}
th,td{{text-align:left;padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
tr:last-child td{{border-bottom:0}}
th{{color:var(--mute);font-weight:600;font-size:13px;white-space:nowrap;position:sticky;top:0;background:var(--card)}}
td.w{{font-weight:700;font-size:18px;white-space:nowrap}}
td.ok{{color:var(--ok);font-weight:600}}
td.ng{{color:var(--ng)}}
td.kind{{white-space:nowrap;color:var(--mute);font-size:13px}}
td.src{{color:var(--mute);font-size:13px;min-width:260px}}
input{{width:100%;font:inherit;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);margin:0 0 10px}}
.count{{color:var(--mute);font-size:13px;margin:0 0 8px}}
.ex td:first-child{{font-weight:700;white-space:nowrap}}
footer{{margin-top:30px;color:var(--mute);font-size:13px;border-top:1px solid var(--line);padding-top:12px}}
</style>
</head>
<body>
<main>
  <h1>繁體中文多音字對照表</h1>
  <p><span class="ver">版本 {version}</span>共 {len(rows)} 個詞</p>
  <p class="sub">AI 配音（TTS）會唸錯的繁體詞，以及正確的讀音。公開 repo：<a href="https://github.com/twoutlook/zh-tw-polyphones">https://github.com/twoutlook/zh-tw-polyphones</a></p>

  <div class="lead">
    語音模型先把中文轉成拼音再發音，用的字典幾乎都是簡體。繁體詞查不到時，多音字會退回「最常見的讀音」，就唸錯了。
    這張表把唸錯過的詞一個一個記下來，配音前載入，模型就會照正確的拼音發音，不必改寫句子。
  </div>

  <h2>三種常見的錯</h2>
  <div class="wrap">
    <table class="ex">
      <tr><th>類型</th><th>例子</th><th>被唸成</th><th>正確</th></tr>
      <tr><td>多音字</td><td>量過（自己量過才算）</td><td class="ng">liàng guò</td><td class="ok">liáng guò，同測量的量</td></tr>
      <tr><td>輕聲</td><td>寫著（畫面上寫著）</td><td class="ng">xiě zhù</td><td class="ok">xiě zhe，著唸輕聲</td></tr>
      <tr><td>三聲連讀</td><td>處理器</td><td class="ng">chù lǐ qì</td><td class="ok">chú lǐ qì，兩個三聲連讀，第一個變二聲</td></tr>
    </table>
  </div>

  <h2>對照表</h2>
  <input id="q" type="search" placeholder="輸入字詞或拼音來篩選，例如：著、liáng、009" aria-label="篩選對照表">
  <p class="count" id="n">顯示 {len(rows)} / {len(rows)} 個詞</p>
  <div class="wrap">
    <table id="t">
      <thead><tr><th>詞</th><th>正確唸法</th><th>被唸成</th><th>類型</th><th>來源</th></tr></thead>
      <tbody>
{body}
      </tbody>
    </table>
  </div>

  <h2>怎麼讀這張表</h2>
  <ul>
    <li>「正確唸法」是實際送給語音模型的拼音：帶聲調符號，輕聲不加符號（zhe）。</li>
    <li>「被唸成」大多是程式查出來「送進模型的拼音」，不是人耳聽到的；來源寫「回報」的列才是實際聽到的。</li>
    <li>同一個詞有兩種讀法、要看上下文的（例：穿著），表裡沒有收。</li>
    <li>版本用日期；每次表有變動就換一個日期，變動內容記在 repo 的 CHANGELOG。</li>
  </ul>

  <footer>版本 {version}　·　資料來源：<a href="https://github.com/twoutlook/zh-tw-polyphones/blob/main/polyphones.md">polyphones.md</a>　·　授權 MIT</footer>
</main>
<script>
const q = document.getElementById("q"), rows = [...document.querySelectorAll("#t tbody tr")], n = document.getElementById("n");
q.addEventListener("input", () => {{
  const s = q.value.trim().toLowerCase();
  let shown = 0;
  for (const r of rows) {{ const hit = !s || r.dataset.k.toLowerCase().includes(s); r.style.display = hit ? "" : "none"; shown += hit; }}
  n.textContent = `顯示 ${{shown}} / ${{rows.length}} 個詞`;
}});
</script>
</body>
</html>
"""
io.open(os.path.join(HERE, "page.html"), "w", encoding="utf-8", newline="\n").write(page)
print(len(rows), "rows ->", os.path.join(HERE, "page.html"))
