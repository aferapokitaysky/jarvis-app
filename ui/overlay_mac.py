"""macOS always-on-top overlay HUD + virtual keyboard panel."""

from __future__ import annotations

from typing import Callable, Optional

import objc
from AppKit import (
    NSApplication,
    NSBackingStoreBuffered,
    NSBezierPath,
    NSBitmapImageRep,
    NSColor,
    NSFont,
    NSImage,
    NSMakeRect,
    NSScreen,
    NSStatusWindowLevel,
    NSView,
    NSWindow,
    NSWindowCollectionBehaviorCanJoinAllSpaces,
    NSWindowCollectionBehaviorFullScreenAuxiliary,
    NSWindowCollectionBehaviorStationary,
    NSWindowStyleMaskBorderless,
    NSVisualEffectView,
    NSVisualEffectBlendingModeBehindWindow,
    NSVisualEffectMaterialUltraDark,
    NSVisualEffectStateActive,
)
from Foundation import NSObject, NSTimer, NSString
from PyObjCTools import AppHelper

from core.state import AppState

BG = (0.04, 0.07, 0.12, 0.92)
CYAN = (0.0, 0.92, 1.0, 1.0)
MAGENTA = (1.0, 0.2, 0.75, 1.0)
LIME = (0.35, 1.0, 0.55, 1.0)
DIM = (0.45, 0.55, 0.65, 0.9)
WHITE = (1.0, 1.0, 1.0, 1.0)
RED = (1.0, 0.25, 0.3, 1.0)

KB_ROWS = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", "<"],
    ["Z", "X", "C", "V", "B", "N", "M", "SPC", "ENT"],
]
KB_LABEL = {"<": "⌫", "SPC": "SPACE", "ENT": "↵"}


def _c(rgba):
    return NSColor.colorWithRed_green_blue_alpha_(*rgba)


def _round_rect(x, y, w, h, r=8):
    p = NSBezierPath.bezierPath()
    p.appendBezierPathWithRoundedRect_xRadius_yRadius_(NSMakeRect(x, y, w, h), r, r)
    return p


def _draw_pill(x, y, text, rgba):
    attrs = {"NSFont": NSFont.boldSystemFontOfSize_(10), "NSColor": _c(rgba)}
    ns_text = NSString.stringWithString_(text)
    sz = ns_text.sizeWithAttributes_(attrs)
    px, py = 10, 5
    pill = _round_rect(x, y, sz.width + px * 2, sz.height + py * 2, 10)
    _c((*rgba[:3], 0.22)).setFill()
    pill.fill()
    _c(rgba).setStroke()
    pill.setLineWidth_(1.0)
    pill.stroke()
    ns_text.drawAtPoint_withAttributes_((x + px, y + py), attrs)


def _to_nsimage(rgb_frame):
    h, w, _ = rgb_frame.shape
    data = rgb_frame.tobytes()
    rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
        (data, None, None, None, None),
        w, h,
        8, 3,
        False, False,
        "NSCalibratedRGBColorSpace",
        w * 3, 24
    )
    img = NSImage.alloc().initWithSize_((w, h))
    img.addRepresentation_(rep)
    return img


def _draw_cursor(x, y, clicking=False):
    # Outer glow
    p = NSBezierPath.bezierPathWithOvalInRect_(NSMakeRect(x - 8, y - 8, 16, 16))
    _c((*CYAN[:3], 0.3)).setFill()
    p.fill()
    
    # Inner dot
    p2 = NSBezierPath.bezierPathWithOvalInRect_(NSMakeRect(x - 3, y - 3, 6, 6))
    _c(WHITE if not clicking else RED).setFill()
    p2.fill()
    _c(CYAN).setStroke()
    p2.setLineWidth_(1.0)
    p2.stroke()


