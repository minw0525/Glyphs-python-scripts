"""Run on macOS with PyObjC and Glyphs 3's Vanilla. Uses a private pasteboard."""
import runpy
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, PropertyMock, patch

import AppKit as A


def test_textsync():
    A.NSApplication.sharedApplication()
    sys.path.append(str(Path.home() / 'Library/Application Support/Glyphs 3/Repositories/vanilla/Lib'))
    api = ModuleType('GlyphsApp')
    class TestPalette(A.NSObject):
        def windowController(self):
            return self.controller

    api.PalettePlugin = TestPalette
    api.UPDATEINTERFACE = 'GSUpdateInterface'
    api.DOCUMENTWILLCLOSE = 'GSDocumentWillCloseNotification'
    tab = SimpleNamespace(text='', layers=[])
    doc = A.NSObject.alloc().init()
    font = Mock(currentTab=tab)
    font.parent = doc
    api.Glyphs = Mock(font=font)
    path = Path(__file__).parents[1] / 'MW TextSync.glyphsPalette/Contents/Resources/plugin.py'
    with patch.dict(sys.modules, {'GlyphsApp': api, 'GlyphsApp.plugins': api}):
        palette = runpy.run_path(str(path))['MWTextSyncPalette'].alloc().init()
    palette.settings()
    assert palette.name == 'MW TextSync'
    palette.controller = Mock(document=Mock(return_value=doc))
    palette.start()
    palette.deferredUpdateInterface()
    view = palette.paletteView.group.textInput.getNSTextView()
    defaults = view.typingAttributes()
    assert not view.isAutomaticQuoteSubstitutionEnabled()
    assert not view.isAutomaticDashSubstitutionEnabled()
    assert not view.isAutomaticTextReplacementEnabled()
    assert not view.isAutomaticSpellingCorrectionEnabled()

    center = A.NSNotificationCenter.defaultCenter()
    def flush():
        A.NSRunLoop.currentRunLoop().runUntilDate_(A.NSDate.dateWithTimeIntervalSinceNow_(0.02))

    # A focus switch between scheduling and delivery must invalidate the update.
    other = A.NSObject.alloc().init()
    center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    api.Glyphs.font = SimpleNamespace(parent=other, currentTab=SimpleNamespace(text='other'))
    flush()
    assert view.string() == ''
    center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    flush()
    assert view.string() == ''
    api.Glyphs.font = font
    center.postNotificationName_object_(api.DOCUMENTWILLCLOSE, other)
    tab.text = 'active'
    center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    flush()
    assert view.string() == 'active'

    # Switching active glyphs must not rebuild the slash-escaped text.
    fast_tab = Mock(string='ABC', textCursor=0)
    formatted = PropertyMock(return_value='ABC')
    type(fast_tab).text = formatted
    font.currentTab = fast_tab
    palette.deferredUpdateInterface()
    for index in (1, 2, 0):
        fast_tab.textCursor = index
        palette.deferredUpdateInterface()
    formatted.assert_called_once_with()
    formatted.return_value = 'ABB'
    raw = PropertyMock(return_value='ABB')
    type(fast_tab).string = raw
    for _ in range(8):
        center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    flush()
    raw.assert_called_once_with()
    assert view.string() == 'ABB'
    font.currentTab = tab
    palette.deferredUpdateInterface()

    text = '한글 ABC'
    html = '<meta charset="utf-8"><span style="background:yellow;color:red;font-size:28px">한글 ABC</span>'
    rtf = br'{\rtf1\ansi{\colortbl;\red255\green0\blue0;}\cf1\fs48 ABC}'
    for kind, data, plain in [(A.NSPasteboardTypeHTML, html.encode(), text),
                              (A.NSPasteboardTypeRTF, rtf, 'ABC')]:
        board = A.NSPasteboard.pasteboardWithUniqueName()
        try:
            board.setData_forType_(data, kind)
            board.setString_forType_(plain, A.NSPasteboardTypeString)
            view.selectAll_(None)
            assert view.readSelectionFromPasteboard_(board)
            assert view.string() == tab.text == plain
            attrs = view.textStorage().attributesAtIndex_effectiveRange_(0, None)[0]
            assert A.NSBackgroundColorAttributeName not in attrs
            for key in (A.NSFontAttributeName, A.NSForegroundColorAttributeName):
                assert attrs[key] == defaults[key]
        finally:
            board.releaseGlobally()

    view.selectAll_(None)
    view.setMarkedText_selectedRange_replacementRange_('ㅎ', (1, 0), (A.NSNotFound, 0))
    assert tab.text == 'ABC'
    view.insertText_replacementRange_('한', (A.NSNotFound, 0))
    assert tab.text == '\u1112\u1161\u11ab'
    view.selectAll_(None)
    view.insertText_('가\nA\u0301 /uni71C9')
    assert tab.text == '가\nA\u0301 /uni71C9'
    tab.text = '\u1100\u1161'
    palette.deferredUpdateInterface()
    assert view.string() == '\u1100\u1161'

    # The same layer sequence can represent different tab strings.
    tab.text = '한\n글 "ABC" --'
    palette.deferredUpdateInterface()
    assert view.string() == tab.text

    # Undo from a long string must never apply to a different, shorter tab.
    undo = view.undoManager()
    undo.beginUndoGrouping()
    view.setSelectedRange_((8, 1))
    view.insertText_('테스트')
    undo.endUndoGrouping()
    assert undo.canUndo()
    font.currentTab = SimpleNamespace(text='ABC', layers=[])
    palette.deferredUpdateInterface()
    assert view.string() == 'ABC'
    assert not view.undoManager().canUndo()
    view.insertText_('X')
    edited = view.string()
    view.undoManager().undo()
    assert view.string() == font.currentTab.text == 'ABC'
    view.undoManager().redo()
    assert view.string() == font.currentTab.text == edited

    # A tab switch may arrive before the deferred UI refresh.
    font.currentTab = SimpleNamespace(text='새 탭', layers=[])
    view.undoManager().undo()
    assert font.currentTab.text == '새 탭'
    palette.deferredUpdateInterface()
    assert view.string() == '새 탭'
    font.currentTab = None
    palette.deferredUpdateInterface()
    assert view.string() == '' and not view.undoManager().canUndo()

    # Glyphs resolves /names to characters. An unencoded alternate takes
    # two UTF-16 units, even though the palette shows its full name.
    tab = Mock(text='ABCABC', textCursor=3, textRange=1, viewPort=A.NSMakeRect(50, 0, 400, 300))
    font.currentTab = tab
    palette.deferredUpdateInterface()
    type(tab).string = PropertyMock(side_effect=['ABCABC', '\U0010fffcABCABC', '\U0010fffcABCABC'])
    type(tab).selectedLayerOrigin = PropertyMock(side_effect=[A.NSMakePoint(150, 0), A.NSMakePoint(210, 0)])
    type(tab).text = PropertyMock(side_effect=['ABCABC', None, '/A.alt ABCABC'])
    view.setSelectedRange_((0, 0))
    view.insertText_('/A.alt ')
    assert (tab.textCursor, tab.textRange, tab.viewPort.origin.x) == (5, 1, 110)

    # A canonicalized spelling must not erase the source or its undo history.
    type(tab).string = '燉'
    type(tab).text = '燉'
    palette.deferredUpdateInterface()
    tab.textCursor = 1
    type(tab).text = PropertyMock(side_effect=['燉', None, '燉', '燉'])
    view.selectAll_(None)
    view.insertText_('/uni71C9')
    palette.deferredUpdateInterface()
    assert view.string() == '/uni71C9' and view.undoManager().canUndo()

    # A rejected edit must not leave UI updates disabled.
    font.currentTab = Mock(text='abc', string='abc', textCursor=0, textRange=0)
    palette.deferredUpdateInterface()
    type(font.currentTab).text = PropertyMock(side_effect=['abc', ValueError('rejected')])
    font.reset_mock()
    with patch('builtins.print') as log:
        view.insertText_('X')
    assert 'rejected' in str(log.call_args_list)
    font.disableUpdateInterface.assert_called_once()
    font.enableUpdateInterface.assert_called_once()
    assert not palette._isSyncing

    font.currentTab = tab
    center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    center.postNotificationName_object_(api.DOCUMENTWILLCLOSE, doc)
    center.postNotificationName_object_(api.UPDATEINTERFACE, None)
    flush()
    assert palette._lastTab is None and view.delegate() is None


if __name__ == '__main__':
    test_textsync()
