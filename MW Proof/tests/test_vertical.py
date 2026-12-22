"""Run with macOS Python, PyObjC (WebKit) and fontTools. No open Glyphs document needed."""
import base64
import runpy
import sys
import time
from tempfile import TemporaryDirectory
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

import AppKit
import Quartz as Q
from Foundation import NSDate, NSRunLoop
from vertical_fixture import make_fixture


def wait_for(check):
    start = time.monotonic()
    while not check():
        if time.monotonic() - start > 10:
            raise TimeoutError('WebKit did not finish')
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(.02))


def check_changes(outline_changes):
    def glyph(name, shapes, width=1000):
        return (f'"{name}";\nlayers = (\n{{\nlayerId = m01;\nshapes = (\n{shapes}\n);\n'
                f'width = {width};\n}}\n);').encode()

    def ref(name):
        return '{\nref = ' + name + ';\n}'

    def path(x):
        return '{\nnodes = (\n(%d,0,l)\n);\n}' % x

    def source(x):
        return [glyph('part', path(x)), glyph('mid', ref('part')), glyph('vowel', path(10)),
                glyph('ga-ko', ref('mid') + ',\n' + ref('vowel')), glyph('na-ko', ref('part')),
                glyph('da-ko', ref('vowel'))]

    old = b'header', source(50)
    current = source(75)
    changed, refs = outline_changes(old, (old[0], current))
    assert changed == {'part', 'mid', 'ga-ko', 'na-ko'}
    assert set(refs) == changed | {'vowel'}
    assert outline_changes(old, (b'feature edit', current)) is None
    assert outline_changes(old, (old[0], current[:-1])) is None
    for invalid in [glyph('part', path(75), 990), glyph('part', ref('mid')),
                    glyph('part', ref('unknown')), current[0]+b'\nanchors = ();']:
        assert outline_changes(old, (old[0], [invalid, *current[1:]])) is None
    assert outline_changes(old, (old[0], [*current[:-1], current[-1]+b'\nkerningLTR = {};'])) is None
    def two_masters(x):
        result = []
        for first, second in zip(source(50), source(x)):
            layer = second.split(b'layers = (\n')[1].split(b'\n}\n);')[0]
            result.append(first[:-3]+b',\n'+layer.replace(b'm01', b'm02')+b'\n}\n);')
        return old[0], result

    a, b = two_masters(50), two_masters(75)
    assert outline_changes(a, b, 2, 'm01')[0] == set()
    assert outline_changes(a, b, 2, 'm02')[0] == changed
    assert outline_changes(a, b, 2)[0] == changed
    b[1][-1] = b[1][-1].replace(b'width = 1000;', b'width = 900;', 1)
    assert outline_changes(a, b, 2, 'm02') is None
    print('PASS nested and shared components, sibling dependencies and unsafe changes')


