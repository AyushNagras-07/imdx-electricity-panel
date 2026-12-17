import json
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from src.config import docs_dir, outputs_dir


def load_font(size: int, bold: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_source_lineage(out_path: Path) -> None:
    s = 2
    w, h = 1500 * s, 820 * s
    img = Image.new("RGB", (w, h), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    def f(sz: int, bold: bool = False):
        return load_font(sz * s, bold=bold)

    def txt(x, y, text, sz, col, bold=False, anchor="la"):
        draw.text((x * s, y * s), text, font=f(sz, bold), fill=col, anchor=anchor)

    def box(x1, y1, x2, y2, fill, outline, r=12, lw=2):
        draw.rounded_rectangle([x1 * s, y1 * s, x2 * s, y2 * s], radius=r * s, fill=fill, outline=outline, width=lw * s)

    def arrow(pts, col, lw=2.2):
        s_pts = [(p[0] * s, p[1] * s) for p in pts]
        for i in range(len(s_pts) - 1):
            draw.line([s_pts[i], s_pts[i + 1]], fill=col, width=int(lw * s))
        p1, p2 = s_pts[-2], s_pts[-1]
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        ah, aw = 8 * s, 4.5 * s
        draw.polygon([p2, (p2[0] - ux * ah + px * aw, p2[1] - uy * ah + py * aw), (p2[0] - ux * ah - px * aw, p2[1] - uy * ah - py * aw)], fill=col)

    txt(40, 32, "Source Lineage & Independence Audit", 25, (15, 23, 42), bold=True)
    txt(40, 66, "Only independent source clusters count toward uncertainty bounds; OWID (Ember copy) and EI (restricted) are excluded from panel aggregation.", 13.5, (71, 85, 105))
    draw.line([(40 * s, 96 * s), (1460 * s, 96 * s)], fill=(226, 232, 240), width=2 * s)

    # Column 1: primary national & regional reporters
    box(40, 120, 370, 770, (241, 245, 249), (203, 213, 225), r=14)
    txt(60, 140, "1. PRIMARY NATIONAL / REGIONAL SOURCES", 11.5, (71, 85, 105), bold=True)
    primaries = [
        ("US EIA-923 / Form 860", "Net generation + pumped hydro (USA)"),
        ("Eurostat / ENTSO-E", "DEU, GBR, POL, TUR gross & net"),
        ("India CEA (Apr-Mar FY)", "Utilities + ~200 TWh captive"),
        ("China NBS & CEC", "Gross output (UNSD own-use = 0)"),
        ("Brazil EPE / Itaipu", "50/50 binational hydro + bagasse"),
        ("Mexico SENER / CFE", "Fuel oil vs private IPP gas splits"),
        ("Nigeria NERC / NBS", "Grid gas vs 016C autoproducers"),
        ("StatsSA / Eskom / EVN", "ZAF rooftop solar & VNM hydro/coal"),
    ]
    for i, (title, sub) in enumerate(primaries):
        cy = 178 + i * 72
        box(60, cy, 350, cy + 56, (255, 255, 255), (148, 163, 184), r=8, lw=1)
        txt(74, cy + 12, title, 12.5, (15, 23, 42), bold=True)
        txt(74, cy + 33, sub, 10.5, (100, 116, 139))

    # Column 2: 3 distribution databases + dependency links
    box(430, 120, 960, 770, (239, 246, 255), (147, 197, 253), r=14)
    txt(450, 140, "2. INGESTED PUBLIC COMPILATIONS (WITH DEPENDENCY LINKS)", 11.5, (29, 78, 216), bold=True)

    # UNSD
    box(455, 178, 935, 342, (255, 255, 255), (2, 132, 199), r=12, lw=2)
    txt(478, 198, "UNSD Energy Statistics (DF_UNDATA_ENERGY)", 16, (15, 23, 42), bold=True)
    txt(478, 222, "Licence: UNdata Free Reuse with Citation  |  Units: GWh -> TWh", 12, (3, 105, 161), bold=True)
    txt(478, 250, "• Collects UN Annual Questionnaires (Gross 01, Net 019, Autoproducer 016C)", 11.5, (51, 65, 85))
    txt(478, 272, "• Flags Secretariat estimates via OBS_STATUS = 'E' (e.g., VNM 2019, ZAF 2023)", 11.5, (51, 65, 85))
    txt(478, 294, "• Note: 01BS (bagasse) sits inside 01SBF; 01CR (crude oil) burned in JPN 2011-15", 11.5, (51, 65, 85))

    # EIA
    box(455, 372, 935, 536, (255, 255, 255), (37, 99, 235), r=12, lw=2)
    txt(478, 392, "U.S. EIA International Bulk (INTL.zip)", 16, (15, 23, 42), bold=True)
    txt(478, 416, "Licence: U.S. Govt Public Domain (17 U.S.C. 105)  |  Units: BKWh = TWh", 12, (29, 78, 216), bold=True)
    txt(478, 444, "• Independent U.S. DOE compilation reported on Net Generation basis", 11.5, (51, 65, 85))
    txt(478, 466, "• Conditional UNSD net->gross applied only where EIA actually aligns with Net", 11.5, (51, 65, 85))
    txt(478, 488, "• Omits NGA off-grid diesel; UKR 2023-2024 available (~103-108 TWh estimates)", 11.5, (51, 65, 85))

    # Ember
    box(455, 566, 935, 742, (255, 255, 255), (15, 118, 110), r=12, lw=2)
    txt(478, 586, "Ember Yearly Electricity Data (Dec 2026 release)", 16, (15, 23, 42), bold=True)
    txt(478, 610, "Licence: CC BY 4.0  |  Units: TWh (Gross primary, EXCEPT USA Net)", 12, (15, 118, 110), bold=True)
    txt(478, 638, "• Composite aggregator: Eurostat (EU), national grids (IND/CHN/BRA), & EIA", 11.5, (51, 65, 85))
    txt(478, 660, "• Directly echoes EIA for USA, VEN (2010-22), NGA (2010-20), COD, ETH, PRY", 11.5, (180, 83, 9), bold=True)
    txt(478, 682, "• Missing UKR 2023-2024 (security telemetry halt); ZAF rooftop PV proxy included", 11.5, (51, 65, 85))
    txt(478, 704, "• Classifies coal-derived gases (01MG) under Coal rather than Gas", 11.5, (51, 65, 85))

    # Dependency arrow inside Col 2: EIA -> Ember
    arrow([(695, 536), (695, 564)], (217, 119, 6), lw=2.5)
    box(704, 540, 916, 560, (254, 243, 199), (245, 158, 11), r=5, lw=1)
    txt(810, 550, "Non-independent feed (USA, VEN, NGA)", 10, (146, 64, 14), bold=True, anchor="mm")

    # Arrows Col 1 -> Col 2
    for y_src, y_dst in [(206, 240), (278, 280), (422, 440), (566, 630), (638, 680)]:
        arrow([(350, y_src), (450, y_dst)], (71, 85, 105), lw=2)

    # Column 3: Excluded traps + final panel
    # Excluded / Audit Box
    box(1020, 120, 1460, 440, (255, 241, 242), (220, 38, 38), r=14, lw=2)
    txt(1040, 140, "3. NON-INDEPENDENT & EXCLUDED SOURCES", 11.5, (153, 27, 27), bold=True)

    box(1040, 178, 1440, 300, (255, 255, 255), (220, 38, 38), r=10, lw=1)
    txt(1060, 196, "Our World in Data (owid_energy_audit.csv)", 14, (153, 27, 27), bold=True)
    txt(1060, 218, "Weight in panel.csv: 0 (EXCLUDED)", 11.5, (220, 38, 38), bold=True)
    txt(1060, 244, "• Codebook cites Ember (2026) on electricity cols", 11, (51, 65, 85))
    txt(1060, 264, "• 80-93% exact row match to Ember (vintage diff only)", 11, (51, 65, 85))

    box(1040, 316, 1440, 422, (255, 255, 255), (220, 38, 38), r=10, lw=1)
    txt(1060, 334, "Energy Institute Statistical Review", 14, (153, 27, 27), bold=True)
    txt(1060, 356, "Excluded from Redistribution (Q5 Licence Cost)", 11.5, (220, 38, 38), bold=True)
    txt(1060, 382, "• Gated download + restrictive table/Platts terms", 11, (51, 65, 85))

    # Arrow Ember -> OWID
    arrow([(935, 650), (990, 650), (990, 240), (1035, 240)], (220, 38, 38), lw=2.2)

    # Final Reconciled Output Box
    box(1020, 474, 1460, 770, (240, 253, 250), (13, 148, 136), r=14, lw=2)
    txt(1040, 494, "4. RECONCILED OUTPUT (LICENCE-CLEAN)", 11.5, (15, 118, 110), bold=True)

    box(1040, 526, 1440, 654, (255, 255, 255), (15, 118, 110), r=12, lw=2)
    txt(1240, 552, "panel.csv (2,100 rows)", 17, (15, 23, 42), bold=True, anchor="mm")
    txt(1240, 578, "20 countries x 2010-2024 x 7 source types", 12, (15, 118, 110), bold=True, anchor="mm")
    txt(1240, 606, "Independent-cluster quality-weighted median", 11.5, (51, 65, 85), anchor="mm")
    txt(1240, 628, "Single-cluster rows flagged + +/-12-15% band", 11.5, (51, 65, 85), anchor="mm")

    box(1040, 674, 1440, 750, (255, 255, 255), (148, 163, 184), r=10, lw=1)
    txt(1240, 696, "Bonus Sanity Check: World Bank SP.POP.TOTL", 12.5, (15, 23, 42), bold=True, anchor="mm")
    txt(1240, 720, "Verifies kWh/capita scale & flags PRY Itaipu distortion", 11, (71, 85, 105), anchor="mm")

    # Arrows Col 2 -> panel.csv
    arrow([(935, 260), (972, 260), (972, 560), (1035, 560)], (15, 118, 110), lw=2.2)
    arrow([(935, 454), (962, 454), (962, 585), (1035, 585)], (15, 118, 110), lw=2.2)
    arrow([(935, 625), (1010, 625), (1010, 610), (1035, 610)], (15, 118, 110), lw=2.2)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((1500, 820), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)


def draw_discrepancy_and_q7(out_path: Path) -> None:
    disc = pd.read_csv(outputs_dir / "discrepancy_ranked.csv").head(10)
    q7 = json.loads((outputs_dir / "q7_answers.json").read_text(encoding="utf-8"))

    s = 2
    w, h = 1520 * s, 760 * s
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    def f(sz: int, bold: bool = False):
        return load_font(sz * s, bold=bold)

    def txt(x, y, text, sz, col, bold=False, anchor="la"):
        draw.text((x * s, y * s), text, font=f(sz, bold), fill=col, anchor=anchor)

    def rect(x1, y1, x2, y2, fill=None, outline=None, r=0, lw=1):
        box = [x1 * s, y1 * s, x2 * s, y2 * s]
        if r > 0:
            draw.rounded_rectangle(box, radius=r * s, fill=fill, outline=outline, width=lw * s if outline else 0)
        else:
            draw.rectangle(box, fill=fill, outline=outline, width=lw * s if outline else 0)

    txt(44, 30, "Cross-Source Discrepancies & Source-Sensitive Findings", 24, (15, 23, 42), bold=True)
    txt(44, 62, "Post-harmonisation fuel disagreement peaks in VEN, MEX, VNM & NGA; source choice flips #5 in Q7(a) clean-growth ranking.", 14, (71, 85, 105))
    draw.line([(44 * s, 92 * s), (1476 * s, 92 * s)], fill=(226, 232, 240), width=2 * s)

    # Panel A: Top 10 Discrepancies (Fuel L1 %)
    rect(44, 112, 770, 690, fill=(248, 250, 252), outline=(226, 232, 240), r=12)
    txt(66, 134, "A. Top 10 Country-Year Discrepancies (Post-Harmonisation)", 16.5, (15, 23, 42), bold=True)
    txt(66, 158, "Sum of fuel-level max-min spreads as % of country-year total generation", 12, (100, 116, 139))

    bar_x0 = 186
    bar_w = 340
    max_pct = 42.0
    cause_colors = {
        "VEN": ((185, 28, 28), "Data collapse"),
        "MEX": ((2, 132, 199), "Fuel-oil vs gas"),
        "VNM": ((217, 119, 6), "UNSD est. 'E'"),
        "NGA": ((15, 118, 110), "Autoproducers"),
    }

    for i, row in disc.iterrows():
        cy = 198 + i * 44
        iso = str(row["country_iso3"])
        yr = int(row["year"])
        pct = float(row["fuel_l1_pct"])
        twh = float(row["fuel_l1_twh"])
        col, tag = cause_colors.get(iso, ((71, 85, 105), "Other"))

        txt(bar_x0 - 12, cy + 14, f"{iso} {yr}", 12.5, (15, 23, 42), bold=True, anchor="rm")
        rect(bar_x0, cy + 2, bar_x0 + bar_w, cy + 28, fill=(226, 232, 240), r=5)
        bw = (pct / max_pct) * bar_w
        rect(bar_x0, cy + 2, bar_x0 + bw, cy + 28, fill=col, r=5)
        txt(bar_x0 + bw + 8, cy + 15, f"{pct:.1f}% ({twh:.1f} TWh) · {tag}", 11, (30, 41, 59), bold=(i < 3), anchor="lm")

    axis_y = 644
    draw.line([(bar_x0 * s, axis_y * s), ((bar_x0 + bar_w) * s, axis_y * s)], fill=(148, 163, 184), width=s)
    for t in [0, 10, 20, 30, 40]:
        tx = bar_x0 + (t / max_pct) * bar_w
        draw.line([(tx * s, axis_y * s), (tx * s, (axis_y + 5) * s)], fill=(148, 163, 184), width=s)
        txt(tx, axis_y + 16, f"{t}%", 10.5, (100, 116, 139), anchor="ma")

    # Panel B: Q7(a) Solar+Wind Share Growth by Source (2015-2023)
    rect(794, 112, 1476, 690, fill=(248, 250, 252), outline=(226, 232, 240), r=12)
    txt(818, 134, "B. Q7(a): Solar + Wind Share Growth (2015-2023)", 16.5, (15, 23, 42), bold=True)
    txt(818, 158, "Top 4 hold across all sources, while #5 flips between VNM (Ember) and POL (EIA/UNSD)", 12, (100, 116, 139))

    src_data = q7["q7a_solar_wind_growth_2015_2023"]
    src_colors = {"ember": (15, 118, 110), "eia_harmonised": (37, 99, 235), "unsd": (217, 119, 6)}
    src_names = {"ember": "Ember", "eia_harmonised": "EIA (harm.)", "unsd": "UNSD"}

    # Legend
    lx = 820
    for sk in ["ember", "eia_harmonised", "unsd"]:
        rect(lx, 186, lx + 14, 200, fill=src_colors[sk], r=3)
        txt(lx + 20, 193, src_names[sk], 11.5, (30, 41, 59), bold=True, anchor="lm")
        lx += 125

    top6 = ["DEU", "AUS", "GBR", "BRA", "VNM", "POL"]
    val_lookup = {sk: {d["iso3"]: d["pp_change"] for d in src_data[sk]} for sk in ["ember", "eia_harmonised", "unsd"]}

    bx0 = 900
    bw_max = 460
    max_pp = 25.0
    for idx, iso in enumerate(top6):
        gy = 230 + idx * 70
        highlight = iso in ("VNM", "POL")
        if highlight:
            rect(812, gy - 4, 1456, gy + 54, fill=(254, 249, 195), outline=(250, 204, 21), r=8)
        txt(bx0 - 14, gy + 24, iso, 14, (15, 23, 42), bold=True, anchor="rm")
        for s_i, sk in enumerate(["ember", "eia_harmonised", "unsd"]):
            by = gy + s_i * 16
            val = val_lookup[sk][iso]
            bw = (val / max_pp) * bw_max
            rect(bx0, by, bx0 + bw, by + 13, fill=src_colors[sk], r=3)
            txt(bx0 + bw + 6, by + 6.5, f"+{val:.2f} pp", 10, (30, 41, 59), anchor="lm")

    draw.line([(bx0 * s, 650 * s), ((bx0 + bw_max) * s, 650 * s)], fill=(148, 163, 184), width=s)
    for t in [0, 5, 10, 15, 20, 25]:
        tx = bx0 + (t / max_pp) * bw_max
        draw.line([(tx * s, 650 * s), (tx * s, 655 * s)], fill=(148, 163, 184), width=s)
        txt(tx, 666, f"+{t} pp", 10.5, (100, 116, 139), anchor="ma")

    txt(44, 718, "Note: USA's raw 200-264 TWh gap vanishes after conditional gross/net harmonisation; remaining gaps reflect real reporting & classification differences.", 11.5, (100, 116, 139))
    img.resize((1520, 760), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)


if __name__ == "__main__":
    draw_source_lineage(docs_dir / "source_lineage.png")
    draw_discrepancy_and_q7(outputs_dir / "fig_discrepancy_and_q7.png")
    print("generated charts in docs/ and outputs/")
