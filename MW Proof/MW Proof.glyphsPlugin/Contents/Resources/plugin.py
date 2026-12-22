import base64
import json
import math
import re
import struct
import tempfile
from pathlib import Path

import AppKit as A
import objc
from Foundation import NSBundle
from GlyphsApp import Glyphs, GSInstance, OTF, VARIABLE, WINDOW_MENU, INSTANCETYPESINGLE, INSTANCETYPEVARIABLE
from GlyphsApp.plugins import GeneralPlugin


def ui_strings():
    languages = NSBundle.mainBundle().preferredLocalizations()
    if languages and languages[0].split("-")[0] in ("ko", "Korean"):
        return {}
    return json.loads(Path(__file__).with_name("English.json").read_text(encoding="utf-8"))


strings = ui_strings()


def tr(label):
    return strings.get(label, label)


def snapshot(font, instance):
    # Change counters can miss node edits. Compare Glyphs' own serialized source,
    # including kerning, features and export settings, without saving the document.
    if font.formatVersion != 3 or not font.masters:
        return None
    safe = {"vendorID", "panose", "unicodeRanges", "fsType", "ROS", "blueScale", "blueShift",
            "glyphOrder", "typoAscender", "typoDescender", "typoLineGap", "winAscent", "winDescent",
            "hheaAscender", "hheaDescender", "strikeoutPosition", "strikeoutSize",
            "underlinePosition", "underlineThickness"}
    if any(p.name not in safe for obj in (font, *font.masters, instance) for p in obj.customParameters):
        return None
    with tempfile.TemporaryDirectory(prefix="mw-source-") as folder:
        path = Path(folder) / "source.glyphs"
        font.save(str(path), formatVersion=3, makeCopy=True)
        raw = path.read_bytes()
    if b"\n.formatVersion = 3;" not in raw or any(key in raw for key in
            (b"\nmetricLeft =", b"\nmetricRight =", b"\nmetricWidth =", b"\npartSettings =")):
        return None
    header, *records = raw.split(b"\nglyphname = ")
    if len(records) != len(font.glyphs):
        return None
    # Glyphs can insert the document creation date on its first static export.
    header = re.sub(rb'\ndate = "[0-9:+ -]+";', b"", header, count=1)
    return header, records


def outline_changes(before, after, master_count=1, master_id=None):
    if before[0] != after[0] or len(before[1]) != len(after[1]):
        return None
    # Compare all master layers, including those away from the current axis position.
    # All other bytes, including fields between glyphs and the file tail, must match.
    timestamp = rb'\nlastChange = "[0-9:+ -]+";'
    shapes = rb'\nshapes = \(\n(?:\{\n[^{}]*\},?\n)+\);'
    # An explicitly pinned master has no contribution from other master layers.
    def selected_shapes(record):
        layers = re.split(rb'\nlayerId = ([^;\n]+);', record)
        for layer_id, body in zip(layers[1::2], layers[2::2]):
            if layer_id.strip(b'"').decode() == master_id:
                return re.findall(shapes, body)
        return None

    changed, refs, users = set(), {}, {}
    affects_target = not master_id
    for old, new in zip(before[1], after[1]):
        end = new.find(b";\n")
        if end < 1:
            return None
        name = new[:end].strip(b'"').decode()
        if name in refs:
            return None
        deps = set()
        if b"\nref = " in new:
            components = re.findall(rb'\nref = ([^;\n]+);', new)
            if len(components) != new.count(b"\nref = "):
                return None
            for ref in components:
                dep = ref.strip(b'"').decode()
                deps.add(dep)
                users.setdefault(dep, set()).add(name)
        refs[name] = deps
        if old == new:
            continue
        old, new = (re.sub(timestamp, b"", record, count=1) for record in (old, new))
        if old == new:
            continue
        if any(record.count(b"\nlayerId = ") != master_count or b"\nbackground = " in record
               or record.count(b"\nshapes = ") > master_count for record in (old, new)):
            return None
        if re.sub(shapes, b"", old) != re.sub(shapes, b"", new):
            return None
        if not affects_target:
            selected = selected_shapes(old)
            affects_target = not selected or selected != selected_shapes(new)
        changed.add(name)
    if not changed:
        return None
    # Walk up through non-exporting jamo and intermediate components, then
    # include all siblings needed to build those syllables in the small font.
    pending = list(changed)
    while pending:
        for parent in users.get(pending.pop(), ()):
            if parent not in changed:
                changed.add(parent)
                pending.append(parent)
    needed = set()

    def include(name, stack):
        if name in needed:
            return True
        if name in stack or name not in refs:
            return False
        if not all(include(dep, stack | {name}) for dep in refs[name]):
            return False
        needed.add(name)
        return True

    if all(include(name, set()) for name in changed):
        return (changed if affects_target else set()), {name: refs[name] for name in needed}


