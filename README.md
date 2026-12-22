# Glyphs Python Scripts

한국어 · [English](README.en.md)

Glyphs에서 글꼴을 만들고 교정할 때 사용하는 macOS 도구 모음입니다.

| 프로그램 | 도구 | 다운로드 | 문서 |
| --- | --- | --- | --- |
| Glyphs 3 | [MW Proof](MW%20Proof/) | [0.9.0 설치용 ZIP](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.9.0-Glyphs3.zip) | [설치와 사용법](MW%20Proof/README.md) · [예제](MW%20Proof/Examples/) |

## MW Proof

작업 중인 글꼴로 한글과 라틴을 가로·세로로 조판하고 실제 크기로 인쇄하거나 PDF로 저장할 수 있습니다. 자주 쓰는 판형과 판면, 텍스트 프레임을 프리셋으로 저장해 다른 글꼴에도 적용할 수 있습니다.

1. Glyphs 3 플러그인 관리자에서 Python과 fontTools 모듈을 확인합니다.
2. 설치용 ZIP을 풀고 `MW Proof.glyphsPlugin`을 더블클릭해 설치한 다음 Glyphs 3를 다시 엽니다.
3. 폰트를 열고 **창 → MW Proof**를 선택합니다. 글리프나 커닝을 수정한 뒤 **⌃⇧⌘R**로 갱신합니다.

교정지에는 작업 중인 폰트가 지원하는 문자만 표시됩니다. 화면이 비어 있으면 문자 도구(T)로 프레임을 클릭하고 폰트에 있는 글자를 입력하세요.

![MW Proof에서 가로쓰기와 세로쓰기를 함께 확인하는 화면](MW%20Proof/Examples/HarfBuzz.png)

[플러그인 소스](MW%20Proof/MW%20Proof.glyphsPlugin/Contents/Resources/) · [테스트](MW%20Proof/tests/)

## 라이선스와 출처

Minwoo Park가 이 저장소에 작성한 코드에는 [MIT 라이선스](LICENSE)를 적용합니다. 외부 코드와 데이터에는 각각의 이용 조건이 적용됩니다.

[외부 구성 요소와 라이선스](THIRD_PARTY_NOTICES.md)
