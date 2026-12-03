"""Generate 300-DPI charts and the clean, non-overlapping 10-slide ResQ presentation (.pptx).

Usage:
    python docs/submission/slides/build_pptx.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
DIAGRAMS = HERE.parent / "diagrams" / "png"
OUT_PPTX = HERE / "resq-presentation.pptx"

# Brand Palette aligned with frontend/public/logo.svg
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
SURFACE_SUBTLE = RGBColor(0xF1, 0xF5, 0xF9)
NAVY = RGBColor(0x0F, 0x17, 0x2A)
RESQ_BLUE = RGBColor(0x0C, 0x4A, 0x75)
CYAN_ACCENT = RGBColor(0x02, 0x84, 0xC7)
SKY_LIGHT = RGBColor(0xE0, 0xF2, 0xFE)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_LIGHT = RGBColor(0xCC, 0xFB, 0xF1)
ALERT_RED = RGBColor(0xDC, 0x26, 0x26)
RED_LIGHT = RGBColor(0xFE, 0xE2, 0xE2)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_LIGHT = RGBColor(0xFE, 0xF3, 0xC7)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
INK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Segoe UI"
SLIDE_W = 13.333
SLIDE_H = 7.5
BODY_TOP = 1.15
BODY_BOTTOM = 6.96


def generate_charts() -> tuple[Path, Path]:
    """Create crisp 300-DPI PNG charts embedded in both LaTeX Beamer and PPTX."""
    ASSETS.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"

    # Chart 1: Mutation score progression (S7 left)
    fig, ax = plt.subplots(figsize=(5.4, 2.35), dpi=300)
    phases = ["Baseline", "Intermediate", "Final"]
    scores = [64.2, 75.0, 84.7]
    colors = ["#0F766E", "#0C4A75", "#D97706"]
    bars = ax.bar(phases, scores, width=0.48, color=colors, zorder=3)
    ax.axhline(84.7, color="#0F172A", linestyle="--", linewidth=1.1, zorder=2)
    ax.text(
        0.02,
        88.5,
        "Final: 84.7% (3,205 killed + 1 timeout / 3,787 mutants)",
        fontsize=8.2,
        fontweight="bold",
        color="#0F172A",
    )
    for bar, val in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val - 9.0,
            f"{val:.1f}%",
            ha="center",
            va="top",
            color="white",
            fontsize=9.5,
            fontweight="bold",
        )
    ax.set_ylim(0, 102)
    ax.set_ylabel("Mutation Score (%)", fontsize=8.5, color="#334155")
    ax.grid(axis="y", linestyle=":", alpha=0.45, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8.5, colors="#334155")
    fig.tight_layout(pad=0.5)
    mut_path = ASSETS / "mutation_chart.png"
    fig.savefig(mut_path, dpi=300, facecolor="white")
    plt.close(fig)

    # Chart 2: NFR Latency comparison (k6 before/after + JMeter live)
    fig, ax = plt.subplots(figsize=(5.6, 2.35), dpi=300)
    labels = [
        "k6 Spike (300 VUs)\nAfter Optimisations",
        "k6 Spike (300 VUs)\nBefore Fixes",
        "JMeter Live 15-min\nEndurance (Avg)",
        "JMeter Live Load\n10 Users (Avg)",
    ]
    vals = [20.1, 423.6, 486.0, 499.0]
    colors = ["#0F766E", "#DC2626", "#0C4A75", "#0284C7"]
    y_pos = list(range(len(labels)))
    bars = ax.barh(y_pos, vals, height=0.56, color=colors, zorder=3)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=8.0, color="#334155")
    ax.invert_yaxis()
    ax.set_xlim(0, 620)
    ax.set_xlabel("Latency (ms) — lower is faster", fontsize=8.5, color="#334155")
    for bar, val in zip(bars, vals):
        label_txt = f"{val:.1f} ms" if val < 100 or val == 423.6 else f"{int(val)} ms"
        ax.text(
            val + 10,
            bar.get_y() + bar.get_height() / 2,
            label_txt,
            va="center",
            ha="left",
            fontsize=8.3,
            fontweight="bold",
            color="#0F172A",
        )
    ax.grid(axis="x", linestyle=":", alpha=0.45, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8.2, colors="#334155")
    fig.tight_layout(pad=0.5)
    lat_path = ASSETS / "latency_chart.png"
    fig.savefig(lat_path, dpi=300, facecolor="white")
    plt.close(fig)
    return mut_path, lat_path


def _load_pil_font(pt: float, bold: bool = False) -> ImageFont.FreeTypeFont:
    px = max(8, int(round(pt * 96 / 72)))
    win_regular = Path("C:/Windows/Fonts/segoeui.ttf")
    win_bold = Path("C:/Windows/Fonts/segoeuib.ttf")
    try:
        path = win_bold if bold and win_bold.exists() else win_regular
        if path.exists():
            return ImageFont.truetype(str(path), size=px)
    except OSError:
        pass
    return ImageFont.load_default()


def estimate_text_height_inches(
    paragraphs: list[tuple[str, float, bool, float]],
    box_width_in: float,
    margin_lr_in: float = 0.24,
    margin_tb_in: float = 0.14,
) -> float:
    """Estimate wrapped text height in inches with a conservative +8% wrap margin."""
    avail_px = max(30.0, (box_width_in - margin_lr_in) * 96.0)
    total_px = margin_tb_in * 96.0
    for text, pt, bold, space_after_pt in paragraphs:
        font = _load_pil_font(pt, bold=bold)
        line_h_px = (pt * 1.24) * (96.0 / 72.0)
        sublines = text.split("\n") if text else [""]
        wrapped_count = 0
        for sub in sublines:
            words = sub.split(" ")
            if not words:
                wrapped_count += 1
                continue
            cur = ""
            lines_here = 1
            for w in words:
                cand = f"{cur} {w}".strip()
                w_px = font.getlength(cand) * 1.03
                if cur and w_px > avail_px:
                    lines_here += 1
                    cur = w
                else:
                    cur = cand
            wrapped_count += lines_here
        total_px += wrapped_count * line_h_px + (space_after_pt * 96.0 / 72.0)
    return total_px / 96.0


def set_bg(slide, color: RGBColor = BG_LIGHT) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_chrome(
    slide,
    kicker: str,
    title: str,
    subtitle: str,
    slide_num: str,
) -> None:
    """Add consistent header banner, accent bars, and non-overlapping footer."""
    # Top dual-tone ribbon (ResQ Deep Blue + Alert Red)
    r1 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10.0), Inches(0.06))
    r1.fill.solid()
    r1.fill.fore_color.rgb = RESQ_BLUE
    r1.line.fill.background()

    r2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.0), Inches(0), Inches(3.333), Inches(0.06))
    r2.fill.solid()
    r2.fill.fore_color.rgb = ALERT_RED
    r2.line.fill.background()

    # Unified single header textbox (no sibling vertical overlap possible)
    hdr = slide.shapes.add_textbox(Inches(0.50), Inches(0.12), Inches(12.33), Inches(0.88))
    tf = hdr.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0)
    tf.margin_top = tf.margin_bottom = Inches(0)

    p0 = tf.paragraphs[0]
    p0.text = kicker.upper()
    p0.font.name = FONT
    p0.font.size = Pt(8.5)
    p0.font.bold = True
    p0.font.color.rgb = TEAL
    p0.space_after = Pt(1)

    p1 = tf.add_paragraph()
    p1.text = title
    p1.font.name = FONT
    p1.font.size = Pt(20)
    p1.font.bold = True
    p1.font.color.rgb = NAVY
    p1.space_after = Pt(1)

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = FONT
        p2.font.size = Pt(9.8)
        p2.font.color.rgb = MUTED

    # Subtle header divider line
    h_div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.50), Inches(1.04), Inches(12.33), Inches(0.015))
    h_div.fill.solid()
    h_div.fill.fore_color.rgb = BORDER_GRAY
    h_div.line.fill.background()

    # Footer divider + caption + pill
    f_div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.50), Inches(7.06), Inches(12.33), Inches(0.012))
    f_div.fill.solid()
    f_div.fill.fore_color.rgb = BORDER_GRAY
    f_div.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.50), Inches(7.10), Inches(11.30), Inches(0.30))
    ft_tf = ft.text_frame
    ft_tf.margin_left = ft_tf.margin_top = Inches(0)
    fp = ft_tf.paragraphs[0]
    fp.text = "ResQ · Disaster Response Coordination Hub (Gujarat) · IT314 Software Engineering · Group 30"
    fp.font.name = FONT
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = MUTED

    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(12.18), Inches(7.11), Inches(0.65), Inches(0.27)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = RESQ_BLUE
    badge.line.fill.background()
    btf = badge.text_frame
    btf.margin_left = btf.margin_right = Inches(0.02)
    btf.margin_top = btf.margin_bottom = Inches(0.02)
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.text = slide_num
    bp.font.name = FONT
    bp.font.size = Pt(9.0)
    bp.font.bold = True
    bp.font.color.rgb = WHITE


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    fill: RGBColor = CARD_BG,
    border: RGBColor = BORDER_GRAY,
    accent: RGBColor | None = RESQ_BLUE,
    paras: list[tuple[str, float, bool, RGBColor, float]] | None = None,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    margin_lr: float = 0.14,
    margin_tb: float = 0.08,
    fit_registry: list[dict] | None = None,
    label: str = "card",
):
    """Add a rounded card whose text lives directly inside its own frame (zero text-box overlap)."""
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(0.85)

    if accent is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(left + 0.01),
            Inches(top + 0.06),
            Inches(0.055),
            Inches(max(0.12, height - 0.12)),
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        strip._is_decor = True  # type: ignore[attr-defined]

    if paras:
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = valign
        tf.margin_left = Inches(margin_lr + (0.04 if accent is not None else 0.0))
        tf.margin_right = Inches(margin_lr)
        tf.margin_top = Inches(margin_tb)
        tf.margin_bottom = Inches(margin_tb)
        for idx, (text, pt, bold, color, space_after) in enumerate(paras):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.LEFT
            p.space_after = Pt(space_after)
            run = p.add_run()
            run.text = text
            run.font.name = FONT
            run.font.size = Pt(pt)
            run.font.bold = bold
            run.font.color.rgb = color

        if fit_registry is not None:
            est_h = estimate_text_height_inches(
                [(t, pt, b, sa) for t, pt, b, _, sa in paras],
                width,
                margin_lr_in=margin_lr * 2 + (0.04 if accent is not None else 0.0),
                margin_tb_in=margin_tb * 2,
            )
            fit_registry.append(
                {
                    "label": label,
                    "left": left,
                    "top": top,
                    "width": width,
                    "height": height,
                    "est_h": est_h,
                }
            )
    return box


def add_pill_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    fill: RGBColor = CARD_BG,
    border: RGBColor = BORDER_GRAY,
    paras: list[tuple[str, float, bool, RGBColor, float]],
    align: PP_ALIGN = PP_ALIGN.CENTER,
    fit_registry: list[dict] | None = None,
    label: str = "pill",
):
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    box.adjustments[0] = 0.05
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    box.line.color.rgb = border
    box.line.width = Pt(0.85)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.10)
    tf.margin_top = tf.margin_bottom = Inches(0.06)
    for idx, (text, pt, bold, color, sa) in enumerate(paras):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(sa)
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(pt)
        r.font.bold = bold
        r.font.color.rgb = color
    if fit_registry is not None:
        est_h = estimate_text_height_inches(
            [(t, pt, b, sa) for t, pt, b, _, sa in paras],
            width,
            margin_lr_in=0.20,
            margin_tb_in=0.12,
        )
        fit_registry.append(
            {
                "label": label,
                "left": left,
                "top": top,
                "width": width,
                "height": height,
                "est_h": est_h,
            }
        )
    return box


def style_table_cell(
    cell,
    text: str,
    *,
    pt: float = 9.0,
    bold: bool = False,
    color: RGBColor = INK,
    bg: RGBColor = CARD_BG,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(pt)
    r.font.bold = bold
    r.font.color.rgb = color


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    """Place image preserving aspect ratio centered inside [left, top, max_w, max_h]."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def validate_layout(records: list[tuple[str, list[dict]]]) -> None:
    """Fail fast if any card overflows text or overlaps sibling cards on the same slide."""
    errors: list[str] = []
    for slide_tag, items in records:
        # 1) Text fit + vertical safe zone checks
        for it in items:
            if it["top"] < BODY_TOP - 0.02:
                errors.append(f"[{slide_tag}] {it['label']} enters header band (top={it['top']:.2f})")
            bottom = it["top"] + it["height"]
            if bottom > 7.03:
                errors.append(f"[{slide_tag}] {it['label']} crosses footer boundary (bottom={bottom:.2f})")
            if it["est_h"] > it["height"] + 0.03:
                errors.append(
                    f"[{slide_tag}] {it['label']} text overflow: est {it['est_h']:.2f}\" > box {it['height']:.2f}\""
                )
        # 2) Pairwise bounding-box overlap (ignore explicitly flagged containers)
        non_container = [x for x in items if not x.get("container", False)]
        for i in range(len(non_container)):
            a = non_container[i]
            ax1, ay1, ax2, ay2 = a["left"], a["top"], a["left"] + a["width"], a["top"] + a["height"]
            for j in range(i + 1, len(non_container)):
                b = non_container[j]
                bx1, by1, bx2, by2 = b["left"], b["top"], b["left"] + b["width"], b["top"] + b["height"]
                ix = min(ax2, bx2) - max(ax1, bx1)
                iy = min(ay2, by2) - max(ay1, by1)
                if ix > 0.02 and iy > 0.02:
                    errors.append(
                        f"[{slide_tag}] Overlap between {a['label']} and {b['label']} ({ix:.2f}x{iy:.2f} in)"
                    )
    if errors:
        raise RuntimeError("Layout validation failed:\n  " + "\n  ".join(errors))


