# MW Sync Metrics 0.1.0

[한국어](#한국어) · Glyphs 3.3+ · Tested in Glyphs 3.5.1 on macOS

Keep linked sidebearings and widths in sync without checking every glyph when you double-click a different glyph. Install [MW Sync Metrics.glyphsPlugin](MW%20Sync%20Metrics.glyphsPlugin/) in the Glyphs 3 Plugins folder, restart Glyphs, then enable **Glyph → MW Sync Metrics**. Keep the original Sync Metrics Keys disabled to avoid duplicate updates.

## Changes from Sync Metrics Keys 0.3

- Switching glyphs records the active layer's metrics without changing the font.
- Metric edits queue a sync after drawing or dragging. The queued edit stays attached to its source layer even if you immediately select another glyph.
- The first edit builds a reverse index of effective metrics keys. Later edits follow references within the same master, including simple chains, and skip empty or automatically aligned layers. Glyphs evaluates the keys.
- The menu name, preferences, bundle identifier and class are independent of the original. This fork does not use the original update feed.

The index is rebuilt after an observed key change, a glyph count change at the next sync, or a document switch at the next sync. Toggle the plug-in off and on after bulk key changes made outside the active layer. Use **Glyph → Update Metrics** for existing inconsistencies. Complex formulas and cyclic references are not guaranteed to resolve.

## 한국어

Glyphs 3의 Plugins 폴더에 [MW Sync Metrics.glyphsPlugin](MW%20Sync%20Metrics.glyphsPlugin/)을 설치하고 재시작한 뒤 **글리프 → MW Sync Metrics**를 켭니다. 중복 실행을 피하려면 원본 Sync Metrics Keys는 꺼 두세요.

글립을 전환할 때는 기준값만 기록합니다. 처음 메트릭을 수정할 때 참조 목록을 만들고 이후에는 같은 마스터에서 연결된 레이어를 따라갑니다. 드래그가 끝나고 화면 그리기가 끝난 뒤 변경을 적용합니다. 바로 다른 글립으로 넘어가도 처음 편집한 레이어를 기준으로 처리합니다.

활성 레이어 밖에서 스크립트 등으로 키를 일괄 수정했다면 메뉴를 껐다 켜서 참조 목록을 초기화하세요. 이미 어긋난 값은 Glyphs의 메트릭 업데이트 명령으로 맞춰 주세요. 복잡한 수식과 순환 참조의 결과는 보장하지 않습니다.

## Origin and license

Derived from [Sync Metrics Keys](https://github.com/underscoretype/glyphs-plugin-sync-metrics-keys/tree/46b7a8cd66fa9a6e715d827834e33ff6e6f78844) by Johannes “kontur” Neumeier, Underscore Type, © 2017–2021. The upstream Git history is included as a subtree. [Original documentation and credits](UPSTREAM.md).

Modified by Minwoo Park on 2026-12-22. This folder retains the upstream [GNU LGPL v3](LICENSE) and accompanying [GNU GPL v3](COPYING). The repository's MIT license does not cover this fork.
