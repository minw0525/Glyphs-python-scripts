"""Run in Glyphs with MW Sync Metrics loaded. Uses an in-memory test font."""
import objc
from Foundation import NSDate, NSRunLoop
from GlyphsApp import GSFont, GSGlyph, GSNode, GSPath, LINE
from time import perf_counter


def check(plugin, font):
    a, b, c, d, e, f = [font.glyphs[n].layers[0] for n in 'ABCDEF']
    b.parent.leftMetricsKey = '=A+10'
    c.leftMetricsKey = '==B'
    d.parent.rightMetricsKey = '=|A'
    e.parent.widthMetricsKey = '=A'
    f.parent.leftMetricsKey = '=G+5'
    for layer in (b, c, d, e):
        layer.syncMetrics()

    def flush():
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(0.06))

    def visit(layer):
        plugin.syncMetricsKeys(layer, None)

    start = perf_counter()
    for _ in range(10):
        visit(b)
        visit(a)
    elapsed = perf_counter() - start
    assert plugin.references is None
    assert f.LSB == 50
    plugin.mouseDown(None)
    a.LSB = 80
    visit(a)
    assert b.LSB == 60
    plugin.mouseUp(None)
    flush()
    assert b.LSB == c.LSB == 90
    assert d.RSB == 80 and e.width == a.width
    assert f.LSB == 50
    index = plugin.references
    a.LSB = 100
    visit(a)
    flush()
    assert b.LSB == c.LSB == 110 and d.RSB == 100
    assert plugin.references is index
    visit(c)
    c.leftMetricsKey = '==A+25'
    visit(c)
    flush()
    assert c.LSB == 125
    visit(a)
    a.LSB = 120
    visit(a)
    visit(f)
    flush()
    assert b.LSB == 130 and c.LSB == 145 and f.LSB == 50
    return elapsed


if __name__ == '__main__':
    sample = GSFont()
    for name in 'ABCDEFG':
        glyph = GSGlyph(name)
        sample.glyphs.append(glyph)
        outline = GSPath()
        for point in [(50, 0), (50, 500), (450, 500), (450, 0)]:
            outline.nodes.append(GSNode(point, type=LINE))
        outline.closed = True
        glyph.layers[0].shapes.append(outline)
        glyph.layers[0].width = 600
    probe = objc.lookUpClass('MWSyncMetrics').alloc().init()
    probe.resetState()
    try:
        print('20 switches, seconds', check(probe, sample))
    finally:
        probe.resetState()
