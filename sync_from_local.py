"""Rebuild polyphones.md of this repository from the working table that the TTS pipelines read.

usage: python sync_from_local.py <path to the working polyphones.md> [version, default = today as YYYY-MM-DD]

Only the table rows are copied (word, correct reading, misreading, source note); the working file's own notes stay local.
The version is a date. It is written into polyphones.md, README.md and VERSION."""
import datetime, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
version = sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat()

rows = [r for r in io.open(src, encoding="utf-8").read().splitlines()
        if r.startswith("|") and not r.startswith("| 詞") and not r.startswith("|---")]
words = [r.strip().strip("|").split("|")[0].strip() for r in rows]
if len(set(words)) != len(words):
    raise SystemExit("duplicate words: " + ", ".join(sorted({w for w in words if words.count(w) > 1})))

head = f"""# 繁體中文多音字對照表（zh-TW polyphones for TTS）

版本 Version：**{version}**　·　共 {len(rows)} 個詞

每一列是一個在語音合成時被唸錯過、或檢查時發現會被唸錯的詞。「正確唸法」是實際要送給語音模型的拼音
（帶聲調符號，音節之間空一格，輕聲不加符號）；兩個三聲連讀而程式沒有自動變調的詞，這一欄直接寫變調後的讀音。
用法與原理見 [README](README.md)。

| 詞 | 正確唸法 | 被唸成 | 來源 |
|---|---|---|---|
"""
io.open(os.path.join(HERE, "polyphones.md"), "w", encoding="utf-8", newline="\n").write(head + "\n".join(rows) + "\n")
io.open(os.path.join(HERE, "VERSION"), "w", encoding="utf-8", newline="\n").write(version + "\n")
readme = os.path.join(HERE, "README.md")
if os.path.exists(readme):
    s = io.open(readme, encoding="utf-8").read()
    s = re.sub(r"版本 Version：\*\*[^*]*\*\*　·　共 \d+ 個詞", f"版本 Version：**{version}**　·　共 {len(rows)} 個詞", s)
    io.open(readme, "w", encoding="utf-8", newline="\n").write(s)
print(f"{len(rows)} words, version {version}")
