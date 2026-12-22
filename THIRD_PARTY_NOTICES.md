# 외부 구성 요소

각 플러그인에 포함한 외부 코드와 데이터의 라이선스 전문은 해당 번들에 함께 배포합니다.

| 구성 요소 | 용도 | 라이선스 및 고지 |
| --- | --- | --- |
| GlyphsSDK | Glyphs 3 플러그인 로더 | [Apache 2.0](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/GlyphsSDK-LICENSE.txt) |
| [Sync Metrics Keys](MW%20Sync%20Metrics/UPSTREAM.md) | MW Sync Metrics 원본 | [LGPL v3](MW%20Sync%20Metrics/LICENSE) · [변경 사항과 출처](MW%20Sync%20Metrics/README.md#origin-and-license) |
| HarfBuzz 15.0.0 | OpenType 조판과 글리프 윤곽 | [HarfBuzz](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/HarfBuzz-LICENSE.txt) |
| harfbuzzjs 1.6.4 | JavaScript 바인딩 | [harfbuzzjs](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/harfbuzzjs-LICENSE.txt) |
| Emscripten | WebAssembly 빌드와 런타임 | [Emscripten](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/Emscripten-LICENSE.txt) |
| Unicode 17.0.0 | 세로쓰기 문자 방향 데이터 | [Unicode](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/Unicode-LICENSE.txt) |

The bundled [harfbuzzjs 1.6.4](https://github.com/harfbuzz/harfbuzzjs) uses a custom build of [HarfBuzz 15.0.0](https://github.com/harfbuzz/harfbuzz/tree/15.0.0). To reproduce the vertical shaping changes, apply [proof.patch](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/proof.patch) at the HarfBuzz source root with `patch -p1`, append `#undef HB_NO_VERTICAL` to the harfbuzzjs `config-override.h`, and run `make harfbuzz` with Emscripten 4.0.21.

MW Proof uses the [GlyphsSDK general plug-in loader](https://github.com/schriftgestalt/GlyphsSDK/tree/Glyphs3/Python%20Templates/General%20Plugin). The templates and output workflow in [Morisawa Proofing Tool](https://github.com/morisawausa/ProofingTool) informed its design.
