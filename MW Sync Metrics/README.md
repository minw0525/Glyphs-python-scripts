# MW Sync Metrics

**English** · [한국어](#한국어) · [Download 0.1.0 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Sync%20Metrics/Releases/MW-Sync-Metrics-0.1.0-Glyphs3.zip)

Keep sidebearings and widths linked by metrics keys in sync as you edit. This fork of [Sync Metrics Keys](UPSTREAM.md) avoids scanning the whole font every time you double-click another glyph.

## Install

1. In Glyphs 3.3 or later on macOS, check that Python is installed under **Window → Plugin Manager → Modules**.
2. Turn off the original **Sync Metrics Keys** to avoid duplicate updates.
3. Unzip the download, double-click `MW Sync Metrics.glyphsPlugin`, and restart Glyphs.
4. Open a font and enable **Glyph → MW Sync Metrics**.

## Sync metrics

Set the left metrics key of B to `=A+10`. Change A’s left sidebearing to 80 units. After you release the mouse, B’s left sidebearing becomes 90 units in the same master.

### Changes from Sync Metrics Keys 0.3

- Switching glyphs only records the active layer’s metrics. The first edit builds a list of references. Later edits follow linked layers, including simple chains, and skip empty or automatically aligned layers.
- Updates run after drawing or dragging. Even if you immediately switch glyphs, the pending update follows the layer you edited.
- The fork has its own menu, preferences, bundle identifier and class. It does not use the original update feed.

**After bulk edits** to keys outside the active layer, toggle the plug-in off and on to rebuild the list on the next edit. Use **Glyph → Update Metrics** for existing inconsistencies. Complex formulas and cycles may need manual checks.

---

## 한국어

[English](#mw-sync-metrics) · **한국어** · [0.1.0 다운로드 (ZIP)](https://raw.githubusercontent.com/minw0525/Glyphs-python-scripts/main/MW%20Sync%20Metrics/Releases/MW-Sync-Metrics-0.1.0-Glyphs3.zip)

메트릭 키로 연결된 글리프의 좌우 여백과 폭을 편집에 맞춰 갱신합니다. [Sync Metrics Keys](UPSTREAM.md)를 바탕으로, 다른 글리프를 더블클릭할 때마다 폰트 전체를 검사하던 동작을 고쳤습니다.

### 설치

1. macOS용 Glyphs 3.3 이상의 **창 → 플러그인 관리자 → 모듈**에서 Python 설치 여부를 확인합니다.
2. 중복 실행을 피하려면 기존 **Sync Metrics Keys**를 꺼 둡니다.
3. ZIP을 풀고 `MW Sync Metrics.glyphsPlugin`을 더블클릭해 설치한 뒤 Glyphs를 다시 엽니다.
4. 폰트를 열고 **글리프 → MW Sync Metrics**를 켭니다.

### 사용법

B의 왼쪽 메트릭 키에 `=A+10`을 입력하고 A의 왼쪽 여백을 80으로 바꿔 보세요. 마우스를 놓으면 같은 마스터에서 B의 왼쪽 여백이 90으로 바뀝니다.

### 원본 0.3에서 바뀐 점

- 글리프를 전환할 때는 활성 레이어의 메트릭만 기록합니다. 처음 수정할 때 참조 목록을 만들고 이후에는 연결된 레이어를 따라갑니다. 단순한 연쇄 참조를 지원하며 빈 레이어와 자동 정렬된 레이어는 건너뜁니다.
- 화면 그리기나 드래그가 끝난 뒤 갱신합니다. 수정 직후 다른 글리프로 넘어가도 처음 편집한 레이어를 기준으로 처리합니다.
- 메뉴와 설정, 번들 식별자, 클래스 이름을 분리했습니다. 원본의 자동 업데이트를 받지 않습니다.

**활성 레이어 밖에서 키를 일괄 수정했다면** 메뉴를 껐다 켜세요. 다음 편집 때 참조 목록을 다시 만듭니다. 이미 어긋난 값은 Glyphs의 메트릭 업데이트 명령으로 맞추고, 복잡한 수식과 순환 참조는 직접 확인하세요.

---

## Origin and license

Derived from [Sync Metrics Keys](https://github.com/underscoretype/glyphs-plugin-sync-metrics-keys/tree/46b7a8cd66fa9a6e715d827834e33ff6e6f78844) by Johannes “kontur” Neumeier, Underscore Type, © 2017–2021. The upstream Git history is included as a subtree. [Original documentation and credits](UPSTREAM.md).

Modified by Minwoo Park on 2026-12-22. This folder retains the upstream [GNU LGPL v3](LICENSE) and accompanying [GNU GPL v3](COPYING). The repository's MIT license does not cover this fork.
