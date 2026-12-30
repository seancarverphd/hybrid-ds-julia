
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgba
from matplotlib.patches import FancyBboxPatch, Polygon
import os
os.makedirs("output", exist_ok=True)
D_RM, D_LEG, D_LAB, D_TAB, D_FOOT, D_DIS, FIGH = 6.95, 7.65, 8.45, 8.87, 11.25, 11.95, 12.5   # inches from top of figure; figure height
TRAIL = 1.2   # MTU of visible trail

# ---------------- parameters (Pang et al. 2016, subsystem for z) ----------------
T_HALF, tau, dC, nd = 2.0, 4.0, 1.4, 3     # half-life (MTU), dosing interval, dose increment
k = np.log(2) / T_HALF                      # elimination rate constant, 0.3466 MTU^-1
C0 = [0.5, 1.0, 2.5]; REF = 1
# ---------------- palette read from the original ----------------
BG, INK = "#F0F3EC", "#22333B"
GREEN, ORANGE, GREY, DOT = "#009E73", "#D55E00", "#8A8A8A", "#E8B87A"
GUIDE = "#0072B2"   # colorblind-safe blue for guide lines
HEAD_MS = 10
MINT = "#E1F1F0"   # sampled from original tau row
ROW = ["#E9E9F5", "#F4F0E4", MINT, MINT, "#F4F3F8"]
HEAD = "#E5E9E8"
T = nd * tau; nfr = 150; HOLD = 30; dt = T / nfr   # HOLD: extra frames pausing on the last frame
plt.rcParams.update({"text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})

def traj(c0, t):
    n = int(np.floor(t / tau + 1e-12)); th = t - n * tau
    c = c0 * np.exp(-k * t) + sum(dC * np.exp(-k * (t - j * tau)) for j in range(1, n + 1))
    return c, th

ts = np.linspace(0, T, 1500)
S = [np.array([traj(c0, t) for t in ts]).T for c0 in C0]
SA = []                                          # time-series data; all curves are broken at the jumps
for i, (cc, _) in enumerate(S):
    cc = cc.copy()
    cc[np.where(np.diff(cc) > 0.5)[0] + 1] = np.nan          # break every curve at its jumps, green included
    SA.append(cc)

fig = plt.figure(figsize=(16.7, 10.8), facecolor=BG)
fig.text(0.50, 0.99, "Drug elimination after periodic bolus doses", fontsize=28, ha="center", va="top", family="DejaVu Sans")
fig.text(0.98, 0.975, "Pang et al. (2016)", fontsize=16, ha="right", va="top")
axA = fig.add_axes([0.055, 0.555, 0.37, 0.29]); axB = fig.add_axes([0.4725, 0.555, 0.16, 0.29])   # four visible panes: equal gaps, group centered on x = 0.5
axC = fig.add_axes([0.7675, 0.555, 0.09, 0.29]); axR = fig.add_axes([0.858, 0.555, 0.087, 0.29]); axD = fig.add_axes([0.775, 0.555, 0.10, 0.29])
axN = fig.add_axes([0.680, 0.555, 0.04, 0.29])
for a in (axA, axB, axN, axC, axR, axD):
    a.set_facecolor(BG); a.set_ylim(0, 2.8); a.set_yticks([0, .5, 1, 1.5, 2, 2.5])
    for s in ("top", "right"): a.spines[s].set_visible(False)
    a.spines["left"].set_visible(False); a.tick_params(length=0)
for a in (axA, axB): a.spines["bottom"].set_color("#BBBBBB")
axA.set(xlim=(0, T), xticks=[0, tau, 2*tau, 3*tau], xticklabels=["0", "τ", "2τ", "3τ"])
axA.set_xlabel("Time-Concentration", fontsize=17, labelpad=12)
fig.text(0.015, 0.70, "Concentration $C$ (mg/L)", rotation=90, fontsize=15, ha="center", va="center")   # far-left label
axB.set(xlim=(0, tau*1.3), xticks=[0, tau], xticklabels=["0", "τ"], yticklabels=[f"{v:.1f}" for v in [0,.5,1,1.5,2,2.5]])
axB.set_xlabel("Clock-Concentration", fontsize=17, labelpad=12)
axN.set(xlim=(-1, 1), xticks=[], yticks=[]); axN.spines["bottom"].set_visible(False)   # new pane: no axis, one tick at C = LEVEL
axN.set_xlabel("Return map to\nClock = 2 MTU", fontsize=17, labelpad=34)
axC.set(xlim=(-1, 1), xticks=[]); axC.set_title("C (mg/L)", fontsize=13)
axC.set_xlabel("Concentration\nPhase Portrait\nand its Return Map", fontsize=17, labelpad=34)
axC.xaxis.label.set_x((0.5 * (0.768 + 0.945) - 0.768) / 0.09)          # label centered across the phase portrait and its return-map pane
axC.tick_params(labelleft=False)
axR.set(xlim=(-1, 1), xticks=[]); axR.spines["bottom"].set_visible(False)      # new pane: one horizontal tick at C = LEVEL, concentration axis on its right
axR.tick_params(axis="y", left=False, labelleft=False, right=True, labelright=True, length=4, width=1.0, color="k", labelsize=12)
axR.spines["right"].set_visible(True); axR.spines["right"].set_color("k"); axR.spines["right"].set_linewidth(1.0)
axR.yaxis.set_label_position("right"); axR.set_ylabel("Concentration (mg/L)", fontsize=15, rotation=90, labelpad=10)
axC.plot([0, 0], [0, 2.8], color="k", lw=1.6)
ca = C0[2] * np.exp(-k * np.arange(0.4, 12, 0.4))
axC.scatter(np.zeros_like(ca), ca, marker="v", s=16, c="k", zorder=3)
lnA, lnB, dA, dB, cols = [], [], [], [], []
for i in range(3):
    col, lw = (GREEN, 2.4) if i == REF else (GREY, 1.1)
    lnA.append(axA.plot([], [], color=col, lw=lw)[0])
    lc = LineCollection([], linewidths=lw + 0.4); axB.add_collection(lc); lnB.append(lc); cols.append(col)
    dA.append(axA.plot([], [], "o", color=col, ms=HEAD_MS, zorder=5)[0]); dB.append(axB.plot([], [], "o", color=col, ms=HEAD_MS, zorder=5)[0])
dC_dot = axC.plot([], [], "o", color=GREEN, ms=HEAD_MS, zorder=4)[0]
LEVEL = 0.5                                  # return-map threshold C (mg/L)
TSTAR = np.log(C0[REF] / LEVEL) / k          # time the green trajectory reaches LEVEL
GSTYLE = dict(color=GUIDE, lw=1.4, ls=":", alpha=0.55, zorder=1)   # shared guide style
axA.axvline(TSTAR, **GSTYLE); axA.axhline(LEVEL, **GSTYLE)
axB.axvline(TSTAR, **GSTYLE); axB.axhline(LEVEL, **GSTYLE)
for ax_ in (axA, axB):                                               # 2 MTU label at the top, right of the vertical guide line
    ax_.text(TSTAR + 0.08, 2.72, "2 MTU", fontsize=12, ha="left", va="top", color=INK, zorder=6)
TKS = 12                                                              # tick label size
for ax_, base in ((axA, [0, tau, 2*tau, 3*tau]), (axB, [0, tau])):     # 1 MTU labeled on both horizontal axes
    ticks = sorted(base + [1.0, TSTAR]); labs = {0: "0", 1.0: "1 MTU", TSTAR: r"$t_{1/2}$", tau: "τ", 2*tau: "2τ", 3*tau: "3τ"}
    ax_.set_xticks(ticks); ax_.set_xticklabels([labs[x] for x in ticks])
    ax_.tick_params(axis="both", labelsize=TKS)
axC.plot([-0.3, 0.3], [LEVEL, LEVEL], **GSTYLE)
axN.plot([0, 0], [0, 2.8], **GSTYLE)   # single vertical tick (section line theta = 2 MTU), same style as the other guide lines
axN.plot([-0.7, 0.7], [LEVEL, LEVEL], **GSTYLE)                       # horizontal tick at C = LEVEL
axR.plot([0, 0], [LEVEL - 0.21, LEVEL + 0.21], **GSTYLE)                       # single horizontal tick at C = LEVEL
for v_ in (0, 1, 1.5, 2, 2.5): axN.plot([-0.3, 0.3], [v_, v_], **GSTYLE)   # smaller ticks where the previous panes have their concentration ticks

# ---- fourth pane: return map (parallel concentration axis) ----
axD.set(xlim=(-1, 1.9), xticks=[]); axD.set_title("C (mg/L)", fontsize=13)
axD.set_xlabel("State return map", fontsize=17, labelpad=34)
axD.tick_params(labelleft=False)
axD.plot([0, 0], [0, 2.8], color="k", lw=1.6)
axD.plot([-0.3, 0.3], [LEVEL, LEVEL], **GSTYLE)
# concentration axis repeated on the right of the vertical line (phase portrait and return map)
for v in [0, .5, 1, 1.5, 2, 2.5]:                      # axis only on the outer right side of the return map
    axD.plot([0, 0.12], [v, v], color="k", lw=1.0, zorder=3)
    axD.text(0.2, v, f"{v:.1f}", ha="left", va="center", fontsize=TKS)
axD.plot([0, 0.12], [LEVEL, LEVEL], color=GUIDE, lw=1.6, zorder=3)     # tick at C = LEVEL
axD.set_visible(False)                                                    # state-return pane removed from the figure (object kept only so existing event bookkeeping still runs)
axB.tick_params(labelleft=False)
# downward crossings of C = LEVEL by the reference (green) trajectory
tcs = []
for j in range(nd):
    cj = C0[REF] * np.exp(-k * j * tau) + sum(dC * np.exp(-k * (j - m) * tau) for m in range(1, j + 1))
    if cj > LEVEL and cj * np.exp(-k * tau) <= LEVEL + 1e-12:
        tcs.append(j * tau + np.log(cj / LEVEL) / k)
FLASH, FADE = 0.7, 6.0                       # MTU: flash length, number lifetime
GFADE, RFADE = 0.8, tau                       # MTU: dot lifetimes
DOTFADE = GFADE
DARKG = "#00241A"                            # overlap marker (unused when only green dots are shown)
DOTGREY = "#B4B4B4"
def down_crossings(c0):
    out = []
    for j in range(nd):
        cj = c0 * np.exp(-k * j * tau) + sum(dC * np.exp(-k * (j - m) * tau) for m in range(1, j + 1))
        if cj >= LEVEL - 1e-12 and cj * np.exp(-k * tau) <= LEVEL + 1e-12:
            out.append(j * tau + np.log(cj / LEVEL) / k)
    return out
others = []                                   # no grey dots on the return maps: green trajectory only
dotsD = [(tc, axD.plot([0], [LEVEL], "o", color=col, ms=HEAD_MS, mew=0, alpha=0, zorder=6 if col == GREEN else 5)[0])
         for col, c0s in ((DOTGREY, others), (GREEN, [C0[REF]])) for c0 in c0s for tc in down_crossings(c0)]
NG = sum(len(down_crossings(c0)) for c0 in others)           # grey events first, then green
PAIRS = [(g, NG + r) for g in range(NG) for r in range(len(dotsD) - NG) if dotsD[NG + r][0] < dotsD[g][0] + GFADE and dotsD[g][0] < dotsD[NG + r][0] + RFADE]
tN = [n * tau + TSTAR for n in range(nd) if n * tau + TSTAR <= T]      # clock reaches theta = 2 MTU (= t_1/2) once per cycle
dotsN = [(tn, axN.plot([0], [traj(C0[REF], tn)[0]], "o", color=GREEN, ms=HEAD_MS, mew=0, alpha=0, clip_on=False, zorder=6)[0]) for tn in tN]   # dot at the concentration on that return
dotsR = [(tc, axR.plot([0], [LEVEL], "o", color=GREEN, ms=HEAD_MS, mew=0, alpha=0, clip_on=False, zorder=6)[0]) for tc in tcs]   # green dot when the green trajectory reaches C = LEVEL
darkD = [axD.plot([0], [LEVEL], "o", color=DARKG, ms=HEAD_MS + 2, mew=0, alpha=0, zorder=7)[0] for _ in PAIRS]
nums = [axD.text(1.1, LEVEL, str(i + 1), color=INK, fontsize=11, va="center", alpha=0) for i in range(len(tcs))]
# ---- flip ("sheet") clock above the clock pane: counts doses given ----
axF = fig.add_axes([0.5475, 0.852, 0.072, 0.074]); axF.axis("off"); axF.set(xlim=(0, 1.2), ylim=(0, 0.8))
CARD, PAPER, FLIP = "#22333B", "#EEF3EC", 0.6        # FLIP: flip duration in MTU
CW, CH = 0.55, 0.8; CX = [0.02, 0.63]
DWF, DHF, TH, G = 0.30, 0.60, 0.07, 0.012
YM = CH / 2; Y0 = YM - DHF / 2
def _rects(ox):
    x0, y0, w, h = ox + (CW - DWF) / 2, Y0, DWF, DHF
    top, bot = y0 + h, y0
    up_v = (YM + TH/2 + G, top - TH - G); lo_v = (bot + TH + G, YM - TH/2 - G)
    return {("a","u"): (x0+TH, top-TH, w-2*TH, TH), ("b","u"): (x0+w-TH, up_v[0], TH, up_v[1]-up_v[0]),
            ("f","u"): (x0, up_v[0], TH, up_v[1]-up_v[0]), ("g","u"): (x0+TH, YM, w-2*TH, TH/2),
            ("d","l"): (x0+TH, bot, w-2*TH, TH), ("c","l"): (x0+w-TH, lo_v[0], TH, lo_v[1]-lo_v[0]),
            ("e","l"): (x0, lo_v[0], TH, lo_v[1]-lo_v[0]), ("g","l"): (x0+TH, YM-TH/2, w-2*TH, TH/2)}
RECTS = [_rects(ox) for ox in CX]
HALF = {"u": ["a", "b", "f", "g"], "l": ["d", "c", "e", "g"]}
cards, layers = [], []
for ci, ox in enumerate(CX):
    axF.add_patch(FancyBboxPatch((ox, 0), CW, CH, boxstyle="round,pad=0,rounding_size=0.06", fc=CARD, ec=CARD, zorder=1))
    L = {}
    for name, z in (("topS", 2), ("botS", 2), ("topF", 3), ("botF", 3)):
        half = "u" if name.startswith("top") else "l"
        L[name] = {sg: axF.add_patch(Polygon([(0, 0)]*4, closed=True, fc=PAPER, ec="none", zorder=z)) for sg in HALF[half]}
    layers.append(L)
    axF.plot([ox + 0.01, ox + CW - 0.01], [YM, YM], color=BG, lw=1.8, zorder=6)     # hinge gap
fig.text(0.6245, 0.889, "doses", fontsize=14, ha="left", va="center")   # label for the sheet clock
def _draw(ci, layer, ch, scale):
    half = "u" if layer.startswith("top") else "l"
    for sg, p in layers[ci][layer].items():
        lit = sg in DIG[ch] and scale > 0.02
        p.set_visible(lit)
        if lit:
            x, y, w, h = RECTS[ci][(sg, half)]
            ys = [YM + (yy - YM) * scale for yy in (y, y, y + h, y + h)]
            p.set_xy(list(zip([x, x + w, x + w, x], ys)))
def set_flip(tf):
    n = min(int(np.floor(tf / tau + 1e-9)), nd); dtf = tf - n * tau
    new, old = f"{n:02d}", f"{max(n - 1, 0):02d}"
    flipping = n >= 1 and dtf < FLIP; p = dtf / FLIP if flipping else 1.0
    for ci in range(2):
        o, nw = old[ci], new[ci]
        if flipping and o != nw:
            _draw(ci, "topS", nw, 1); _draw(ci, "botS", o, 1)
            _draw(ci, "topF", o, max(0, 1 - 2 * p) if p < 0.5 else 0)       # old top sheet falls
            _draw(ci, "botF", nw, 0 if p < 0.5 else min(1, 2 * p - 1))      # new bottom sheet drops into place
        else:
            _draw(ci, "topS", nw, 1); _draw(ci, "botS", nw, 1); _draw(ci, "topF", nw, 0); _draw(ci, "botF", nw, 0)

# ---- digital watch (seven-segment LCD) above the time-concentration plot ----
axT = fig.add_axes([0.160, 0.858, 0.16, 0.075]); axT.axis("off"); axT.set(xlim=(0, 2.67), ylim=(0, 0.81))
axT.add_patch(plt.Rectangle((0.0, 0.18), 0.2, 0.45, fc="#4A5A60", ec="none"))      # straps
axT.add_patch(plt.Rectangle((2.47, 0.18), 0.2, 0.45, fc="#4A5A60", ec="none"))
axT.add_patch(FancyBboxPatch((0.18, 0.02), 2.31, 0.77, boxstyle="round,pad=0,rounding_size=0.12", fc="#22333B", ec="#22333B"))
axT.add_patch(FancyBboxPatch((0.28, 0.1), 2.11, 0.61, boxstyle="round,pad=0,rounding_size=0.06", fc="#CBD8C4", ec="#8FA08A", lw=1))
LCD_ON, LCD_OFF = "#18261F", "#B9C7B2"
SEG = {"a": (0, 1), "b": (1, 1), "c": (1, 0), "d": (0, -1), "e": (-1, 0), "f": (-1, 1), "g": (0, 0)}
DIG = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg",
       "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def _seg_poly(x0, y0, w, h, name, th=0.05, g=0.012, sh=0.12):
    rect = {"a": (g+th, h-th, w-2*g-2*th, th), "d": (g+th, 0, w-2*g-2*th, th), "g": (g+th, h/2-th/2, w-2*g-2*th, th),
            "b": (w-th, h/2+g, th, h/2-th/2-g-g), "c": (w-th, g+g, th, h/2-th/2-g-g),
            "f": (0, h/2+g, th, h/2-th/2-g-g), "e": (0, g+g, th, h/2-th/2-g-g)}[name]
    rx, ry, rw, rh = rect
    pts = [(rx, ry), (rx+rw, ry), (rx+rw, ry+rh), (rx, ry+rh)]
    return [(x0 + px + sh*(py), y0 + py) for px, py in pts]
DW, DH, DY = 0.2, 0.36, 0.2
DX = [0.5, 0.78, 1.2, 1.48]                                   # xx . xx
digit_polys = []
for x0 in DX:
    d = {}
    for nm in "abcdefg":
        p = Polygon(_seg_poly(x0, DY, DW, DH, nm), closed=True, fc=LCD_OFF, ec="none"); axT.add_patch(p); d[nm] = p
    digit_polys.append(d)
axT.add_patch(plt.Rectangle((1.1, DY), 0.05, 0.05, fc=LCD_ON, ec="none"))                 # decimal point
axT.text(0.34, 0.58, "t", fontsize=10, color=LCD_ON, ha="left", va="center")
axT.text(2.0, 0.28, "MTU", fontsize=11, color=LCD_ON, ha="left", va="center", weight="bold")
def set_lcd(t):
    txt4 = f"{t:05.2f}".replace(".", "")[-4:]
    for d, ch in zip(digit_polys, txt4):
        for nm, p in d.items(): p.set_facecolor(LCD_ON if nm in DIG[ch] else LCD_OFF)

# ---- analog stopwatch above the clock pane (one revolution = tau) ----
axW = fig.add_axes([0.4955, 0.852, 0.058, 0.085]); axW.set_aspect("equal"); axW.axis("off")
axW.set(xlim=(-1.45, 1.45), ylim=(-1.45, 1.45))
axW.add_patch(plt.Circle((0, 0), 1.0, fc="#FAFBF8", ec=INK, lw=1.6))
def _pt(frac, r): return r * np.sin(2*np.pi*frac), r * np.cos(2*np.pi*frac)   # clockwise from top
axW.plot([0, 0], [0.60, 1.0], color=INK, lw=4.2, solid_capstyle="butt", zorder=4)         # large tick: theta = tau
axW.text(0, 1.14, "τ", ha="center", va="bottom", fontsize=14)
for m in range(1, int(tau)):                                                    # small ticks every 1 MTU
    (x0, y0), (x1, y1) = _pt(m / tau, 0.74), _pt(m / tau, 1.0)     # all small ticks identical
    axW.plot([x0, x1], [y0, y1], color=INK, lw=2.4, solid_capstyle="butt", zorder=4)
hand, = axW.plot([0, 0], [0, 0.85], color=ORANGE, lw=2.2, solid_capstyle="round")
axW.plot([0], [0], "o", color=INK, ms=4)
fig.legend(handles=[plt.Line2D([], [], color=GREEN, lw=2.4, label="Continuous drug elimination"),
                    plt.Line2D([], [], color=ORANGE, lw=2.2, ls="--", label="Bolus jumps in concentration")],
           loc="center", bbox_to_anchor=(0.45, 0.455), ncol=2, frameon=False, fontsize=12 * 1.3)
fig.text(0.45, 0.395, "State variable, time, and parameter values", ha="center", fontsize=15 * 1.3)
rows = [["C", "Drug concentration", "0.5, 1, 2.5", "mg/L", "Initial states"],
        ["t, θ", "Total time or time since last dose", "0", "MTU", "Initial time / clock"],
        ["τ", "Dosing interval", "4", "MTU", "Tunable"],
        ["ΔC", "Concentration increment per dose", "1.4", "mg/L", "Tunable"],
        ["t½", "Elimination half-life", "2", "MTU", "Fixed"]]
tb = fig.add_axes([0.15, 0.185, 0.63, 0.2]); tb.axis("off")
t = tb.table(cellText=rows, colLabels=["Symbol", "Meaning", "Value*", "Units", "Role"], loc="center",
             cellLoc="left", colWidths=[0.09, 0.40, 0.15, 0.10, 0.26])
t.auto_set_font_size(False); t.set_fontsize(10.5 * 1.3); t.scale(1, 2.0)
for (r, c), cell in t.get_celld().items():
    cell.set_edgecolor("#DDE2E2"); cell.set_facecolor(HEAD if r == 0 else ROW[r-1])
    cell.get_text().set_color(INK)
t[(1, 2)].get_text().set_color("#777777")
fig.text(0.15, 0.17, "*For C, t, and the clock, values are initial values. Tunable values are the settings "
         "illustrated, not optimized values.", fontsize=8.5 * 1.3)
fig.text(0.45, 0.09, "Illustrative example; simulated data not patient data.", ha="center", fontsize=14 * 1.3)

# ---- make room below the panes: taller figure; lower elements placed by absolute distance from the top (inches) ----
SC = 1.3                                        # size factor for legend, table label, table, footnote, disclaimer (relative sizes kept)
FH0, FH = 10.8, FIGH
fig.set_size_inches(16.7, FH); s_ = FH0 / FH
def _top(y): return 1 - (1 - y) * s_
ABS = {"State variable": D_LAB, "*For C": D_FOOT, "Illustrative": D_DIS}
for ax_ in fig.axes:
    pp = ax_.get_position()
    if pp.y0 < 0.5: ax_.set_position([pp.x0, 1 - (D_TAB + pp.height * FH0) / FH, pp.width, pp.height * FH0 / FH])     # table axes
    else:
        y1 = _top(pp.y1); ax_.set_position([pp.x0, y1 - pp.height * s_, pp.width, pp.height * s_])
for tx_ in fig.texts:
    x_, y_ = tx_.get_position()
    d_ = next((v for k, v in ABS.items() if tx_.get_text().startswith(k)), None)
    tx_.set_position((x_, 1 - d_ / FH if d_ is not None else _top(y_)))
for lg_ in fig.legends:
    lg_.set_bbox_to_anchor((0.45, 1 - D_LEG / FH), transform=fig.transFigure)
fig.text(0.5, 1 - D_RM / FH, "Return maps to $C$ = 0.5 mg/L", ha="center", va="center", fontsize=17)   # label centered across the whole figure

# ---- time-concentration phase portrait (flow of dC/dt = -kC, no jumps), under the phase portrait and its return map ----
D_PT, D_PB = 6.70, 8.35                                               # top / bottom of the rectangle, inches from the top of the figure
_x0 = axC.get_position().x0; _x1 = axR.get_position().x1              # left edge = phase portrait, right edge = rightmost axis
axP = fig.add_axes([_x0, 1 - D_PB / FH, _x1 - _x0, (D_PB - D_PT) / FH]); axP.set_facecolor(BG)
axP.set(xlim=(0, 2), ylim=(0, 0.5), xticks=[0, 1, 2], xticklabels=["0", "1", "2"], yticks=[0, 0.5], yticklabels=["0", "0.5"])
axP.tick_params(labelsize=11, length=3)
for sp_ in axP.spines.values(): sp_.set_color(INK); sp_.set_linewidth(1.0)
STARTS = (0.0, 0.5, 1.0, 1.5)                                          # trajectories start on the upper edge (C = 0.5) at multiples of 0.5 MTU
for ts_ in STARTS:
    t_ = np.linspace(ts_, 2, 80); axP.plot(t_, 0.5 * np.exp(-k * (t_ - ts_)), color=GREY, lw=1.1, zorder=2)
axP.plot([0, 2], [0, 0], color="k", lw=1.4, zorder=4, clip_on=False)      # black trajectory at C = 0
from matplotlib.patches import Rectangle
_clip = Rectangle((0, -0.03), 2, 0.53, transform=axP.transData)          # keeps heads inside the rectangle
def _head(t0, c0, col, lw):                                              # arrowhead only: its tip sits on the trajectory, pointing along the flow
    eps = 0.05; dc = -k * c0
    an = axP.annotate("", xy=(t0, c0), xytext=(t0 - eps, c0 - dc * eps), annotation_clip=False, zorder=5,
                      arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=11, shrinkA=0, shrinkB=0))
    an.arrow_patch.set_clip_path(_clip)
for tt_ in (0.5, 1.0, 1.5, 2.0):                                         # heads aligned in vertical columns at multiples of 0.5 MTU
    for ts_ in STARTS:
        if tt_ > ts_: _head(tt_, 0.5 * np.exp(-k * (tt_ - ts_)), GREY, 1.1)
    _head(tt_, 0.0, "k", 1.4)
axP.set_xlabel("Time-Concentration\nPhase Portrait", fontsize=15, labelpad=6)

# ---- clock return map, lined up under the clock pane: fires when the clock reaches theta = t_1/2 ----
pb_ = axB.get_position()
axE = fig.add_axes([pb_.x0, pb_.y0 - 0.80 / FH - 0.50 / FH, pb_.width, 0.50 / FH]); axE.set_facecolor(BG)
axE.set(xlim=axB.get_xlim(), ylim=(0, 1), yticks=[])
for sp_ in ("top", "right", "left"): axE.spines[sp_].set_visible(False)
axE.spines["bottom"].set_color("k"); axE.spines["bottom"].set_linewidth(1.6)      # horizontal axis line on the clock return map
axE.set_xticks([0, 1.0, TSTAR, tau]); axE.set_xticklabels(["0", "1 MTU", r"$t_{1/2}$", "τ"])   # labeled as on the clock pane
axE.tick_params(axis="x", labelsize=TKS, length=4, width=1.0, color="k")
axE.axvline(TSTAR, **GSTYLE)
axE.text(TSTAR + 0.08, 0.97, "2 MTU", fontsize=12, ha="left", va="top", color=INK, zorder=6)   # same label as on panes 1 and 2
EFADE = tau                                                          # MTU: clock-dot lifetime
tE = list(tcs)                                                      # dots flash when C reaches LEVEL, at the clock angle theta of that moment
thE = [tc - np.floor(tc / tau + 1e-9) * tau for tc in tE]
numsE = [axE.text(th_ + 0.17, 0.14, str(i + 1), color=INK, fontsize=11, ha="left", va="center", alpha=0) for i, th_ in enumerate(thE)]   # return counter
dotsE = [(te, axE.plot([th_], [0], "o", color=GREEN, ms=HEAD_MS, mew=0, alpha=0, clip_on=False, zorder=6)[0]) for te, th_ in zip(tE, thE)]

# ---- time return map, lined up under the time-concentration pane: green trajectory returns to C = LEVEL ----
pa_ = axA.get_position()
axG = fig.add_axes([pa_.x0, pa_.y0 - 0.80 / FH - 0.50 / FH, pa_.width, 0.50 / FH]); axG.set_facecolor(BG)
axG.set(xlim=axA.get_xlim(), ylim=(0, 1), yticks=[])
for sp_ in ("top", "right", "left"): axG.spines[sp_].set_visible(False)
axG.spines["bottom"].set_color("k"); axG.spines["bottom"].set_linewidth(1.6)      # horizontal axis line on the time return map
axG.set_xticks([0, 1.0, TSTAR, tau, 2*tau, 3*tau]); axG.set_xticklabels(["0", "1 MTU", r"$t_{1/2}$", "τ", "2τ", "3τ"])
axG.tick_params(axis="x", labelsize=TKS, length=4, width=1.0, color="k")
axG.axvline(TSTAR, **GSTYLE)
numsG = [axG.text(tc + 0.17, 0.14, str(i + 1), color=INK, fontsize=11, ha="left", va="center", alpha=0) for i, tc in enumerate(tcs)]
dotsG = [(tc, axG.plot([tc], [0], "o", color=GREEN, ms=HEAD_MS, mew=0, alpha=0, clip_on=False, zorder=6)[0]) for tc in tcs]

done = []
PLATEAU = 0.0                                    # MTU: dot stays fully saturated this long before it starts to fade
def _alpha(tD, tc, fade, tnext=None):            # fully opaque on its first frame; a later return restarts the dot
    tq = np.ceil(tc / dt - 1e-9) * dt
    if tD < tq - 1e-9: return 0.0
    if tnext is not None and tD >= np.ceil(tnext / dt - 1e-9) * dt - 1e-9: return 0.0     # superseded by the next return (same spot)
    age = tD - tq
    return 1.0 if age <= PLATEAU else max(0.0, 1 - (age - PLATEAU) / fade)
_nx = lambda L, q: L[q + 1] if q + 1 < len(L) else None
def update(f):
    f_raw = f; f = min(f, nfr)
    t = f * dt; m = ts <= t + 1e-9; n = int(np.floor(t / tau + 1e-9))
    for i in range(3):
        c, th = S[i]
        lnA[i].set_data(ts[m], SA[i][m])
        lo = max(t - TRAIL, n * tau); w = (ts >= lo) & m
        xs, ys, tt = th[w], c[w], ts[w]
        segs = np.stack([np.c_[xs[:-1], ys[:-1]], np.c_[xs[1:], ys[1:]]], axis=1) if len(xs) > 1 else []
        a = np.clip(1 - (t - tt[1:]) / TRAIL, 0, 1) if len(xs) > 1 else []
        lnB[i].set_segments(segs); lnB[i].set_color([to_rgba(cols[i], ai) for ai in a])
        cn, thn = traj(C0[i], t)
        dA[i].set_data([t], [cn]); dB[i].set_data([thn], [cn])
        if i == REF:
            dC_dot.set_data([0], [cn])
            ages = [t - tc for tc in tcs if t >= tc]
            tD = f_raw * dt                                   # dots and numbers keep fading during the end hold
            tl_ = [tc for tc, _ in dotsD]
            al = [_alpha(tD, tc, GFADE if q_ < NG else RFADE, _nx(tl_, q_)) for q_, (tc, _) in enumerate(dotsD)]
            for (tc, dot), a_ in zip(dotsD, al): dot.set_alpha(a_)
            for tn_, dN_ in dotsN: dN_.set_alpha(_alpha(tD, tn_, EFADE))
            for q_, (te_, dE_) in enumerate(dotsE): dE_.set_alpha(_alpha(tD, te_, EFADE)); numsE[q_].set_alpha(_alpha(tD, te_, EFADE))
            for (tg_, dG_), nG_ in zip(dotsG, numsG):
                dG_.set_alpha(_alpha(tD, tg_, RFADE)); nG_.set_alpha(_alpha(tD, tg_, RFADE))
            for (g, r), dk in zip(PAIRS, darkD): dk.set_alpha(min(al[g], al[r]))   # dark green only while both are visible
            for q, (tc_, dR_) in enumerate(dotsR): dR_.set_alpha(_alpha(tD, tc_, RFADE, _nx(tcs, q)))
            for q, (tc, tx) in enumerate(zip(tcs, nums)):
                tx.set_alpha(_alpha(tD, tc, RFADE, _nx(tcs, q)))                # counter fades together with its dot
    while len(done) < n:
        tj = (len(done) + 1) * tau
        for i in (REF,):                              # only the green trajectory's jump is marked
            cm, _ = traj(C0[i], tj - 1e-9)
            r = i == REF
            axA.plot([tj, tj], [cm, cm + dC], color=ORANGE if r else GREY, ls="--", lw=1.9 if r else 1.0)
        cm, _ = traj(C0[REF], tj - 1e-9)
        axA.text(tj + 0.12, cm + dC/2, "ΔC", color=ORANGE, fontsize=14)
        done.append(tj)
    hx, hy = _pt((t - n * tau) / tau, 0.85); hand.set_data([0, hx], [0, hy])
    set_lcd(t); set_flip(f_raw * dt)

ani = FuncAnimation(fig, update, frames=nfr + 1 + HOLD, interval=80)
ani.save("output/elimination_runnable_v67.gif", writer=PillowWriter(fps=12), dpi=60)
update(nfr + HOLD); fig.savefig("output/elimination_runnable_v67_last_frame.png", dpi=70)
