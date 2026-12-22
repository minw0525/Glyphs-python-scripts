# Glyphs Python Scripts

[한국어](README.md) · English

Tools for designing and proofing typefaces in Glyphs 3 on macOS.

| Plug-in | Download | Documentation |
| --- | --- | --- |
| MW Proof | [MW Proof 0.9.0 for Glyphs 3 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.9.0-Glyphs3.zip) | [English guide](MW%20Proof/README.en.md) · [Sample presets and PDFs](MW%20Proof/Examples/) |

## MW Proof

Proof a typeface as you draw it. Set horizontal and vertical text side by side, compare kerning and variable font settings across frames, then print at actual size or save a PDF. Save the layout as a preset to try the same text in another font.

1. In Glyphs 3, open **Window → Plugin Manager → Modules** and check that Python and fontTools are installed.
2. Download and unzip MW Proof. Double-click `MW Proof.glyphsPlugin`, confirm the installation, then restart Glyphs 3.
3. Open a font and choose **Window → MW Proof**. After editing glyphs or kerning, press **⌃⇧⌘R** to refresh the proof.

**Blank proof?** MW Proof skips characters missing from your font. Press **T**, click a frame, and type characters you have already drawn.

![MW Proof showing horizontal and vertical text with a passage selected in the rightmost column](MW%20Proof/Examples/HarfBuzz.png)

[Canvas shortcuts](MW%20Proof/README.en.md#canvas-shortcuts) · [Page setup](MW%20Proof/README.en.md#page-setup) · [Plug-in source](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/) · [Tests](MW%20Proof/tests/)

## License

Minwoo Park’s code in this repository is available under the [MIT License](LICENSE). Third-party code and data retain their [respective licenses](THIRD_PARTY_NOTICES.md).
