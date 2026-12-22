# encoding: utf-8
# MW Sync Metrics, based on Sync Metrics Keys by Johannes "kontur" Neumeier
# Copyright 2017–2021 Johannes Neumeier. LGPL-3.0, see COPYING.LESSER.
# Modified 2026-12-22 by Minwoo Park: defer writes and follow metric references.
import re
from collections import defaultdict

import objc
from Foundation import NSObject
from GlyphsApp import Glyphs, GLYPH_MENU, DRAWFOREGROUND, MOUSEDOWN, MOUSEUP, DOCUMENTWILLCLOSE
from GlyphsApp.plugins import GeneralPlugin
from GlyphsApp.UI import MenuItem


STATE = 'local.mw.SyncMetrics.enabled'
KEYS = ('left', 'right', 'width', 'top', 'bottom', 'vertWidth', 'vertOrigin')


def reference_index(font):
    # Read the effective keys, including layer overrides, in bulk.
    layers = font.valueForKeyPath_('glyphs.layers.@unionOfArrays.allValues')
    refs = defaultdict(list)
    for side in KEYS:
        for i, key in enumerate(layers.valueForKey_(side + 'PlainMetricsKey')):
            if key:
                name = re.split(r'@|[+*/]|-(?=\d)', key.lstrip('=|'), 1)[0]
                if name:
                    refs[name].append(layers[i])
    return refs


def metrics(layer):
    return (layer.LSB, layer.RSB, layer.width, layer.TSB, layer.BSB, layer.vertWidth)


def keys(layer):
    return tuple(layer.valueForKey_(side + 'PlainMetricsKey') for side in KEYS)


class MWSyncMetrics(GeneralPlugin):

    @objc.python_method
    def settings(self):
        self.name = 'MW Sync Metrics'

    @objc.python_method
    def start(self):
        self.resetState()
        item = MenuItem(self.name, action=self.toggleMenu_, target=self)
        item.setState_(bool(Glyphs.defaults[STATE]))
        Glyphs.menu[GLYPH_MENU].append(item)
        if Glyphs.defaults[STATE]:
            self.setEnabled(True)

    def toggleMenu_(self, sender):
        enabled = not bool(Glyphs.defaults[STATE])
        self.setEnabled(enabled)
        Glyphs.defaults[STATE] = enabled
        sender.setState_(enabled)

    @objc.python_method
    def setEnabled(self, enabled):
        register = Glyphs.addCallback if enabled else Glyphs.removeCallback
        for callback, event in ((self.syncMetricsKeys, DRAWFOREGROUND),
                                (self.mouseDown, MOUSEDOWN), (self.mouseUp, MOUSEUP),
                                (self.resetState, DOCUMENTWILLCLOSE)):
            register(callback, event)
        self.resetState()
        Glyphs.redraw()

    @objc.python_method
    def resetState(self, notification=None):
        NSObject.cancelPreviousPerformRequestsWithTarget_(self)
        self.currentLayer = None
        self.references = None
        self.cacheKey = None
        self.isMouseDown = False
        self.busy = False

    @objc.python_method
    def mouseDown(self, info):
        self.isMouseDown = True

    @objc.python_method
    def mouseUp(self, info):
        self.isMouseDown = False
        if self.currentLayer is not None:
            self.syncMetricsKeys(self.currentLayer, None)

    @objc.python_method
    def syncMetricsKeys(self, layer, info):
        if self.busy or self.isMouseDown or not layer.parent or not layer.parent.parent:
            return
        if layer != self.currentLayer:
            # Switching glyphs is read-only, even when other glyphs are stale.
            self.currentLayer = layer
            self.lastMetrics = metrics(layer)
            self.lastKeys = keys(layer)
            return
        current, currentKeys = metrics(layer), keys(layer)
        if current == self.lastMetrics and currentKeys == self.lastKeys:
            return
        if currentKeys != self.lastKeys:
            self.references = None
        self.lastMetrics, self.lastKeys = current, currentKeys
        # The active glyph may change before the next run-loop turn.
        NSObject.cancelPreviousPerformRequestsWithTarget_selector_object_(self, 'syncPending:', layer)
        self.performSelector_withObject_afterDelay_('syncPending:', layer, 0.0)

    def syncPending_(self, layer):
        if self.busy or not layer.parent or not layer.parent.parent:
            return
        font = layer.parent.parent
        self.busy = True
        try:
            cacheKey = (font, len(font.glyphs))
            if self.references is None or self.cacheKey != cacheKey:
                self.references = reference_index(font)
                self.cacheKey = cacheKey
            pending = [layer]
            seen = set()
            for target in pending:
                identity = (target.parent.name, target.layerId)
                if identity in seen or target.associatedMasterId != layer.associatedMasterId:
                    continue
                seen.add(identity)
                if target.shapes and not target.hasAlignedWidth() and target.metricsKeysOutOfSync():
                    target.beginChanges()
                    try:
                        target.syncMetrics()
                    finally:
                        target.endChanges()
                elif target != layer:
                    continue
                pending.extend(self.references.get(target.parent.name, ()))
            if self.currentLayer == layer:
                self.lastMetrics = metrics(layer)
        finally:
            self.busy = False

    @objc.python_method
    def __file__(self):
        return __file__
