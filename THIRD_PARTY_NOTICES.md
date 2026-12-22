# 외부 구성 요소

MW Proof에 포함한 외부 코드와 데이터의 라이선스 전문은 플러그인 번들에 함께 배포합니다.

| 구성 요소 | 용도 | 라이선스 및 고지 |
| --- | --- | --- |
| GlyphsSDK | Glyphs 3 플러그인 로더 | [Apache 2.0](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/GlyphsSDK-LICENSE.txt) |
| HarfBuzz 15.0.0 | OpenType 조판과 글리프 윤곽 | [HarfBuzz](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/HarfBuzz-LICENSE.txt) |
| harfbuzzjs 1.6.4 | JavaScript 바인딩 | [harfbuzzjs](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/harfbuzzjs-LICENSE.txt) |
| Emscripten | WebAssembly 빌드와 런타임 | [Emscripten](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/Emscripten-LICENSE.txt) |
| Unicode 17.0.0 | 세로쓰기 문자 방향 데이터 | [Unicode](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/Unicode-LICENSE.txt) |

세로쓰기 지원을 위해 HarfBuzz를 수정해 빌드했습니다. [패치](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/vendor/proof.patch)와 [빌드 설명](MW%20Proof/README.md#설치-및-소스)을 참고하세요.