def build_deck() -> None:
    mut_png, lat_png = generate_charts()
    logo_png = ASSETS / "resq_logo.png"
    use_case_png = DIAGRAMS / "use-case.png"
    for p in (logo_png, use_case_png, mut_png, lat_png):
        if not p.exists():
            raise FileNotFoundError(f"Missing required asset: {p}")

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    audit_records: list[tuple[str, list[dict]]] = []

    # ------------------------------------------------------------------ S1: Title & Overview
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_chrome(
        s1,
        "IT314 Software Engineering · DA-IICT · Autumn 2026–27",
        "ResQ — Disaster Response Coordination Hub",
        "Group 30 · Instructor: Prof. Saurabh Tiwari · Group Leader: Siddh · Release v1.0.0",
        "S1",
    )
    r1: list[dict] = []

    # Hero Left: Original Logo + Live Links card (y = 1.20 to 3.45)
    add_card(
        s1, 0.50, 1.20, 4.10, 2.25,
        fill=CARD_BG, border=BORDER_GRAY, accent=None,
        paras=[
            ("", 6, False, MUTED, 0),
        ],
        fit_registry=None, label="s1_logo_frame",
    )
    r1.append({"label": "s1_logo_frame", "left": 0.50, "top": 1.20, "width": 4.10, "height": 2.25, "est_h": 1.0, "container": True})
    add_picture_fit(s1, logo_png, 0.75, 1.32, 3.60, 1.25)
    add_card(
        s1, 0.65, 2.66, 3.80, 0.68,
        fill=SKY_LIGHT, border=CYAN_ACCENT, accent=None, valign=MSO_ANCHOR.MIDDLE, margin_tb=0.04,
        paras=[
            ("Live URL: it-314-software-project.vercel.app", 9.0, True, RESQ_BLUE, 2),
            ("Repo: github.com/Siddhcreator-1706/IT314_Software_Project", 8.3, False, INK, 0),
        ],
        fit_registry=r1, label="s1_live_links",
    )

    # Hero Right: Original Problem Name & Description card (y = 1.20 to 3.45)
    add_card(
        s1, 4.80, 1.20, 8.03, 2.25,
        fill=NAVY, border=NAVY, accent=ALERT_RED, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.20, margin_tb=0.14,
        paras=[
            ("ORIGINAL PROBLEM STATEMENT: DISASTER RESPONSE COORDINATION HUB", 9.2, True, RGBColor(0x38, 0xBD, 0xF8), 6),
            (
                "A web/mobile platform that ingests live data (social-media distress posts, 112 call volumes, drone imagery) and uses GenAI to triage reported incidents, cluster nearby alerts, and prioritize dispatch. Provides a shared map UI with roles (medic, firefighter, logistician), real-time chat, and auto-generated incident summaries.",
                11.8, False, WHITE, 6,
            ),
            (
                "Implemented for Gujarat: end-to-end citizen intake, verified public map, role-isolated dispatch, field teams, advisory AI & donations.",
                9.4, True, RGBColor(0xCB, 0xD5, 0xE1), 0,
            ),
        ],
        fit_registry=r1, label="s1_problem_desc",
    )

    # Bottom Row: 4 Architecture/Capability Cards (y = 3.72 to 6.84)
    s1_cards = [
        (
            "Gujarat Operational Scope",
            RESQ_BLUE,
            "Strict PostGIS state & district geofencing validates every report.\nClosed 3-scenario focus: cyclone, industrial_fire, urban_flooding.",
        ),
        (
            "4 Role-Scoped Portals",
            TEAL,
            "Citizen (EN / HI / GU intake), Disaster Management (/dm triage & dispatch), Field Responder (/field live loop), and Public Map.",
        ),
        (
            "Advisory AI & Live Feeds",
            AMBER,
            "Guarded /triage rules, ConvNeXt + IndicBERT fusion-v2, and SACHET CAP + News/Bluesky ingestion with 5-language need tags.",
        ),
        (
            "Production Engineering",
            ALERT_RED,
            "FastAPI + Neon PostGIS (36 tables), Next.js 16 BFF, SHA-256 audit hash-chain, Vercel + Render + GHCR CI/CD.",
        ),
    ]
    cw = (12.33 - 0.24 * 3) / 4
    for idx, (hdr_txt, acc, body_txt) in enumerate(s1_cards):
        cx = 0.50 + idx * (cw + 0.24)
        add_card(
            s1, cx, 3.72, cw, 3.10,
            fill=CARD_BG, border=BORDER_GRAY, accent=acc, margin_lr=0.14, margin_tb=0.14,
            paras=[
                (hdr_txt, 11.5, True, NAVY, 8),
                (body_txt, 9.8, False, INK, 0),
            ],
            fit_registry=r1, label=f"s1_card_{idx+1}",
        )
    audit_records.append(("S1", r1))

    # ------------------------------------------------------------------ S2: Group Leader & Member Assignments
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_chrome(
        s2,
        "Team Structure & Ownership (10 Members)",
        "Group Leader & Detailed Member Task Assignments",
        "Grouped by core functional responsibility — each member earned a module title based on major deliverables",
        "S2",
    )
    r2: list[dict] = []

    members = [
        (
            "Siddh (Leader) · Integration & Release Architect",
            RESQ_BLUE,
            "Led repo architecture, Docker, blocking CI/CD pipelines & GHCR/Render/Vercel deploys; built Gujarat geofence, SACHET CAP/social ingestion adapters, DM signals & responder progress UI, donations & evidence metadata stripping, PR integration, and release/security runbooks.",
        ),
        (
            "Zalak · Auth, Citizen & Admin Steward",
            RESQ_BLUE,
            "Delivered role-based login, TOTP MFA, Google OAuth & invites; citizen reporting & idempotency; full /admin staff/session console; shelters, similarity scoring & LLM prompt-block hardening; semantic release automation; and team backup/position sharing.",
        ),
        (
            "Nisarg · Dispatch & Geo Engine Lead",
            TEAL,
            "Built field-team backend APIs with strict team isolation, atomic dispatch state machine with row locking & audit, PostGIS spatial cache & utilities, spatial team-ranking recommendation engine with EXPLAIN tuning, and full submission SRS/backlog/UML reconciliation.",
        ),
        (
            "Shlok · DM Core & Payments Engineer",
            TEAL,
            "Implemented Disaster Management backend APIs & workspace live map; PaymentGateway abstraction (MockGateway + Razorpay signed webhooks); conflict-safe donations with server-side cancel/expiry & receipts; DB backup/restore script; and Mermaid state/activity diagrams.",
        ),
        (
            "Janvi · Citizen UX & Accessibility Lead",
            CYAN_ACCENT,
            "Built citizen auth proxy, report submission & My Reports timeline UI; live field polling; mobile responsiveness, WCAG keyboard/contrast fixes & declined payment flows; standardized UnifiedSiteHeader navigation across all portals; and final UI Figma specs.",
        ),
        (
            "Tanishq · Schema, QA Reports & Perf Lead",
            CYAN_ACCENT,
            "Designed BCNF schema & migrations (20 to 36 tables); dispatcher & Gujarat-locked public UIs; CodeQL XSS/ReDoS fixes; mutmut mutation testing (64.2% to 84.7%); k6 & JMeter 5.6.3 NFR suites; limit=200 & async worker optimizations; and earthquake cleanup.",
        ),
        (
            "Dhruv · QA Harness & Test Lead",
            AMBER,
            "Built core-loop & cyclone scenario runners, guarded seed reset, isolated DB test fixtures & CI skipped-test guard; DB-backed integration tests for field, signals & payment webhooks; defect list triage; and sprint class/sequence UML diagrams.",
        ),
        (
            "Rudra · Signal Ingestion & NLP Analyst",
            AMBER,
            "Built hazard ingestion monitoring, CAP multi-area handling & pre-label reuse; adversarial signal sanitization stripping invisible chars/links; English /analyze-text triage classifier; 5-language /analyze-needs tagging; and read-only report classification card.",
        ),
        (
            "Neeti · AI Lead, Session Security & Docs Architect",
            ALERT_RED,
            "Created crisis text dataset baseline & /triage evaluation harness; rotating refresh-token session security & DOM-XSS fix; docs/ architecture reorganization & legacy doc consolidation; backend branch coverage expansion (79.8% to 89.2%); formal test reports & Beamer slides.",
        ),
        (
            "Dhruvil · Vision, Multilingual NLP & Fusion Engineer",
            ALERT_RED,
            "Trained & packaged ConvNeXt-Tiny image classifier and IndicBERT/MuRIL multilingual text models in models/; delivered three-phase async fusion-v2 report classification worker (SKIP LOCKED), stale-job sweep workflows, and unclassified backlog auto-backfill.",
        ),
    ]

    # 2 columns x 5 rows grid in y=[1.16..6.94] -> 5 rows of height 1.08", gap 0.085"
    col_w = 6.04
    row_h = 1.07
    gap_y = 0.095
    for idx, (m_title, m_acc, m_desc) in enumerate(members):
        col = idx // 5
        row = idx % 5
        mx = 0.50 + col * (col_w + 0.25)
        my = 1.18 + row * (row_h + gap_y)
        is_leader = idx == 0
        add_card(
            s2, mx, my, col_w, row_h,
            fill=SKY_LIGHT if is_leader else CARD_BG,
            border=RESQ_BLUE if is_leader else BORDER_GRAY,
            accent=m_acc,
            margin_lr=0.11, margin_tb=0.055,
            paras=[
                (m_title, 9.6, True, RESQ_BLUE if is_leader else NAVY, 2),
                (m_desc, 8.2, False, INK, 0),
            ],
            fit_registry=r2, label=f"s2_member_{idx+1}",
        )
    audit_records.append(("S2", r2))

    # ------------------------------------------------------------------ S3: Problem & Gujarat Scope + Objectives
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_chrome(
        s3,
        "Problem Justification & System Design Goals",
        "Problem Statement, Gujarat Focus & Real System Objectives",
        "Why narrowing geography to Gujarat maximized geospatial accuracy and end-to-end delivery quality",
        "S3",
    )
    r3: list[dict] = []

    # Left Column: Core Problem (top) + Why Gujarat Scope (bottom)
    add_card(
        s3, 0.50, 1.20, 5.75, 2.35,
        fill=CARD_BG, border=BORDER_GRAY, accent=ALERT_RED, margin_lr=0.16, margin_tb=0.12,
        paras=[
            ("The Real-World Coordination Gap", 12.0, True, NAVY, 6),
            (
                "During sudden cyclones, industrial fires, and urban floods, emergency teams are flooded by unverified social posts, duplicate citizen reports, and fragmented phone calls. Without a unified spatial hub, dispatchers cannot verify credibility fast enough, field teams risk conflicting team allocations, and sharing raw reports publicly exposes victim personal data.",
                9.8, False, INK, 0,
            ),
        ],
        fit_registry=r3, label="s3_problem_gap",
    )

    add_card(
        s3, 0.50, 3.72, 5.75, 3.14,
        fill=SKY_LIGHT, border=CYAN_ACCENT, accent=RESQ_BLUE, margin_lr=0.16, margin_tb=0.12,
        paras=[
            ("Why We Scoped Implementation to Gujarat", 12.0, True, RESQ_BLUE, 6),
            (
                "• Geospatial Precision: PostGIS district/state polygons let us strictly validate coordinates, reject out-of-region noise, and rank responders accurately.",
                9.2, False, INK, 4,
            ),
            (
                "• Focused End-to-End Reliability: Focusing on Gujarat's 3 major hazard profiles (Cyclone, Industrial Fire, Urban Flooding) enabled deep testing and realistic seed/CAP alignment.",
                9.2, False, INK, 4,
            ),
            (
                "• Multilingual & Authority Alignment: Tailored trilingual UI (EN/HI/GU) and NDMA SACHET + GSDMA safety advisories for one clear operational context before pan-India scaling.",
                9.2, False, INK, 0,
            ),
        ],
        fit_registry=r3, label="s3_gujarat_scope",
    )

    # Right Column: System Objectives justifying original prompt
    add_card(
        s3, 6.45, 1.20, 6.38, 5.66,
        fill=CARD_BG, border=BORDER_GRAY, accent=TEAL, margin_lr=0.18, margin_tb=0.14,
        paras=[
            ("Core System Objectives (Aligned with Original Prompt)", 12.2, True, NAVY, 8),
            ("1. Multi-Source Intake & Alert Clustering", 10.2, True, TEAL, 2),
            (
                "Ingest Gujarat-bounded citizen reports (idempotent submissions) alongside live NDMA SACHET CAP, News & Bluesky distress feeds, surfacing rule + similarity-based duplicate candidates.",
                9.1, False, INK, 8,
            ),
            ("2. Advisory GenAI/ML Triage & Incident Summaries", 10.2, True, TEAL, 2),
            (
                "Generate severity/priority advice (/triage), multimodal fusion-v2 photo+text scores, 5-language help-need tags, and LLM summaries strictly in separate advisory tables — humans always decide.",
                9.1, False, INK, 8,
            ),
            ("3. Role-Scoped Shared Map & Real-Time Loop", 10.2, True, TEAL, 2),
            (
                "Serve tailored portals for Citizen, DM Dispatcher, Field Responder (acknowledge, progress, backup, opt-in position), and anonymized Public Map (coords rounded to 4 decimals).",
                9.1, False, INK, 8,
            ),
            ("4. Atomic Priority Dispatch & Verified Governance", 10.2, True, TEAL, 2),
            (
                "Prevent resource double-booking via PostGIS spatial ranking + SELECT ... FOR UPDATE locks, backed by TOTP MFA, server-verified donations, and SHA-256 hash-chained audit logs.",
                9.1, False, INK, 0,
            ),
        ],
        fit_registry=r3, label="s3_objectives",
    )
    audit_records.append(("S3", r3))

    # ------------------------------------------------------------------ S4: Milestones (Actual Execution vs Planned)
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_chrome(
        s4,
        "Project Execution & Delivery Timeline",
        "Milestones: Actual Execution vs. Initial Plan",
        "How work actually unfolded — adapting from a 5x2-week textbook schedule to Sprint 0 + 3 agile sprints with stabilisation buffers",
        "S4",
    )
    r4: list[dict] = []

    # Top Banner: Planned vs Actual reality
    add_card(
        s4, 0.50, 1.18, 6.05, 1.02,
        fill=AMBER_LIGHT, border=AMBER, accent=AMBER, margin_lr=0.14, margin_tb=0.08,
        paras=[
            ("Original Plan (Mid-Eval Report_1.pdf)", 10.2, True, NAVY, 2),
            (
                "5 x 2-week rigid sprints (10 weeks), 3 user roles, pan-India scope, 119 initial stories assuming fixed day-one team velocity.",
                8.8, False, INK, 0,
            ),
        ],
        fit_registry=r4, label="s4_planned",
    )
    add_card(
        s4, 6.78, 1.18, 6.05, 1.02,
        fill=TEAL_LIGHT, border=TEAL, accent=TEAL, margin_lr=0.14, margin_tb=0.08,
        paras=[
            ("Actual Reality (S0 + 3 Weekly Sprints + Buffers)", 10.2, True, TEAL, 2),
            (
                "Extended Sprint 0 foundations + 3 intense 1-week build sprints, each paired with stabilisation Buffers (B1-B3) — growing to 4 roles & 141 stories.",
                8.8, False, INK, 0,
            ),
        ],
        fit_registry=r4, label="s4_actual",
    )

    # 4 Milestone Cards (2x2 clean grid, y = 2.36 to 6.88)
    s4_phases = [
        (
            "Sprint 0 · 11 Sep – 29 Oct",
            "Foundations, Mid-Eval & Prototype Merge",
            RESQ_BLUE,
            "• Baselined SRS v1, 119 stories, BCNF schema & blocking CI/CD (lint, PostGIS, security scans) from week 1.\n"
            "• Built staff TOTP MFA, JWT revocation, DM core & leaflets.\n"
            "• Reality: Had to reconcile two parallel prototypes (UI SQLite/localStorage stand-in vs real FastAPI backend) right before mid-eval cleanup.",
        ),
        (
            "Sprint 1 + Buffer 1 · 30 Oct – 6 Nov",
            "Real End-to-End Core Loop on Staging",
            TEAL,
            "• Scope: Connect citizen intake → dispatcher verification → public Gujarat map strictly on the live PostgreSQL backend.\n"
            "• Retired remaining UI mocks, added Gujarat geofence, seeded payments/ingestion skeletons & baseline AI /triage service.\n"
            "• Buffer 1: Stabilized CI smoke tests (`scripts/smoke.py`) on staging & staff email invitations.",
        ),
        (
            "Sprint 2 + Buffer 2 · 7 Nov – 14 Nov",
            "Field Loop, Advisory AI & Ingestion",
            CYAN_ACCENT,
            "• Scope: Deliver Field Responder portal (4th role), atomic dispatch state machine & spatial team ranking.\n"
            "• Integrated SACHET CAP + News/Bluesky ingestion, Razorpay sandbox donations & guarded /triage advice.\n"
            "• Buffer 2 Reality: Absorbed our heaviest cross-module catch-up merges & finalized owner-only photo upload storage.",
        ),
        (
            "Sprint 3 + Buffer 3 · 15 Nov – 3 Dec",
            "Hardening, ML Fusion, Testing & Convergence",
            NAVY,
            "• Shipped /admin console, rotating sessions, shelters, trilingual EN/HI/GU UI & server-side payment expiry.\n"
            "• Removed out-of-scope earthquake data (migrations 18 & 22); launched async fusion-v2 classification & 5-lang need tags.\n"
            "• Buffer 3: Ran 3,787-mutant mutmut, k6 + JMeter 5.6.3 live NFRs, UML/Mermaid updates & final v1.0.0 submission alignment.",
        ),
    ]
    pw, ph = 6.05, 2.15
    for idx, (ptag, psub, pacc, pbody) in enumerate(s4_phases):
        px = 0.50 + (idx % 2) * (pw + 0.23)
        py = 2.36 + (idx // 2) * (ph + 0.18)
        add_card(
            s4, px, py, pw, ph,
            fill=CARD_BG, border=BORDER_GRAY, accent=pacc, margin_lr=0.15, margin_tb=0.10,
            paras=[
                (f"{ptag}  —  {psub}", 10.6, True, pacc if pacc != NAVY else RESQ_BLUE, 5),
                (pbody, 8.75, False, INK, 0),
            ],
            fit_registry=r4, label=f"s4_phase_{idx+1}",
        )
    audit_records.append(("S4", r4))

    # ------------------------------------------------------------------ S5: Use Case Diagram & Backlog by Sprint
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_chrome(
        s5,
        "Functional Scope & Agile Story Delivery",
        "Use Case Diagram & User Story Backlog",
        "As-built actor interactions (4 user roles + external services) alongside backlog delivery by sprint",
        "S5",
    )
    r5: list[dict] = []

    # Left: Use Case Diagram Frame (x=0.50, y=1.18, w=4.35, h=5.72)
    add_card(
        s5, 0.50, 1.18, 4.35, 5.72,
        fill=CARD_BG, border=BORDER_GRAY, accent=None, margin_lr=0.10, margin_tb=0.06,
        paras=[
            ("As-Built System Use Case Diagram", 10.2, True, NAVY, 0),
        ],
        fit_registry=None, label="s5_uc_frame",
    )
    r5.append({"label": "s5_uc_frame", "left": 0.50, "top": 1.18, "width": 4.35, "height": 5.72, "est_h": 1.0, "container": True})
    add_picture_fit(s5, use_case_png, 0.58, 1.50, 4.19, 5.30)

    # Right Top: Summary KPI cards (y=1.18, h=1.08, x=5.05..12.83)
    s5_kpis = [
        ("141 Stories · 18 Epics", "Expanded from 119 mid-eval stories", RESQ_BLUE),
        ("99 Done · 31 Partial", "92% core or partial feature delivery", TEAL),
        ("11 Backlog Items", "Physical aid pickup, SMS/push, export", AMBER),
        ("69 FRs · 47 NFRs", "48 FR Done · 15 Partial · 6 Backlog", CYAN_ACCENT),
    ]
    kw = (7.78 - 0.14 * 3) / 4
    for idx, (knum, ksub, kacc) in enumerate(s5_kpis):
        kx = 5.05 + idx * (kw + 0.14)
        add_card(
            s5, kx, 1.18, kw, 1.04,
            fill=CARD_BG, border=BORDER_GRAY, accent=kacc, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.10, margin_tb=0.06,
            paras=[
                (knum, 10.5, True, kacc, 2),
                (ksub, 8.0, False, MUTED, 0),
            ],
            fit_registry=r5, label=f"s5_kpi_{idx+1}",
        )

    # Right Middle: Sprint Backlog Delivery Table (y=2.36..6.04)
    rows_s5 = [
        ("Sprint / Stage", "Stories", "Major Epics & User Story Scope Delivered (No Task IDs)"),
        ("Sprint 0 (Sep–Oct)", "27", "Staff identity & TOTP MFA, audit governance, DM triage & dispatch foundations"),
        ("Sprint 1 (Oct–Nov)", "17", "Citizen registration & Gujarat-bounded report intake, verification, public map"),
        ("Sprint 2 (Nov)", "36", "Field Responder workflow, atomic team dispatch, spatial ranking, SACHET & donations"),
        ("Sprint 3 (Nov)", "46", "Admin console, shelters, agencies, rotating sessions, trilingual UI & analytics"),
        ("Buffer 3 (+1 Config)", "4", "Multimodal fusion-v2 report classification, 5-lang help tags, team backup/position privacy"),
        ("Backlog (Deferred)", "11", "Citizen physical-aid registration, SMS/push notifications, automated archival/exports"),
    ]
    tbl_shape = s5.shapes.add_table(len(rows_s5), 3, Inches(5.05), Inches(2.36), Inches(7.78), Inches(3.64))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.85)
    tbl.columns[1].width = Inches(0.85)
    tbl.columns[2].width = Inches(5.08)
    for r_idx, row_vals in enumerate(rows_s5):
        tbl.rows[r_idx].height = Inches(0.46 if r_idx == 0 else 0.53)
        is_hdr = r_idx == 0
        bg_c = NAVY if is_hdr else (SURFACE_SUBTLE if r_idx % 2 == 0 else CARD_BG)
        for c_idx, val in enumerate(row_vals):
            style_table_cell(
                tbl.cell(r_idx, c_idx),
                val,
                pt=8.8 if not is_hdr else 9.0,
                bold=is_hdr or c_idx < 2,
                color=WHITE if is_hdr else (RESQ_BLUE if c_idx == 1 else INK),
                bg=bg_c,
                align=PP_ALIGN.CENTER if c_idx == 1 else PP_ALIGN.LEFT,
            )
    r5.append({"label": "s5_backlog_table", "left": 5.05, "top": 2.36, "width": 7.78, "height": 3.64, "est_h": 3.4})

    # Right Bottom Note Banner (y=6.12..6.90)
    add_card(
        s5, 5.05, 6.12, 7.78, 0.78,
        fill=SKY_LIGHT, border=CYAN_ACCENT, accent=RESQ_BLUE, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.14, margin_tb=0.06,
        paras=[
            (
                "Velocity Progression (27 → 17 → 36 → 46 → 3): Once migrations, auth & CI stabilized in S0–S1, S2 & S3 velocity more than doubled while maintaining strict human-in-the-loop and audit acceptance criteria.",
                8.8, False, INK, 0,
            ),
        ],
        fit_registry=r5, label="s5_velocity_note",
    )
    audit_records.append(("S5", r5))

    # ------------------------------------------------------------------ S6: Lessons Learnt (Team + Individual)
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_chrome(
        s6,
        "Engineering & Organisational Reflections",
        "Lessons Learnt: Team vs. Individual Growth",
        "Distinguishing system-level coordination lessons from personal software engineering habits",
        "S6",
    )
    r6: list[dict] = []

    # Left Part: Team Learning
    add_card(
        s6, 0.50, 1.20, 6.05, 5.66,
        fill=CARD_BG, border=BORDER_GRAY, accent=RESQ_BLUE, margin_lr=0.18, margin_tb=0.14,
        paras=[
            ("Part 1 · Team Learning (Scope, Clarity & Process)", 12.6, True, RESQ_BLUE, 10),
            ("1. Define Scope Early & Know When to Restrict", 10.2, True, NAVY, 2),
            (
                "Locking ResQ to Gujarat and 3 hazards prevented unfinishable feature creep. Saying 'no' to pan-India breadth let us deepen geospatial checks, safety advisories, and end-to-end tests.",
                9.1, False, INK, 9,
            ),
            ("2. Clarity Beats Visual Polish Under Pressure", 10.2, True, NAVY, 2),
            (
                "We saw firsthand how fear of missing deadlines makes teams rush UI screens over broken assumptions — proving a great-looking demo collapses without clear backend contracts and shared definitions.",
                9.1, False, INK, 9,
            ),
            ("3. Managing a Multi-Module Project Requires Real Rhythm", 10.2, True, NAVY, 2),
            (
                "Managing 10 contributors across Frontend, Backend, DB, ML & QA meant API contracts and DB schemas had to lead code, with small frequent PRs replacing stressful buffer catch-ups.",
                9.1, False, INK, 9,
            ),
            ("4. Real-World SE Principles Actually Protect Velocity", 10.2, True, NAVY, 2),
            (
                "Blocking CI gates, versioned SQL migrations, conflict registers, and honest defect lists were not academic overhead — they were what kept parallel integrations from silently breaking main.",
                9.1, False, INK, 0,
            ),
        ],
        fit_registry=r6, label="s6_team_learning",
    )

    # Right Part: Individual Learning
    add_card(
        s6, 6.78, 1.20, 6.05, 5.66,
        fill=CARD_BG, border=BORDER_GRAY, accent=TEAL, margin_lr=0.18, margin_tb=0.14,
        paras=[
            ("Part 2 · Individual Learning (Solo Coding vs. Team Engineering)", 12.6, True, TEAL, 10),
            ("1. Individual Work ≠ Team Engineering", 10.2, True, NAVY, 2),
            (
                "Solo coding optimizes local speed (like our early SQLite/localStorage prototype or standalone ML notebooks). Production team work demands reading others' schemas, honoring shared conventions, and surviving strict code review.",
                9.1, False, INK, 9,
            ),
            ("2. Designing for Failure & Concurrency Paths", 10.2, True, NAVY, 2),
            (
                "Writing happy-path endpoints isn't enough: we learned why DB savepoints, Idempotency-Keys, SELECT ... FOR UPDATE locks, and 404 stealth isolation protect real users under stress.",
                9.1, False, INK, 9,
            ),
            ("3. Replace 'Works on My Machine' with Measurable Proof", 10.2, True, NAVY, 2),
            (
                "Running mutmut mutation testing, Playwright accessibility audits, and live JMeter/k6 load suites shifted how we judge quality — exposing silent edge-case bugs unit counts alone missed.",
                9.1, False, INK, 9,
            ),
            ("4. Own Documentation & Cleanup as Part of 'Done'", 10.2, True, NAVY, 2),
            (
                "Leaving legacy docs stale creates organizational debt; keeping SRS, runbooks, and environment configs aligned with code is every engineer's responsibility.",
                9.1, False, INK, 0,
            ),
        ],
        fit_registry=r6, label="s6_individual_learning",
    )
    audit_records.append(("S6", r6))

    # ------------------------------------------------------------------ S7: Achievements (Real wins, ML, Live NFR & Optimisations)
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_chrome(
        s7,
        "Tangible Engineering Outcomes",
        "Key Achievements: ML, Testing, Live Deployment & NFR Optimisations",
        "Verified production-grade infrastructure, hosted ML models, live Apache JMeter & k6 stress wins, and concrete latency cuts",
        "S7",
    )
    r7: list[dict] = []

    # Top Row: 4 Real Achievement Pillars (y=1.18, h=2.55)
    pillars = [
        (
            "ML Models Built & Guarded",
            RESQ_BLUE,
            "• Trained ConvNeXt-Tiny vision (0.839 acc) + IndicBERT / MuRIL NLP classifiers packaged in models/.\n"
            "• Built async fusion-v2 report triage worker (SKIP LOCKED), /triage rules, & 5-language /analyze-needs tags strictly human-advisory.",
        ),
        (
            "Live Cloud + GitHub Architecture",
            TEAL,
            "• Deployed continuously on Vercel + Render + Neon PostGIS + GHCR container registry.\n"
            "• Enforced fork-PR reviews, Conventional Commits, blocking CI gates (Bandit, CodeQL, Trivy, gitleaks), semantic releases & staging smoke gate.",
        ),
        (
            "Multi-Layer Testing Proof",
            AMBER,
            "• Verified 2,432 backend tests (96.0% stmt / 89.2% branch) + 642 AI tests + Playwright WCAG/i18n E2E.\n"
            "• Raised mutmut score from 64.2% to 84.7% across 3,787 mutants in 15 critical modules.",
        ),
        (
            "Live NFR & Concrete Optimisations",
            ALERT_RED,
            "• Ran live Apache JMeter 5.6.3 (9,371 HTTP samples across Smoke, Load, Stress, Spike, 15m Endurance & Volume; 0.011% total error).\n"
            "• Cut 300-VU k6 spike p95 by 95.3% (423.6 → 20.1 ms) via limit=200, db.read_only(), threadpool & savepoints.",
        ),
    ]
    pw7 = (12.33 - 0.18 * 3) / 4
    for idx, (pt, pa, pb) in enumerate(pillars):
        px = 0.50 + idx * (pw7 + 0.18)
        add_card(
            s7, px, 1.18, pw7, 2.55,
            fill=CARD_BG, border=BORDER_GRAY, accent=pa, margin_lr=0.12, margin_tb=0.09,
            paras=[
                (pt, 10.6, True, pa if pa != AMBER else NAVY, 5),
                (pb, 8.4, False, INK, 0),
            ],
            fit_registry=r7, label=f"s7_pillar_{idx+1}",
        )

    # Bottom Row: 2 Chart Cards (y=3.90, h=3.02)
    add_card(
        s7, 0.50, 3.90, 6.00, 3.02,
        fill=CARD_BG, border=BORDER_GRAY, accent=None, margin_lr=0.14, margin_tb=0.08,
        paras=[
            ("Mutation Testing Proof (mutmut across 15 critical modules)", 10.2, True, NAVY, 0),
        ],
        fit_registry=None, label="s7_chart1_frame",
    )
    r7.append({"label": "s7_chart1_frame", "left": 0.50, "top": 3.90, "width": 6.00, "height": 3.02, "est_h": 1.0, "container": True})
    add_picture_fit(s7, mut_png, 0.65, 4.24, 5.70, 2.58)

    add_card(
        s7, 6.83, 3.90, 6.00, 3.02,
        fill=CARD_BG, border=BORDER_GRAY, accent=None, margin_lr=0.14, margin_tb=0.08,
        paras=[
            ("NFR Latency: Isolated k6 Spike Gains vs. Live JMeter Cloud Staging", 10.2, True, NAVY, 0),
        ],
        fit_registry=None, label="s7_chart2_frame",
    )
    r7.append({"label": "s7_chart2_frame", "left": 6.83, "top": 3.90, "width": 6.00, "height": 3.02, "est_h": 1.0, "container": True})
    add_picture_fit(s7, lat_png, 6.98, 4.24, 5.70, 2.58)
    audit_records.append(("S7", r7))

    # ------------------------------------------------------------------ S8: Mistakes & Challenges (2 Clear Parts)
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_chrome(
        s8,
        "Honest Engineering Critique",
        "Mistakes Made & Challenges Faced",
        "Two non-overlapping perspectives: process/coordination mistakes vs. technical traps overcome & remaining gaps",
        "S8",
    )
    r8: list[dict] = []

    # Part 1: Team, Scope & Repository Mistakes (Left)
    add_card(
        s8, 0.50, 1.20, 6.05, 5.66,
        fill=CARD_BG, border=BORDER_GRAY, accent=ALERT_RED, margin_lr=0.18, margin_tb=0.14,
        paras=[
            ("Part 1 · Team, Scope & Repository Process Mistakes", 12.2, True, ALERT_RED, 10),
            ("1. Weak Initial Coordination Distorted Real Scope", 10.2, True, NAVY, 2),
            (
                "Without firm day-one sync, UI built a parallel localStorage/SQLite stand-in while DM built the real FastAPI core (`Sprint 0`), and out-of-scope earthquake alerts entered seeds until scrubbed across migrations 18 & 22.",
                9.1, False, INK, 10,
            ),
            ("2. Drifting from Disciplined Repo Method Mid-Build", 10.2, True, NAVY, 2),
            (
                "Unclear mental models of module layout forced us to reorganize repo structure twice (`ai-workers/` vs `models/` split, plus `docs/` purpose foldering and deleting redundant memos), and an early cleanup accidentally dropped mid-eval docs.",
                9.1, False, INK, 10,
            ),
            ("3. Late Catch-Up Merges & AI Dataset Deferral", 10.2, True, NAVY, 2),
            (
                "Batching big merges into Buffers 2 & 3 compressed verification time, leaving our 3-scenario text dataset unfrozen at 200 draft rows (`/triage` stayed on rules; prod photo classification still answers 503 `D-07`/`D-08`).",
                9.1, False, INK, 0,
            ),
        ],
        fit_registry=r8, label="s8_team_mistakes",
    )

    # Part 2: Technical Challenges Fixed & Late Audit Finds (Right)
    add_card(
        s8, 6.78, 1.20, 6.05, 5.66,
        fill=CARD_BG, border=BORDER_GRAY, accent=RESQ_BLUE, margin_lr=0.18, margin_tb=0.14,
        paras=[
            ("Part 2 · Technical Challenges Fixed & Open Audit Gaps", 12.2, True, RESQ_BLUE, 10),
            ("1. Load Saturation Hidden Behind Happy-Path Tests", 10.2, True, NAVY, 2),
            (
                "Unbounded `LIMIT 1000` public map payloads (~250 KB JSON) and write-wrapped shelter reads (`db.transaction()`) choked single-CPU workers until k6 spike tests exposed them (`#219`, `#220`).",
                9.1, False, INK, 10,
            ),
            ("2. Event-Loop, Transaction & Flaky DB Isolation Traps", 10.2, True, NAVY, 2),
            (
                "Fixed OAuth/webhook sync calls blocking FastAPI (`#207`), swallowed DB errors poisoning outer transactions without `SAVEPOINT` (`#206`), JWT clock-skew (`#214`), and parallel pytest DB clashes via `TEST_DB_CLONE=1`.",
                9.1, False, INK, 10,
            ),
            ("3. Security Gaps Caught Only in Final Audit", 10.2, True, NAVY, 2),
            (
                "Final audit uncovered two open defects: spoofable `X-Forwarded-For` header trust in rate limiting (`D-19`) and resource reservation endpoints checking `DMUser` without requiring `DISPATCH` (`D-28`).",
                9.1, False, INK, 0,
            ),
        ],
        fit_registry=r8, label="s8_tech_challenges",
    )
    audit_records.append(("S8", r8))

    # ------------------------------------------------------------------ S9: Artefacts Rating (Deployment 4.5, others 3.0-4.0)
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_chrome(
        s9,
        "Self-Assessment of Deliverables",
        "Rating of Software Artefacts (0 – 5 Scale)",
        "Restrained, evidence-based grading: Deployment & CI/CD stands out at 4.5/5; remaining artefacts honestly rated 3.0–4.0",
        "S9",
    )
    r9: list[dict] = []

    rows_s9 = [
        ("Artefact", "Rating", "Key Owners", "Honest Justification"),
        ("Requirements & SRS (v2)", "3.8 / 5", "Neeti, Nisarg, All", "69 FR / 47 NFR specs reconciled post-build, but stakeholder interviews were skipped."),
        ("User Stories & Backlog (v6)", "3.8 / 5", "Nisarg, Neeti, All", "141 stories across 18 epics traced cleanly; 31 remain partial & 11 stay in backlog."),
        ("System Design & UML Diagrams", "3.8 / 5", "Dhruv, Shlok, Tanishq", "Strong 36-table BCNF ER, Mermaid & PlantUML, but repo layout changed twice."),
        ("Source Code (API, Web, DB)", "4.0 / 5", "All Members", "Clean layered modules, row locks & hash-chained audit; D-19/D-28 remain open."),
        ("Testing & NFR Verification", "4.0 / 5", "Dhruv, Tanishq, Neeti, Janvi", "84.7% mutmut, Playwright E2E, k6 & live JMeter; 89.2% branch cov below 100%."),
        ("Deployment, CI/CD & Infra", "4.5 / 5", "Siddh, Zalak", "Blocking CI scanners, GHCR images, staging smoke gate → Render/Vercel prod & releases."),
        ("AI Components & ML Models", "3.0 / 5", "Neeti, Dhruvil, Rudra", "Strong guardrails & fusion-v2 pipeline; unfrozen text dataset & 503 prod photo gap."),
    ]
    tbl9_shape = s9.shapes.add_table(len(rows_s9), 4, Inches(0.50), Inches(1.22), Inches(12.33), Inches(4.78))
    t9 = tbl9_shape.table
    t9.columns[0].width = Inches(2.85)
    t9.columns[1].width = Inches(1.15)
    t9.columns[2].width = Inches(2.25)
    t9.columns[3].width = Inches(6.08)
    for r_idx, row_vals in enumerate(rows_s9):
        t9.rows[r_idx].height = Inches(0.50 if r_idx == 0 else 0.61)
        is_hdr = r_idx == 0
        is_deploy = r_idx == 6
        bg_c = NAVY if is_hdr else (TEAL_LIGHT if is_deploy else (SURFACE_SUBTLE if r_idx % 2 == 0 else CARD_BG))
        for c_idx, val in enumerate(row_vals):
            txt_color = WHITE if is_hdr else (TEAL if is_deploy and c_idx <= 1 else (RESQ_BLUE if c_idx == 1 else INK))
            style_table_cell(
                t9.cell(r_idx, c_idx),
                val,
                pt=9.6 if not is_hdr else 9.8,
                bold=is_hdr or c_idx <= 1,
                color=txt_color,
                bg=bg_c,
                align=PP_ALIGN.CENTER if c_idx == 1 else PP_ALIGN.LEFT,
            )
    r9.append({"label": "s9_ratings_table", "left": 0.50, "top": 1.22, "width": 12.33, "height": 4.78, "est_h": 4.5})

    add_card(
        s9, 0.50, 6.14, 12.33, 0.74,
        fill=SKY_LIGHT, border=CYAN_ACCENT, accent=RESQ_BLUE, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.16, margin_tb=0.06,
        paras=[
            (
                "Why Restraint Matters: Only Deployment/CI-CD (4.5) reached near-complete production maturity; AI (3.0) and Specs/Code/Testing (3.8–4.0) explicitly reflect real unfinished datasets, partial backlog stories, and late audit findings.",
                9.2, False, INK, 0,
            ),
        ],
        fit_registry=r9, label="s9_footnote",
    )
    audit_records.append(("S9", r9))

    # ------------------------------------------------------------------ S10: Overall Rating (7.5 / 10)
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_chrome(
        s10,
        "Final Evaluation & Demo Handover",
        "Overall Project Rating: 7.5 / 10",
        "Strong live engineering spine and verifiable NFR rigour balanced against honest scope, dataset, and coordination deductions",
        "S10",
    )
    r10: list[dict] = []

    # Top Score Hero Card (y=1.18, h=1.30)
    add_pill_card(
        s10, 0.50, 1.18, 2.75, 1.30,
        fill=NAVY, border=NAVY,
        paras=[
            ("7.5 / 10", 30.0, True, RGBColor(0x38, 0xBD, 0xF8), 1),
            ("OVERALL PROJECT SCORE", 9.0, True, WHITE, 0),
        ],
        fit_registry=r10, label="s10_score_badge",
    )
    add_card(
        s10, 3.45, 1.18, 9.38, 1.30,
        fill=SKY_LIGHT, border=CYAN_ACCENT, accent=RESQ_BLUE, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.18, margin_tb=0.10,
        paras=[
            ("Balanced Assessment Summary", 11.2, True, RESQ_BLUE, 4),
            (
                "ResQ delivers a genuine, live-deployed, security-hardened Gujarat disaster coordination loop backed by mutation and live cloud NFR testing — while losing 2.5 points where team coordination drift, unfrozen ML text data, and late audit findings fell short of ideal execution.",
                9.5, False, INK, 0,
            ),
        ],
        fit_registry=r10, label="s10_summary_banner",
    )

    # Middle Left: Strengths Earned (+7.5)
    add_card(
        s10, 0.50, 2.66, 6.05, 3.22,
        fill=CARD_BG, border=BORDER_GRAY, accent=TEAL, margin_lr=0.16, margin_tb=0.12,
        paras=[
            ("What Earned the 7.5 Score", 11.6, True, TEAL, 6),
            ("• Complete 4-role live workflow deployed on Vercel + Render + Neon PostGIS.", 9.2, False, INK, 5),
            ("• Real ML models built & integrated (ConvNeXt, IndicBERT, fusion-v2, 5-lang tags) under strict human-in-the-loop isolation.", 9.2, False, INK, 5),
            ("• Production security: TOTP MFA, FOR UPDATE row locks, SHA-256 hash-chained audit logs (1,312 verified rows) & blocking CI gates.", 9.2, False, INK, 5),
            ("• Measured NFR proof: 84.7% mutmut score, 95.3% k6 spike cut & 9,371 live Apache JMeter staging requests.", 9.2, False, INK, 0),
        ],
        fit_registry=r10, label="s10_strengths",
    )

    # Middle Right: Deductions (-2.5)
    add_card(
        s10, 6.78, 2.66, 6.05, 3.22,
        fill=CARD_BG, border=BORDER_GRAY, accent=ALERT_RED, margin_lr=0.16, margin_tb=0.12,
        paras=[
            ("Why 2.5 Points Were Deducted", 11.6, True, ALERT_RED, 6),
            ("• (-0.8) Early coordination drift & workflow deviation forced dual prototypes, earthquake seed cleanup & two repo restructures.", 9.2, False, INK, 5),
            ("• (-0.7) Unfrozen 3-scenario text dataset (200 draft rows keeping /triage on rules) & prod photo analysis disabled (503).", 9.2, False, INK, 5),
            ("• (-0.5) Real stakeholder interviews not executed; 11 backlog & 31 partial stories (physical aid pickup, SMS/push).", 9.2, False, INK, 5),
            ("• (-0.5) 89.2% branch coverage (below 100% goal) & open audit catches D-19 (X-Forwarded-For) and D-28 (reservation permission).", 9.2, False, INK, 0),
        ],
        fit_registry=r10, label="s10_deductions",
    )

    # Bottom Demo Transition Strip (y=6.06, h=0.82)
    add_card(
        s10, 0.50, 6.06, 12.33, 0.82,
        fill=NAVY, border=NAVY, accent=RGBColor(0x38, 0xBD, 0xF8), valign=MSO_ANCHOR.MIDDLE, margin_lr=0.18, margin_tb=0.06,
        paras=[
            (
                "Next — Live 10-Minute Demonstration (it-314-software-project.vercel.app): Citizen Report (Gujarat Geofence) → Advisory AI Triage → Dispatcher Verification & Atomic Dispatch → Field Team Progress → 4-Decimal Public Map.",
                9.5, True, WHITE, 0,
            ),
        ],
        fit_registry=r10, label="s10_demo_handover",
    )
    audit_records.append(("S10", r10))

    validate_layout(audit_records)
    prs.save(OUT_PPTX)
    print(f"Generated cleanly (0 overlaps, 0 overflows): {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
