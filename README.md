# Glyphs Python Scripts

**English** · [한국어](#한국어)

Tools for designing and proofing typefaces in Glyphs 3 on macOS.

## MW Proof 0.9.0

Proof a typeface as you draw it. Set horizontal and vertical text side by side, compare kerning and variable font settings across frames, then print at actual size or save a PDF. Save the layout as a preset to try the same text in another font.

**[Download MW Proof for Glyphs 3 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.9.0-Glyphs3.zip)** · [Installation](#installation) · [Sample presets and PDFs](MW%20Proof/Examples/) · [Troubleshooting](#troubleshooting)

[First proof](#make-your-first-proof) · [Shortcuts](#canvas-shortcuts) · [Page setup](#page-setup) · [Korean composition](#korean-composition) · [Vertical text](#vertical-text-and-tate-chu-yoko) · [OpenType](#opentype-features) · [Variable fonts](#variable-fonts)

![MW Proof with the English interface, frame language, and word spacing controls](MW%20Proof/Examples/English.png)

Version 0.9.0 uses HarfBuzz for horizontal text, vertical text, and short horizontal runs within vertical text. Some screenshots and sample PDFs show earlier versions, so line breaks and toolbar labels may differ.

### Installation

1. In Glyphs 3, go to **Window → Plugin Manager → Modules**. Install Python and fontTools if needed.
2. Download the ZIP above and unzip it. Double-click `MW Proof.glyphsPlugin` and confirm the installation in Glyphs 3.
3. Restart Glyphs 3, open a font, and choose **Window → MW Proof**.

After editing glyphs or kerning, press **⌃⇧⌘R** to refresh the proof.

**Blank proof?** MW Proof skips characters missing from your font. Press **T**, click a frame, and type characters you have already drawn.

Tested with Glyphs 3.5.1, Python 3.11, and fontTools. MW Proof uses Korean when Glyphs runs in Korean and English otherwise. The interface language is independent of the language you choose for each text frame.

### Make your first proof

1. Choose an instance at the top of the window. MW Proof generates a temporary OTF for a static instance. If your font has no static instances, it uses the selected master’s axis coordinates. The font stays local and is never installed system-wide.
2. Press **T**, click a frame, then press **⌘A** and type your sample. You can also edit the text in the sidebar. If your font has only a few glyphs, start with those characters.
3. Press **Esc** to return to the selection tool. Duplicate the frame with **⌘D**, move the copy, and set **Writing direction** to **Vertical** under **Character and Paragraph**. Compare both frames at the same point size.
4. To correct a glyph, press **T**, drag across the text, and choose **Open in New Edit Tab**. Glyphs opens the selection in the font that generated the proof. The selection retains typed line breaks, slashes, and combined digits. Automatic line breaks and formatting stay in MW Proof.
5. After editing the font or switching documents, press **⌃⇧⌘R** (Control–Shift–Command–R) or choose **Window → Refresh MW Proof**. Bringing the proof window to the front leaves the previous font loaded.
6. Choose **Save Preset** to keep an editable layout. Check for overset frames before choosing **Save PDF** or **Print**. PDF text is outlined, so you cannot search or copy it from the PDF.

[Horizontal and vertical preset](MW%20Proof/Examples/가로세로%20교정지.json) · [Sample PDF in Malgun Gothic](MW%20Proof/Examples/가로세로%20교정지.pdf)

![Horizontal and vertical text with a selection in the rightmost column](MW%20Proof/Examples/HarfBuzz.png)

#### Reuse a layout

A JSON preset stores the trim size, type area, paper size, frames, text, combined ranges, axis values, and composition settings. It contains no font file. Open another font in Glyphs, refresh MW Proof, and use **Open Preset** to try the same layout.

**Save your current preset first.** Opening a preset replaces all frames and clears undo history. Save any layout you want to keep before quitting.

### Canvas shortcuts

| Action | Shortcut or gesture |
| --- | --- |
| Move or resize a frame | Press **V** and drag the frame or one of its eight handles. Arrow keys move it by 0.1 mm, or 1 mm with **Shift**. |
| Select several frames | Drag from an empty area with **V**. Shift-drag to add frames, Shift-click to toggle one, or press **⌘A** to select all. |
| Add a frame | Press **T** and drag over an empty area, or click **＋** beside the frame list. |
| Edit text | Click with **T** or double-click with **V**. Press **Esc** to return to selection. |
| Select a passage | Drag with **T**. Press **⌘C** to copy plain text or choose **Open in New Edit Tab**. |
| Duplicate or delete | Press **⌘D** or Option-drag to duplicate. Press **⌫** or **Delete** to remove. |
| Copy, cut, or paste frames | With **V**, use **⌘C**, **⌘X**, or **⌘V** within the same proof window. Formatting travels with the text. |
| Undo or redo | **⌘Z** or **⇧⌘Z**, up to 40 steps. A continuous typing session counts as one step. |
| Pan | Hold **Space** and drag, use the hand tool (**H**), or drag with the middle mouse button. |
| Zoom | Command-scroll around the pointer or use **⌘+** and **⌘−** around the center. **⌘0** fits the page and **⌘1** sets 100%. |

While typing, **V**, **T**, **H**, and **Space** insert characters. **⌘A** selects the text in the active frame. Command-drag with the text tool to move the frame.

![Editing Korean text on the canvas](MW%20Proof/Examples/Inline.png)

#### Align and distribute frames

The selection rectangle picks up every frame it touches. If frames overlap, choose one from the sidebar list. On one page, dragging an outer handle resizes and repositions the selected frames together while preserving the type size.

Set **Align to** to **Selection**, **Type Area**, or **Page**, then align edges or centers. **Distribute horizontal spacing** and **Distribute vertical spacing** equalize the gaps between frame edges. With **Selection**, the two outer frames stay fixed, so you need at least three frames. With **Type Area** or **Page**, two are enough. Facing pages are calculated separately.

![Several frames selected for alignment](MW%20Proof/Examples/Workspace.png)

### Page setup

Open **Page Setup** to change the finished page size, the area occupied by type, and the paper you print on.

1. **Trim Size** sets the size of one finished page. Choose A4, A5, JIS B5 or B6, Shingukpan, Gukpan, Saryukpan, or a custom size. With **Facing Pages**, each page has its own origin at the top left. Frame coordinates and dimensions are in millimeters.
2. **Type Area** offers two methods. **Margins** uses top, bottom, inside, and outside margins. The inside edge faces the spine. **Character Grid** centers the type area using full-width characters per line, lines per column, point size, leading, and tracking. Horizontal columns sit side by side. Vertical columns stack from top to bottom.
3. **Keep Existing Frames** preserves the layout. On a smaller page, free frames shrink along the affected dimensions while type size stays fixed. Switching to a single page can cause overlaps. **Start with Empty Frames** replaces the current layout with one empty frame per column on each page.
4. Select a frame and choose **Position and Size → Fit to Type Area** to fit it to a page and column. In grid mode this also applies size, leading, and tracking. The frame follows later changes to the type area until you move or resize it manually. Text does not flow between frames.

![Page setup for a Shingukpan page on A4 paper](MW%20Proof/Examples/판형과%20판면.png)

#### Size a page by character count

For a 32 × 24 grid, choose **Character Grid**, set **Chars per line** to 32 and **Lines** to 24, then use 10 pt type, 16 pt leading, and zero tracking. These examples use facing Shingukpan pages on A4 sheets.

| Direction | Type area per page | Preset | PDF with crop marks |
| --- | --- | --- | --- |
| Horizontal | 112.89 × 133.35 mm | [Horizontal JSON](MW%20Proof/Examples/신국판%20가로%2032자%2024행.json) | [Horizontal PDF](MW%20Proof/Examples/신국판%20가로%2032자%2024행.pdf) |
| Vertical | 133.35 × 112.89 mm | [Vertical JSON](MW%20Proof/Examples/신국판%20세로%2032자%2024행.json) | [Vertical PDF](MW%20Proof/Examples/신국판%20세로%2032자%2024행.pdf) |

Line length in points is `size × (characters + (characters − 1) × tracking / 1000)`. The perpendicular dimension is `size + (lines − 1) × leading`. The dimensions swap for vertical text. Actual line counts can vary with glyph widths, vertical metrics, punctuation, and mixed scripts.

#### Print at actual size

Set **Paper Size** to **Same as Trim** or choose a larger sheet. MW Proof centers each page at 100% and prints facing pages on separate sheets, left page first. **Crop Marks** start 2 mm outside the trim and extend 5 mm, so leave at least 7 mm on each side. Match the paper size and set scaling to 100% in the print dialog. Guides, selection handles, and warnings stay off the printed page.

### Language and word spacing

Under **Character and Paragraph**, set **Language** for each frame. Choose Korean, English (US or UK), Dutch, German, French, Romanian, Turkish, Japanese, or Chinese (Simplified or Traditional). New frames and older presets without a language use Korean. HarfBuzz uses this setting for language-specific substitutions such as `locl`. MW Proof does not provide automatic hyphenation or spell checking.

Turn on **Word Spacing · %** to adjust ordinary spaces relative to the font’s space width. The initial values are **Minimum** 80%, **Desired** 100%, and **Maximum** 133%. Enter values from 0% to 1000% in ascending order, allowing equal values.

**Start**, **Center**, and **End** use the desired width. **Justify** can vary spaces within the range and leaves the last line unstretched. If spaces reach the maximum and there are no other places to add space, a line may end short.

### Korean composition

Use **Korean Composition** to control line breaks and spacing in the selected frame. The [comparison preset](MW%20Proof/Examples/한글%20조판%20비교.json) sets the same text horizontally above and vertically below. Compare **Legacy presets** on the left with **Least Adjustment** and **Words First** on the right.

![Korean composition settings beside a comparison proof](MW%20Proof/Examples/한글%20조판.png)

[View the comparison PDF in Malgun Gothic](MW%20Proof/Examples/한글%20조판%20비교.pdf)

#### Line breaks and kinsoku

Under **Line breaks**, choose **By syllable** to allow breaks between Korean syllables or **By word** to keep words together. **Kinsoku** controls which characters may start or end a line.

| Setting | How it affects a line break |
| --- | --- |
| **Push Out Only** | Break earlier to keep an opening bracket off the end of a line or a closing bracket off the start of the next line. This is the default. |
| **Push In First** | Try tightening spaces and gaps between characters before moving text to the next line. |
| **Least Adjustment** | Compare the spacing changes needed to break earlier or fit more on the line. |
| **None** | Allow prohibited characters at line edges. Keep number sequences, nonbreaking spaces, and combined runs together where possible. |
| **Legacy presets** | Apply line-edge restrictions without punctuation trimming or extra CJK–Latin spacing. Older presets may wrap differently from the original WebKit layout. |

Choose **Edit Prohibited Characters** and enter characters without separators under **No Line Start** or **No Line End**. For example, if a line normally breaks as `가나다 / 라마`, adding `라` to **No Line Start** can move the break to `가나 / 다라마`.

Words or numbers wider than the frame can split. In very narrow frames, there may be no break that satisfies all restrictions.

#### Punctuation and justification

- **Punctuation** offers **Font Width**, **Trim Edges and Pairs** (default), and **Half Width**. Trimming removes available sidebearing space without distorting the glyph. Half Width also tightens punctuation within a line.
- **CJK–Latin** adds 0, ⅛ em (default), or ¼ em between Hangul, Han characters, or kana and Latin letters or digits. It skips existing spaces and line boundaries.
- **Justification** appears when you choose **Justify**. **Even** is the default. **Words First** and **Letters First** give the preferred gaps four times the weight. MW Proof compares possible breaks across the paragraph and leaves the final line and lines ending in a typed break unstretched.

The design draws on Adobe’s documentation for [kinsoku](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/use-kinsoku-settings.html), [mojikumi](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/customize-mojikumi-spacing-sets.html), and [paragraph composition](https://helpx.adobe.com/kr/indesign/desktop/format-and-style-text/composition-and-text-wrapping/set-text-composition.html). MW Proof uses its own character lists and spacing calculations. It does not import InDesign spacing tables or support hanging punctuation.

### Vertical text and tate-chu-yoko

Vertical lines run from top to bottom and progress from right to left. **Tate-chu-yoko** sets a short horizontal run within a vertical line.

- Choose **Off**, **1–2 digits** (default), **1–3 digits**, or **1–4 digits**. In `2026년 12월`, the default combines only `12`. Longer numbers stay intact instead of splitting into smaller groups.
- To combine letters or digits manually, select one to four characters without spaces on the canvas or in the sidebar and click **Combine**. Select the same range and click **Uncombine** to restore the automatic rule. Editing text inside a manual group removes that grouping.
- A number such as `1,234.56%` stays on one line when it fits, even if it contains several combined groups.

![Selecting a passage in a vertical frame](MW%20Proof/Examples/Selection.png)

### OpenType features

The **OpenType** panel lists features from the font’s GSUB and GPOS tables, plus a kerning control. Choose **Default**, **On**, or **Off** for the entire frame. Results depend on the script, language, and glyphs. You cannot select alternates by index.

| What to check | Features and behavior |
| --- | --- |
| Kerning and ligatures | Compare `kern` and `liga` in horizontal text and sideways Latin. Carets inside ligatures use GDEF positions when available and fall back to equal divisions. |
| Vertical alternates | MW Proof uses `vert` by default, or `vrt2` if that is the only one available. Enabling `vrt2` disables `vert`. Turn both off to inspect the original glyphs. Some punctuation rotates when no alternate is available. |
| Vertical spacing and positioning | Compare `vkrn`, `vpal`, `vhal`, `vchw`, and `valt` in separate frames. MW Proof reshapes runs at line breaks so kerning does not carry across lines. |

[Compare seven vertical features in a PDF](MW%20Proof/Examples/세로%20피처%20검증.pdf). The sample uses rectangular glyphs to make position and spacing changes easy to see.

### Variable fonts

Choose a **VF ·** instance to generate a temporary variable TTF. If your masters have different axis coordinates and no variable export setting, MW Proof offers **VF · Variable**. The masters still need to be compatible for export in Glyphs.

Use **Variation Axes** to set values for each frame. Moving a slider updates the proof without another export. Refresh after editing outlines or features. When you reuse a preset with a different font, only matching axis tags apply and values stay within the new font’s range.

For fonts with an `opsz` axis, enable **Match point size** to follow the frame’s point size. With an axis range of 8–144, sizes of 6, 24, and 160 pt give values of 8, 24, and 144. Zoom has no effect. Turning the option off restores the manual value.

[Vertical variable font preset](MW%20Proof/Examples/가변%20세로쓰기.json) · [PDF comparing Pretendard Variable at weights 340 and 650](MW%20Proof/Examples/가변%20세로쓰기.pdf)

### Troubleshooting

| What you see | What to check |
| --- | --- |
| Blank frame or missing characters | MW Proof skips unsupported characters without leaving gaps. The sidebar and preset retain the original text. Add the glyphs to the font and refresh, or enter characters already in the font. Color glyphs without monochrome outlines may be invisible. |
| **Overset frames** | Enlarge the listed frames or reduce the text size. Output clips anything outside the frame. Text does not continue onto another page. |
| **No vertical metrics** | HarfBuzz estimates vertical positions and spacing. Check the font’s vertical metrics before judging the spacing. |
| Changes in Glyphs do not appear | Press **⌃⇧⌘R**. Generating a large font can take a moment. |
| A PDF looks right but you cannot copy its text | MW Proof saves glyphs as vector outlines in both directions. Use the JSON preset to recover editable text. |

### Source and tests

The plug-in runs locally. [Browse the source files](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/) or [open the test suite](MW%20Proof/tests/).

| File | Responsibility |
| --- | --- |
| `plugin.py` | Glyphs menus and window, temporary font generation, feature discovery, presets, PDF output, and printing |
| `proof.html` | WebKit interface, text input, SVG display, and page capture |
| `editor.js` | Frame tools, selection, cursor positions, zoom, panning, and undo |
| `pages.js` | Trim size, facing pages, columns, type area, and paper size |
| `korean.js` | Line breaking, kinsoku, tracking, and word spacing in both directions |
| `shaping.js` | HarfBuzz shaping, [Unicode vertical orientation](https://www.unicode.org/Public/17.0.0/ucd/VerticalOrientation.txt), outline caching, and SVG placement |

The bundled [harfbuzzjs 1.6.4](https://github.com/harfbuzz/harfbuzzjs) uses a custom build of [HarfBuzz 15.0.0](https://github.com/harfbuzz/harfbuzz/tree/15.0.0). To reproduce the vertical shaping changes, apply [proof.patch](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/proof.patch) at the HarfBuzz source root with `patch -p1`, append `#undef HB_NO_VERTICAL` to the harfbuzzjs `config-override.h`, and run `make harfbuzz` with Emscripten 4.0.21. The JavaScript wrapper loads the bundled WebAssembly bytes locally. For fonts without GPOS kerning, MW Proof handles legacy Windows format 0 horizontal kerning pairs separately.

Run `python3 -B tests/test_vertical.py` from the `MW Proof` directory on macOS with PyObjC, WebKit, and fontTools available. The tests cover shaping, text selection, frame editing, Korean composition, language settings, variable axes, page geometry, and PDF output. See the [verification history in Korean](#검증-기록) for measurements and test fonts.

### Credits and license

MW Proof uses the [GlyphsSDK general plug-in loader](https://github.com/schriftgestalt/GlyphsSDK/tree/Glyphs3/Python%20Templates/General%20Plugin). The templates and output workflow in [Morisawa Proofing Tool](https://github.com/morisawausa/ProofingTool) informed its design.

Minwoo Park’s code is available under the [MIT License](LICENSE). Third-party components retain their [respective licenses](THIRD_PARTY_NOTICES.md). The plug-in includes the license texts in `Contents/Resources`.

[Back to top](#glyphs-python-scripts) · [한국어](#한국어)

---

## 한국어

[English](#glyphs-python-scripts) · **한국어**

**MW Proof 0.9.0**은 macOS용 Glyphs 3 플러그인입니다. 작업 중인 글꼴로 한글과 라틴을 가로·세로로 조판하고 실제 크기로 인쇄하거나 PDF로 저장할 수 있습니다. 자주 쓰는 판형과 판면, 텍스트 프레임을 프리셋으로 저장해 다른 글꼴에도 적용할 수 있습니다.

**[Glyphs 3용 MW Proof 다운로드 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.9.0-Glyphs3.zip)** · [설치 방법](#설치) · [예제 프리셋과 PDF](MW%20Proof/Examples/) · [조판 확인](#조판-확인)

[사용법](#사용법) · [캔버스 조작](#캔버스-조작) · [판형과 판면](#판형과-판면-및-출력-용지) · [한글 조판](#한글-조판) · [세로쓰기](#세로쓰기와-선택문-편집) · [OpenType](#가로쓰기와-세로쓰기의-opentype-교정) · [가변 폰트](#가변-폰트)

![가로·세로 교정과 텍스트 선택](MW%20Proof/Examples/HarfBuzz.png)

0.9.0에서 가로·세로 본문과 가로묶기를 HarfBuzz로 통합했습니다. 폰트에 없는 글자는 건너뛰며 PDF에는 글자 윤곽을 저장합니다. 아래의 이전 버전 화면과 예제 PDF는 현재 버전과 줄바꿈이나 도구 표시가 다를 수 있습니다.

### 설치

1. Glyphs 3 플러그인 관리자에서 Python과 fontTools 모듈을 확인합니다.
2. 설치용 ZIP을 풀고 `MW Proof.glyphsPlugin`을 더블클릭해 설치한 다음 Glyphs 3를 다시 엽니다.
3. 폰트를 열고 **창 → MW Proof**를 선택합니다. 글리프나 커닝을 수정한 뒤 **⌃⇧⌘R**로 갱신합니다.

교정지에는 작업 중인 폰트가 지원하는 문자만 표시됩니다. 화면이 비어 있으면 문자 도구(T)로 프레임을 클릭하고 폰트에 있는 글자를 입력하세요.

### 사용법

1. Glyphs 3에서 폰트를 열고 **창 → MW Proof**를 선택합니다. 처음 열 때 정적 인스턴스 하나를 임시 OTF로 만듭니다. 정적 인스턴스가 없으면 선택한 마스터의 축 좌표를 사용합니다.
2. **선택(V)** 도구로 프레임 안을 끌어 옮깁니다. 모서리와 변 가운데의 핸들 8개로 크기를 바꿉니다. 겹친 프레임은 오른쪽 목록에서 선택합니다. 위치와 크기는 왼쪽 위 기준 mm 단위로도 입력할 수 있습니다.
3. **문자(T)** 도구로 프레임 안을 클릭하면 그 자리에서 본문을 입력합니다. 오른쪽 입력란도 그대로 사용할 수 있습니다. 프레임 목록 옆의 **＋**는 빈 프레임을 만듭니다. 프레임마다 가로·세로, 정렬, 크기와 행간(pt), 자간(1/1000 em), 한글 줄바꿈, OpenType 설정을 따로 지정합니다.
4. **프리셋 저장**으로 JSON을 저장합니다. **프리셋 열기**는 현재 프레임 전체를 교체합니다. 판형과 판면, 출력 용지, 본문, 가로묶기 범위, 축 값과 조판 속성을 저장합니다. 폰트 파일은 포함하지 않으므로 다른 글꼴에도 적용할 수 있습니다. 앱을 종료하기 전에 필요한 조판은 직접 저장하세요.
5. 글리프나 커닝을 수정하거나 다른 폰트 문서로 전환하면 **⌃⇧⌘R**(Control + Shift + Command + R) 또는 **창 → MW Proof 갱신**을 누릅니다. 기존 창을 다시 표시하는 것만으로는 갱신되지 않습니다.
6. 하단 경고를 확인하고 **PDF 저장** 또는 **인쇄**를 선택합니다. 교정지의 편집 테두리와 경고는 출력에 포함되지 않습니다.

[예제 프리셋](MW%20Proof/Examples/가로세로%20교정지.json) · [맑은 고딕 출력 예시](MW%20Proof/Examples/가로세로%20교정지.pdf)

### 캔버스 조작

![여러 프레임 선택과 정렬](MW%20Proof/Examples/Workspace.png)

| 작업 | 조작 |
|---|---|
| 프레임 이동과 크기 변경 | V로 선택 후 드래그. 방향키로 0.1 mm, Shift와 함께 1 mm 이동 |
| 여러 프레임 선택 | V로 빈 곳에서 드래그. Shift를 누르고 클릭하면 추가·해제, ⌘A로 전체 선택 |
| 직접 입력 | T로 본문 클릭 또는 V로 본문 더블클릭. T로 빈 곳을 드래그하면 새 프레임 생성 |
| 복제 · 삭제 | ⌘D 또는 ⌥ 드래그로 복제. ⌫ 또는 Delete로 삭제 |
| 프레임 복사 · 잘라내기 · 붙여넣기 | 선택 도구에서 ⌘C · ⌘X · ⌘V. 같은 MW Proof 창 안에서 본문과 조판 속성을 함께 복사 |
| 실행 취소 · 다시 실행 | ⌘Z · ⇧⌘Z. 최대 40단계. 프리셋을 열면 기록 초기화 |
| 문자열 선택 | T로 문자 도구 전환 후 드래그. ⌘C로 일반 텍스트 복사 또는 **새 편집 탭 열기** |
| 화면 이동 | Space를 누른 채 드래그, H로 손 도구 전환 또는 마우스 가운데 버튼 드래그 |
| 확대 · 축소 | ⌘와 휠로 포인터 위치에서 확대·축소. ⌘+와 ⌘−는 화면 중앙 기준. ⌘0은 맞춤, ⌘1은 100% |

#### 여러 프레임 정렬

선택 도구로 빈 곳에서 드래그하면 사각형에 닿은 프레임이 모두 선택됩니다. Shift와 함께 드래그하면 기존 선택에 추가합니다. 같은 쪽에서는 바깥 핸들로 프레임 크기와 위치를 함께 바꿀 수 있습니다. 글자 크기는 유지합니다.

오른쪽에서 **선택 영역**, **판면**, **쪽** 중 기준을 고른 뒤 가로 또는 세로로 양 끝이나 가운데를 맞춥니다. **간격 균등 분배**는 프레임 가장자리 사이의 거리를 맞춥니다. 선택 영역 기준에서는 양 끝을 고정하므로 세 개 이상, 판면이나 쪽 기준에서는 두 개 이상 필요합니다. 맞쪽에 걸쳐 선택하면 각 쪽에서 따로 계산합니다.

#### 캔버스에서 본문 편집

본문을 드래그한 뒤 입력하면 선택한 부분을 교체합니다. 입력 중에는 Space와 V·T·H도 일반 문자로 들어갑니다. ⌘A는 해당 프레임의 본문을 선택합니다. Esc를 누르면 선택 도구로 돌아갑니다. 한 번에 이어서 입력한 내용은 ⌘Z로 함께 되돌립니다. 문자 도구에서 ⌘를 누르고 드래그하면 프레임을 옮길 수 있습니다.

![캔버스에서 한글 수정](MW%20Proof/Examples/Inline.png)

![세로쓰기 원문 드래그 선택](MW%20Proof/Examples/Selection.png)

### UI 언어와 프레임 조판 언어

Glyphs 3가 한국어로 실행되면 한국어 UI, 그 밖의 경우 영어 UI를 표시합니다. 앱의 메뉴와 창에서 표시하는 언어는 프리셋에 저장하지 않습니다. 프리셋의 텍스트, 글꼴 이름, 인스턴스 이름은 그대로 표시됩니다.

![영어 UI의 프레임 언어와 어간 설정](MW%20Proof/Examples/English.png)

**문자와 문단 → 조판 언어**에서 각 프레임에 한국어, 영어(미국·영국), 네덜란드어, 독일어, 프랑스어, 루마니아어, 튀르키예어, 일본어, 중국어(간체·번체)를 지정합니다. 새 프레임과 언어 정보가 없는 기존 프리셋의 기본값은 한국어입니다. HarfBuzz에 프레임 언어를 전달합니다. 글꼴에 해당 언어의 대체 규칙이 있는 경우 `locl` 등의 결과가 달라질 수 있습니다. 영문 자동 하이픈이나 언어별 맞춤법 교정은 지원하지 않습니다.

**어간 조정 · %**를 켜면 선택한 프레임에서 일반 공백의 폭을 글꼴 기준으로 조정합니다. 기본 설정은 최소 80%, 기준 100%, 최대 133%입니다. 0~1000% 범위에서 최소 ≤ 기준 ≤ 최대 순으로 입력합니다. 시작·가운데·끝 맞춤에는 기준값을 사용합니다. 양끝맞춤에서는 최소·최대 범위 안에서 어간을 조절하고 문단 마지막 줄은 늘리지 않습니다. 영문 단어 사이가 최대값에 도달하면 줄 끝에 여백이 남을 수 있습니다.

**가변 축 → opsz · 크기에 자동 연동**은 선택한 가변 폰트에 `opsz` 축이 있을 때만 표시됩니다. 프레임의 글자 크기(pt)를 해당 축 범위로 제한해 사용합니다. 예를 들어 8~144 범위에서는 6pt가 8, 24pt가 24, 160pt가 144가 됩니다. 끄면 원래 수동값으로 돌아갑니다. 화면 확대율은 영향을 주지 않습니다.

두 옵션은 기본적으로 꺼져 있습니다. 프레임의 언어와 활성화한 어간 범위, 광학 크기 연동 여부와 수동 축 값은 프리셋에 저장됩니다.

### 판형과 판면 및 출력 용지

상단 **판형·판면**을 열면 작업 중에도 규격을 바꿀 수 있습니다. 예전 프리셋은 A4 단면과 원래 프레임 좌표로 열립니다. 0.5부터 저장하는 JSON은 버전 2입니다.

![신국판 본문과 A4 출력 설정](MW%20Proof/Examples/판형과%20판면.png)

1. **판형**에서 A4·A5, JIS B5·B6, 신국판, 국판, 사륙판 또는 사용자 지정 크기와 방향을 고릅니다. 한 쪽 기준입니다. 맞쪽을 켜면 좌우 두 쪽을 나란히 보며, 프레임의 X와 Y는 해당 쪽 왼쪽 위 기준입니다.
2. **여백 기준**은 위·아래·안쪽·바깥쪽을 mm로 입력합니다. 맞쪽에서 안쪽은 책등 쪽입니다. **글자 수·행 수 기준**은 한 단의 전각 글자 수와 행 수, 크기, 행간, 자간으로 판면을 계산해 쪽 가운데에 놓습니다. 단 수와 단 사이 간격을 지정하면 가로쓰기는 좌우로, 세로쓰기는 위아래로 단을 나눕니다.
3. **기존 프레임 유지**가 기본입니다. 판형이 작아지는 방향으로는 자유 프레임의 위치와 크기를 비례해 줄이고 활자 크기는 유지합니다. 맞쪽을 단면으로 바꾸면 두 쪽의 프레임이 겹칠 수 있습니다. **빈 판면으로 새로 시작**은 현재 내용을 지우고 쪽마다 각 단에 빈 프레임을 만듭니다. 필요한 내용은 먼저 저장하세요.
4. 기존 프레임을 선택한 뒤 **위치와 크기 → 판면에 맞춤**을 누르면 해당 쪽과 단에 맞춰 배치하고 글자 수 기준이면 크기·행간·자간도 적용합니다. 맞춘 프레임은 판면 설정을 따라갑니다. 드래그하거나 위치·크기를 직접 입력하면 자유 프레임으로 돌아갑니다. 각 단의 본문은 독립적이며 자동으로 연결되지 않습니다.
5. **출력 용지**를 판형과 동일하게 두거나 별도 용지를 선택합니다. 각 쪽을 100%로 용지 중앙에 배치합니다. 맞쪽은 왼쪽부터 두 장으로 출력합니다. 재단선은 완성선에서 2 mm 떨어진 곳부터 길이 5 mm로 표시합니다. 사방에 7 mm 이상 공간이 있어야 하며, 출력 용지가 작으면 적용을 막습니다. 편집 가이드는 출력되지 않습니다. 실물 출력 시 프린터 대화상자에서도 같은 용지와 배율 100%를 확인하세요.

한 행 길이는 글자 크기 × [글자 수 + (글자 수 − 1) × 자간 / 1000]입니다. 행 방향에 수직인 길이는 글자 크기 + (행 수 − 1) × 행간입니다. 가로쓰기와 세로쓰기에서 두 길이의 가로·세로가 바뀝니다. 전각 기준의 판면이므로 실제 문자 폭, 세로 메트릭, 금칙과 혼식에 따라 들어가는 글자 수는 달라집니다.

| 신국판 맞쪽 · 10pt · 행간 16pt · 자간 0 | 한 쪽의 판면 | 프리셋 | A4 재단선 PDF |
|---|---|---|---|
| 가로 32자 × 24행 | 112.89 × 133.35 mm | [가로 JSON](MW%20Proof/Examples/신국판%20가로%2032자%2024행.json) | [가로 PDF](MW%20Proof/Examples/신국판%20가로%2032자%2024행.pdf) |
| 세로 32자 × 24행 | 133.35 × 112.89 mm | [세로 JSON](MW%20Proof/Examples/신국판%20세로%2032자%2024행.json) | [세로 PDF](MW%20Proof/Examples/신국판%20세로%2032자%2024행.pdf) |

### 한글 조판

[비교 프리셋](MW%20Proof/Examples/한글%20조판%20비교.json)을 열면 같은 원문을 왼쪽에는 기존 프리셋 호환, 오른쪽에는 조정량 우선과 어간 우선으로 배치합니다. 위쪽은 가로쓰기, 아래쪽은 세로쓰기입니다. [맑은 고딕으로 출력한 A4 PDF](MW%20Proof/Examples/한글%20조판%20비교.pdf)도 볼 수 있습니다.

![한글 조판 설정과 비교 교정지](MW%20Proof/Examples/한글%20조판.png)

오른쪽 **한글 조판**에서 선택한 프레임에만 적용합니다. 새 프레임은 다음 줄로 보내기, 행두·행말·연속 조임, ⅛ em 혼식 간격, 균등 배분으로 시작합니다. 0.3까지의 버전에서 저장했거나 한글 조판 설정이 없는 프리셋은 **기존 프리셋 호환**으로 열립니다. 이 모드에서는 행두·행말 금칙을 적용하고 문장부호 조임과 혼식 간격 추가를 생략합니다. 예전 WebKit 방식과 줄바꿈이 달라질 수 있습니다.

| 설정 | 처리 방식 |
|---|---|
| 다음 줄로 보내기 | 여는 괄호가 줄 끝에 남거나 닫는 괄호가 다음 줄 첫 글자가 되면 앞쪽에서 끊습니다. |
| 앞줄에 넣기 우선 | 같은 줄에 넣을 수 있도록 혼식 간격과 공백, 자간을 줄입니다. 한도를 넘으면 다음 줄로 보냅니다. |
| 조정량 우선 | 줄을 앞에서 끊는 경우와 간격을 좁혀 넣는 경우의 조정량을 비교합니다. |
| 금칙 없음 | 행두·행말 제한을 해제합니다. 숫자열, 줄바꿈 방지 공백과 가로묶기는 유지합니다. |
| 금칙 문자 편집 | 줄 앞이나 뒤에 올 수 없는 문자를 구분자 없이 입력합니다. 예를 들어 행두 금지에 ‘라’를 추가하면 ‘가나다 / 라마’ 대신 ‘가나 / 다라마’로 나뉩니다. |
| 문장부호 | 원래 폭, 줄 처음과 끝 및 연속 괄호·구두점의 여백 조임, 줄 중간까지 포함하는 반각 조임 중 선택합니다. 글리프를 변형하지 않고 여백이 허용하는 만큼만 반각까지 줄입니다. |
| 한글–영숫자 | 한글·한자·가나와 라틴·숫자 사이에 0, ⅛, ¼ em을 더합니다. 이미 띄어 쓴 곳과 줄 경계에는 더하지 않습니다. |
| 양끝 배분 | **문자와 문단 → 양끝 맞춤**에서 표시됩니다. 문단 전체의 줄 후보를 비교하고 남은 폭을 균등하게 또는 어간·자간 한쪽에 가중해 나눕니다. 문단 마지막 줄과 원문에서 줄을 바꾼 곳은 늘리지 않습니다. |

프레임보다 긴 어절과 숫자열은 들어가는 단위로 나뉠 수 있습니다. 한 글자조차 들어가지 않거나 모든 줄바꿈이 금칙을 위반하는 폭에서는 금칙을 지키지 못할 수 있습니다. 세로에서 자동 가로묶기가 여러 개로 나뉘어도 ‘1,234.56%’처럼 한 줄에 들어가는 숫자열은 함께 넘깁니다.

Adobe의 [금칙 설정](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/use-kinsoku-settings.html), [문자 간격 세트](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/customize-mojikumi-spacing-sets.html), [문단 컴포저](https://helpx.adobe.com/kr/indesign/desktop/format-and-style-text/composition-and-text-wrapping/set-text-composition.html)를 참고했습니다. 금칙 목록과 계산값은 MW Proof에서 정했습니다. 조일 수 있는 공백은 원래 폭의 40%, 글자 사이는 추가 혼식 간격과 0.045 em까지입니다. 양끝맞춤에서 우선하는 간격의 가중치는 4배입니다. 인디자인의 한글 금칙표나 문자 클래스별 최소·권장·최대 간격표를 가져오는 기능, 프레임 밖으로 구두점을 내미는 기능은 없습니다.

### 세로쓰기와 선택문 편집

- 세로쓰기 프레임에서 **숫자 가로묶기**를 끄거나 최대 2·3·4자리로 정합니다. 기본값은 1~2자리입니다. 예를 들어 ‘2026년 12월’에서 ‘12’만 가로로 묶입니다. 제한보다 긴 숫자는 잘라 묶지 않습니다.
- 교정지 또는 우측 본문에서 공백 없는 1~4자를 드래그하고 **가로묶기**를 누르면 영문 등도 묶을 수 있습니다. 같은 범위를 다시 선택해 **묶기 해제**를 누르면 해당 범위의 자동 규칙으로 돌아갑니다. 수동 범위 안의 글자를 고치면 이 범위의 수동 설정이 사라집니다.
- **문자(T)** 도구로 가로·세로 본문에서 원하는 부분을 드래그하고 **새 편집 탭 열기**를 누릅니다. 교정할 때 사용한 원본 폰트에 새 Glyphs 편집 탭이 열립니다. 묶은 숫자, 슬래시, 원래의 줄바꿈은 전달하고 교정지에서 자동으로 줄이 바뀐 위치와 조판 속성은 전달하지 않습니다.

### 가로쓰기와 세로쓰기의 OpenType 교정

가로 본문, 세로에서 옆으로 눕는 라틴과 가로묶기는 HarfBuzz로 왼쪽에서 오른쪽으로 조판합니다. 세로로 서는 한글·한자·가나와 문장부호는 위에서 아래로 조판합니다. MW Proof가 글리프 이동량을 기준으로 줄을 나누고 간격을 조절합니다. 화면, 선택 영역, 커서, PDF가 같은 좌표를 사용합니다.

- **커닝과 합자**는 글꼴에 따라 `kern`과 `liga`를 켜고 끌 수 있습니다. GPOS 커닝이 없는 글꼴의 구형 Windows `kern` 가로 쌍(형식 0)은 내장 HarfBuzz 빌드에서 빠져 있어 조판 후 별도로 반영합니다. 합자 안의 커서는 글꼴의 GDEF 위치를 사용하며, 쓸 수 있는 정보가 없으면 균등하게 나눕니다.
- **대체 글리프**는 기본적으로 `vert`를 쓰며 `vrt2`만 있는 폰트는 그 피처를 씁니다. `vrt2`를 켜면 `vert`와 중복 적용하지 않습니다. 원형을 확인하려면 두 항목을 모두 끄세요. 유니코드 방향 규칙상 회전하는 문장부호는 대체가 없을 때 기본 글리프를 회전합니다.
- **간격과 위치**는 `vkrn`, `vpal`, `vhal`, `vchw`, `valt` 등 폰트에 있는 피처를 프레임별로 바꿔 비교합니다. 줄이 바뀌면 두 줄에 걸쳐 커닝하지 않도록 경계에서 다시 조판합니다.
- **선택과 출력** 시 화면에서 원문을 드래그해 새 편집 탭으로 보낼 수 있습니다. 가로·세로 본문 모두 PDF에 벡터 윤곽으로 저장하므로 PDF에서 본문을 검색하거나 복사할 수 없습니다. 원문이 필요하면 프리셋도 저장하세요. 단색 윤곽이 없는 컬러 그림 문자는 표시되지 않습니다.

[세로 피처 7개 켜기·끄기 비교 PDF](MW%20Proof/Examples/세로%20피처%20검증.pdf)에는 대체와 간격 차이를 알아보기 쉽도록 직사각형 글리프를 넣었습니다.

### 가변 폰트

상단에서 **VF · 이름**을 선택하면 해당 글꼴을 가변 TTF로 한 번 생성합니다. 서로 다른 축 좌표의 마스터가 있고 가변 내보내기 설정이 없으면 임시 **VF · Variable**을 제공합니다. 마스터 간 호환 등 Glyphs에서 가변 내보내기가 가능한 상태여야 합니다.

우측 **가변 축**에서 슬라이더나 숫자로 선택 프레임의 축 값을 변경합니다. 슬라이더는 다시 내보내지 않고 화면에 반영됩니다. 원본 윤곽이나 피처를 바꿨을 때는 갱신하세요. 프리셋을 다른 폰트에 적용하면 일치하는 태그만 사용하고 해당 폰트 범위를 벗어난 값은 가장 가까운 경곗값으로 표시합니다.

[가변 세로쓰기 프리셋](MW%20Proof/Examples/가변%20세로쓰기.json) · [PDF 예시](MW%20Proof/Examples/가변%20세로쓰기.pdf)

예제는 Pretendard Variable에서 wght 340과 650을 비교했습니다. 이 폰트에는 vmtx가 없어 HarfBuzz가 세로 메트릭을 추정했습니다.

### 조판 확인

- **넘침**이 표시되면 프레임 밖의 본문은 출력에서 잘립니다. 높이나 폭을 늘리세요. 아직 다음 페이지로 이어지지 않습니다.
- **폰트에 없는 문자**는 교정지와 PDF에서 건너뜁니다. 해당 글자의 자리는 남기지 않으며 원래 띄어쓰기와 줄바꿈은 유지합니다. 오른쪽 본문과 프리셋에는 원문이 남아 있어, 글자를 추가하고 갱신하면 다시 표시됩니다.
- **세로 메트릭 없음**이 표시되면 세로 위치와 간격은 추정값입니다.
- **음절 단위**는 한글 음절 사이에서 줄바꿈을 허용합니다. **어절 단위**는 어절을 유지하다가 한 어절이 프레임보다 긴 경우 나눕니다.
- **OpenType**은 GSUB·GPOS에 기록된 태그와 커닝 제어를 표시합니다. 기본·켜기·끄기를 프레임 전체에 적용합니다. 실제 적용 여부는 폰트의 문자 체계, 언어와 조판 엔진에 달려 있습니다. 태그가 표시돼도 모든 문자에서 동작하는 것은 아닙니다. 번호별 대체자 선택은 지원하지 않습니다.
- 인스턴스 선택과 갱신 시에만 폰트를 생성합니다. 대형 글꼴을 생성하는 동안 Glyphs가 잠시 기다릴 수 있습니다. 자동 힌팅과 CFF 서브루틴 최적화는 생략합니다. 시스템에 폰트를 설치하지 않습니다.

### 설치 및 소스

Glyphs 3.5.1의 Python 3.11과 fontTools 모듈에서 확인했습니다. [플러그인 소스](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/) · [테스트](MW%20Proof/tests/)

- `Contents/Resources/plugin.py`에서 메뉴와 창, 임시 OTF·가변 TTF 생성, 피처 추출, 프리셋 파일과 PDF·인쇄를 처리합니다.
- `Contents/Resources/proof.html`은 내장 WKWebView에서 실행됩니다. WebKit은 UI와 입력기, 완성된 SVG 표시 및 PDF 캡처를 담당합니다. 외부 서버를 호출하지 않습니다.
- `Contents/Resources/editor.js`에서 도구, 프레임 조작, 글자 위치와 원문 범위 연결, 확대·이동과 작업 기록을 처리합니다.
- `Contents/Resources/pages.js`에서 판형, 맞쪽, 단과 판면의 치수를 계산합니다. PDF는 쪽별로 캡처하고 Quartz에서 실제 용지 크기와 재단 영역을 기록합니다.
- `Contents/Resources/korean.js`에서 가로·세로 줄바꿈, 금칙, 자간과 어간을 계산합니다.
- `Contents/Resources/shaping.js`는 [유니코드 17 세로 방향 데이터](https://www.unicode.org/Public/17.0.0/ucd/VerticalOrientation.txt)를 기준으로 방향을 정하고 HarfBuzz로 조판합니다. 조판 결과와 윤곽은 제한된 크기의 캐시에 보관하고 가변 축이 달라지면 비웁니다. 글리프 순서와 윤곽이 그대로면 SVG에서 위치만 바꿉니다.
- `Contents/Resources/vendor`에는 [harfbuzzjs 1.6.4](https://github.com/harfbuzz/harfbuzzjs)와 [HarfBuzz 15.0.0](https://github.com/harfbuzz/harfbuzz/tree/15.0.0), 라이선스를 포함했습니다. 배포판의 축소 빌드에서는 세로 기능이 빠져 있어 직접 빌드했습니다. HarfBuzz 소스 루트에 `patch -p1 < 경로/proof.patch`를 적용하고 harfbuzzjs의 `config-override.h` 마지막에 `#undef HB_NO_VERTICAL`을 추가한 뒤 Emscripten 4.0.21로 `make harfbuzz`를 실행했습니다. 패치는 명시적으로 세로 대체를 지정했을 때 유니코드 세로형 대체가 먼저 일어나는 것을 막습니다. JS는 로컬 WASM 바이트를 받아 초기화하도록 묶었습니다.
- `Contents/MacOS/plugin`은 [공식 GlyphsSDK의 Glyphs3 General Plugin 로더](https://github.com/schriftgestalt/GlyphsSDK/tree/Glyphs3/Python%20Templates/General%20Plugin)입니다. Apache 2.0 라이선스는 Resources/GlyphsSDK-LICENSE.txt에 포함했습니다.
- [Morisawa Proofing Tool](https://github.com/morisawausa/ProofingTool)의 템플릿과 출력 흐름을 참고했습니다. 조판과 편집 코드는 새로 작성했습니다.

### 라이선스

Minwoo Park가 작성한 MW Proof 코드에는 [MIT 라이선스](LICENSE)를 적용합니다. [외부 구성 요소](THIRD_PARTY_NOTICES.md)에는 각 라이선스가 적용됩니다. 플러그인 번들의 `Contents/Resources`에 라이선스 원문이 포함되어 있습니다.

### 검증 기록

<details>
<summary>버전별 테스트와 측정 결과 보기</summary>

- 0.9.0의 `tests/shaping.js`는 가로·회전 라틴 커닝, 합자 내부 커서, 가로묶기, 줄 경계, SVG 재사용과 확대 독립성을 검사합니다. 별도 WebKit 창에서 맑은 고딕 24pt ‘AVATAR To Wa Yo’의 가로·회전 라틴 폭은 커닝을 켜면 193.16pt, 끄면 205.83pt로 `hb-shape` 결과와 일치했습니다.

- 0.8의 `tests/canvas.js`는 영역 선택, 정렬과 간격 분배, 다중 이동·크기 변경·복제·삭제, 맞쪽의 안팎 여백, 빈 행과 세로쓰기 커서, 가로묶기 범위 보존과 입력 취소를 검사합니다. 별도 WebKit 창에서 macOS의 조합 중 텍스트와 확정 입력으로 가로·세로에 ‘한글’을 입력했습니다.

- 0.7의 `tests/editor.js`에서 8개 핸들, 양방향 조판의 역방향 드래그, 자동 줄바꿈과 가로묶기, 삭제·복구, 입력란 보호와 확대 기준점을 확인합니다. 별도 WebKit 창에서 마우스로 세로쓰기 ‘《글줄 사이의 빛》  12월의 기록’을 선택하고 클립보드와 편집 탭에 전달할 원문을 검사했습니다.

- 0.6에서 `tests/english.js`는 가로·세로 어간 범위, 언어에 따른 `locl` 대체, `opsz` 범위 제한과 프리셋 복원을 검사합니다. Glyphs 3의 한국어 UI와 별도 WebKit 창의 영어 UI에서 통과했습니다. Roboto Flex의 32pt ‘AVATAR To’에서 어간을 100%에서 125%로 바꾸면 공백은 7.81pt에서 9.77pt로 늘고 ‘AVATAR’의 폭은 같았습니다. `opsz` 자동 32와 수동 32의 폭도 일치했습니다.

- 0.5에서 `python3 -B tests/test_vertical.py`가 판형, 32자 × 24행 전각 교정, 맞쪽 여백, 다단, 프리셋 호환과 출력 용지 검증을 포함합니다. 두 PDF 페이지 모두 MediaBox는 210 × 297 mm, TrimBox는 152 × 225 mm이며 좌우 29 mm, 상하 36 mm의 여백을 확인했습니다. 실제 Glyphs 3.5.1에서도 세로 768자를 24행에 배치했습니다. 사용자 지정 가로 용지와 가변 축 갱신은 별도 WebKit 창에서 확인했습니다.

- 0.4에서 `python3 -B tests/test_vertical.py`는 `tests/korean.js`도 실행합니다. 두 방향의 금칙 처리와 개별 문자 편집, 어절·음절, 문장부호 조임, 혼식 간격, 양끝 배분, 숫자열과 가로묶기, 원문 보존, 예전 프리셋, 세로 커닝의 줄 경계를 검사합니다.
- Glyphs 3.5.1의 테스트 글꼴에서 20pt 12자를 높이 94pt로 세로 양끝맞춤했을 때 vkrn을 끄면 3열, 켜면 2열로 나뉘었습니다. 별도 WebKit 창에서 맑은 고딕의 선택문 전달과 프리셋 복원, Pretendard Variable의 프레임별 축 변경과 갱신을 확인했습니다. 인디자인 출력물과의 직접 대조는 하지 않았습니다.

- 0.3에서 macOS PyObjC(WebKit)와 fontTools가 있는 환경에서 `python3 -B tests/test_vertical.py`로 재검증할 수 있습니다. 40pt 테스트 폰트에서 첫 두 글자의 이동량은 끄면 40pt, 켜면 vkrn 26pt, vpal 30pt, vhal·vchw 각각 20pt입니다. vert·vrt2 대체, valt 위치, 줄 경계와 유니코드 세로형이 있는 vrt2 전용 폰트도 검사합니다.
- Glyphs 3.5.1에서 별도 테스트 글꼴을 정적 OTF와 가변 TTF로 생성했습니다. 둘 다 vkrn을 켜면 이동량이 1000에서 700으로 바뀌었고 가변 글꼴의 wght 100과 900에서 윤곽이 달라졌습니다.
- 0.2에서 Glyphs 테스트 글꼴의 가변 내보내기 설정 유무 두 경우에 wght 100~900을 확인했습니다. Roboto Flex에서는 13개 축을 읽고 프레임별 wght·wdth가 갱신 뒤 유지되는 것을 확인했습니다.
- WebKit 마우스 입력으로 가로와 세로 본문을 선택하고 묶은 숫자가 원래 문자열로 전달되는 것을 확인했습니다. Glyphs 3의 테스트 문서에서 ‘가12/VA’와 다음 줄 ‘A’가 각각 원문에 맞는 글리프로 열렸습니다.
- Glyphs에서 세 글자짜리 테스트 폰트를 만들어 정적 인스턴스 유무에 따라 두 번 내보내고 각각 kern과 한글·라틴 cmap을 확인했습니다. 창 메뉴의 단축키 이벤트로 테스트 폰트가 다시 로드되는 것을 확인했습니다.
- 별도 WKWebView 테스트에서 마우스 이벤트로 프레임 위치와 크기를 변경하고 JSON을 저장·복원했습니다. PDF 저장 경로 선택은 테스트용으로 대체했고, 출력된 한 페이지를 렌더링해 편집 표시가 없는 것을 확인했습니다.
- 맑은 고딕 16pt에서 폭 29mm의 ‘가나다라마.바’는 ‘가나다라 / 마.바’, ‘가나다라(마바)’는 ‘가나다라 / (마바)’로 나뉘었습니다. 폭 30mm에서 ‘가나다 라마바’는 음절 설정 시 ‘가나다 라 / 마바’, 어절 설정 시 ‘가나다 / 라마바’로 나뉘었습니다.
- 맑은 고딕 24pt의 ‘AVATAR To Wa Yo’는 커닝을 끄면 205.83pt, 켜면 193.16pt였습니다. 세로쓰기에서 아래로 진행하고 다음 줄은 왼쪽에서 시작하는 것을 확인했습니다.
- 설치 후 앱 재시작, 실제 프린터 출력, 대형 제작 원본의 전체 생성 시간은 검증하지 않았습니다.

</details>

[맨 위로](#glyphs-python-scripts) · [한국어 목차](#한국어)
