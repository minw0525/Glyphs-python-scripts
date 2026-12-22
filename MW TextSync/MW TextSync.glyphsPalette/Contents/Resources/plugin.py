# encoding: utf-8
from __future__ import division, print_function, unicode_literals
import objc
from AppKit import NSWindowDidBecomeMainNotification
from Foundation import (NSObject, NSNotificationCenter, NSUndoManager,
                        NSUndoManagerDidUndoChangeNotification, NSUndoManagerDidRedoChangeNotification)
from GlyphsApp import *
from GlyphsApp.plugins import *
from vanilla import Window, Group, TextEditor


def tab_string(tab):
    # tab.text resolves glyph names. Only pay that cost on older Glyphs builds.
    value = getattr(tab, 'string', None)
    return str(value) if value is not None else (tab.text or "")


def replace_tab_text(tab, text, caret):
    # Glyphs counts UTF-16 units in the resolved string, not in /glyphname syntax.
    before = (getattr(tab, 'string', None) or '').encode('utf-16-le')
    if not before or not 0 <= tab.textCursor * 2 < len(before):
        tab.text = text
        return

    start, length = tab.textCursor, tab.textRange
    origin, viewport = tab.selectedLayerOrigin, tab.viewPort
    tab.text = text
    after = (tab.string or '').encode('utf-16-le')
    if not after.endswith(before[start * 2:]):
        return

    # In a run of identical glyphs, the palette caret disambiguates the edit.
    new_start = start + (len(after) - len(before)) // 2
    if caret > new_start and after.startswith(before[:(start + max(1, length)) * 2]):
        return
    if new_start != start:
        tab.textCursor = new_start
        if tab.textRange != length:
            tab.textRange = length
    moved = tab.selectedLayerOrigin
    if moved != origin:
        viewport.origin.x += moved.x - origin.x
        viewport.origin.y += moved.y - origin.y
        tab.viewPort = viewport