def check_vertical():
    AppKit.NSApplication.sharedApplication()
    api = ModuleType('GlyphsApp')
    api.INSTANCETYPESINGLE, api.INSTANCETYPEVARIABLE = 0, 1
    api.OTF, api.VARIABLE = 'otf', 'variable'
    api.WINDOW_MENU = None
    api.GeneralPlugin = AppKit.NSObject
    api.Glyphs = api

    api.menu = {api.WINDOW_MENU: []}
    exports = 0

    def generate(fontPath, **kwargs):
        nonlocal exports
        exports += 1
        make_fixture(Path(fontPath) / 'fixture.otf', vrt2_only)
        return True

    def variable_export(fontPath, **kwargs):
        nonlocal exports
        exports += 1
        make_fixture(Path(fontPath) / 'fixture.ttf', variation=(60, 0))
        return True

    api.GSInstance = lambda: SimpleNamespace(type=0, generate=generate, lastExportedFilePath=None)

    class MWVerticalFixture(AppKit.NSObject):
        familyName = 'MW Vertical Test'
        masters = [SimpleNamespace(name='Regular', id='m01', axes=[400]),
                   SimpleNamespace(name='Bold', id='m02', axes=[800])]
        instances = [SimpleNamespace(name='Test', type=0, generate=generate, lastExportedFilePath=None),
                     SimpleNamespace(name='Test VF', type=1, generate=variable_export, lastExportedFilePath=None)]

    vrt2_only = False
    api.font = MWVerticalFixture.new()
    api.fonts = [api.font]
    path = Path(__file__).resolve().parents[1] / 'MW Proof.glyphsPlugin/Contents/Resources/plugin.py'
    with patch.dict(sys.modules, {'GlyphsApp': api, 'GlyphsApp.plugins': api}):
        module = runpy.run_path(str(path))
        check_changes(module['outline_changes'])
        key, target, options = module['proof_target'](api.font, 'm:m02')
        assert target.manualInterpolation and target.instanceInterpolations == {'m02': 1.0}
        assert key == 'm:m02' and target.axes == [800] and len(options) == 4
        plugin = module['MWGlyphsProof'].new()
    plugin.settings()
    plugin.start()
    menu = AppKit.NSMenu.new()
    for item in api.menu[api.WINDOW_MENU]:
        menu.addItem_(item)
    visible = [item.title() for item in menu.itemArray() if not item.isHidden()]
    assert visible == ['MW Proof'], visible
    menu.performActionForItemAtIndex_(menu.indexOfItemWithTitle_('MW Proof'))

    def js(source):
        result = []
        plugin.web.evaluateJavaScript_completionHandler_(source, lambda v, e: result.append((v, e)))
        wait_for(lambda: result)
        value, error = result[0]
        assert not error, str(error)
        return value

    try:
        wait_for(lambda: not plugin.web.isLoading())
        wait_for(lambda: js("typeof busy !== 'undefined' && !busy"))
        assert js('valid && hasVertical'), js("$('notice').textContent")
        assert exports == 1
        plugin.proofWindow.orderOut_(None)
        menu.performActionForItemAtIndex_(menu.indexOfItemWithTitle_('MW Proof'))
        assert plugin.proofWindow.isVisible() and js("valid && !busy") and exports == 1
        flags = (AppKit.NSEventModifierFlagCommand | AppKit.NSEventModifierFlagControl |
                 AppKit.NSEventModifierFlagShift)
        event = AppKit.NSEvent.keyEventWithType_location_modifierFlags_timestamp_windowNumber_context_characters_charactersIgnoringModifiers_isARepeat_keyCode_(
            AppKit.NSEventTypeKeyDown, (0, 0), flags, 0, plugin.proofWindow.windowNumber(),
            None, 'R', 'R', False, 15)
        assert menu.performKeyEquivalent_(event)
        wait_for(lambda: exports == 2 and js('valid && !busy'))
        js("$('reload').click()")
        wait_for(lambda: exports == 3 and js('valid && !busy'))
        print('PASS one visible menu item, reopen without export, shortcut and button refresh')
        js("""
          function check(tag,on,c,height=240){
            frames=[{...base,text:c.repeat(4),h:height/mm,size:40,leading:54,
                     direction:'vertical-rl',ot:{vert:0,vrt2:0,[tag]:on}}];
            draw();
            const copy=paper.firstChild.firstChild;
            const units=[...copy.layout.rows.values()].flat();
            const [first,second]=units;
            const path=copy.querySelector('path');
            return [first.advance,Math.round(second.start-first.start),path.getAttribute('d'),
                    copy.querySelector('use').getAttribute('transform'),units.at(-1).advance];
          }
        """)
        for tag, char, delta in [('vkrn','다',26), ('vpal','라',30), ('vhal','마',20), ('vchw','바',20)]:
            off, on = [js(f"check('{tag}',{k},'{char}')") for k in (0, 1)]
            assert list(off[:2]) == [1, 40], (tag, off)
            assert list(on[:2]) == [delta/40, delta], (tag, on)
            if tag in ('vkrn', 'vchw'):
                assert on[4] == 1
        for tag, char in [('vert','가'), ('vrt2','나')]:
            assert js(f"check('{tag}',1,'{char}')[2] !== check('{tag}',0,'{char}')[2]")
        assert js("check('valt',1,'사')[3] !== check('valt',0,'사')[3]")
        assert js("check('vkrn',1,'다',72); paper.querySelector('.copy').layout.rows.get(0)[1].advance === 1")
        assert js("paper.querySelector('.copy').layout.text === '다다다다'")
        assert js((Path(__file__).parent / 'shaping.js').read_text())
        print('PASS horizontal, sideways, ligature carets, kern, TCY, SVG reuse and zoom')
        assert js((Path(__file__).parent / 'coverage.js').read_text())
        print('PASS missing glyphs, source offsets and font coverage changes')
        assert js((Path(__file__).parent / 'korean.js').read_text())
        print('PASS Korean composition, horizontal and vertical')
        assert js((Path(__file__).parent / 'pages.js').read_text())
        print('PASS trim, grid, spreads and stock')
        assert js((Path(__file__).parent / 'english.js').read_text())
        print('PASS language and spacing',js('document.documentElement.lang'))
        assert js((Path(__file__).parent / "editor.js").read_text())
        print("PASS text selection, bounding box, keyboard, undo and zoom")
        assert js((Path(__file__).parent / "canvas.js").read_text())
        print("PASS marquee, alignment, grouped transforms, facing pages and direct text editing")
        with TemporaryDirectory() as folder, patch.object(AppKit, 'NSSavePanel') as save:
            from fontTools.ttLib import TTFont
            subset = Path(folder) / 'subset.ttf'
            make_fixture(subset)
            with TTFont(subset) as font:
                font['glyf']['ga'].coordinates[2] = (650, 330)
                font['hmtx']['na'] = (880, 50)
                font.save(subset)
            data = base64.b64encode(subset.read_bytes()).decode()
            js(f"window.testPatch={{data:'{data}',codes:[44032]}};void 0")
            assert js("""(()=>{
              frames=['horizontal-tb','vertical-rl'].map(direction=>({...base,direction,
                text:'가가',ot:{vert:0,vrt2:0}}));
              choose([0]);draw();
              const paths=()=>[...paper.querySelectorAll('path')].map(p=>p.getAttribute('d'));
              const before=paths();
              patchFace(testPatch);
              shaper.paths.clear();draw();
              const after=paths();
              return after.length===2 && after.every((d,i)=>d!==before[i] && d.includes('650'));
            })()""")
            js("patchFace({...testPatch,codes:[45208]})")
            wait_for(lambda: exports == 4 and js("!busy && valid && !shaper.patches.size"))
            js("patchFace(testPatch);$('reload').dispatchEvent(new MouseEvent('click',{altKey:true}))")
            wait_for(lambda: exports == 5 and js("!busy && valid && !shaper.patches.size"))
            js("patchFace(testPatch)")
            assert js("shaper.patches.size===1")
            print('PASS partial horizontal/vertical redraw, metric fallback and forced refresh')
            for delta, advance in [(100, 0), (150, 0), (100, 80)]:
                make_fixture(subset, variation=(delta, advance))
                data = base64.b64encode(subset.read_bytes()).decode()
                js(f"window.vfPatch={{data:'{data}',codes:[44032],variable:true}};void 0")
                assert js(f"""(()=>{{
                  const font=new ProofFont(shaper.hb,decodeBytes(testPatch.data),[]);
                  if(!font.patch(vfPatch)) return false;
                  const id=font.font.nominalGlyph(44032);
                  function at(wght){{
                    font.configure({{axes:{{wght}},ot:{{}},language:'ko'}},[{{tag:'wght',min:400,max:800}}]);
                    return font.path(id);
                  }}
                  const initial=at(400);
                  try{{
                    if(!at(600).includes(String(440+{delta}/2))) return false;
                    return at(800).includes(String(440+{delta})) && at(400)===initial && !{advance};
                  }}catch(err){{return err instanceof PatchMismatch && !!{advance}}}
                }})()""")
            print('PASS axis-specific outlines and non-default metric drift')
            pdf = Path(folder) / 'proof.pdf'
            panel = save.savePanel.return_value
            panel.runModal.return_value = AppKit.NSModalResponseOK
            panel.URL.return_value = AppKit.NSURL.fileURLWithPath_(str(pdf))
            js("""
              applyPage({...defaultPage,format:'신국판',pw:152,ph:225,stock:'A4',
                         facing:true,marks:true,guidesOn:true},true);
              frames[0].text='가나다';frames[1].text='라마바';draw();
              $('pdf').click();
            """)
            wait_for(lambda: pdf.exists() and js('!busy'))
            assert exports == 6 and js("!shaper.patches.size")
            doc = Q.CGPDFDocumentCreateWithURL(panel.URL.return_value)
            assert Q.CGPDFDocumentGetNumberOfPages(doc) == 2
            for i in [1, 2]:
                page = Q.CGPDFDocumentGetPage(doc, i)
                for box, expected in [(Q.kCGPDFMediaBox, (0, 0, 210, 297)),
                                      (Q.kCGPDFTrimBox, (29, 36, 152, 225))]:
                    rect = Q.CGPDFPageGetBoxRect(page, box)
                    values = (*rect.origin, *rect.size)
                    assert all(abs(a*25.4/72-b) < .01 for a,b in zip(values,expected)), rect
            assert js('[...paper.children].every(el=>!el.hidden)')
            print('PASS two A4 sheets with centered 152 x 225 mm trim boxes')
        assert js("frames[0].text='가한나';draw();paper.firstChild.firstChild.layout.text==='가나'")
        vrt2_only = True
        js("refresh()")
        wait_for(lambda: js("!busy"))
        assert js("valid && tags.includes('vrt2') && !tags.includes('vert')")
        assert js("paper.firstChild.firstChild.layout.text==='가한나'")
        assert js("""(()=>{
          for(const direction of ['horizontal-tb','vertical-rl']){
            const f=frames[0];
            Object.assign(f,{text:'AV',size:20,direction,align:'start',tracking:0});
            for(const [ot,width] of [[{},17.5],[{kern:0},20],[{kern:1},17.5]]){
              f.ot=ot;paint(0);
              const row=paper.firstChild.firstChild.layout.rows.get(0);
              if(row[1].end!==width || (width===17.5 && row[1].parts[0].x!==-62)) return false;
            }
          }
          return true;
        })()""")
        print('PASS legacy kern pairs and feature toggles')
        assert js("check('vrt2',0,'「')[2] === check('vrt2',0,'나')[2]")
        assert js("check('vrt2',1,'「')[2] === check('vrt2',1,'나')[2]")
        print('PASS', js('shaper.hb.versionString()'), 'vert vrt2 vkrn vpal vhal vchw valt')
        count = exports
        assert js("""$('instance').value==='i:0' && $('instance').children.length===3""")
        js("""frames=[{...base,text:'가',axes:{wght:400},direction:'horizontal-tb'}];choose([0]);
              $('instance').value='v:0';$('instance').dispatchEvent(new Event('change'))""")
        wait_for(lambda: exports == count+1 and js("valid && !busy && axes[0].tag==='wght'"))
        # This subset changes advance only away from the default. Moving the slider
        # must trigger a new full export even after the patch was accepted.
        assert js("patchFace(vfPatch);valid && !busy && shaper.patches.size===1")
        js("""const slider=$('axes').querySelector('input[type=range]');
              slider.value=800;slider.dispatchEvent(new Event('input'))""")
        wait_for(lambda: exports == count+2 and js("valid && !busy && !shaper.patches.size"))
        assert js("$('instance').value==='v:0' && frames[0].axes.wght===800")
        print('PASS master pinning, target groups and automatic refresh on axis change')
    finally:
        plugin.proofWindow.close()
        plugin.web.configuration().userContentController().removeScriptMessageHandlerForName_('proof')


if __name__ == '__main__':
    check_vertical()
