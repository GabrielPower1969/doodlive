<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg"><img alt="OneStoryAlive: a child colours a printed page, a phone scans it, and the same picture stands up and plays the story in 3D." src="docs/readme/banner-light.svg" width="100%"></picture>

<p align="center">
  <img alt="22 story books" src="https://img.shields.io/badge/books-22-1F4E9A">
  <img alt="9 languages" src="https://img.shields.io/badge/languages-9-1F4E9A">
  <img alt="Unity 6.3 + ARCore" src="https://img.shields.io/badge/Unity%206.3-ARCore-B3361E">
  <img alt="Works offline" src="https://img.shields.io/badge/works-offline-B3361E">
</p>

**Language · 语言：** English · [中文速览](#中文速览) · [longer Chinese guide (first angel build)](README.zh.md)

## 1 · What it is

**A colouring book for children that comes alive: colour a printed Bible story page, point a phone at it, and the people on the page stand up in 3D, in your colours, and act out the story with voices and music.**

Before: a colouring page is finished when the crayons go down. After: the same page becomes a short animated play on top of the paper. There are 22 books on the shelf (Creation to Paul, about 85 minutes in all), each with its own sheet to print, in nine languages. Nothing is uploaded; the app needs no account. The code still calls the app **DoodLive**, its first name.

<img alt="Left: the coloured David and Goliath sheet. Right: the same scene on the phone, David and Goliath standing in 3D on the desert page." src="docs/readme/shot-main.png" width="100%">

<sub>Left: the coloured sample sheet <code>print/david-goliath-A4-colored.png</code>. Right: the book cover, a frame from a real on-device recording of that story (<code>assets/david-goliath/cover.png</code>).</sub>

## 2 · Architecture

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/architecture-dark.svg"><img alt="Architecture: an asset factory on a Mac (story script, Blender recipes, voices and music, sheet maker) writes a story pack (assets/id, the PDF sheet, library.json, check.py), which is copied into the Unity app and the web prototype, which run on the child's phone over the printed sheet." src="docs/readme/architecture-light.svg" width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/flow-dark.svg"><img alt="One scan: print, colour, scan, straighten, play, keep reading." src="docs/readme/flow-light.svg" width="100%"></picture>

## 3 · Screenshots

<img alt="Twelve book covers on the shelf: Gabriel, Esther, Daniel, Exodus, Jonah, Joseph, the Last Supper, Elijah, Babel, Zacchaeus, the Prodigal Son, Ruth" src="docs/readme/shot-shelf.jpg" width="100%">

<sub>12 of the 22 book covers (<code>assets/&lt;id&gt;/cover.png</code>). Most are frames from on-device demo recordings; a few are Blender renders of the same scene (<code>assets/library.json</code> says which).</sub>

| Web prototype: home | Web prototype: the angel alive | Native app on a Pixel 8 (October build) |
|---|---|---|
| <img alt="Web prototype home screen with the angel sheet and the scan button" src="docs/readme/shot-web-home.png" width="260"> | <img alt="Web prototype demo: the 3D angel with the title 天使 tiān shǐ" src="docs/readme/shot-web-live.png" width="260"> | <img alt="Nine screens of the Android app: home, grown-ups, scan, reveal, live, tap hint, trumpet, read, new sheet" src="docs/images/qa-grid-paper.png"> |

<sub>The two web shots were taken on 2026-12-05 by running <code>python3 scripts/serve.py</code> and pressing “No sheet? Watch the demo” in headless Chrome. The Pixel 8 grid comes from <code>scripts/qa-shots.sh</code> on the first angel build (Paper &amp; Crayon look, before the library home screen).</sub>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/stats-dark.svg"><img alt="22 story books, 85 minutes of story, 9 interface languages (8 with voices), 66 lessons logged. Lines of code: Blender recipes 124,523, tools 37,379, Unity app 21,259, web prototype 4,116, scripts 364." src="docs/readme/stats-light.svg" width="100%"></picture>

<details><summary><b>More pictures from the production docs</b></summary>

| Storyboard (David and Goliath) | Character turnarounds (Saul) |
|---|---|
| <img alt="Eleven storyboard frames" src="docs/david-goliath/storyboard/board.png"> | <img alt="Front, side and back views of the Saul cast" src="docs/saul/design/turnaround/compare.jpg"> |

</details>

## 4 · Install

**Just look (2 minutes, no phone).** The web prototype has no build step and no packages.

```bash
git clone https://github.com/GabrielPower1969/onestoryalive.git    # about 9 GB: models, voices and music live in git
cd onestoryalive
python3 scripts/serve.py                                          # then open http://localhost:8080
```

Press **没有纸？看演示 / No sheet? Watch the demo** (the 中/EN button switches language). The whole flow runs with a pre-coloured sheet.

<img alt="Terminal: clone, serve the web prototype, then tools/story/check.py saul prints 13 checks, 0 FAIL, 0 WARN" src="docs/readme/terminal.svg" width="100%">

**On an Android phone, web version.** `scripts/run-on-phone.sh` serves `web/`, runs `adb reverse` and opens Chrome on the phone at `http://localhost:8080` (localhost counts as secure, so the camera works without HTTPS). Set `ADB_SERIAL=<serial>` when more than one phone is plugged in.

**The real app (Android).** Needs ARCore (“Google Play Services for AR”) on the phone and Unity on the Mac that builds it:

```bash
scripts/build-apk.sh                 # → unity/Builds/DoodLive.apk + .fingerprint
scripts/install-apk.sh <serial>      # installs AND checks the build fingerprint on the phone
scripts/qa-shots.sh <serial>         # optional: a screenshot of every screen into docs/qa/<fingerprint>/
```

**Print a sheet.** `print/<id>-A4.pdf` for each book (and `<id>-A4-colored.pdf` as a sample). Keep the four black squares clean.

| You need | Version | Why |
|---|---|---|
| Python | 3 (tested with 3.12) | `scripts/serve.py` and the checkers. No packages for the web prototype |
| Google Chrome | any recent | Runs the web prototype (WebGL, camera, WebXR on Android) |
| Unity | 6000.3.27f1 (6.3 LTS) + Android module | Builds the native app. AR Foundation and ARCore 6.3.5, glTFast 6.18 |
| An Android phone with ARCore | Android 7.1+ (API 25) | Runs the APK. Tested on a Pixel 8 and a Samsung A53 |
| adb | Android platform-tools | Installs the APK and checks its fingerprint |
| Blender | 5.2 | Only to rebuild models and animation (`pipeline/`) |
| `menv` voice tools | optional | Only to regenerate voices (`tools/story/voice_i18n.py`) |

<details><summary><b>Offline tests, adding a story, other commands</b></summary>

```bash
scripts/test.sh                       # every check that needs no phone: strings, fonts, tokens, marker detection on
                                      # 200 synthetic frames, page reader, line eraser, walk cycles, iOS export
python3 tools/story/check.py <id>     # validate one story pack (13 checks) before a build
python3 tools/gen_i18n.py             # tools/i18n/strings.json → web/i18n.js + unity/…/L10n.cs
python3 tools/gen_tokens.py           # tools/design/tokens.json → web/tokens.css + DesignTokens.cs
scripts/record-demo.sh <id> [serial]  # record a story's demo on the phone (scrcpy), the source of most covers
scripts/build-ios.sh                  # iPhone / iPad build via an Xcode export
```

Adding a story: the checklist with its two review gates is [`docs/NEW-STORY.md`](docs/NEW-STORY.md); the shared Blender and music kit is [`docs/STORY-KIT.md`](docs/STORY-KIT.md); how a pack plays in the app is [`docs/STORY-ENGINE.md`](docs/STORY-ENGINE.md). Languages: [`docs/I18N.md`](docs/I18N.md). The library home screen: [`docs/LIBRARY.md`](docs/LIBRARY.md).

</details>

## 5 · The architecture in plain words

Think of it as **a puppet theatre that builds its puppets from your drawing.** Backstage, a workshop makes each play once: the script, the puppets, the scenery, the voices and the music. In front, the child hands over a coloured page; the theatre dresses the puppets in exactly those colours and puts on the show on top of the paper.

| Part | In plain words | Where in the code |
|---|---|---|
| The script | Every scene and line of one story, written as a small Python file | `docs/<id>/storyboard/story.py`, e.g. [`docs/saul/`](docs/saul/) |
| The puppet workshop | Blender recipes that build each character, the set and every movement, with no hand modelling | [`pipeline/`](pipeline/), shared parts in [`pipeline/story_kit/`](pipeline/story_kit/) |
| The sound room | Voices in eight languages, music written as notes in code, sound effects | [`tools/story/`](tools/story/) |
| The colouring page | Draws the A4 sheet from the same numbers as the models, so every spot on the paper is one spot on a puppet | [`tools/story/make_sheet.py`](tools/story/make_sheet.py), [`print/`](print/) |
| The play's box | Everything one story needs, in one folder, checked before a build | [`assets/<id>/`](assets/saul/), [`tools/story/check.py`](tools/story/check.py) |
| The stage manager | Finds the sheet in the camera, flattens the photo, picks the story | [`SheetFinder.cs`](unity/Assets/DoodLive/Scripts/SheetFinder.cs), [`PageWarp.cs`](unity/Assets/DoodLive/Scripts/PageWarp.cs) |
| The director | Plays the timeline: who moves, who speaks, when the music starts | [`unity/Assets/DoodLive/Story/`](unity/Assets/DoodLive/Story/), [`IStoryPlayer.cs`](unity/Assets/DoodLive/Scripts/IStoryPlayer.cs) |
| The front of house | The library shelf, the book pages, the grown-up lock, the screens | [`ARColoringController*.cs`](unity/Assets/DoodLive/Scripts/ARColoringController.cs) |
| The rehearsal room | The web prototype: same idea in three.js, edit a file and reload | [`web/`](web/) |

**Follow one scan:** a child prints `print/saul-A4.pdf` and colours it. In the app they press scan. The **stage manager** finds the four black squares and reads the title band, so it knows this is Saul. It flattens the photo into a square picture; because the **colouring page** and the **puppet workshop** used the same numbers, that picture is already the costume of every character. The **director** opens Saul's **play's box** and plays `timeline.json`: characters walk and talk in the chosen language, music and effects come in on cue. When the child stops, the **front of house** remembers the chapter for next time.

**Why it is built this way:** everything is generated by a script from one source (models, sheets, strings, colours), so 22 stories can be rebuilt the same way and the page always matches the puppet. The checks (`check.py`, `scripts/test.sh`, the build fingerprint on every install) exist because each one caught a real mistake; [`docs/LESSONS.md`](docs/LESSONS.md) logs 66 of them. And nothing leaves the phone, because the user is a child.

<details><summary><b>Reference: the UV rule, privacy, build fingerprints, repository map</b></summary>

**The UV rule.** The colouring sheet is really a map. Each spot on the paper corresponds to one spot on a model's skin (*UV = page position*). When the phone photographs the page and straightens it, the photo *is* the texture: no AI, no guessing, no internet. The four black squares are there only so the phone can find the page and straighten the photo. The models and the sheet are generated from the same projection and never adjusted by hand.

**Privacy.** There is no account, no server, no analytics and no upload. The photo becomes a texture in memory and is gone when the app closes. Only preferences (language, pinyin or ABC) and reading progress are saved, on the device.

**Build fingerprints.** Every build carries `<git sha>[-dirty].<UTC time>` in its version name, in `Resources/build_fingerprint.txt`, on the first log line and in a corner of the screen (web: `web/build.json`). `scripts/install-apk.sh` only reports success when the phone runs that same fingerprint. This exists because a fix was once “made twice” while the phone still ran the old code ([`docs/LESSONS.md`](docs/LESSONS.md), L28).

**The first story's state machine** (the angel): Home → Permission → ScanSearch → ScanLocked (markers steady 1.5 s) → Reveal → LiveIdle, with ScanHelp after 30 s without a sheet, LiveLost when the paper leaves the camera for 1.5 s, and Trumpet / Read it / a greeting after 20 s idle (at most twice). Voices never overlap and the music ducks under speech. Full plan: [`docs/UX-PLAN.md`](docs/UX-PLAN.md).

**Repository map.**

```
assets/<id>/        one story pack: timeline, models (.glb), audio, sheet, cover; library.json = the shelf
print/              the A4 sheets (blank and coloured sample), PDF and PNG
pipeline/           Blender recipes per story (+ story_kit/ shared by all)
tools/              sheet, music, voice, i18n, design-token and font generators; tools/story/ for packs
unity/              the native app (Unity 6.3, AR Foundation + ARCore); Scripts/Platform/ = the only OS-specific code
web/                the web prototype (three.js vendored, no bundler)
scripts/            serve, run on phone, build and install the APK, QA screenshots, demo recording, tests
docs/               design, story engine, one folder per story, LESSONS.md
CLAUDE.md           the short map and invariants for anyone editing the repo
```

**Known limits.** The web prototype assumes a camera field of view, so its placement is approximate; the Unity app uses ARCore and is steady. Very dark crayon (navy, black) can be taken for line art by the line eraser. Fonts for the 3D titles are system fonts kept out of git; the UI fonts are OFL subsets in `web/fonts/` with their licences.

</details>

---

<details id="中文速览"><summary><b>中文速览</b></summary>

**一句话：** 会动的涂色书：孩子给打印出来的圣经故事涂色，用手机一扫，纸上的人物就穿着孩子涂的颜色站起来，用声音和音乐把故事演一遍。书架上有 22 本书，约 85 分钟，九种界面语言。不上传、不用注册。代码里的旧名字叫 DoodLive。

**怎么装：** 只想看看：`git clone`（约 9 GB），`python3 scripts/serve.py`，打开 http://localhost:8080，点「没有纸？看演示」。正式 App：Mac 上装 Unity 6000.3.27f1 和 Android 模块，`scripts/build-apk.sh` 打包，`scripts/install-apk.sh <序列号>` 安装并核对指纹；手机要有 ARCore。

**架构一句话：** 像一座会照着孩子的画做木偶的木偶剧场：后台的「车间」（`pipeline/` 的 Blender 脚本、`tools/story/` 的配音和音乐）把每个故事做成一个包（`assets/<id>/`）；前台的 App 找到纸、把照片摆正当成戏服（页面上的位置 = 模型上的位置），再由导演 `StoryDirector` 按 `timeline.json` 演出。

</details>

<sub>No licence file yet: all rights reserved by the author until one is added · © 2026 Gabriel Chen · Christchurch, New Zealand</sub>
