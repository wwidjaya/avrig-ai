import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

SLIDE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SLIDE_DIR / "assets"
OUT_PPTX = SLIDE_DIR / "avrig-ai-sponsor-pitch.pptx"
VERSIONED_PPTX = SLIDE_DIR / "2026.12.10 avrig-ai-sponsor-pitch v1.0.3.pptx"

# Brand Palette (Dark Mode Executive Theme matching avrig.ai)
BG_DARK = RGBColor(0x0B, 0x0E, 0x14)
CARD_BG = RGBColor(0x13, 0x18, 0x22)
CARD_BG_ALT = RGBColor(0x18, 0x1F, 0x2C)
BORDER = RGBColor(0x26, 0x30, 0x42)
FG = RGBColor(0xF8, 0xFA, 0xFC)
MUTED = RGBColor(0x94, 0xA3, 0xB8)
BLUE = RGBColor(0x3B, 0x82, 0xF6)
BLUE_LIGHT = RGBColor(0x60, 0xA5, 0xFA)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
EMERALD_BG = RGBColor(0x0D, 0x2A, 0x22)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
FONT_MAIN = "Segoe UI"


def set_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER, radius=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(1)
    else:
        shp.line.fill.background()
    if radius and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    return shp


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    size=14,
    color=FG,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing=1.2,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = FONT_MAIN
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, size=13.5, color=MUTED, space_after=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        if isinstance(item, tuple):
            lead, body = item
            r0 = p.add_run()
            r0.text = "• "
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = BLUE_LIGHT

            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = FG

            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = "• " + item
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(size)
            r0.font.color.rgb = color
    return tb


def add_pill(slide, left, top, text, bg_color=RGBColor(0x17, 0x25, 0x54), text_color=BLUE_LIGHT, width=None):
    w = width or max(1.2, len(text) * 0.088 + 0.36)
    shp = add_rect(slide, left, top, w, 0.30, fill_color=bg_color, border_color=None, radius=True)
    if len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.45
    tf = shp.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = text_color
    return shp


def add_header(slide, kicker, title, subtitle=None, page_num=None):
    # Subtle top accent bar
    add_rect(slide, 0, 0, 13.333, 0.06, fill_color=BLUE, border_color=None, radius=False)
    add_text(slide, 0.7, 0.35, 6.0, 0.28, kicker.upper(), size=10.5, color=BLUE_LIGHT, bold=True)
    add_text(slide, 0.7, 0.62, 11.8, 0.55, title, size=26, color=FG, bold=True)
    if subtitle:
        add_text(slide, 0.7, 1.18, 11.8, 0.40, subtitle, size=13.5, color=MUTED)
    # Footer
    add_rect(slide, 0.7, 7.02, 11.933, 0.015, fill_color=BORDER, border_color=None, radius=False)
    add_text(slide, 0.7, 7.10, 5.5, 0.25, "avrig.ai  |  AI Work Factory  |  Sponsor Pitch Deck", size=9.5, color=MUTED)
    if page_num is not None:
        add_text(slide, 11.4, 7.10, 1.23, 0.25, f"{page_num} / 12", size=9.5, color=MUTED, align=PP_ALIGN.RIGHT)


