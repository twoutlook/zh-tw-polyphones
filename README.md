# zh-tw-polyphones — 繁體中文多音字對照表

版本 Version：**2026-12-08**　·　共 129 個詞

給中文語音合成（TTS）用的多音字詞組對照表：哪些繁體詞會被唸錯、正確該怎麼唸。
A table of Traditional Chinese (Taiwan) words that text-to-speech reads with the wrong tone or the wrong reading, with
the correct pinyin, and a small loader for F5-TTS / pypinyin.

- 對照表：[polyphones.md](polyphones.md)
- 載入與檢查工具：[polyphones.py](polyphones.py)
- 版本紀錄：[CHANGELOG.md](CHANGELOG.md)

## 為什麼會唸錯

F5-TTS 這類模型先把中文轉成拼音再發音，轉換用的是 `pypinyin`。它的詞組字典幾乎都是簡體，繁體詞組查不到時
會退回「單字最常見的讀音」，多音字就錯了。

| 詞 | 被送成 | 應該是 | 原因 |
|---|---|---|---|
| 仔細 | zǎi xì | zǐ xì | 簡體「仔细」查得到，繁體查不到，「仔」退回最常見的 zǎi |
| 寫著 | xiě zhù | xiě zhe | 繁體的「著」一律被當成 zhù；動詞後面應該是輕聲 |
| 量過 | liàng guò | liáng guò | 「量」當動詞（測量）是二聲 |
| 處理器 | chù lǐ qì | chú lǐ qì | 本字是 chǔ；兩個三聲連讀，第一個變二聲 |

用語音辨識回讀檢查抓不到這種錯，因為轉回文字還是同一個詞。只能靠人聽，或在配音前先檢查拼音。

## 兩個三聲連讀

兩個三聲連在一起，第一個要唸成二聲（你好 → ní hǎo）。`pypinyin` 開啟 `tone_sandhi` 時會自動處理一般的詞，
對照表裡兩個字的詞也會；但三個字以上的自訂詞不一定會變。所以表裡這類詞的「正確唸法」直接寫變調後的讀音，
加列之後一定要用檢查指令看實際送出的拼音。

## 怎麼用

需要 `pypinyin`；搭配 F5-TTS 時在第一次 `infer()` 之前載入：

```python
import polyphones
polyphones.apply()          # 把對照表載入 pypinyin，並確保斷詞時不會把表裡的詞切開
```

檢查某個詞或某句話實際會被送成什麼拼音（要在裝了 F5-TTS 的環境裡跑）：

```bash
python -X utf8 polyphones.py 仔細 寫著 "所以數字一定要自己量過才算"
```

整份腳本先掃一遍，找出還沒收進表裡的可疑詞（把繁體和簡體各轉一次拼音，列出不一樣的地方）：

```bash
python -X utf8 polyphones.py --scan script.json
```

`script.json` 的格式是 `{"hook": [beat], "chapters": [{"beats": [beat]}], "closing": [beat]}`，每個 beat 有
`"lines": ["一句旁白", …]`。列出來的不一定是錯的，要人判斷後才加進表格。

只用對照表、不用這支程式也可以：`polyphones.md` 是一般的 Markdown 表格，第一欄是詞，第二欄是拼音。

## 怎麼加一列

1. 聽到唸錯（記下影片與時間），或用檢查指令發現送出的拼音不對。
2. 在表格最下面加一列：詞、正確唸法（帶聲調符號、音節之間空一格、輕聲不加符號）、被唸成、來源。
3. 再跑一次檢查指令，確認 `after` 是你要的拼音；連續兩個三聲沒有自動變調的話，把第一個直接寫成二聲。

## 版本

版本用日期。每次對照表有變動就更新日期並寫進 [CHANGELOG.md](CHANGELOG.md)。

## 限制

- 「被唸成」欄大多是程式查出來「送進模型的拼音」，不是人耳聽到的；只有來源寫明「回報」的列是實際聽到的。
- 同一個詞有兩種讀法、要看上下文的（例：穿著），表裡沒有收。
- 只在 F5-TTS 加 `pypinyin` 的組合上驗證過。

## 授權

MIT，見 [LICENSE](LICENSE)。
