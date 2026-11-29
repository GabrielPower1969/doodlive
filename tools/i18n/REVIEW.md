# Translation review list (2026-11-22)

The six new languages were translated by Claude in one pass each. These are the points the translators were not sure
about. A native speaker should look at them first; then listen to the lines that `assets/<story>/audio/voice/report-<lang>.json`
flags (word error above the limit, or too long).

## All languages

- **The angel's gender.** Chinese and English call the colour-in angel "she". "Ange" (fr), "Engel" (de), "anjo" (pt),
  "ملاك" (ar) are masculine nouns, so the UI mostly says "the angel" and avoids pronouns; a few strings still use the
  masculine (de: `tagline`, `tapXR`, `xrPlaced`; fr: `tagline`, `lost`, `tapXR`, `xrPlaced`, `howtoStep4`).
- **"AR"** is kept as "AR" in fr and ar, "RA" in pt.
- **`readEnglish`** is "English" in each language. It names the English word on the 3D word card, so that is correct.
- **Sound words** (hmph, splash, achoo, ribbit…) are guesses in every language: listen to them.

## French
- Shortened lines: `ex_34`, `ex_33`, `ex_02`, `ls_32`, `ls_08`, `es_04b`; `rs_30` "Paix à vous !", `rs_37` "Mon Seigneur, mon Dieu !".
- `ru_06`: Ruth calls Naomi "maman".

## German
- `modeShow` "Bühne" (alternative "Zeigen"); `readHanzi` "Schriftzeichen" (long).
- `pr_16` and `pr_20` no longer match word for word; `mi_16` "Kind, deine Sünden sind vergeben"; `rs_31`/`rs_32` "Geist".

## Japanese
- Many lines are terser than the English to fit the time (e.g. `mi_25`, `rs_04`, `es_17`).
- `sa_40` 「のちのパウロです。」 may be hard for a six-year-old; `jn_28`, `ex_14`; narrator ends in だ-style in `ex_18`, `ex_20`.
- UI words to check: `haptics` しんどう, `sheetBlank` まっ白, `dg_herald` おふれ役.

## Spanish
- Mixed tú / usted towards kings; "ustedes" (Latin American) throughout; `sa_05` "panqueques"; `rs_30` "¡Paz a ustedes!".
- `ga_02` "pequeño" is masculine.

## Arabic
- Dual forms in `rs_09`, `rs_10`, `rs_12`; `mi_20` "رجلاي"; Bible verses are simplified, not Van Dyck quotes.
- How Arabic and Latin text ("AR", "ABC") mix on screen: check on the phone.

## Portuguese
- `modeShow` "Exibição", `wordCard` "Cartão de palavras"; the angel speaks in the feminine in `hello`.
- The prodigal son says "você" to his father.

## Cantonese (yue, added 2026-11-30)

Written Hong Kong Cantonese in Traditional characters, colloquial for children (嘅 咗 啲 喺 唔). Names follow the HK
Union Version. Translated by Claude from the zh text; **no native speaker has checked it**. Points to look at:

- **Register.** Some words may be too slangy for a title or for 4–8-year-olds: 犀利 (es_12b), 走佬 (jonah), 好嬲 (saul
  S01 and blurb), 一嘢衝咗入去 (rs_19).
- **Words a child may misread.** 奶奶 for Naomi (mother-in-law, but a child may hear "grandma"); BB仔 (ruth S11, ru_24:
  the TTS may read the Latin letters oddly, 啤啤 is the fallback); 褥子 (miracles, 張蓆 is simpler); 小信 (peter, 你嘅信心好細).
- **Sound words and stutters** are guesses: 喊露 (yawn, daniel), 口窒窒…窒吓窒吓 (ex_09), 潺潺滑滑 (jn_14), 硬掘掘 /
  黑蚊蚊 (babel). Listen to them.
- **Consistency.** 畀 and 俾 both appear for "give"; 船 and 艇 (peter pe_12); 哥哥們 (joseph) is written style, 啲哥哥 is spoken.
- **UI.** "Tap" is 㩒 throughout (HKSCS character, covered by Noto Sans HK); 填色 for colouring, 列印 / 儲存 for print /
  save; `pinyin` / `readPinyin` still say 拼音 (the app shows Mandarin pinyin, not Jyutping); `dg_daniel_king` uses
  大利烏王 (HK Union Version) where zh has 大流士王.
- **Lines shortened to fit the time slot:** es_04b, es_14 (and 8 lines in lastsupper / risen / saul, 4 in peter / babel).

## Peter and Babel in fr de ja es ar pt (added 2026-11-30)

Translated by Claude from zh with en as a cross-check, same name conventions as the other packs (Pierre / Petrus /
ペトロ / Pedro / بطرس / Pedro; Andrew, John, James = André, Andreas, アンデレ, Andrés, أندراوس, André … James is
"Jacobo" in es, "Tiago" in pt). Points to look at:

- **Puns.** fr `pe_25` and es `pe_25` use the Pierre / pierre and Pedro / piedra pun instead of "the Rock"; ar `bb_30`
  uses the Babel / بلبلة pun; de, ja and pt explain the meaning.
- **Babel's foreign lines** (`bb_20`–`bb_25`, `bb_31`–`bb_35`) keep the foreign words in every track, with a gloss in the
  track's language in brackets; in the line's own language the gloss is left out (fr `bb_20` is just "Comment ? Je ne
  comprends pas !"). Japanese is written in kana in the ja track and in rōmaji in the others, as in en. The voice is the
  en clip, copied (`voice_i18n.py`, speakLang lines). The blurb quotes two foreign words other than the track's own.
- **pt** uses "você" to Jesus throughout (`pe_15`, `pe_24`, `pe_39`, `pe_42`) and colloquial "Eu não conheço ele".
- **ja**: `pe_20` 「信じる心が小さいね」 softens 「信仰の薄い者よ」; `bb_12` うどん for "noodles"; `bb_06` しっくい may be hard.
- **Role names** (UI `dg_babel_*`, `dg_peter_girl`): "Gros Costaud", "Larguirucho", "Fortão" are playful guesses.