def add_framed_image(slide, img_path, left, top, width, height, caption=None):
    add_rect(slide, left - 0.06, top - 0.06, width + 0.12, height + 0.12, fill_color=CARD_BG_ALT, border_color=BORDER, radius=True)
    if img_path.exists():
        slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(width), height=Inches(height))
    else:
        add_text(slide, left + 0.2, top + height / 2 - 0.2, width - 0.4, 0.4, "Preview unavailable", size=12, color=MUTED, align=PP_ALIGN.CENTER)
    if caption:
        add_text(slide, left, top + height + 0.12, width, 0.28, caption, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: COVER
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_rect(s1, 0, 0, 13.333, 0.08, fill_color=BLUE, border_color=None, radius=False)

    add_pill(s1, 0.75, 0.85, "SPONSOR BRIEFING  ·  2026", bg_color=RGBColor(0x17, 0x25, 0x54), text_color=BLUE_LIGHT, width=2.45)
    add_text(s1, 0.75, 1.40, 5.8, 0.75, "avrig.ai", size=46, color=FG, bold=True)
    add_text(s1, 0.75, 2.22, 5.7, 0.85, "Automate the Work.\nA Person Signs It Off.", size=24, color=BLUE_LIGHT, bold=True, line_spacing=1.18)
    add_text(
        s1,
        0.75,
        3.30,
        5.55,
        1.55,
        "Automates configurable use-cases from software engineering and enterprise operations to omnichannel customer chatbots and personal assistants, with AI peer review, strict human sign-off, safe Vault credentials, and live token cost observability.",
        size=14.0,
        color=MUTED,
        line_spacing=1.35,
    )

    # Key capability pills
    add_pill(s1, 0.75, 5.05, "AI Peer Review + SLA", bg_color=EMERALD_BG, text_color=EMERALD, width=2.15)
    add_pill(s1, 3.03, 5.05, "HTTP API & TUI/CLI", bg_color=CARD_BG_ALT, text_color=FG, width=2.20)
    add_pill(s1, 0.75, 5.48, "Token & Cost Analytics", bg_color=CARD_BG_ALT, text_color=FG, width=2.25)
    add_pill(s1, 3.13, 5.48, "Omnichannel & 3D Office", bg_color=CARD_BG_ALT, text_color=FG, width=2.35)

    add_text(s1, 0.75, 6.45, 5.5, 0.55, "Presented by Wirianto Widjaja, Founder\nConfidential  ·  For Prospective Platform Sponsors", size=11, color=MUTED, line_spacing=1.35)

    # Right visual: Landing page screenshot
    add_framed_image(
        s1,
        ASSETS_DIR / "slide-landing.png",
        left=6.55,
        top=1.35,
        width=6.15,
        height=3.46,
        caption="Live avrig.ai platform landing experience (Dark Mode)",
    )
    add_framed_image(
        s1,
        ASSETS_DIR / "slide-overview.png",
        left=6.55,
        top=5.12,
        width=2.95,
        height=1.66,
    )
    add_framed_image(
        s1,
        ASSETS_DIR / "slide-vo.png",
        left=9.75,
        top=5.12,
        width=2.95,
        height=1.66,
    )

    # -------------------------------------------------------------------------
    # SLIDE 2: THE PROBLEM
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(
        s2,
        "The Enterprise Gap",
        "Why Enterprise AI Pilots Stall Before Production",
        "Autonomy without structure creates risk. Organizations need observable, auditable delivery rather than disconnected chat prompts.",
        page_num=2,
    )

    problems = [
        (
            "01",
            "Unstructured Autonomy",
            AMBER,
            "Ad-hoc agent chats generate uncoordinated artifacts with no stage lifecycle, clear role ownership, or repeatable process control.",
            [
                "No distinction between one-off projects and recurring operational runs.",
                "Context resets between sessions; teams repeat instructions manually.",
            ],
        ),
        (
            "02",
            "Ungoverned Approvals",
            RGBColor(0xEF, 0x44, 0x44),
            "Regulated and enterprise teams cannot allow AI agents to self-approve deliverables, financial reconciliations, or production changes.",
            [
                "Approval authority is often bolted on as an afterthought.",
                "AI assumptions get mixed into business requirements without human clarification.",
            ],
        ),
        (
            "03",
            "Broken Traceability",
            PURPLE,
            "Requirements, architecture, code, documents, and sign-offs live in separate silos, making audits and root-cause reviews expensive.",
            [
                "Hard to prove which artifact version satisfied which requirement.",
                "Institutional knowledge evaporates when staff or prompts change.",
            ],
        ),
    ]

    for idx, (num, heading, accent, summary, pts) in enumerate(problems):
        x = 0.7 + idx * 4.08
        add_rect(s2, x, 1.80, 3.78, 4.85, fill_color=CARD_BG, border_color=BORDER)
        add_rect(s2, x, 1.80, 3.78, 0.08, fill_color=accent, border_color=None, radius=False)
        add_text(s2, x + 0.25, 2.05, 0.8, 0.4, num, size=20, color=accent, bold=True)
        add_text(s2, x + 0.25, 2.50, 3.28, 0.45, heading, size=18, color=FG, bold=True)
        add_text(s2, x + 0.25, 3.05, 3.28, 1.20, summary, size=13, color=MUTED, line_spacing=1.3)
        add_rect(s2, x + 0.25, 4.35, 3.28, 0.015, fill_color=BORDER, border_color=None, radius=False)
        add_bullets(s2, x + 0.25, 4.55, 3.28, 1.85, pts, size=12.5, color=FG, space_after=10)

    # -------------------------------------------------------------------------
    # SLIDE 3: THE SOLUTION
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(
        s3,
        "The avrig.ai Solution",
        "A Virtual Company Where Humans and AI Deliver Together",
        "avrig.ai turns AI execution into an organized, observable, and traceable operating system for domain-based work delivery.",
        page_num=3,
    )

    pillars = [
        (
            "Configurable Lifecycles & Board/Gantt",
            BLUE_LIGHT,
            "Model any business or engineering domain as stages, activities, and gates across Single-Stream and Repetitive workstreams with synced Board, Gantt, and Late filters.",
        ),
        (
            "AI Peer Review + Human Gate SLA",
            EMERALD,
            "Planning work iterates with another AI position (such as a Senior Analyst) before reaching a human gate with configurable SLA and replies from Web, Telegram, WhatsApp, or Slack.",
        ),
        (
            "Token, Cache & Cost Observability",
            AMBER,
            "Route models across HTTP API and TUI/CLI providers with per-model Input/Cache/Output cost estimators, token optimization toggles, and live USD cost rollups per stage and job.",
        ),
        (
            "Version-Pinned Traceability & ERD",
            PURPLE,
            "Explicit epistemic status on every knowledge item, interactive Crow's Foot ERD modeling, and typed traceability links pinned to exact artifact versions.",
        ),
    ]

    for idx, (title, accent, desc) in enumerate(pillars):
        col = idx % 2
        row = idx // 2
        x = 0.7 + col * 6.12
        y = 1.85 + row * 2.45
        add_rect(s3, x, y, 5.82, 2.20, fill_color=CARD_BG, border_color=BORDER)
        add_rect(s3, x + 0.25, y + 0.28, 0.12, 0.42, fill_color=accent, border_color=None, radius=True)
        add_text(s3, x + 0.50, y + 0.28, 5.05, 0.42, title, size=17, color=FG, bold=True)
        add_text(s3, x + 0.25, y + 0.82, 5.32, 1.15, desc, size=13.5, color=MUTED, line_spacing=1.35)

    # -------------------------------------------------------------------------
    # SLIDE 4: PRODUCT WALKTHROUGH — WORKSPACE & GOVERNANCE BOARD
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(
        s4,
        "Product Showcase  ·  Workspace Console",
        "Domain Treeview, Workstream Table, Records & Approval Gates",
        "Operators switch domains/sub-domains above the Overview tabs (Board, Workstream, Record, Activity, Analytics) and govern every gate.",
        page_num=4,
    )

    add_rect(s4, 0.7, 1.75, 4.75, 4.95, fill_color=CARD_BG, border_color=BORDER)
    add_text(s4, 0.95, 1.98, 4.25, 0.35, "Core Workspace Capabilities", size=16, color=FG, bold=True)
    add_bullets(
        s4,
        0.95,
        2.45,
        4.25,
        4.05,
        [
            ("Synced Board & Gantt Views:", "Track Single-Stream and Repetitive workstreams with canonical Workstream IDs and synced All / Ongoing / Late / Finished filters."),
            ("Paginated Workstream & Activity Tables:", "Navigate high-volume workstreams and live ongoing job executions with clean pagination and dynamic workstream switching."),
            ("Planning & AI Review Iterations:", "Activity Detail records every iteration between the planning AI position and the Senior Analyst reviewer prior to human sign-off."),
            ("Token, Cache & USD Cost Analytics:", "Monitor Input, Cache, Output, and Cost ($) across lifecycle stages, activities, and jobs, linked directly to per-model pricing."),
            ("Human Approval Gate SLA:", "Enforce SLA thresholds with evidence-backed Approve/Reject decisions and omnichannel human reply indicators."),
        ],
        size=12.0,
        color=MUTED,
        space_after=9,
    )

    add_framed_image(
        s4,
        ASSETS_DIR / "slide-overview.png",
        left=5.75,
        top=1.78,
        width=6.85,
        height=3.85,
        caption="Live prototype: Overview with Domain/Sub-Domain treeview, Workstream ID picker, and synchronized Stage Board",
    )
    add_pill(s4, 5.75, 6.08, "Synced Board + Gantt", bg_color=EMERALD_BG, text_color=EMERALD, width=2.15)
    add_pill(s4, 8.05, 6.08, "AI Review Iterations", bg_color=CARD_BG_ALT, text_color=FG, width=2.15)
    add_pill(s4, 10.35, 6.08, "Cost ($) & Cache Telemetry", bg_color=RGBColor(0x17, 0x25, 0x54), text_color=BLUE_LIGHT, width=2.25)

    # -------------------------------------------------------------------------
    # SLIDE 5: CONFIGURABLE WORKFLOWS
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(
        s5,
        "Product Showcase  ·  Workflow & Governance Settings",
        "Configurable Lifecycles & Cross-Sub-Domain Workstream Triggers",
        "Design stages, failure return paths, and approval-triggered workstreams across nested domains inside a structured Settings tree.",
        page_num=5,
    )

    add_framed_image(
        s5,
        ASSETS_DIR / "slide-workflow.png",
        left=0.7,
        top=1.78,
        width=7.45,
        height=4.19,
        caption="Live prototype: Workflow Designer with On Approval Failure routing & Cross-Sub-Domain Workstream Triggers",
    )

    add_rect(s5, 8.45, 1.78, 4.18, 4.75, fill_color=CARD_BG, border_color=BORDER)
    add_text(s5, 8.70, 2.02, 3.68, 0.35, "Structured Platform Settings", size=16, color=FG, bold=True)
    add_bullets(
        s5,
        8.70,
        2.48,
        3.68,
        3.85,
        [
            ("Planning + AI Reviewer + SLA:", "Planning activities support automated peer review by another AI position (Senior Analyst) plus configurable human approval SLAs."),
            ("HTTP API & TUI/CLI Providers:", "Configure cloud APIs and CLI agents (Claude Code, Codex, Gemini CLI, OpenCode, Antigravity) with per-model cost estimators and token optimization."),
            ("Global AI Instructions:", "Maintain organization-wide AI position instructions with one-click Polish, Summarize, Undo, and Reset controls."),
            ("Full Infrastructure Suite:", "Manage Nodes (odd-quorum HA), Image, Compute (Docker, K8s, Kiri), PostgreSQL, IAM, Email, Channels (Omnichannel APIs & Social Media), and Vault PKI."),
        ],
        size=12.0,
        color=MUTED,
        space_after=10,
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: VIRTUAL OFFICE & AI EMPLOYEE CAST
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(
        s6,
        "Product Showcase  ·  Virtual Office, Infrastructure & Omnichannel",
        "3D Virtual Office, Live Infra Telemetry & Omnichannel Chat",
        "Watch AI positions collaborate in a full-width 3D office alongside auto-refreshing infrastructure metrics and external messaging channels.",
        page_num=6,
    )

    add_rect(s6, 0.7, 1.78, 4.45, 4.85, fill_color=CARD_BG, border_color=BORDER)
    add_text(s6, 0.95, 2.02, 3.95, 0.35, "Live Operations & Human-AI Loop", size=16, color=FG, bold=True)
    add_bullets(
        s6,
        0.95,
        2.48,
        3.95,
        3.95,
        [
            ("3D Virtual Office (DeskRPG):", "Full-width interactive virtual floor with Start Meeting, Restore Cast, Reload, and live presence for 7 specialized AI positions."),
            ("Auto-Refreshing Infra View:", "Real-time server & compute telemetry paired with a time-series root-cause analysis chart correlating service downtime with known errors."),
            ("Omnichannel Chatbot & Handover:", "Connect omnichannel API hubs, messaging apps, and social media accounts with dual human takeover (Omnichannel Queue + avrig.ai Chat) and composite session isolation."),
            ("Searchable Chat & Default Model:", "Search chat threads instantly and designate a default model for automatic chat summarization and thread title synthesis."),
        ],
        size=11.8,
        color=MUTED,
        space_after=9,
    )

    vo_img = ASSETS_DIR / "slide-vo.png" if (ASSETS_DIR / "slide-vo.png").exists() else ASSETS_DIR / "slide-vo.jpg"
    add_framed_image(
        s6,
        vo_img,
        left=5.45,
        top=1.78,
        width=7.18,
        height=4.04,
        caption="Live prototype: DeskRPG 3D Virtual Office with Founder and 6 online AI Employees seated in HQ",
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: KNOWLEDGE, ARTIFACTS & REPOSITORIES
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(
        s7,
        "Institutional Memory & Deliverables",
        "Knowledge, Stage Artifacts & Repositories in One Loop",
        "Every entry carries a Unique ID, SemVer 2.0.0 version, and domain-scoped traceability across the delivery lifecycle.",
        page_num=7,
    )

    cols = [
        (
            "Knowledge (KM)",
            BLUE_LIGHT,
            "Workspace & Platform Vaults",
            [
                ("Unique ID & Epistemic Status:", "Track KN-WS/KN-PL IDs, SemVer 2.0.0 versions, Canonicity, and inline editable Epistemic Status per item."),
                ("Salient Classification Tree:", "Collapsible treeview with expand/collapse toggle, YAML properties, and clickable [[Doc#Section]] links."),
                ("Upload, Replace & PDF Export:", "Upload or update existing entries with auto-classification and one-click direct binary PDF download."),
            ],
        ),
        (
            "Artifact (ART & ERD)",
            EMERALD,
            "Stage Deliverables & Data Modeling",
            [
                ("Interactive Crow's Foot ERD:", "Drag-and-drop enterprise data model diagrammer with +Entity, +Relationship, Auto Layout, Mermaid copy, pan/zoom, and full-screen expand."),
                ("Inline Search & Stage Filter:", "Search output artifacts by stage directly inside the panel, inspect Record drawers, and track ART-ID metadata."),
                ("Approve / Reject with Files:", "Review stage outputs and approve or reject with comments and supporting attachments."),
            ],
        ),
        (
            "Repository (GIT / Share)",
            PURPLE,
            "Domain-Scoped Code & Folders",
            [
                ("Per-Domain Repositories:", "Each Domain and Sub-Domain maps to its own Git repositories or Shared Folders."),
                ("Unified Explorer:", "Inspect folders, source previews, release tags, active branches, and issues in one view."),
                ("Granular Workspace Access:", "Grant or revoke workspace access per Assigned Sub-Domain by Organization Unit or User."),
            ],
        ),
    ]

    for idx, (title, accent, sub, pts) in enumerate(cols):
        x = 0.7 + idx * 4.08
        add_rect(s7, x, 1.80, 3.78, 4.90, fill_color=CARD_BG, border_color=BORDER)
        add_rect(s7, x, 1.80, 3.78, 0.08, fill_color=accent, border_color=None, radius=False)
        add_text(s7, x + 0.24, 2.04, 3.30, 0.36, title, size=18, color=FG, bold=True)
        add_text(s7, x + 0.24, 2.42, 3.30, 0.30, sub, size=12, color=accent, bold=True)
        add_bullets(s7, x + 0.24, 2.86, 3.30, 3.60, pts, size=12.5, color=MUTED, space_after=12)

    # -------------------------------------------------------------------------
    # SLIDE 8: GOVERNANCE & ENTERPRISE ARCHITECTURE
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(
        s8,
        "Enterprise-Grade Foundation",
        "Architecture Built for Security, Auditability & Control",
        "Designed from day one for private-cloud and on-premise enterprise deployment with strict governance invariants.",
        page_num=8,
    )

    # Left: Governance Invariants
    add_rect(s8, 0.7, 1.78, 5.75, 4.95, fill_color=CARD_BG, border_color=BORDER)
    add_text(s8, 0.95, 2.02, 5.25, 0.35, "Non-Negotiable Design Invariants", size=16.5, color=EMERALD, bold=True)
    invariants = [
        ("Guardrail::check_action", "Hard-blocks agents from executing ApproveArtifact. Mutating tool calls require audit records."),
        ("Explicit Epistemic Status", "6 canonical levels editable per Knowledge item distinguish authoritative baselines from reference practices and agent inferences."),
        ("7-State Artifact Lifecycle", "Draft -> Candidate -> Validated -> Reviewed -> Approved (with terminal Superseded / Rejected states)."),
        ("Versioned Traceability Graph", "Typed links (DerivedFrom, Satisfies, ImplementedBy, VerifiedBy, DeployedAs) pinned to exact versions."),
    ]
    for i, (k, v) in enumerate(invariants):
        y = 2.52 + i * 1.02
        add_rect(s8, 0.95, y, 5.25, 0.88, fill_color=CARD_BG_ALT, border_color=BORDER)
        add_text(s8, 1.12, y + 0.10, 4.90, 0.26, k, size=12.5, color=FG, bold=True)
        add_text(s8, 1.12, y + 0.38, 4.90, 0.44, v, size=11.5, color=MUTED, line_spacing=1.2)

    # Right: Technology Stack Layers
    add_rect(s8, 6.78, 1.78, 5.85, 4.95, fill_color=CARD_BG, border_color=BORDER)
    add_text(s8, 7.03, 2.02, 5.35, 0.35, "Production Technology Stack", size=16.5, color=BLUE_LIGHT, bold=True)
    layers = [
        ("Client & Omnichannel", "Web Console, Tauri Desktop, Mobile, Bevy PET, Omnichannel API Hubs & Social Media Channels", BLUE),
        ("Core Rust Runtime", "avrig-harness, avrig-sdlc, Axum HTTP/WebSocket API, Guardrail Engine & HTTP/CLI Model Router", PURPLE),
        ("Identity & Security", "Rauthy OIDC/IAM, Google & Apple ID SSO, Platform Admin RBAC, Vault PKI & Messaging Senders", EMERALD),
        ("Compute & Data Infra", "Odd-Quorum Nodes, Docker/K8s/Kiri Compute, PostgreSQL 16 EDM, Garage S3 & Token/Cost Telemetry", AMBER),
    ]
    for i, (layer, desc, accent) in enumerate(layers):
        y = 2.52 + i * 1.02
        add_rect(s8, 7.03, y, 5.35, 0.88, fill_color=CARD_BG_ALT, border_color=BORDER)
        add_rect(s8, 7.03, y, 0.10, 0.88, fill_color=accent, border_color=None, radius=False)
        add_text(s8, 7.26, y + 0.10, 4.95, 0.26, layer, size=12.5, color=FG, bold=True)
        add_text(s8, 7.26, y + 0.38, 4.95, 0.44, desc, size=11.5, color=MUTED, line_spacing=1.2)

    # -------------------------------------------------------------------------
    # SLIDE 9: TARGET MARKETS & USE CASES
    # -------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(
        s9,
        "Market Versatility",
        "High-Value Use Cases Across Industries",
        "One governed platform adapts to both complex engineering initiatives and high-frequency operational workflows.",
        page_num=9,
    )

    use_cases = [
        (
            "Software & Platform Engineering",
            "Single-Stream Lifecycle",
            BLUE_LIGHT,
            "End-to-end SDLC from requirements, architecture, and data modeling to implementation, automated testing, and release sign-off.",
        ),
        (
            "Finance & Payments Operations",
            "Repetitive Process Instance",
            EMERALD,
            "Daily settlement reconciliation matching bank clearing files against the general ledger, triaging exceptions, and routing to Controller sign-off.",
        ),
        (
            "Risk, Audit & Regulatory Compliance",
            "Repetitive / Periodic Audits",
            AMBER,
            "Automated evidence collection, policy cross-checking, and version-pinned audit packages with mandatory human officer approval.",
        ),
        (
            "Omnichannel Customer Support & Chatbot",
            "Intent Sub-Domains",
            PURPLE,
            "Omnichannel API & social media chatbots answering from Approved Knowledge and triggering governed workstreams across Product Q&A, Refunds, Billing/Tax, and Technical Support with dual human handover.",
        ),
    ]

    for idx, (title, tag, accent, desc) in enumerate(use_cases):
        col = idx % 2
        row = idx // 2
        x = 0.7 + col * 6.12
        y = 1.82 + row * 2.48
        add_rect(s9, x, y, 5.82, 2.22, fill_color=CARD_BG, border_color=BORDER)
        add_text(s9, x + 0.26, y + 0.24, 3.65, 0.40, title, size=16.5, color=FG, bold=True)
        add_pill(s9, x + 3.85, y + 0.26, tag, bg_color=CARD_BG_ALT, text_color=accent, width=1.78)
        add_text(s9, x + 0.26, y + 0.80, 5.30, 1.20, desc, size=13.5, color=MUTED, line_spacing=1.35)

    # -------------------------------------------------------------------------
    # SLIDE 10: ROADMAP & MILESTONES
    # -------------------------------------------------------------------------
    # -------------------------------------------------------------------------
    # SLIDE 10: PERSONAL ASSISTANT WORKSPACE
    # -------------------------------------------------------------------------
    s_pa = prs.slides.add_slide(blank)
    set_bg(s_pa)
    add_header(
        s_pa,
        "Personal Productivity Use Case",
        "Dedicated Personal Assistant Workspace & Governed Routines",
        "Every user gets one isolated Personal Workspace with Brief, Calendar, Personal Analytics, configurable Persona, and safe Vault credential handoff.",
        page_num=10,
    )

    add_rect(s_pa, 0.7, 1.82, 5.45, 4.92, fill_color=CARD_BG, border_color=BORDER)
    add_text(s_pa, 0.95, 2.02, 4.95, 0.34, "Isolated Personal Scope & Automation", size=16.5, color=BLUE_LIGHT, bold=True)
    add_bullets(
        s_pa,
        0.95,
        2.48,
        4.95,
        4.10,
        [
            ("One Personal Workspace per User:", "Strictly isolated from Business domains under the Personal User role, with one-click switching back to Business Workspaces."),
            ("Brief, Calendar & Analytics:", "Morning routine briefings, alerts, interactive to-dos, list and monthly calendar views, and personal token/cost telemetry."),
            ("Scheduled & On-Demand Routines:", "Automated weekday briefings delivered to Telegram and WhatsApp, plus ad-hoc meeting prep and travel research."),
            ("Configuration Agent & Safe Vault Entry:", "Conversational setup of Persona, Connectors, Tools, Skills, Repositories, Knowledge, and Artifacts without secrets ever entering chat history."),
            ("Human-Only Outbound Guardrail:", "Read-only triage runs automatically while outbound replies stay draft-only until explicitly approved."),
        ],
        size=12.0,
        color=MUTED,
        space_after=9,
    )

    add_framed_image(
        s_pa,
        ASSETS_DIR / "slide-personal.png",
        left=6.42,
        top=1.88,
        width=6.20,
        height=3.49,
        caption="Live Personal Workspace Overview: Routine Briefings, Alerts & Personal To-Do",
    )
    add_rect(s_pa, 6.42, 5.82, 6.20, 0.92, fill_color=CARD_BG_ALT, border_color=BORDER)
    add_pill(s_pa, 6.62, 6.08, "Persona & Routines", bg_color=EMERALD_BG, text_color=EMERALD, width=1.85)
    add_pill(s_pa, 8.60, 6.08, "List & Calendar Grid", bg_color=RGBColor(0x17, 0x25, 0x54), text_color=BLUE_LIGHT, width=1.90)
    add_pill(s_pa, 10.63, 6.08, "Vault Zero-Leak", bg_color=CARD_BG, text_color=AMBER, width=1.78)

    # -------------------------------------------------------------------------
    # SLIDE 11: ROADMAP
    # -------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(
        s10,
        "Execution Plan",
        "Product Roadmap & Delivery Milestones",
        "De-risked progression from working interactive prototype and Rust core foundation to enterprise pilot and scale.",
        page_num=11,
    )

    phases = [
        (
            "PHASE 1",
            "Foundation & Prototype",
            "COMPLETE",
            EMERALD,
            [
                "System & technology architecture baselines in Vault.",
                "Rust governance invariants & SDLC domain crates.",
                "Interactive prototype: Board/Gantt, Crow's Foot ERD, Cost/Cache analytics & TUI/CLI routing.",
                "Live 3D DeskRPG Office, Infra RCA charts & Omnichannel Profile/Messaging.",
            ],
        ),
        (
            "PHASE 2",
            "Runtime & Orchestration",
            "IN PROGRESS",
            BLUE_LIGHT,
            [
                "Connect Axum API & PostgreSQL EDM to live UI.",
                "Persistent Workstream execution & stage state machine.",
                "Multi-agent tool execution with guardrail audit logs.",
                "Automated agent:km classification pipeline.",
            ],
        ),
        (
            "PHASE 3",
            "Sponsor Pilot Deployment",
            "NEXT",
            AMBER,
            [
                "Deploy first two production domains: Software Engineering & Finance Reconciliation.",
                "Enterprise SSO/Rauthy RBAC & Vault PKI hardening.",
                "Token cost governance & SLA analytics.",
            ],
        ),
        (
            "PHASE 4",
            "Scale & Ecosystem",
            "FUTURE",
            PURPLE,
            [
                "Reusable Domain Workflow Blueprints library.",
                "Private-cloud, on-premise & multi-tenant SaaS options.",
                "Partner SDK for custom agents, tools & ERP connectors.",
            ],
        ),
    ]

    for idx, (ph, name, status, accent, pts) in enumerate(phases):
        x = 0.7 + idx * 3.05
        add_rect(s10, x, 1.82, 2.82, 4.90, fill_color=CARD_BG, border_color=BORDER)
        add_rect(s10, x, 1.82, 2.82, 0.08, fill_color=accent, border_color=None, radius=False)
        add_text(s10, x + 0.20, 2.02, 1.3, 0.26, ph, size=10.5, color=accent, bold=True)
        add_pill(s10, x + 1.48, 2.00, status, bg_color=CARD_BG_ALT, text_color=accent, width=1.15)
        add_text(s10, x + 0.20, 2.40, 2.42, 0.55, name, size=15.5, color=FG, bold=True, line_spacing=1.15)
        add_rect(s10, x + 0.20, 3.05, 2.42, 0.015, fill_color=BORDER, border_color=None, radius=False)
        add_bullets(s10, x + 0.20, 3.22, 2.42, 3.35, pts, size=11.5, color=MUTED, space_after=9)

    # -------------------------------------------------------------------------
    # SLIDE 11: SPONSORSHIP OPPORTUNITY & CTA
    # -------------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_header(
        s11,
        "Partnership & Sponsorship",
        "Partner with avrig.ai to Shape Governed Agentic Delivery",
        "We are inviting strategic sponsors and design partners to accelerate production rollout and co-define domain blueprints.",
        page_num=12,
    )

    # Left card: What Sponsors Gain
    add_rect(s11, 0.7, 1.82, 5.80, 3.65, fill_color=CARD_BG, border_color=BORDER)
    add_text(s11, 0.95, 2.06, 5.30, 0.36, "What Sponsors Receive", size=17, color=EMERALD, bold=True)
    add_bullets(
        s11,
        0.95,
        2.55,
        5.30,
        2.75,
        [
            ("Design Partner Priority:", "Direct input into domain workflows, ERP/tool connectors, and governance policies."),
            ("Early Pilot Access:", "Dedicated private deployment for one Single-Stream or Repetitive operational process."),
            ("Full IP & Data Sovereignty:", "Private-cloud or on-premise ready architecture with Vault-managed credentials."),
            ("Executive Visibility:", "Measurable cycle-time, exception-handling, and token-efficiency telemetry."),
        ],
        size=12.5,
        color=MUTED,
        space_after=10,
    )

    # Right card: How Sponsorship Accelerates Delivery
    add_rect(s11, 6.83, 1.82, 5.80, 3.65, fill_color=CARD_BG, border_color=BORDER)
    add_text(s11, 7.08, 2.06, 5.30, 0.36, "Where Sponsorship Accelerates Impact", size=17, color=BLUE_LIGHT, bold=True)
    add_bullets(
        s11,
        7.08,
        2.55,
        5.30,
        2.75,
        [
            ("Core Orchestration Runtime:", "Completing the live Rust multi-agent execution engine and Workstream scheduler."),
            ("Production Pilot Hardening:", "Enterprise RBAC, SSO integration, compliance logging, and automated E2E verification."),
            ("Domain Blueprint Packs:", "Packaging turnkey workflows for Software Engineering, Finance Ops, and Compliance."),
            ("Dedicated Onboarding:", "Hands-on engineering support to migrate your first governed workflow."),
        ],
        size=12.5,
        color=MUTED,
        space_after=10,
    )

    # Bottom CTA Banner
    add_rect(s11, 0.7, 5.75, 11.93, 1.05, fill_color=RGBColor(0x13, 0x20, 0x38), border_color=BLUE)
    add_text(s11, 1.0, 5.92, 7.8, 0.38, "Ready for a Live Walkthrough of avrig.ai?", size=18, color=FG, bold=True)
    add_text(s11, 1.0, 6.32, 8.2, 0.32, "Wirianto Widjaja  ·  Founder, avrig.ai  ·  Live interactive prototype & technical architecture review available on request", size=12, color=MUTED)
    add_pill(s11, 9.75, 6.08, "Schedule Sponsor Demo", bg_color=BLUE, text_color=FG, width=2.55)

    prs.save(str(OUT_PPTX))
    prs.save(str(VERSIONED_PPTX))
    print(f"Saved presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024:.1f} KB, {len(prs.slides)} slides)")
    print(f"Saved versioned copy: {VERSIONED_PPTX}")


if __name__ == "__main__":
    build_deck()
