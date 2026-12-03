"""Generate the README phone mockups for Tisk.

Colors, radii, spacing, icons and copy are taken from the screen code:
app/(tabs)/index.tsx, app/(tabs)/explore.tsx and app/(tabs)/profile.tsx.

Usage: python3 scripts/generate-readme-mockups.py docs/assets/readme
"""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/assets/readme"
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif"
GREEN, BLUE, RED, ORANGE, PINK = "#4CAF50", "#007AFF", "#ff6b6b", "#ffa500", "#e91e63"
W, H = 320, 692  # screen size inside a phone

THEMES = {
    "light": dict(bg="#fff", text="#11181C", sub="#687076", border="#ddd", chip="#f0f0f0", card="#fff",
                  sep="#f0f0f0", tint="#0a7ea4", tabIdle="#687076", catBg="#e3f2fd", pinBg="#fce4ec"),
    "dark": dict(bg="#151718", text="#ECEDEE", sub="#9BA1A6", border="#333", chip="#2a2a2a", card="#1e2022",
                 sep="#2a2a2a", tint="#fff", tabIdle="#9BA1A6", catBg="#1a2a3a", pinBg="#2a1a2a"),
}


def t(x, y, s, size=14, weight=400, fill="#11181C", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def rect(x, y, w, h, r=0, fill="none", stroke="none", sw=1, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def line(x1, y1, x2, y2, c, w=1.6, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'


# ---------------------------------------------------------------- icons (Ionicons-like)
def ic_checkbox(x, y, s, on, idle="#888"):
    if on:
        return (rect(x, y, s, s, 4, fill=GREEN) +
                f'<path d="M{x+s*.24} {y+s*.52} l{s*.18} {s*.18} l{s*.34} {-s*.36}" stroke="#fff" '
                f'stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    return rect(x + 1.5, y + 1.5, s - 3, s - 3, 4, stroke=idle, sw=2)


def ic_list(x, y, c):
    return "".join(f'<circle cx="{x+1.5}" cy="{y+2+i*5}" r="1.4" fill="{c}"/>' + line(x + 5, y + 2 + i * 5, x + 14, y + 2 + i * 5, c, 1.6)
                   for i in range(3))


def ic_radio(x, y, c):
    return f'<circle cx="{x+7}" cy="{y+7}" r="6" fill="none" stroke="{c}" stroke-width="1.6"/><circle cx="{x+7}" cy="{y+7}" r="3" fill="{c}"/>'


def ic_done(x, y, c):
    return (f'<path d="M{x} {y+7} l4 4 l8 -9 M{x+7} {y+11} l0.5 0.5 l8 -9" stroke="{c}" stroke-width="1.7" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def ic_calendar(x, y, c, s=12):
    return (rect(x, y + 1, s, s - 1, 2, stroke=c, sw=1.4) + line(x, y + 4.5, x + s, y + 4.5, c, 1.4) +
            line(x + 3, y, x + 3, y + 2, c, 1.4) + line(x + s - 3, y, x + s - 3, y + 2, c, 1.4))


def ic_flag(x, y, c):
    return f'<path d="M{x+1} {y+13} V{y+1} H{x+11} l-2 3 l2 3 H{x+1}" stroke="{c}" stroke-width="1.5" fill="none" stroke-linejoin="round"/>'


def ic_folder(x, y, c):
    return f'<path d="M{x} {y+3} h5 l2 2 h7 v8 h-14 z" stroke="{c}" stroke-width="1.5" fill="none" stroke-linejoin="round"/>'


def ic_pin(x, y, c, s=1.0, hole="#fff"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M7 0C3.1 0 0 3 0 6.8 0 11.8 7 18 7 18s7-6.2 7-11.2C14 3 10.9 0 7 0z" '
            f'fill="{c}"/><circle cx="7" cy="6.8" r="2.6" fill="{hole}"/></g>')


def ic_person(cx, cy, r, c):
    return (f'<circle cx="{cx}" cy="{cy-r*.38}" r="{r*.42}" fill="{c}"/>'
            f'<path d="M{cx-r*.85} {cy+r*.85} q0 {-r*.9} {r*.85} {-r*.9} q{r*.85} 0 {r*.85} {r*.9} z" fill="{c}"/>')


def ic_chev(x, y, c, up=False):
    d = f"M{x} {y+5} l4 -4 l4 4" if up else f"M{x} {y+1} l4 4 l4 -4"
    return f'<path d="{d}" stroke="{c}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def ic_plus(cx, cy, s, c, w=2.6):
    return line(cx - s, cy, cx + s, cy, c, w) + line(cx, cy - s, cx, cy + s, c, w)


def ic_x(cx, cy, s, c, w=2.2):
    return line(cx - s, cy - s, cx + s, cy + s, c, w) + line(cx + s, cy - s, cx - s, cy + s, c, w)


def ic_check(cx, cy, c, w=2.4):
    return f'<path d="M{cx-6} {cy} l4 4 l8 -9" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'


def ic_navigate(cx, cy, c, fill=True):
    p = f"M{cx-7} {cy+1} L{cx+7} {cy-7} L{cx} {cy+8} L{cx-1} {cy+2} Z"
    return f'<path d="{p}" fill="{c if fill else "none"}" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>'


def ic_refresh(cx, cy, c):
    return (f'<path d="M{cx+6} {cy-2} A6.5 6.5 0 1 0 {cx+5} {cy+4}" stroke="{c}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx+2} {cy-4} l4.5 2 l0.5 -4.8" stroke="{c}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def ic_person_add(cx, cy, c):
    return ic_person(cx - 3, cy + 1, 7, c) + ic_plus(cx + 7, cy - 2, 3.2, c, 1.8)


# ---------------------------------------------------------------- chrome
def status_bar(th):
    c = "#fff" if th == "dark" else "#000"
    return (t(30, 30, "9:41", 15, 600, c) +
            rect(258, 20, 22, 11, 3, stroke=c, sw=1.2) + rect(260, 22, 15, 7, 1.5, fill=c) +
            "".join(rect(228 + i * 5, 28 - i * 2.5, 3, 3 + i * 2.5, 1, fill=c) for i in range(4)))


def tab_bar(active, th):
    T = THEMES[th]
    y0 = H - 76
    o = [rect(0, y0, W, 76, 0, fill=T["bg"]), line(0, y0, W, y0, T["border"], 0.8)]
    for i, n in enumerate(("Map", "Tasks", "Profile")):
        cx, iy = 53 + i * 107, y0 + 22
        c = T["tint"] if n == active else T["tabIdle"]
        if n == "Map":
            o.append(f'<path d="M{cx-11} {iy-7} l7 -3 l8 3 l7 -3 v17 l-7 3 l-8 -3 l-7 3 z M{cx-4} {iy-10} v17 M{cx+4} {iy-7} v17" '
                     f'stroke="{c}" stroke-width="1.7" fill="none" stroke-linejoin="round"/>')
        elif n == "Tasks":
            o.append(f'<circle cx="{cx}" cy="{iy}" r="11" stroke="{c}" stroke-width="1.8" fill="none"/>' + ic_check(cx + 0.5, iy, c, 1.9))
        else:
            o.append(f'<circle cx="{cx}" cy="{iy-5}" r="5" stroke="{c}" stroke-width="1.8" fill="none"/>'
                     f'<path d="M{cx-10} {iy+11} q0 -9 10 -9 q10 0 10 9 z" stroke="{c}" stroke-width="1.8" fill="none" stroke-linejoin="round"/>')
        o.append(t(cx, y0 + 50, n, 10, 500, c, "middle"))
    o.append(rect(W / 2 - 67, H - 10, 134, 5, 2.5, fill="#fff" if th == "dark" else "#000"))
    return "".join(o)


def switch(x, y, on):
    return (rect(x, y, 44, 26, 13, fill=GREEN if on else "#ccc") +
            f'<circle cx="{x+31 if on else x+13}" cy="{y+13}" r="11" fill="#fff" filter="url(#sh)"/>')


# ---------------------------------------------------------------- Tasks screen
def priority_color(p):
    return {"high": RED, "medium": ORANGE, "low": GREEN}[p]


def task_card(T, y, title, desc, due, pri, cat, pin, done=False, overdue=False):
    pc = priority_color(pri)
    tags = []  # (width, svg-builder)
    if due:
        dc = RED if overdue else T["sub"]
        tags.append((128, lambda x, my: rect(x, my, 128, 21, 6, fill=T["chip"]) + ic_calendar(x + 7, my + 4, RED if overdue else "#888", 11)
                     + t(x + 23, my + 14.5, due, 11, 700 if overdue else 500, dc)))
    label = pri.capitalize()
    pw = 14 + len(label) * 6.6
    tags.append((pw, lambda x, my: rect(x, my, pw, 21, 6, fill=pc, stroke=pc, extra='fill-opacity="0.09"') + t(x + 7, my + 14.5, label, 11, 700, pc)))
    if cat:
        cw = 14 + len(cat) * 6.2
        tags.append((cw, lambda x, my: rect(x, my, cw, 21, 6, fill=T["catBg"]) + t(x + 7, my + 14.5, cat, 11, 500, "#1976d2")))
    if pin:
        tags.append((44, lambda x, my: rect(x, my, 44, 21, 6, fill=T["pinBg"]) + ic_pin(x + 6, my + 4, PINK, 0.72) + t(x + 20, my + 14.5, "Pin", 11, 500, PINK)))
    my = y + (62 if desc else 42)
    x, parts = 68, []
    for w, draw in tags:
        if x + w > 290:
            x, my = 68, my + 27
        parts.append(draw(x, my))
        x += w + 6
    h = my + 21 + 14 - y
    deco = 'text-decoration="line-through" opacity="0.5"' if done else ""
    o = [f'<g opacity="{0.5 if done else 1}">',
         rect(20, y, 280, h, 10, fill=T["card"], stroke=RED if overdue else T["border"], sw=2 if overdue else 1),
         ic_checkbox(34, y + 14, 22, done), t(68, y + 30, title, 16, 600, T["text"], extra=deco)]
    if desc:
        o.append(t(68, y + 50, desc, 13, 400, T["sub"]))
    o += parts + ["</g>"]
    return "".join(o), h


def tasks(th="light", dim=False):
    T = THEMES[th]
    o = [rect(0, 0, W, H, 0, fill=T["bg"]), status_bar(th)]
    y = 60
    counters = (("All", "4", ic_list), ("Active", "3", ic_radio), ("Completed", "1", ic_done))
    cw = (280 - 20) / 3
    for i, (lbl, n, icon) in enumerate(counters):
        x = 20 + i * (cw + 10)
        active = i == 0
        o.append(rect(x, y, cw, 64, 12, fill=GREEN if active else T["bg"], stroke=GREEN if active else T["border"]))
        c = "#fff" if active else "#888"
        lw = len(lbl) * 6.4 + 20
        o.append(icon(x + cw / 2 - lw / 2, y + 13, c))
        o.append(t(x + cw / 2 - lw / 2 + 20, y + 24, lbl, 12, 400, "#fff" if active else T["sub"]))
        o.append(t(x + cw / 2, y + 52, n, 22, 700, "#fff" if active else T["text"], "middle"))
    y += 76
    o.append(rect(20, y, 280, 6, 3, fill=T["chip"]) + rect(20, y, 70, 6, 3, fill=GREEN))
    y += 18
    x = 20
    for lbl, icon, active in (("Date", ic_calendar, True), ("Priority", ic_flag, False), ("Category", ic_folder, False)):
        w = 28 + 20 + len(lbl) * 7.2
        o.append(rect(x, y, w, 34, 17, fill=GREEN if active else T["bg"], stroke=GREEN if active else T["border"]))
        c = "#fff" if active else "#888"
        o.append(icon(x + 14, y + 10, c) if icon is not ic_calendar else ic_calendar(x + 14, y + 10, c, 13))
        o.append(t(x + 34, y + 22, lbl, 13, 600, "#fff" if active else T["text"]))
        x += w + 8
    y += 48
    cards = (
        ("Take out the trash", "Bins to the curb before 7am", "12/01/2026 7:00 AM", "high", "Home", True, False, True),
        ("Inspect HVAC unit", "Site B, roof access", "12/04/2026 2:30 PM", "medium", "Work", True, False, False),
        ("Pick up groceries", None, "12/05/2026 6:00 PM", "low", None, True, False, False),
        ("Water the plants", None, None, "low", "Home", True, True, False),
    )
    for title, desc, due, pri, cat, pin, done, overdue in cards:
        s, h = task_card(T, y, title, desc, due, pri, cat, pin, done, overdue)
        o.append(s)
        y += h + 10
    o.append(f'<circle cx="272" cy="{H-76-24-28}" r="28" fill="{GREEN}" filter="url(#fab)"/>' + ic_plus(272, H - 76 - 52, 9, "#fff", 2.8))
    o.append(tab_bar("Tasks", th))
    if dim:
        o.append(too_far_modal(th))
    return "".join(o)


def too_far_modal(th):
    T = THEMES[th]
    o = [rect(0, 0, W, H, 0, fill="#000", extra='fill-opacity="0.55"')]
    cx, y0, cw, ch = 32, 190, 256, 300
    o.append(rect(cx, y0, cw, ch, 20, fill=T["card"], stroke=T["border"], extra='filter="url(#modal)"'))
    mid = cx + cw / 2
    o.append(f'<circle cx="{mid}" cy="{y0+60}" r="32" fill="{RED}" fill-opacity="0.12"/>')
    o.append(f'<g transform="translate({mid-11},{y0+44})"><path d="M11 0C4.9 0 0 4.7 0 10.6 0 18.4 11 28 11 28s11-9.6 11-17.4C22 4.7 17.1 0 11 0z" '
             f'fill="none" stroke="{RED}" stroke-width="2.2"/><circle cx="11" cy="10.6" r="3.8" fill="none" stroke="{RED}" stroke-width="2.2"/></g>')
    o.append(t(mid, y0 + 128, "Too far away", 20, 700, T["text"], "middle"))
    o.append(t(mid, y0 + 154, "You need to be within 50 meters", 14, 400, T["sub"], "middle"))
    o.append(t(mid, y0 + 174, "of the task location to complete it.", 14, 400, T["sub"], "middle"))
    o.append(rect(mid - 88, y0 + 192, 176, 34, 17, fill=RED, extra='fill-opacity="0.1"'))
    o.append(ic_navigate(mid - 66, y0 + 209, RED, fill=False) + t(mid - 52, y0 + 214, "You are 1,240m away", 15, 700, RED))
    o.append(rect(cx + 28, y0 + 240, cw - 56, 46, 12, fill=RED) + t(mid, y0 + 269, "Got it", 16, 700, "#fff", "middle"))
    return "".join(o)


# ---------------------------------------------------------------- Map screen (dark, CARTO dark tiles)
def map_screen(th="dark"):
    T = THEMES[th]
    o = [rect(0, 0, W, H, 0, fill="#262626")]
    # CARTO dark_all styled base map
    o.append('<path d="M-10 470 C 70 430, 150 520, 330 470 L330 560 L-10 560 Z" fill="#191a1a"/>')  # water
    for (px, py, pw, ph) in ((200, 80, 110, 110), (16, 250, 84, 66)):
        o.append(rect(px, py, pw, ph, 6, fill="#2b2f2b"))
    for x in (64, 158, 252):
        o.append(line(x, 0, x + 34, H, "#3a3a3a", 6))
    for y in (130, 225, 360):
        o.append(line(0, y, W, y - 24, "#3a3a3a", 6))
    o.append(line(0, 300, W, 268, "#4a4a4a", 9))
    for (bx, by) in ((110, 150), (22, 160), (190, 380), (30, 380), (256, 300), (120, 410)):
        o.append(rect(bx, by, 26, 18, 2, fill="#303030"))
    o.append(t(244, 140, "Lake Yosemite Park", 8.5, 500, "#777", "middle"))

    def task_pin(cx, cy, c):
        return (f'<circle cx="{cx}" cy="{cy}" r="34" fill="{c}" fill-opacity="0.15" stroke="{c}" stroke-width="2" stroke-dasharray="6 4"/>'
                + ic_pin(cx - 10, cy - 28, c, 1.45))

    o.append(task_pin(112, 205, RED))       # my high-priority task
    o.append(task_pin(246, 330, ORANGE))    # my medium task
    o.append(task_pin(84, 448, BLUE))       # a friend's task
    # me
    o.append(f'<circle cx="176" cy="276" r="26" fill="{GREEN}" fill-opacity="0.12" stroke="{GREEN}" stroke-width="2"/>')
    o.append(f'<circle cx="176" cy="276" r="11" fill="{GREEN}" stroke="#fff" stroke-width="2.5"/><circle cx="176" cy="276" r="3.8" fill="#fff"/>')
    # friends: live (blue) and last seen (grey)
    for (fx, fy, name, c) in ((262, 214, "jordan", BLUE), (186, 404, "alex_r", BLUE), (40, 330, "leo", "#999999")):
        o.append(f'<circle cx="{fx}" cy="{fy}" r="11" fill="{c}" stroke="#fff" stroke-width="2.5"/><circle cx="{fx}" cy="{fy}" r="3.8" fill="#fff"/>')
        o.append(rect(fx - 24, fy + 14, 48, 16, 8, fill="#000", extra='fill-opacity="0.7"') + t(fx, fy + 25.5, name, 9.5, 600, "#fff", "middle"))
    # status bar strip (SafeAreaView top edge)
    o.append(rect(0, 0, W, 44, 0, fill=T["bg"]) + status_bar(th))
    # top bar: user selector + task selector
    y = 56
    o.append(rect(12, y, 166, 40, 20, fill="#000", extra='fill-opacity="0.75"'))
    o.append(f'<circle cx="35" cy="{y+20}" r="9" fill="{GREEN}"/>' + ic_person(35, y + 21, 5.5, "#fff"))
    o.append(t(52, y + 25, "Me", 14, 700, "#fff") + ic_chev(156, y + 17, "#fff"))
    o.append(rect(186, y, 122, 40, 20, fill="#000", extra='fill-opacity="0.75"'))
    o.append(ic_list(200, y + 14, "#fff") + t(222, y + 25, "Tasks (3)", 14, 700, "#fff") + ic_chev(288, y + 17, "#fff"))
    # bottom: address pill + fabs
    by = H - 76 - 24
    o.append(rect(16, by - 40, W - 16 - 72, 40, 20, fill="#000", extra='fill-opacity="0.7"'))
    o.append(ic_pin(30, by - 28, GREEN, 0.8) + t(50, by - 15.5, "5200 N Lake Rd, Merced, CA", 13, 500, "#fff"))
    o.append(f'<circle cx="282" cy="{by-22}" r="22" fill="{GREEN}" filter="url(#fab)"/>' + ic_navigate(282, by - 22, "#fff"))
    o.append(f'<circle cx="282" cy="{by-76}" r="22" fill="{GREEN}" filter="url(#fab)"/>' + ic_refresh(281, by - 76, "#fff"))
    o.append(tab_bar("Map", th))
    return "".join(o)


# ---------------------------------------------------------------- Profile screen
def profile(th="dark"):
    T = THEMES[th]
    o = [rect(0, 0, W, H, 0, fill=T["bg"]), status_bar(th)]
    o.append(f'<circle cx="160" cy="{44+32+44}" r="42.5" fill="none" stroke="{GREEN}" stroke-width="3"/>' + ic_person(160, 122, 22, GREEN))
    o.append(t(160, 202, "Maya Chen", 20, 700, T["text"], "middle") + t(160, 222, "maya@tisk.app", 14, 400, T["sub"], "middle"))
    y = 240

    def card(y, h):
        return rect(20, y, 280, h, 10, fill=T["card"], stroke=T["border"])

    o.append(card(y, 92) + t(36, y + 28, "Friend Requests (1)", 16, 600, T["text"]))
    o.append(t(36, y + 60, "jordan", 14, 600, T["text"]) + t(36, y + 77, "Jordan Park", 12, 400, T["sub"]))
    o.append(f'<circle cx="236" cy="{y+64}" r="16" fill="{GREEN}"/>' + ic_check(236.5, y + 64, "#fff", 2.2))
    o.append(f'<circle cx="274" cy="{y+64}" r="16" fill="{RED}"/>' + ic_x(274, y + 64, 5, "#fff"))
    y += 104
    o.append(card(y, 82) + t(36, y + 28, "Friends (1)", 16, 600, T["text"]) + ic_person_add(280, y + 22, GREEN))
    for i, (u, n) in enumerate((("alex_r", "Alex Rivera"),)):
        fy = y + 58 + i * 42
        o.append(t(36, fy, u, 14, 600, T["text"]) + t(36, fy + 17, n, 12, 400, T["sub"]))
        o.append(f'<circle cx="276" cy="{fy+4}" r="10" fill="{RED}"/>' + ic_x(276, fy + 4, 3.6, T["card"], 2))
        if i == 0:
            o.append(line(36, fy + 26, 284, fy + 26, T["sep"], 1))
    y += 94
    o.append(card(y, 216) + t(36, y + 28, "Preferences", 16, 600, T["text"]))
    rows = (("Dark Mode", True, None), ("Notifications", True, None), ("Share Location", True, "Let friends see your location on the map"),
            ("Task Layout", None, "Choose list or grid view"))
    ry = y + 40
    for lbl, on, desc in rows:
        rh = 46 if desc else 38
        o.append(t(36, ry + (18 if desc else 24), lbl, 14, 600, T["text"]))
        if desc:
            o.append(t(36, ry + 36, desc, 11, 400, T["sub"]))
        if on is None:
            o.append(rect(222, ry + 8, 64, 32, 8, fill="none", stroke="#333") + rect(222.5, ry + 8.5, 31.5, 31, 7.5, fill=GREEN))
            o.append(ic_list(231, ry + 19, "#fff"))
            for gx in (0, 7):
                for gy in (0, 7):
                    o.append(rect(263 + gx, ry + 17 + gy, 5.5, 5.5, 1, fill="#888"))
        else:
            o.append(switch(242, ry + 8 if desc else ry + 6, on))
        if lbl != "Task Layout":
            o.append(line(36, ry + rh, 284, ry + rh, T["sep"], 1))
        ry += rh
    o.append(tab_bar("Profile", th))
    return "".join(o)


# ---------------------------------------------------------------- assembly
DEFS = ('<defs>'
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f1faf1"/><stop offset="1" stop-color="#eef4fb"/></linearGradient>'
        '<filter id="phsh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#0b2a14" flood-opacity="0.22"/></filter>'
        '<filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-opacity="0.25"/></filter>'
        '<filter id="fab" x="-40%" y="-40%" width="180%" height="180%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.3"/></filter>'
        '<filter id="modal" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="10" flood-opacity="0.3"/></filter>'
        '</defs>')


def phone(x, y, inner, caption, sub, idx):
    pw, ph = W + 20, H + 20
    return (f'<g transform="translate({x},{y})">'
            f'<rect x="0" y="0" width="{pw}" height="{ph}" rx="50" fill="#111" filter="url(#phsh)"/>'
            f'<rect x="2" y="2" width="{pw-4}" height="{ph-4}" rx="48" fill="none" stroke="#3a3a3a" stroke-width="2"/>'
            f'<clipPath id="clip{idx}"><rect x="0" y="0" width="{W}" height="{H}" rx="40"/></clipPath>'
            f'<g clip-path="url(#clip{idx})" transform="translate(10,10)">{inner}</g>'
            f'<rect x="{pw/2-48}" y="20" width="96" height="26" rx="13" fill="#000"/>'
            f'</g>'
            + t(x + pw / 2, y + ph + 44, caption, 20, 700, "#11181C", "middle")
            + t(x + pw / 2, y + ph + 70, sub, 14, 400, "#5b6670", "middle"))


screens = [
    (tasks("light"), "Tasks", "Every task is pinned to a place"),
    (map_screen("dark"), "Live map", "Friends, task pins and 50 m zones"),
    (tasks("light", dim=True), "Proof of presence", "Can't check it off from the couch"),
    (profile("dark"), "Profile", "Friends, privacy and dark mode"),
]
gap, pad = 48, 56
total_w = pad * 2 + 4 * (W + 20) + 3 * gap
body = "".join(phone(pad + i * (W + 20 + gap), 48, s, c, d, i) for i, (s, c, d) in enumerate(screens))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{48 + H + 20 + 100}" '
       f'viewBox="0 0 {total_w} {48 + H + 20 + 100}" font-family="{FONT}">'
       f'{DEFS}<rect width="100%" height="100%" rx="28" fill="url(#bg)"/>{body}</svg>')
open(f"{OUT}/screens.svg", "w").write(svg)
print("wrote", f"{OUT}/screens.svg")