class HUDView(NSView):
    def initWithState_(self, app_state: AppState):
        self = objc.super(HUDView, self).init()
        if self is None:
            return None
        self.app_state = app_state
        return self

    def isFlipped(self):
        return True

    def drawRect_(self, _):
        st = self.app_state.snapshot()
        w, h = self.bounds().size.width, self.bounds().size.height

        # No background fill here, NSVisualEffectView handles it
        
        # Center title
        NSString.stringWithString_("JARVIS").drawAtPoint_withAttributes_(
            (30, 12), {"NSFont": NSFont.boldSystemFontOfSize_(15), "NSColor": _c(CYAN)}
        )

        _draw_pill(100, 10, "● LIVE" if st.tracking else "○ IDLE", LIME if st.tracking else DIM)
        if st.kb_active:
            _draw_pill(190, 10, "⌨ KEYBOARD", MAGENTA)
        if st.clicking:
            _draw_pill(310, 10, "◎ CLICK", RED)

        # Center help text
        NSString.stringWithString_("OK → kb  ·  fist → click  ·  ⌥⌘J quit").drawAtPoint_withAttributes_(
            (w * 0.48, 14), {"NSFont": NSFont.systemFontOfSize_(11), "NSColor": _c(DIM)}
        )
        
        # FPS on the right
        NSString.stringWithString_(f"{st.fps:.0f} FPS").drawAtPoint_withAttributes_(
            (w - 70, 14),
            {"NSFont": NSFont.monospacedSystemFontOfSize_weight_(11, 0), "NSColor": _c(CYAN)},
        )


class KeyboardView(NSView):
    def initWithState_(self, app_state: AppState):
        self = objc.super(KeyboardView, self).init()
        if self is None:
            return None
        self.app_state = app_state
        return self

    def isFlipped(self):
        return True

    def drawRect_(self, _):
        st = self.app_state.snapshot()
        w, h = self.bounds().size.width, self.bounds().size.height
        
        # Draw Ghost Camera Feed
        img = self.app_state.cached_image
        if img is not None:
            img.drawInRect_fromRect_operation_fraction_(
                self.bounds(), NSMakeRect(0, 0, img.size().width, img.size().height), 
                1, 0.30 # Opacity: 30%
            )

        pad, gap = 12, 6
        rows = len(KB_ROWS)
        row_h = (h - pad * 2 - gap * (rows - 1)) / rows
        y = pad
        
        for row in KB_ROWS:
            weights = [2 if k in ("SPC", "ENT") else 1 for k in row]
            total = sum(weights)
            avail = w - pad * 2 - gap * (len(row) - 1)
            unit = avail / total
            x = pad
            for key in row:
                span = 2 if key in ("SPC", "ENT") else 1
                kw = unit * span + gap * (span - 1)
                label = KB_LABEL.get(key, key)
                is_hover = st.hover_key == key

                cell = _round_rect(x, y, kw, row_h, 12)
                
                if is_hover:
                    _c((*MAGENTA[:3], 0.5)).setFill() # Slightly more opaque on hover
                    cell.fill()
                    _c(CYAN).setStroke()
                    cell.setLineWidth_(2.5)
                else:
                    _c((1.0, 1.0, 1.0, 0.1)).setFill() # Keys are now semi-transparent
                    cell.fill()
                    _c((1.0, 1.0, 1.0, 0.2)).setStroke()
                    cell.setLineWidth_(1.0)
                cell.stroke()

                attrs = {
                    "NSFont": NSFont.boldSystemFontOfSize_(14),
                    "NSColor": _c(WHITE if is_hover else WHITE), # Keep text white for contrast
                }
                ns_label = NSString.stringWithString_(label)
                sz = ns_label.sizeWithAttributes_(attrs)
                ns_label.drawAtPoint_withAttributes_(
                    (x + (kw - sz.width) / 2, y + (row_h - sz.height) / 2), attrs
                )
                x += kw + gap
            y += row_h + gap
            
        # Draw Holographic Cursor
        if st.cursor:
            cx, cy = st.cursor[0] * w, st.cursor[1] * h
            _draw_cursor(cx, cy, st.clicking)


