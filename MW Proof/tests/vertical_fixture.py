"""Small TTF with visibly different vertical substitutions and advances (UPM 1000)."""
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import newTable
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString


def make_fixture(path, vrt2_only=False, variation=None):
    names = ['ga', 'na', 'da', 'ra', 'ma', 'ba', 'sa', 'a', 'ja', 'cha', 'open', 'close', 'space']
    order = ['.notdef', *names, 'wide', 'tall', 'A', 'V', 'f', 'i', 'fi']
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    cmap = dict(zip(map(ord, '가나다라마바사아자차「」 '), names))
    cmap[0xFE41] = 'wide'  # Unicode fallback must not mask the actual vrt2 lookup.
    cmap.update({ord(c): c for c in 'AVfi'})
    # Numeric wrapping and combined digits must use the test font itself.
    cmap.update({ord(c): 'A' for c in '123456,.%'})
    if vrt2_only:
        cmap[ord('한')] = 'ga'
    fb.setupCharacterMap(cmap)
    outlines = {}
    for name in order:
        pen = TTGlyphPen(None)
        if name != 'space':
            w, h = {'wide': (900, 180), 'tall': (180, 800)}.get(name, (440, 330))
            pen.moveTo((50, 0))
            for point in [(50, h), (w, h), (w, 0)]:
                pen.lineTo(point)
            pen.closePath()
        outlines[name] = pen.glyph()
    fb.setupGlyf(outlines)
    fb.setupHorizontalMetrics({g: (500 if g in ('A', 'V', 'f', 'i') else 1000, 50) for g in order})
    fb.setupHorizontalHeader(ascent=880, descent=-120)
    fb.setupVerticalMetrics({g: (1000, 100) for g in order})
    fb.setupVerticalHeader(ascent=500, descent=-500)
    fb.setupNameTable({'familyName': 'MW Vertical Test', 'styleName': 'Regular'})
    fb.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=880, usWinDescent=120)
    fb.setupPost()
    fb.setupMaxp()
    features = """
        languagesystem DFLT dflt;
        languagesystem hang dflt;
        languagesystem hang JAN;
        languagesystem latn dflt;
        languagesystem latn TRK;
        table GDEF {
            LigatureCaretByPos fi 350;
        } GDEF;
        feature kern {pos A V -100;} kern;
        feature liga {sub f i by fi;} liga;
        feature locl {
            script latn; language TRK; sub A by wide;
            script hang; language JAN; sub ja by tall;
        } locl;
        feature vert {sub ga by wide; sub open by wide;} vert;
        feature vrt2 {sub na by tall; sub open by tall;} vrt2;
        feature vkrn {pos da da <0 0 0 -350>;} vkrn;
        feature vpal {pos ra <0 0 0 -250>;} vpal;
        feature vhal {pos ma <0 0 0 -500>;} vhal;
        feature vchw {pos ba' <0 0 0 -500> ba;} vchw;
        feature valt {pos sa <120 80 0 0>;} valt;
    """
    if vrt2_only:
        features = '\n'.join(line for line in features.splitlines() if 'feature vert ' not in line and 'feature kern ' not in line)
    addOpenTypeFeaturesFromString(fb.font, features)
    # The GPOS pair takes priority when both tables are present.
    kern = newTable('kern')
    kern.version = 0
    sub = KernTable_format_0()
    sub.version, sub.coverage = 0, 1
    sub.kernTable = {('A', 'V'): -125}
    kern.kernTables = [sub]
    fb.font['kern'] = kern
    if variation is not None:
        from fontTools.ttLib.tables.TupleVariation import TupleVariation
        fb.setupFvar([('wght', 400, 400, 800, 'Weight')], [])
        dx, advance = variation
        points = [(0, 0), (0, 0), (dx, 0), (dx, 0)]
        metrics = [(0, 0), (advance, 0), (0, 0), (0, 0)]
        fb.setupGvar({'ga': [TupleVariation({'wght': (0, 1, 1)}, points + metrics)]})
    fb.save(path)
