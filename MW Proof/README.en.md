# MW Proof 0.9.0

[한국어](README.md) · English

MW Proof is a Glyphs 3 plug-in for macOS. Use it to check a typeface in horizontal and vertical text, compare instances, and print single pages or facing pages at actual size.

[Download MW Proof 0.9.0 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.9.0-Glyphs3.zip) · [Installation](#installation) · [Canvas shortcuts](#canvas-shortcuts) · [Sample presets and PDFs](Examples/) · [Troubleshooting](#troubleshooting)

![MW Proof with the English interface, frame language, and word spacing controls](Examples/English.png)

Version 0.9.0 uses HarfBuzz for horizontal text, vertical text, and short horizontal runs within vertical text. Some screenshots and sample PDFs show earlier versions, so line breaks and toolbar labels may differ.

## Installation

1. In Glyphs 3, go to **Window → Plugin Manager → Modules**. Install Python and fontTools if needed.
2. Download the ZIP above and unzip it. Double-click `MW Proof.glyphsPlugin` and confirm the installation in Glyphs 3.
3. Restart Glyphs 3, open a font, and choose **Window → MW Proof**.

Tested with Glyphs 3.5.1, Python 3.11, and fontTools. MW Proof uses Korean when Glyphs runs in Korean and English otherwise. The interface language is independent of the language you choose for each text frame.

## Make your first proof

1. Choose an instance at the top of the window. MW Proof generates a temporary OTF for a static instance. If your font has no static instances, it uses the selected master’s axis coordinates. The font stays local and is never installed system-wide.
2. Press **T**, click a frame, then press **⌘A** and type your sample. You can also edit the text in the sidebar. If your font has only a few glyphs, start with those characters.
3. Press **Esc** to return to the selection tool. Duplicate the frame with **⌘D**, move the copy, and set **Writing direction** to **Vertical** under **Character and Paragraph**. Compare both frames at the same point size.
4. To correct a glyph, press **T**, drag across the text, and choose **Open in New Edit Tab**. Glyphs opens the selection in the font that generated the proof. The selection retains typed line breaks, slashes, and combined digits. Automatic line breaks and formatting stay in MW Proof.
5. After editing the font or switching documents, press **⌃⇧⌘R** (Control–Shift–Command–R) or choose **Window → Refresh MW Proof**. Bringing the proof window to the front leaves the previous font loaded.
6. Choose **Save Preset** to keep an editable layout. Check for overset frames before choosing **Save PDF** or **Print**. PDF text is outlined, so you cannot search or copy it from the PDF.

[Horizontal and vertical preset](Examples/가로세로%20교정지.json) · [Sample PDF in Malgun Gothic](Examples/가로세로%20교정지.pdf)

![Horizontal and vertical text with a selection in the rightmost column](Examples/HarfBuzz.png)

### Reuse a layout

A JSON preset stores the trim size, type area, paper size, frames, text, combined ranges, axis values, and composition settings. It contains no font file. Open another font in Glyphs, refresh MW Proof, and use **Open Preset** to try the same layout.

**Save your current preset first.** Opening a preset replaces all frames and clears undo history. Save any layout you want to keep before quitting.

## Canvas shortcuts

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

![Editing Korean text on the canvas](Examples/Inline.png)

### Align and distribute frames

The selection rectangle picks up every frame it touches. If frames overlap, choose one from the sidebar list. On one page, dragging an outer handle resizes and repositions the selected frames together while preserving the type size.

Set **Align to** to **Selection**, **Type Area**, or **Page**, then align edges or centers. **Distribute horizontal spacing** and **Distribute vertical spacing** equalize the gaps between frame edges. With **Selection**, the two outer frames stay fixed, so you need at least three frames. With **Type Area** or **Page**, two are enough. Facing pages are calculated separately.

![Several frames selected for alignment](Examples/Workspace.png)

## Page setup

Open **Page Setup** to change the finished page size, the area occupied by type, and the paper you print on.

1. **Trim Size** sets the size of one finished page. Choose A4, A5, JIS B5 or B6, Shingukpan, Gukpan, Saryukpan, or a custom size. With **Facing Pages**, each page has its own origin at the top left. Frame coordinates and dimensions are in millimeters.
2. **Type Area** offers two methods. **Margins** uses top, bottom, inside, and outside margins. The inside edge faces the spine. **Character Grid** centers the type area using full-width characters per line, lines per column, point size, leading, and tracking. Horizontal columns sit side by side. Vertical columns stack from top to bottom.
3. **Keep Existing Frames** preserves the layout. On a smaller page, free frames shrink along the affected dimensions while type size stays fixed. Switching to a single page can cause overlaps. **Start with Empty Frames** replaces the current layout with one empty frame per column on each page.
4. Select a frame and choose **Position and Size → Fit to Type Area** to fit it to a page and column. In grid mode this also applies size, leading, and tracking. The frame follows later changes to the type area until you move or resize it manually. Text does not flow between frames.

![Page setup for a Shingukpan page on A4 paper](Examples/판형과%20판면.png)

### Size a page by character count

For a 32 × 24 grid, choose **Character Grid**, set **Chars per line** to 32 and **Lines** to 24, then use 10 pt type, 16 pt leading, and zero tracking. These examples use facing Shingukpan pages on A4 sheets.

| Direction | Type area per page | Preset | PDF with crop marks |
| --- | --- | --- | --- |
| Horizontal | 112.89 × 133.35 mm | [Horizontal JSON](Examples/신국판%20가로%2032자%2024행.json) | [Horizontal PDF](Examples/신국판%20가로%2032자%2024행.pdf) |
| Vertical | 133.35 × 112.89 mm | [Vertical JSON](Examples/신국판%20세로%2032자%2024행.json) | [Vertical PDF](Examples/신국판%20세로%2032자%2024행.pdf) |

Line length in points is `size × (characters + (characters − 1) × tracking / 1000)`. The perpendicular dimension is `size + (lines − 1) × leading`. The dimensions swap for vertical text. Actual line counts can vary with glyph widths, vertical metrics, punctuation, and mixed scripts.

### Print at actual size

Set **Paper Size** to **Same as Trim** or choose a larger sheet. MW Proof centers each page at 100% and prints facing pages on separate sheets, left page first. **Crop Marks** start 2 mm outside the trim and extend 5 mm, so leave at least 7 mm on each side. Match the paper size and set scaling to 100% in the print dialog. Guides, selection handles, and warnings stay off the printed page.

## Language and word spacing

Under **Character and Paragraph**, set **Language** for each frame. Choose Korean, English (US or UK), Dutch, German, French, Romanian, Turkish, Japanese, or Chinese (Simplified or Traditional). New frames and older presets without a language use Korean. HarfBuzz uses this setting for language-specific substitutions such as `locl`. MW Proof does not provide automatic hyphenation or spell checking.

Turn on **Word Spacing · %** to adjust ordinary spaces relative to the font’s space width. The initial values are **Minimum** 80%, **Desired** 100%, and **Maximum** 133%. Enter values from 0% to 1000% in ascending order, allowing equal values.

**Start**, **Center**, and **End** use the desired width. **Justify** can vary spaces within the range and leaves the last line unstretched. If spaces reach the maximum and there are no other places to add space, a line may end short.

## Korean composition

Use **Korean Composition** to control line breaks and spacing in the selected frame. The [comparison preset](Examples/한글%20조판%20비교.json) sets the same text horizontally above and vertically below. Compare **Legacy presets** on the left with **Least Adjustment** and **Words First** on the right.

![Korean composition settings beside a comparison proof](Examples/한글%20조판.png)

[View the comparison PDF in Malgun Gothic](Examples/한글%20조판%20비교.pdf)

### Line breaks and kinsoku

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

### Punctuation and justification

- **Punctuation** offers **Font Width**, **Trim Edges and Pairs** (default), and **Half Width**. Trimming removes available sidebearing space without distorting the glyph. Half Width also tightens punctuation within a line.
- **CJK–Latin** adds 0, ⅛ em (default), or ¼ em between Hangul, Han characters, or kana and Latin letters or digits. It skips existing spaces and line boundaries.
- **Justification** appears when you choose **Justify**. **Even** is the default. **Words First** and **Letters First** give the preferred gaps four times the weight. MW Proof compares possible breaks across the paragraph and leaves the final line and lines ending in a typed break unstretched.

The design draws on Adobe’s documentation for [kinsoku](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/use-kinsoku-settings.html), [mojikumi](https://helpx.adobe.com/kr/indesign/desktop/language-and-proofing/chinese-japanese-and-korean/customize-mojikumi-spacing-sets.html), and [paragraph composition](https://helpx.adobe.com/kr/indesign/desktop/format-and-style-text/composition-and-text-wrapping/set-text-composition.html). MW Proof uses its own character lists and spacing calculations. It does not import InDesign spacing tables or support hanging punctuation.

## Vertical text and tate-chu-yoko

Vertical lines run from top to bottom and progress from right to left. **Tate-chu-yoko** sets a short horizontal run within a vertical line.

- Choose **Off**, **1–2 digits** (default), **1–3 digits**, or **1–4 digits**. In `2026년 12월`, the default combines only `12`. Longer numbers stay intact instead of splitting into smaller groups.
- To combine letters or digits manually, select one to four characters without spaces on the canvas or in the sidebar and click **Combine**. Select the same range and click **Uncombine** to restore the automatic rule. Editing text inside a manual group removes that grouping.
- A number such as `1,234.56%` stays on one line when it fits, even if it contains several combined groups.

![Selecting a passage in a vertical frame](Examples/Selection.png)

## OpenType features

The **OpenType** panel lists features from the font’s GSUB and GPOS tables, plus a kerning control. Choose **Default**, **On**, or **Off** for the entire frame. Results depend on the script, language, and glyphs. You cannot select alternates by index.

| What to check | Features and behavior |
| --- | --- |
| Kerning and ligatures | Compare `kern` and `liga` in horizontal text and sideways Latin. Carets inside ligatures use GDEF positions when available and fall back to equal divisions. |
| Vertical alternates | MW Proof uses `vert` by default, or `vrt2` if that is the only one available. Enabling `vrt2` disables `vert`. Turn both off to inspect the original glyphs. Some punctuation rotates when no alternate is available. |
| Vertical spacing and positioning | Compare `vkrn`, `vpal`, `vhal`, `vchw`, and `valt` in separate frames. MW Proof reshapes runs at line breaks so kerning does not carry across lines. |

[Compare seven vertical features in a PDF](Examples/세로%20피처%20검증.pdf). The sample uses rectangular glyphs to make position and spacing changes easy to see.

## Variable fonts

Choose a **VF ·** instance to generate a temporary variable TTF. If your masters have different axis coordinates and no variable export setting, MW Proof offers **VF · Variable**. The masters still need to be compatible for export in Glyphs.

Use **Variation Axes** to set values for each frame. Moving a slider updates the proof without another export. Refresh after editing outlines or features. When you reuse a preset with a different font, only matching axis tags apply and values stay within the new font’s range.

For fonts with an `opsz` axis, enable **Match point size** to follow the frame’s point size. With an axis range of 8–144, sizes of 6, 24, and 160 pt give values of 8, 24, and 144. Zoom has no effect. Turning the option off restores the manual value.

[Vertical variable font preset](Examples/가변%20세로쓰기.json) · [PDF comparing Pretendard Variable at weights 340 and 650](Examples/가변%20세로쓰기.pdf)

## Troubleshooting

| What you see | What to check |
| --- | --- |
| Blank frame or missing characters | MW Proof skips unsupported characters without leaving gaps. The sidebar and preset retain the original text. Add the glyphs to the font and refresh, or enter characters already in the font. Color glyphs without monochrome outlines may be invisible. |
| **Overset frames** | Enlarge the listed frames or reduce the text size. Output clips anything outside the frame. Text does not continue onto another page. |
| **No vertical metrics** | HarfBuzz estimates vertical positions and spacing. Check the font’s vertical metrics before judging the spacing. |
| Changes in Glyphs do not appear | Press **⌃⇧⌘R**. Generating a large font can take a moment. |
| A PDF looks right but you cannot copy its text | MW Proof saves glyphs as vector outlines in both directions. Use the JSON preset to recover editable text. |

## Source and tests

The plug-in runs locally. [Browse the source files](MW%20Proof.glyphsPlugin/Contents/Resources/) or [open the test suite](tests/).

| File | Responsibility |
| --- | --- |
| `plugin.py` | Glyphs menus and window, temporary font generation, feature discovery, presets, PDF output, and printing |
| `proof.html` | WebKit interface, text input, SVG display, and page capture |
| `editor.js` | Frame tools, selection, cursor positions, zoom, panning, and undo |
| `pages.js` | Trim size, facing pages, columns, type area, and paper size |
| `korean.js` | Line breaking, kinsoku, tracking, and word spacing in both directions |
| `shaping.js` | HarfBuzz shaping, [Unicode vertical orientation](https://www.unicode.org/Public/17.0.0/ucd/VerticalOrientation.txt), outline caching, and SVG placement |

The bundled [harfbuzzjs 1.6.4](https://github.com/harfbuzz/harfbuzzjs) uses a custom build of [HarfBuzz 15.0.0](https://github.com/harfbuzz/harfbuzz/tree/15.0.0). To reproduce the vertical shaping changes, apply [proof.patch](MW%20Proof.glyphsPlugin/Contents/Resources/vendor/proof.patch) at the HarfBuzz source root with `patch -p1`, append `#undef HB_NO_VERTICAL` to the harfbuzzjs `config-override.h`, and run `make harfbuzz` with Emscripten 4.0.21. The JavaScript wrapper loads the bundled WebAssembly bytes locally. For fonts without GPOS kerning, MW Proof handles legacy Windows format 0 horizontal kerning pairs separately.

Run `python3 -B tests/test_vertical.py` from the `MW Proof` directory on macOS with PyObjC, WebKit, and fontTools available. The tests cover shaping, text selection, frame editing, Korean composition, language settings, variable axes, page geometry, and PDF output. See the [verification history in Korean](README.md#검증-기록) for measurements and test fonts.

## Credits and license

MW Proof uses the [GlyphsSDK general plug-in loader](https://github.com/schriftgestalt/GlyphsSDK/tree/Glyphs3/Python%20Templates/General%20Plugin). The templates and output workflow in [Morisawa Proofing Tool](https://github.com/morisawausa/ProofingTool) informed its design.

Minwoo Park’s code is available under the [MIT License](../LICENSE). Third-party components retain their [respective licenses](../THIRD_PARTY_NOTICES.md). The plug-in includes the license texts in `Contents/Resources`.
