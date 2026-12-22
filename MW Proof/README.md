# MW Proof

**English** · [한국어](#한국어) · [Download 0.10.0 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.10.0-Glyphs3.zip) · [Examples](Examples/)

Proof horizontal and vertical text side by side in Glyphs 3. Compare kerning, OpenType features, and variable font settings across frames, then print at actual size or save a PDF.

![MW Proof with horizontal and vertical text frames](Examples/English.png)

## Install

1. In Glyphs 3 on macOS, check that Python and fontTools are installed under **Window → Plugin Manager → Modules**.
2. Unzip the download, double-click `MW Proof.glyphsPlugin`, and restart Glyphs.
3. Open a font and choose **Window → MW Proof**. Choose a master, instance, or variable font from the dropdown.

## Make a proof

- Press **⌃⇧⌘R** after editing. MW Proof refreshes changed glyphs and their composites when possible. **⌥-click Refresh** to rebuild the entire font.
- **V** selects, moves, and resizes frames. Press **⌘D** to duplicate a frame for comparison.
- **T** lets you type in a frame or drag to create one. Select a passage and click **Open in New Edit Tab** to edit the glyphs in Glyphs.
- Set **Writing direction** per frame. In vertical text, use **Tate-chu-yoko** for digits or **Combine** for a short selection.
- In **Page Setup**, choose a trim size, set the type area by margins or character count, and select the paper size.
- Use **Save Preset** to keep an editable layout. **Save PDF** converts text to outlines.

**Blank proof?** MW Proof skips missing characters. Press **T** and type characters your font contains.

---

## 한국어

[English](#mw-proof) · **한국어** · [0.10.0 다운로드 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Proof/Releases/MW-Proof-0.10.0-Glyphs3.zip) · [예제](Examples/)

Glyphs 3에서 가로쓰기와 세로쓰기를 나란히 놓고 교정합니다. 프레임별로 커닝, OpenType 피처, 가변 축을 비교하고 실제 크기로 인쇄하거나 PDF로 저장할 수 있습니다.

![가로쓰기와 세로쓰기를 함께 배치한 교정지](Examples/HarfBuzz.png)

### 설치

1. macOS용 Glyphs 3의 **창 → 플러그인 관리자 → 모듈**에서 Python과 fontTools 설치 여부를 확인합니다.
2. ZIP을 풀고 `MW Proof.glyphsPlugin`을 더블클릭해 설치한 뒤 Glyphs를 다시 엽니다.
3. 폰트를 열고 **창 → MW Proof**를 선택합니다. 드롭다운에서 마스터, 인스턴스 또는 가변 폰트를 고릅니다.

### 사용법

- 폰트를 수정한 뒤 **⌃⇧⌘R**을 누르면 가능한 경우 수정한 글리프와 해당 부품을 쓰는 글리프만 갱신합니다. 전체 갱신은 **⌥**를 누른 채 **갱신**을 클릭하세요.
- **V**로 프레임을 선택해 옮기거나 크기를 바꿉니다. **⌘D**로 복제하면 같은 본문에 다른 설정을 적용해 비교할 수 있습니다.
- **T**로 프레임을 클릭해 입력하거나 빈 곳을 드래그해 새 프레임을 만듭니다. 본문을 드래그한 뒤 **새 편집 탭 열기**를 누르면 Glyphs에서 해당 글리프를 편집할 수 있습니다.
- 프레임마다 가로쓰기와 세로쓰기를 선택합니다. 세로쓰기에서는 **숫자 가로묶기**를 설정하거나 짧은 구간을 선택해 **가로묶기**를 적용합니다.
- **판형·판면**에서 판형과 출력 용지를 고르고, 여백이나 글자 수·행 수로 판면을 정합니다.
- 편집할 원문과 조판 설정은 **프리셋 저장**으로 남겨 두세요. **PDF 저장**은 글자를 윤곽으로 변환합니다.

**교정지가 비어 있나요?** 폰트에 없는 문자는 표시하지 않습니다. **T**로 프레임을 클릭하고 폰트에 있는 글자를 입력하세요.