class MWTextSyncPalette(PalettePlugin):

    @objc.python_method
    def settings(self):
        self.name = "MW TextSync"

        width = 150
        height = 150
        self.paletteView = Window((width, height))
        self.paletteView.group = Group((0, 0, width, height))

        # We do NOT use Vanilla's callback anymore.
        # We will use the native NSTextViewDelegate to avoid IME blocking.
        self.paletteView.group.textInput = TextEditor((10, 10, -10, -10), "")

        self.dialog = self.paletteView.group.getNSView()

        self._isSyncing = False
        self._updatePending = False
        self._undoManager = NSUndoManager.alloc().init()
        self._lastTab = None
        self._lastGlyphsText = ""
        self._lastPaletteText = ""

    @objc.python_method
    def start(self):
        # Attach native AppKit delegate to the Vanilla NSTextView
        ns_text_view = self.paletteView.group.textInput.getNSTextView()
        # Preserve literal characters and ignore formatting from the clipboard.
        ns_text_view.setRichText_(False)
        ns_text_view.setAutomaticQuoteSubstitutionEnabled_(False)
        ns_text_view.setAutomaticDashSubstitutionEnabled_(False)
        ns_text_view.setAutomaticTextReplacementEnabled_(False)
        ns_text_view.setAutomaticSpellingCorrectionEnabled_(False)
        ns_text_view.setDelegate_(self)

        center = NSNotificationCenter.defaultCenter()
        for name in (NSUndoManagerDidUndoChangeNotification, NSUndoManagerDidRedoChangeNotification):
            center.addObserver_selector_name_object_(self, "textDidChange:", name, self._undoManager)

        # Observe directly so Glyphs' callback registry never retains a palette.
        center.addObserver_selector_name_object_(self, "updateInterface:", UPDATEINTERFACE, None)
        center.addObserver_selector_name_object_(self, "windowBecameMain:", NSWindowDidBecomeMainNotification, None)
        center.addObserver_selector_name_object_(self, "documentWillClose:", DOCUMENTWILLCLOSE, None)
        self.updateInterface_(None)

    def windowBecameMain_(self, notification):
        if notification.object() == self.dialog.window():
            self.updateInterface_(None)

    def documentWillClose_(self, notification):
        controller = self.windowController()
        if controller and controller.document() == notification.object():
            NSNotificationCenter.defaultCenter().removeObserver_(self)
            NSObject.cancelPreviousPerformRequestsWithTarget_selector_object_(self, "deferredUpdateInterface", None)
            self.paletteView.group.textInput.getNSTextView().setDelegate_(None)
            self._lastTab = None

    @objc.python_method
    def activeFont(self):
        controller = self.windowController()
        font = Glyphs.font
        if controller and font and controller.document() == font.parent:
            return font

    @objc.python_method
    def isPaletteFocused(self):
        """Returns True if the Vanilla TextEditor is currently focused by the user."""
        try:
            ns_text_view = self.paletteView.group.textInput.getNSTextView()
            window = ns_text_view.window()
            if window and window.firstResponder() == ns_text_view:
                return True
        except Exception:
            pass
        return False

    def undoManagerForTextView_(self, view):
        return self._undoManager

    def textDidChange_(self, notification):
        """Native AppKit Delegate: Palette -> Document"""
        font = self.activeFont()
        if self._isSyncing or not font:
            return

        try:
            self._isSyncing = True

            ns_text_view = self.paletteView.group.textInput.getNSTextView()

            if ns_text_view.hasMarkedText():
                return
            palette_text = str(ns_text_view.string())

            tab = font.currentTab
            if tab is not self._lastTab:
                # A pending edit or undo still belongs to the previous tab.
                self.updateInterface_(None)
                return
            if not tab or self._lastPaletteText == palette_text:
                return
            if tab.text != palette_text:
                font.disableUpdateInterface()
                try:
                    replace_tab_text(tab, palette_text, ns_text_view.selectedRange().location)
                finally:
                    font.enableUpdateInterface()

            # Glyphs may read /uni71C9 back as 燉. Keep the typed source until
            # the document actually changes or a different tab becomes active.
            self._lastGlyphsText = tab_string(tab)
            self._lastPaletteText = palette_text

        except Exception as e:
            self._lastGlyphsText = None
            import traceback
            print("MWTextSyncPalette textDidChange_ Error: %s" % e)
            print(traceback.format_exc())
        finally:
            self._isSyncing = False

    def updateInterface_(self, sender):
        """Document -> Palette (Entry Point)"""
        if self._updatePending or (sender is not None and not self.activeFont()):
            return
        # Defer the actual read to the next runloop tick (0.0s delay).
        # This is CRITICAL because Glyphs fires UPDATEINTERFACE in the middle of `insertText:`
        # before its internal layout manager has finished updating bounds. Reading `.text` or `.layers`
        # synchronously during this fragile state causes an NSRangeException crash (Out of bounds).
        self._updatePending = True
        self.performSelector_withObject_afterDelay_("deferredUpdateInterface", None, 0.0)

    def deferredUpdateInterface(self):
        """Document -> Palette (Deferred Execution)"""
        self._updatePending = False
        font = self.activeFont()
        if self._isSyncing or not font:
            return

        tab = font.currentTab
        if tab is self._lastTab and self.isPaletteFocused():
            return

        try:
            self._isSyncing = True
            content = tab_string(tab) if tab else ""
            if tab is not self._lastTab or self._lastGlyphsText != content:
                current_text = (tab.text or "") if tab else ""
                ns_text_view = self.paletteView.group.textInput.getNSTextView()
                # Old edit ranges are invalid after replacing the palette contents.
                ns_text_view.breakUndoCoalescing()
                self._undoManager.removeAllActions()
                ns_text_view.setString_(current_text)
                self._lastGlyphsText = content
                self._lastPaletteText = current_text
                self._lastTab = tab
        except Exception as e:
            import traceback
            print("MWTextSyncPalette deferredUpdateInterface Error: %s" % e)
            print(traceback.format_exc())
        finally:
            self._isSyncing = False

    @objc.python_method
    def __file__(self):
        """Please leave this method unchanged"""
        return __file__

    @objc.python_method
    def minHeight(self):
        return 80

    @objc.python_method
    def maxHeight(self):
        return 300