def _window(frame, level, rounded=False):
    win = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        frame, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, False
    )
    win.setLevel_(level)
    win.setOpaque_(False)
    win.setBackgroundColor_(NSColor.clearColor())
    win.setHasShadow_(True)
    win.setIgnoresMouseEvents_(True)
    win.setCollectionBehavior_(
        NSWindowCollectionBehaviorCanJoinAllSpaces
        | NSWindowCollectionBehaviorStationary
        | NSWindowCollectionBehaviorFullScreenAuxiliary
    )
    
    # Add blur effect
    effect = NSVisualEffectView.alloc().initWithFrame_(NSMakeRect(0, 0, frame.size.width, frame.size.height))
    effect.setBlendingMode_(NSVisualEffectBlendingModeBehindWindow)
    effect.setMaterial_(NSVisualEffectMaterialUltraDark)
    effect.setState_(NSVisualEffectStateActive)
    if rounded:
        effect.setWantsLayer_(True)
        effect.layer().setCornerRadius_(20.0)
        effect.layer().setMasksToBounds_(True)
        effect.layer().setBorderWidth_(1.0)
        effect.layer().setBorderColor_(NSColor.colorWithWhite_alpha_(1.0, 0.1).CGColor())
    
    win.setContentView_(effect)
    return win


class OverlayController(NSObject):
    tick_callback: Optional[Callable[[], None]] = None

    def initWithState_tickCallback_(self, app_state: AppState, tick_callback):
        self = objc.super(OverlayController, self).init()
        if self is None:
            return None
        self.app_state = app_state
        self.tick_callback = tick_callback
        self.hud_inner = None
        self.kb_inner = None
        self._build()
        self._register_quit_hotkey()
        return self

    def _build(self):
        screen = NSScreen.mainScreen().frame()
        sw, sh = screen.size.width, screen.size.height

        # HUD as a floating capsule below the notch
        hud_w, hud_h = min(800, sw * 0.7), 44
        hud_x = (sw - hud_w) / 2
        # Y position: sh - hud_h - 32 (well below the notch / status bar)
        self.hud_window = _window(NSMakeRect(hud_x, sh - hud_h - 32, hud_w, hud_h), NSStatusWindowLevel + 1, rounded=True)
        
        self.hud_inner = HUDView.alloc().initWithState_(self.app_state)
        self.hud_inner.setFrame_(NSMakeRect(0, 0, hud_w, hud_h))
        self.hud_window.contentView().addSubview_(self.hud_inner)

        kb_w, kb_h = min(920, sw - 40), 240 # Bigger keyboard
        kb_x = (sw - kb_w) / 2
        self.kb_window = _window(NSMakeRect(kb_x, 32, kb_w, kb_h), NSStatusWindowLevel, rounded=True)
        
        self.kb_inner = KeyboardView.alloc().initWithState_(self.app_state)
        self.kb_inner.setFrame_(NSMakeRect(0, 0, kb_w, kb_h))
        self.kb_window.contentView().addSubview_(self.kb_inner)
        self.kb_window.setIsVisible_(False)

    def _register_quit_hotkey(self):
        try:
            from AppKit import NSEvent, NSKeyDownMask

            def on_key(event):
                flags = event.modifierFlags() & 0xFFFF0000
                # Option(0x80000) + Command(0x100000) + J (keyCode 38)
                if flags & 0x180000 == 0x180000 and event.keyCode() == 38:
                    self.app_state.stop()

            NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(
                NSKeyDownMask, on_key
            )
        except Exception:
            pass

    def refresh_ui(self):
        st = self.app_state.snapshot()
        self.kb_window.setIsVisible_(st.kb_active)
        self.hud_inner.setNeedsDisplay_(True)
        if st.kb_active:
            self.kb_inner.setNeedsDisplay_(True)

    @objc.python_method
    def on_tick(self):
        self.refresh_ui()
        if not self.app_state.snapshot().running:
            AppHelper.stopEventLoop()

    def onTick_(self, _timer):
        self.on_tick()

    def show(self):
        self.hud_window.orderFrontRegardless()


def launch_overlay(app_state: AppState, _unused=None) -> OverlayController:
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(1)  # NSApplicationActivationPolicyAccessory
    ctrl = OverlayController.alloc().initWithState_tickCallback_(app_state, None)
    ctrl.show()
    NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
        1.0 / 60.0, ctrl, "onTick:", None, True # Faster UI refresh (60fps)
    )
    return ctrl


def run_event_loop():
    AppHelper.runEventLoop()
