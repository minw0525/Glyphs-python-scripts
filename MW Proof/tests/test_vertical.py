"""Run with macOS Python, PyObjC (WebKit) and fontTools. No open Glyphs document needed."""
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


def check_vertical():
    AppKit.NSApplication.sharedApplication()
    api = ModuleType('GlyphsApp')
    api.INSTANCETYPESINGLE, api.INSTANCETYPEVARIABLE = 0, 1
    api.OTF, api.VARIABLE = 'otf', 'variable'
    api.GSInstance = api.WINDOW_MENU = None
    api.GeneralPlugin = AppKit.NSObject
    api.Glyphs = api

    def generate(fontPath, **kwargs):
        make_fixture(Path(fontPath) / 'fixture.otf', vrt2_only)
        return True

    class MWVerticalFixture(AppKit.NSObject):
        familyName = 'MW Vertical Test'
        masters = []
        instances = [SimpleNamespace(name='Test', type=0, generate=generate, lastExportedFilePath=None)]

    vrt2_only = False
    api.font = MWVerticalFixture.new()
    path = Path(__file__).resolve().parents[1] / 'MW Proof.glyphsPlugin/Contents/Resources/plugin.py'
    with patch.dict(sys.modules, {'GlyphsApp': api, 'GlyphsApp.plugins': api}):
        plugin = runpy.run_path(str(path))['MWGlyphsProof'].new()
    plugin.settings()
    plugin.showProof_(None)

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
    finally:
        plugin.proofWindow.close()
        plugin.web.configuration().userContentController().removeScriptMessageHandlerForName_('proof')


if __name__ == '__main__':
    check_vertical()