def subset_font(font, instance, changes):
    from GlyphsApp import GSFont

    changed, refs = changes
    # Copying thousands of full multi-layer glyphs can exceed a fresh export.
    if len(refs) > max(1024, len(font.glyphs) // 8):
        return None
    glyphs, codes = [], []
    masters = {m.id for m in font.masters}
    for name, deps in refs.items():
        glyph = font.glyphs[name]
        if (glyph.smartComponentAxes or len(glyph.layers) != len(masters)
                or (len(masters) > 1 and not glyph.mastersCompatible)):
            return None
        # mastersCompatible can lag the latest node edit in Glyphs.
        structure = glyph.layers[0].compareString() if len(masters) > 1 else None
        for layer in glyph.layers:
            if (layer.layerId not in masters or layer.hints or layer.anchors
                    or (structure is not None and layer.compareString() != structure)
                    or {c.componentName for c in layer.components} != deps):
                return None
        if name in changed and glyph.export:
            if (not glyph.unicode or len(glyph.unicodes) != 1
                    or font.glyphForUnicode_(glyph.unicode).name != name):
                return None
            codes.append(int(glyph.unicode, 16))
        if changed:
            glyphs.append(glyph.copy())
    if not changed:
        return None, []
    if not codes or len(set(codes)) != len(codes):
        return None
    subset = GSFont()
    subset.familyName = "MW Proof"
    subset.upm = font.upm
    subset.grid = font.grid
    subset.gridSubDivisions = font.gridSubDivisions
    subset.disablesAutomaticAlignment = font.disablesAutomaticAlignment
    subset.disablesNiceNames = font.disablesNiceNames
    subset.axes = [a.copy() for a in font.axes]
    subset.masters = [m.copy() for m in font.masters]
    subset.instances = [instance.copy()]
    subset.glyphs = glyphs
    return subset, codes


def generate(instance, folder, is_variable):
    previous = instance.lastExportedFilePath
    try:
        result = instance.generate(format=VARIABLE if is_variable else OTF, fontPath=folder,
                                   autoHint=False, useSubroutines=False)
    finally:
        instance.lastExportedFilePath = previous
    if result is not True:
        raise ValueError(str(result))
    path, = Path(folder).rglob("*.ttf" if is_variable else "*.otf")
    return path


def proof_target(font, key):
    masters = list(font.masters)
    static = [i for i in font.instances if i.type == INSTANCETYPESINGLE]
    variables = [i for i in font.instances if i.type == INSTANCETYPEVARIABLE]
    if not variables and len({tuple(m.axes) for m in masters}) > 1:
        variable = GSInstance(INSTANCETYPEVARIABLE)
        variable.font = font
        variable.name = "Variable"
        variables.append(variable)
    targets = {}
    if len(masters) > 1 or not static:
        for master in masters:
            targets["m:" + master.id] = (tr("마스터"), master)
    for prefix, group, items in (("i:", tr("인스턴스"), static), ("v:", tr("가변 폰트"), variables)):
        for index, item in enumerate(items):
            targets[prefix + str(index)] = (group, item)
    if key not in targets:
        if static:
            key = "i:0"
        else:
            master = getattr(font, "selectedFontMaster", None) or masters[0]
            key = "m:" + master.id
    options = [(k, group, item.name) for k, (group, item) in targets.items()]
    instance = targets[key][1]
    if key.startswith("m:"):
        master = instance
        instance = GSInstance()
        instance.font = font
        instance.name = master.name
        instance.axes = list(master.axes)
        instance.manualInterpolation = True
        instance.instanceInterpolations = {master.id: 1.0}
    return key, instance, options


def variation_signature(ot):
    axes = tuple((a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in ot["fvar"].axes)
    mapping = ot.getTableData("avar") if "avar" in ot else None
    return axes, mapping, tuple(tag in ot for tag in ("gvar", "HVAR", "vmtx", "VVAR"))


def proof_font(font, key, previous=None):
    from fontTools.ttLib import TTFont

    key, instance, options = proof_target(font, key)
    is_variable = instance.type == INSTANCETYPEVARIABLE
    current = None
    try:
        current = snapshot(font, instance)
        if current and previous and previous[0] == key:
            master_id = key[2:] if key.startswith("m:") else None
            changes = outline_changes(previous[1], current, len(font.masters), master_id)
            patch = changes and subset_font(font, instance, changes)
            if patch:
                subset, codes = patch
                if subset is None:
                    return "finishRefresh", None, (key, current, None)
                with tempfile.TemporaryDirectory(prefix="mw-proof-") as folder:
                    path = generate(subset.instances[0], folder, is_variable)
                    if is_variable:
                        with TTFont(path, lazy=True) as ot:
                            if variation_signature(ot) != previous[2]:
                                raise ValueError("Variable subset axes or metrics differ")
                    data = base64.b64encode(path.read_bytes()).decode()
                # A VF replaces the entire previous subset, so diff from the last full export.
                state = previous if is_variable else (key, current, None)
                return "patchFace", dict(data=data, codes=codes, variable=is_variable), state
    except Exception:
        # Unsupported source formats or failed subset exports use the normal exporter.
        current = None
    with tempfile.TemporaryDirectory(prefix="mw-proof-") as folder:
        path = generate(instance, folder, is_variable)
        with TTFont(path, lazy=True) as ot:
            axes = []
            if is_variable:
                if "fvar" not in ot:
                    raise ValueError(tr("가변 축이 없습니다. Glyphs의 가변 폰트 내보내기 설정을 확인하세요."))
                axes = [dict(tag=a.axisTag, min=a.minValue, max=a.maxValue, value=a.defaultValue)
                        for a in ot["fvar"].axes]
            features = set()
            for table in ("GSUB", "GPOS"):
                if table in ot and ot[table].table.FeatureList:
                    features.update(r.FeatureTag for r in ot[table].table.FeatureList.FeatureRecord)
            # The bundled subset of HarfBuzz omits the legacy Windows kern table.
            legacy = {}
            if "kern" in ot and "kern" not in features and "kerx" not in ot and ot["kern"].version == 0:
                for sub in ot["kern"].kernTables:
                    if sub.format == 0 and sub.coverage == 1:
                        for (left, right), value in sub.kernTable.items():
                            pair = ot.getGlyphID(left) * 65536 + ot.getGlyphID(right)
                            legacy[pair] = legacy.get(pair, 0) + value
            state = (key, current, variation_signature(ot) if is_variable else None) if current else None
            payload = dict(family=font.familyName, options=options, key=key, axes=axes,
                           tags=sorted(features), legacyKern=legacy or None, cmap=list(ot.getBestCmap() or {}),
                           vertical="vmtx" in ot, data=base64.b64encode(path.read_bytes()).decode())
            return "loadFace", payload, state


def print_sheets(pages, trim, sheet, marks):
    """Center each WebKit page at actual size and record its PDF trim box."""
    import Quartz as Q

    w, h = trim
    x, y = (sheet[0] - w) / 2, (sheet[1] - h) / 2
    result = A.NSMutableData.data()
    ctx = Q.CGPDFContextCreate(Q.CGDataConsumerCreateWithCFData(result), ((0, 0), sheet), None)
    box = struct.pack('4d', x, y, w, h)
    for data in pages:
        source = Q.CGPDFDocumentCreateWithProvider(Q.CGDataProviderCreateWithCFData(data))
        page = Q.CGPDFDocumentGetPage(source, 1)
        height = Q.CGPDFPageGetBoxRect(page, Q.kCGPDFMediaBox).size.height
        Q.CGPDFContextBeginPage(ctx, {Q.kCGPDFContextTrimBox: A.NSData.dataWithBytes_length_(box, len(box))})
        Q.CGContextSaveGState(ctx)
        Q.CGContextClipToRect(ctx, ((x, y), trim))
        Q.CGContextTranslateCTM(ctx, x, y + h - height)
        Q.CGContextDrawPDFPage(ctx, page)
        Q.CGContextRestoreGState(ctx)
        if marks:
            mm = 72 / 25.4
            Q.CGContextSetLineWidth(ctx, .25)
            for a, dx in [(x, -mm), (x + w, mm)]:
                for b, dy in [(y, -mm), (y + h, mm)]:
                    Q.CGContextMoveToPoint(ctx, a + dx * 2, b)
                    Q.CGContextAddLineToPoint(ctx, a + dx * 7, b)
                    Q.CGContextMoveToPoint(ctx, a, b + dy * 2)
                    Q.CGContextAddLineToPoint(ctx, a, b + dy * 7)
            Q.CGContextStrokePath(ctx)
        Q.CGPDFContextEndPage(ctx)
    Q.CGPDFContextClose(ctx)
    return result


class MWProofWindow(A.NSWindow):
    # Route canvas shortcuts before Glyphs' font-editing menu equivalents.
    editing = False

    def performKeyEquivalent_(self, event):
        flags = event.modifierFlags()
        key = (event.charactersIgnoringModifiers() or "").lower()
        if (self.editing in (False, "canvas") and flags & A.NSEventModifierFlagCommand
                and not flags & (A.NSEventModifierFlagControl | A.NSEventModifierFlagOption)
                and key in ("a", "c", "x", "v", "d", "z", "-", "+", "=", "0", "1")):
            if self.editing == "canvas":
                actions = {"a": "selectAll_", "c": "copy_", "x": "cut_", "v": "paste_"}
                if key in actions:
                    getattr(self.contentView(), actions[key])(None)
                    return True
                if key == "d":
                    return False
            shift = bool(flags & A.NSEventModifierFlagShift)
            self.contentView().evaluateJavaScript_completionHandler_(
                "command(%s,%s)" % (json.dumps(key), json.dumps(shift)), None)
            return True
        return objc.super(MWProofWindow, self).performKeyEquivalent_(event)


class MWGlyphsProof(GeneralPlugin):
    @objc.python_method
    def settings(self):
        self.name = "MW Proof"
        self.proofWindow = None
        self.source = None
        self.snapshot = None

    @objc.python_method
    def start(self):
        for title, action, key in [(self.name, self.showProof_, ""),
                                   (tr("MW Proof 갱신"), self.refreshProof_, "R")]:
            item = A.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, action, key)
            item.setTarget_(self)
            if key:
                # Keep the shortcut active in Glyphs even with the proof window closed.
                item.setAllowsKeyEquivalentWhenHidden_(True)
                item.setHidden_(True)
                item.setKeyEquivalentModifierMask_(A.NSEventModifierFlagCommand |
                                                   A.NSEventModifierFlagControl |
                                                   A.NSEventModifierFlagShift)
            Glyphs.menu[WINDOW_MENU].append(item)

    def showProof_(self, sender):
        if self.proofWindow is None:
            from WebKit import WKWebView, WKWebViewConfiguration
            config = WKWebViewConfiguration.new()
            config.userContentController().addScriptMessageHandler_name_(self, "proof")
            style = (A.NSWindowStyleMaskTitled | A.NSWindowStyleMaskClosable |
                     A.NSWindowStyleMaskMiniaturizable | A.NSWindowStyleMaskResizable)
            win = MWProofWindow.alloc().initWithContentRect_styleMask_backing_defer_(
                ((0, 0), (1080, 810)), style, A.NSBackingStoreBuffered, False)
            win.setTitle_(self.name)
            win.setReleasedWhenClosed_(False)
            win.setContentMinSize_((880, 560))
            win.center()
            self.proofWindow = win
            self.web = WKWebView.alloc().initWithFrame_configuration_(win.contentView().bounds(), config)
            win.setContentView_(self.web)
            page = Path(__file__).with_name("proof.html")
            vendor = page.parent / "vendor"
            scripts = [vendor / "harfbuzz.js", vendor / "orientation.js", page.with_name("shaping.js"),
                       page.with_name("korean.js"), page.with_name("pages.js"), page.with_name("editor.js")]
            html = page.read_text(encoding="utf-8").replace(
                "/* MW_SCRIPTS */", "\n".join(p.read_text(encoding="utf-8") for p in scripts))
            html = html.replace("MW_TRANSLATIONS", json.dumps(strings, ensure_ascii=False))
            wasm = base64.b64encode((vendor / "harfbuzz.wasm").read_bytes()).decode()
            self.web.loadHTMLString_baseURL_(html.replace("MW_HB_WASM", wasm), None)
        self.proofWindow.makeKeyAndOrderFront_(None)

    @objc.python_method
    def js(self, function, *args):
        self.web.evaluateJavaScript_completionHandler_(
            function + "(" + ",".join(json.dumps(arg) for arg in args) + ");void 0", None)

    def refreshProof_(self, sender):
        loaded = self.proofWindow is not None
        self.showProof_(sender)
        if loaded:
            self.js("refresh")

    def userContentController_didReceiveScriptMessage_(self, controller, message):
        try:
            args = json.loads(message.body())
            action = args[0]
            if action == "refresh":
                _, key, force, output, retain_source = args
                font = Glyphs.font or (Glyphs.fonts[0] if len(Glyphs.fonts) else None)
                if output or retain_source:
                    font = next((f for f in Glyphs.fonts if objc.pyobjc_id(f) == self.source), None)
                    if font is None:
                        raise ValueError(tr("교정한 폰트를 다시 열고 갱신하세요."))
                if not font:
                    raise ValueError(tr("Glyphs에서 폰트를 열고 갱신하세요."))
                source = objc.pyobjc_id(font)
                if source != self.source:
                    key, force = None, True
                previous = None if force else self.snapshot
                self.snapshot = None
                method, payload, self.snapshot = proof_font(font, key, previous)
                self.source = source
                self.js(method, payload, output)
            elif action == "editing":
                self.proofWindow.editing = args[1]
            elif action == "copy":
                board = A.NSPasteboard.generalPasteboard()
                board.clearContents()
                board.setString_forType_(args[1], A.NSPasteboardTypeString)
            elif action == "edit":
                font = next((f for f in Glyphs.fonts if objc.pyobjc_id(f) == self.source), None)
                if font is None:
                    raise ValueError(tr("교정한 폰트를 다시 열고 갱신하세요."))
                font.show()
                font.newTab(args[1].replace("/", "//"))
            elif action == "open":
                panel = A.NSOpenPanel.openPanel()
                panel.setAllowedFileTypes_(["json"])
                if panel.runModal() == A.NSModalResponseOK:
                    self.js("restore", Path(panel.URL().path()).read_text(encoding="utf-8"))
            elif action == "save":
                panel = A.NSSavePanel.savePanel()
                panel.setNameFieldStringValue_("MW Proof.json")
                panel.setAllowedFileTypes_(["json"])
                if panel.runModal() == A.NSModalResponseOK:
                    Path(panel.URL().path()).write_text(args[1], encoding="utf-8")
            elif action in ("pdf", "print"):
                self.output(action, args[1])
        except Exception as error:
            self.js("fail", str(error))

    @objc.python_method
    def output(self, action, layout):
        from WebKit import WKPDFConfiguration
        from Quartz import PDFDocument, kPDFPrintPageScaleNone

        trim = tuple(n * 72 / 25.4 for n in layout["trim"])
        sheet = tuple(n * 72 / 25.4 for n in layout["sheet"])
        pages = []
        config = WKPDFConfiguration.new()
        config.setRect_(((0, 0), (math.ceil(trim[0]), math.ceil(trim[1]))))

        def right_page(_, error):
            if error:
                self.js("fail", str(error))
            else:
                self.web.createPDFWithConfiguration_completionHandler_(config, finished)

        def finished(data, error):
            if error or not data:
                self.js("fail", str(error or tr("PDF를 만들지 못했습니다.")))
                return
            pages.append(data)
            if layout["facing"] and len(pages) == 1:
                self.web.evaluateJavaScript_completionHandler_("outputSide(1)", right_page)
                return
            self.js("endOutput")
            try:
                data = print_sheets(pages, trim, sheet, layout["marks"])
            except Exception as exc:
                self.js("fail", str(exc))
                return
            if action == "print":
                doc = PDFDocument.alloc().initWithData_(data)
                info = A.NSPrintInfo.sharedPrintInfo().copy()
                info.setPaperSize_(sheet)
                info.setScalingFactor_(1.0)
                op = doc.printOperationForPrintInfo_scalingMode_autoRotate_(info, kPDFPrintPageScaleNone, False)
                op.runOperation()
            else:
                panel = A.NSSavePanel.savePanel()
                panel.setAllowedFileTypes_(["pdf"])
                panel.setNameFieldStringValue_("MW Proof.pdf")
                if panel.runModal() == A.NSModalResponseOK and not data.writeToURL_atomically_(panel.URL(), True):
                    self.js("fail", tr("PDF를 저장하지 못했습니다."))

        self.web.createPDFWithConfiguration_completionHandler_(config, finished)

    @objc.python_method
    def __file__(self):
        return __file__
