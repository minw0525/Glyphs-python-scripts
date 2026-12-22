import base64
import json
import math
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


def proof_font(font, index):
    from fontTools.ttLib import TTFont

    instances = [i for i in font.instances if i.type == INSTANCETYPESINGLE]
    if not instances:
        master = getattr(font, "selectedFontMaster", None) or font.masters[0]
        instance = GSInstance()
        instance.font = font
        instance.name = master.name
        instance.axes = list(master.axes)
        instances = [instance]
    variables = [i for i in font.instances if i.type == INSTANCETYPEVARIABLE]
    if not variables and len({tuple(m.axes) for m in font.masters}) > 1:
        variable = GSInstance(INSTANCETYPEVARIABLE)
        variable.font = font
        variable.name = "Variable"
        variables.append(variable)
    instances.extend(variables)
    if not 0 <= index < len(instances):
        index = 0
    instance = instances[index]
    is_variable = instance.type == INSTANCETYPEVARIABLE
    previous = instance.lastExportedFilePath
    with tempfile.TemporaryDirectory(prefix="mw-proof-") as folder:
        try:
            result = instance.generate(format=VARIABLE if is_variable else OTF, fontPath=folder,
                                       autoHint=False, useSubroutines=False)
        finally:
            instance.lastExportedFilePath = previous
        if result is not True:
            raise ValueError(str(result))
        path, = Path(folder).rglob("*.ttf" if is_variable else "*.otf")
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
            names = [("VF · " if i.type == INSTANCETYPEVARIABLE else "") + i.name for i in instances]
            return dict(family=font.familyName, names=names, index=index, axes=axes,
                        tags=sorted(features), legacyKern=legacy or None, cmap=list(ot.getBestCmap() or {}),
                        vertical="vmtx" in ot, data=base64.b64encode(path.read_bytes()).decode())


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

    @objc.python_method
    def start(self):
        for title, action, key in [(self.name, self.showProof_, ""),
                                   (tr("MW Proof 갱신"), self.refreshProof_, "R")]:
            item = A.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, action, key)
            item.setTarget_(self)
            if key:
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
                font = Glyphs.font or (Glyphs.fonts[0] if len(Glyphs.fonts) else None)
                if not font:
                    raise ValueError(tr("Glyphs에서 폰트를 열고 갱신하세요."))
                source = objc.pyobjc_id(font)
                index = args[1] if source == self.source else 0
                payload = proof_font(font, index)
                self.source = source
                self.js("loadFace", payload)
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
