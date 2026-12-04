#!/usr/bin/env python3
"""Build the current RoboFix Edge 2.0 Homingo PowerPoint and narrated MP4.

The deck is editable PowerPoint content. The video is a slide-based narrated
walkthrough using the current dashboard screenshot and saved partial SLAM map.
No simulation results are fabricated or promoted to full-arena success.
"""
from __future__ import annotations

import os
import subprocess
import textwrap
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "images"
PRESENTATIONS = ROOT / "presentations"
MEDIA = ROOT / "media"
TMP = Path("/tmp/robofix-homingo-assets-2026-12-04")
PRESENTATIONS.mkdir(exist_ok=True)
MEDIA.mkdir(exist_ok=True)
TMP.mkdir(exist_ok=True)

PPTX_OUT = PRESENTATIONS / "Robofix-Edge-2-Homing-2026-12-04.pptx"
VIDEO_OUT = MEDIA / "robofix-edge-2-voiceover-demo-2026-12-04.mp4"
SCRIPT_OUT = ROOT / "docs" / "HOMINGO_DEMO_SCRIPT.md"

DARK = "071426"
PANEL = "10233B"
PANEL2 = "142B46"
BLUE = "2EA7FF"
CYAN = "55DDE5"
WHITE = "F4F8FF"
MUTED = "A9BBD0"
GREEN = "54D6A0"
AMBER = "FFC86B"
RED = "FF8C8C"
FONT = "Aptos"

DASH = IMG / "robofix-live-dashboard-hero-2026-12-04.png"
MAP = IMG / "robofix-frontier-edgeaware-partial-2026-12-04.png"
RUNTIME = IMG / "robofix-edge-2-runtime-status.jpg"
TRIALS = IMG / "robofix-edge-2-nav2-trials.jpg"

SCENES = [
    {
        "title": "RoboFix Edge 2.0",
        "section": "INTRODUCTION",
        "narration": "Hello. RoboFix Edge 2.0 is a human-supervised robotics diagnostics and simulation-navigation platform.",
        "eyebrow": "HOMINGO HACK DAYS 2026  /  AGENTS",
        "body": "One robot. One evidence-driven dashboard. A simulation-first autonomy stack.",
        "image": DASH,
        "foot": "Simulation-only research prototype"
    },
    {
        "title": "The engineering problem",
        "section": "WHY IT EXISTS",
        "narration": "Robot debugging splits across ROS graphs, sensor streams, maps and logs. RoboFix brings that evidence into one local workflow.",
        "eyebrow": "FRAGMENTED ROBOTICS DEBUGGING",
        "body": "ROS graph  •  Sensor telemetry  •  Mapping  •  Navigation  •  Incident evidence",
        "image": None,
        "foot": "Deterministic checks first; AI explanations second"
    },
    {
        "title": "System architecture",
        "section": "HOW IT WORKS",
        "narration": "Gazebo simulates one blue robot. ROS 2 carries LiDAR, odometry and TF. SLAM Toolbox maps; Nav2 plans; the dashboard presents the evidence.",
        "eyebrow": "GAZEBO  →  ROS 2  →  SLAM / NAV2  →  DASHBOARD",
        "body": "Gazebo robot → ROS 2 bridge → LiDAR + odometry → SLAM map and Nav2 costmaps → human-supervised dashboard",
        "image": DASH,
        "foot": "The local language model does not command the robot"
    },
    {
        "title": "Live dashboard and perception",
        "section": "CURRENT BUILD CAPTURE",
        "narration": "This is the actual running dashboard. The captured scan had 360 samples, 299 valid returns, a 1.38 metre nearest return and 2.69 metre front clearance.",
        "eyebrow": "LIVE STREAMLIT APP  /  CAPTURED 4 DECEMBER 2026",
        "body": "360 LaserScan samples  •  299 valid returns  •  1.38 metre nearest return  •  2.69 metre front clearance",
        "image": DASH,
        "foot": "Values shown are from the captured local session"
    },
    {
        "title": "SLAM mapping result",
        "section": "PARTIAL OCCUPANCY GRID",
        "narration": "The latest saved map is 279 by 240 cells at five-centimetre resolution. Its last arena-coverage estimate was 75.6 percent; it is partial.",
        "eyebrow": "SLAM TOOLBOX  /  SAVED MAP EXPORT",
        "body": "279 × 240 cells  •  0.05 metre resolution  •  75.6% last-reported arena estimate",
        "image": MAP,
        "foot": "Partial map only — not full-arena completion"
    },
    {
        "title": "Nav2 readiness and trial outcome",
        "section": "SAFETY-GATED SIMULATION",
        "narration": "All seven Nav2 lifecycle nodes were active. Preflight found zero hard-lethal cells inside the stationary footprint. Four frontier goals were attempted, with zero verified arrivals.",
        "eyebrow": "NAV2 LIFECYCLE  /  COSTMAPS  /  FOOTPRINT PREFLIGHT",
        "body": "7 of 7 lifecycle nodes active  •  0 hard-lethal cells in stationary footprint  •  4 goals attempted / 0 verified arrivals",
        "image": RUNTIME,
        "foot": "Latest frontier run incomplete; no safety checks were bypassed"
    },
    {
        "title": "Frontier detection update",
        "section": "SOFTWARE IMPROVEMENTS",
        "narration": "We added boundary-aware frontier detection and grid-index safeguards. The full regression suite now passes 105 tests. Collision checks remain enabled.",
        "eyebrow": "BOUNDARY-AWARE FRONTIER GEOMETRY",
        "body": "Map-edge detection  •  bounded grid indices  •  no row-wrap components  •  full-footprint path validation",
        "image": MAP,
        "foot": "Safety filters remain active"
    },
    {
        "title": "Evidence, local AI and human review",
        "section": "INCIDENT CENTER",
        "narration": "Local Ollama explains supplied evidence and possible causes. It does not repair the robot or replace operator decisions.",
        "eyebrow": "LOCAL QWEN 2.5  /  HUMAN-SUPERVISED",
        "body": "Observed evidence → bounded analysis → possible causes → read-only checks → human decision",
        "image": DASH,
        "foot": "AI explanations are not proof of root cause"
    },
    {
        "title": "Evaluation and limitations",
        "section": "HONEST RESULTS",
        "narration": "This exploration run did not finish the arena. The operator stop was acknowledged and measured velocity returned to zero. No physical robot was tested.",
        "eyebrow": "105 AUTOMATED TESTS PASSED",
        "body": "75.6% partial coverage  •  4 frontier goals attempted  •  0 verified arrivals  •  full arena not completed",
        "image": TRIALS,
        "foot": "Software tests and live navigation outcomes are separate measurements"
    },
    {
        "title": "Next steps",
        "section": "ROADMAP",
        "narration": "Next, we will diagnose Nav2 aborts, improve accessible frontier choices and repeat controlled mapping trials. Thank you.",
        "eyebrow": "REPEATABLE AUTONOMY RESEARCH",
        "body": "Diagnose controller progress → improve frontier accessibility → repeat controlled runs → publish benchmark results",
        "image": MAP,
        "foot": "No physical robot validation or full-arena completion claimed"
    },
]

def rgb(hexstr: str) -> RGBColor:
    return RGBColor.from_string(hexstr)

def font_for(size: int, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Aptos.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size, index=0)
            except Exception:
                pass
    return ImageFont.load_default()

def ppt_text(slide, text, x, y, w, h, size=18, color=WHITE, bold=False,
             font=FONT, align=None, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.025)
    tf.margin_bottom = Inches(0.025)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.text = text
    if align is not None:
        p.alignment = align
    for run in p.runs:
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return box

def ppt_rect(slide, x, y, w, h, fill=PANEL, line=None, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    if line:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def ppt_base(title, section, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb(DARK)
    ppt_rect(slide, 0, 0, 0.12, 7.5, BLUE)
    ppt_text(slide, "ROBOFIX  /  EDGE 2.0", 0.55, 0.22, 3.4, 0.28, 10, CYAN, True)
    ppt_text(slide, section.upper(), 10.0, 0.22, 2.75, 0.28, 9, MUTED, True, align=PP_ALIGN.RIGHT)
    ppt_text(slide, title, 0.60, 0.76, 12.1, 0.74, 28, WHITE, True)
    ppt_rect(slide, 0.62, 1.58, 12.0, 0.025, "24405F")
    ppt_text(slide, "HOMINGO HACK DAYS 2026  •  SIMULATION-ONLY RESEARCH", 0.6, 7.15, 8.0, 0.18, 8, MUTED)
    ppt_text(slide, f"{page:02d} / {len(SCENES):02d}", 11.75, 7.15, 0.9, 0.18, 8, MUTED, align=PP_ALIGN.RIGHT)
    return slide

def add_ppt_image(slide, path, x, y, w, h):
    if not path or not Path(path).exists():
        return
    # Add image into a panel while preserving aspect ratio by Pillow crop.
    with Image.open(path) as im:
        im = im.convert("RGB")
        target = (int(w * 120), int(h * 120))
        fitted = ImageOps.contain(im, target)
        canvas = Image.new("RGB", target, (12, 27, 46))
        canvas.paste(fitted, ((target[0]-fitted.width)//2, (target[1]-fitted.height)//2))
        temp = TMP / f"ppt_img_{Path(path).stem}_{x}_{y}.jpg"
        canvas.save(temp, quality=92)
    slide.shapes.add_picture(str(temp), Inches(x), Inches(y), Inches(w), Inches(h))

def create_pptx():
    global prs
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "RoboFix Edge 2.0 — Homingo Hack Days 2026"
    prs.core_properties.subject = "Human-supervised robotics diagnostics and simulation navigation"
    prs.core_properties.author = "RoboFix Edge 2.0 project"
    prs.core_properties.keywords = "ROS 2, Gazebo, SLAM, Nav2, robotics, simulation"

    # 1. Cover
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(DARK)
    ppt_rect(s, 0, 0, 0.16, 7.5, BLUE)
    ppt_text(s, "HOMINGO HACK DAYS 2026  /  AGENTS TRACK", 0.75, 0.72, 5.8, 0.3, 10, CYAN, True)
    ppt_text(s, "RoboFix\nEdge 2.0", 0.75, 1.45, 5.8, 1.8, 38, WHITE, True)
    ppt_text(s, "Human-supervised robotics diagnostics\nand simulation navigation research", 0.80, 3.55, 5.5, 1.1, 20, MUTED)
    ppt_rect(s, 0.80, 5.18, 4.8, 0.06, BLUE)
    ppt_text(s, "ROS 2 Humble  •  Gazebo Fortress  •  SLAM Toolbox  •  Nav2  •  Local Ollama", 0.8, 5.45, 5.7, 0.55, 11, CYAN, True)
    add_ppt_image(s, DASH, 6.75, 0.9, 5.9, 5.35)
    ppt_text(s, "4 December 2026  |  Simulation-only prototype", 0.8, 7.04, 6.0, 0.2, 8, MUTED)

    # 2. Problem and response
    s = ppt_base("The problem: robotics evidence is fragmented", "Problem", 2)
    cards = [
        ("SYSTEM STATE", "Nodes, topics and services must be checked against the expected ROS graph."),
        ("SENSOR EVIDENCE", "Odometry and LiDAR readings need freshness, quality and context."),
        ("AUTONOMY STATE", "Mapping and navigation failures need traceable evidence, not guesses."),
    ]
    for i,(h,b) in enumerate(cards):
        x=0.7+i*4.12
        ppt_rect(s,x,2.05,3.75,2.1,PANEL,line="24405F",radius=True)
        ppt_text(s,h,x+0.22,2.32,3.3,0.3,12,CYAN,True)
        ppt_text(s,b,x+0.22,2.85,3.25,1.0,16,WHITE)
    ppt_rect(s,0.72,4.65,11.95,1.2,PANEL2,radius=True)
    ppt_text(s,"ROBOFIX RESPONSE",0.98,4.92,2.1,0.25,11,AMBER,True)
    ppt_text(s,"Bring diagnostics, measured telemetry, SLAM / Nav2 state and human-reviewed AI explanations into one local workflow.",3.0,4.84,9.25,0.64,17,WHITE,True)

    # 3. Architecture
    s = ppt_base("One simulation pipeline, with the operator in control", "Architecture", 3)
    blocks = [
        ("GAZEBO", "Single blue robot"),
        ("ROS 2", "Bridge • odom • TF • LiDAR"),
        ("SLAM + NAV2", "Map • costmaps • actions"),
        ("ROBOFIX UI", "Diagnostics • telemetry"),
        ("LOCAL AI", "Evidence explanation"),
    ]
    xs=[0.55,3.07,5.59,8.11,10.63]
    for i,(h,b) in enumerate(blocks):
        ppt_rect(s,xs[i],2.35,2.12,1.48,PANEL,line="2B4B6C",radius=True)
        ppt_text(s,h,xs[i]+0.14,2.67,1.83,0.28,12,CYAN,True,align=PP_ALIGN.CENTER)
        ppt_text(s,b,xs[i]+0.12,3.05,1.88,0.54,12,WHITE,align=PP_ALIGN.CENTER)
        if i<4:
            ppt_text(s,"→",xs[i]+2.13,2.86,0.36,0.35,22,BLUE,True,align=PP_ALIGN.CENTER)
    ppt_rect(s,0.75,4.55,11.82,1.1,PANEL2,radius=True)
    ppt_text(s,"HUMAN SUPERVISION",1.0,4.86,2.35,0.28,11,AMBER,True)
    ppt_text(s,"The AI explains evidence; deterministic checks and the operator govern system decisions.",3.45,4.78,8.7,0.54,16,WHITE,True)
    ppt_text(s,"No autonomous repair, physical robot control or learned human-like controller is claimed.",0.85,6.2,11.4,0.35,12,MUTED)

    # 4. Current dashboard
    s = ppt_base("Live dashboard and measured perception", "Current build", 4)
    add_ppt_image(s,DASH,0.72,1.95,7.55,4.45)
    ppt_rect(s,8.55,2.05,3.95,3.95,PANEL,line="24405F",radius=True)
    metrics=[("360","LaserScan samples"),("299","Valid range returns"),("1.38 m","Nearest return"),("2.69 m","Front clearance")]
    for i,(v,l) in enumerate(metrics):
        y=2.37+i*0.83
        ppt_text(s,v,8.88,y,1.42,0.38,22,CYAN,True)
        ppt_text(s,l,10.25,y+0.03,1.95,0.34,11,WHITE)
    ppt_text(s,"Values visible in the captured local app session. Range returns are not semantic object detections.",0.82,6.53,11.6,0.28,10,MUTED)

    # 5. SLAM map
    s = ppt_base("Latest saved SLAM map: partial coverage", "Mapping", 5)
    add_ppt_image(s,MAP,0.85,1.95,6.0,4.55)
    ppt_rect(s,7.25,2.05,4.85,3.9,PANEL,line="24405F",radius=True)
    ppt_text(s,"75.6%",7.65,2.47,3.6,0.8,34,CYAN,True)
    ppt_text(s,"Last-reported fixed-arena coverage before the operator stop",7.68,3.34,3.75,0.76,15,WHITE)
    ppt_text(s,"279 × 240",7.68,4.36,2.5,0.42,20,WHITE,True)
    ppt_text(s,"cells  •  0.05 m resolution",7.68,4.82,3.8,0.32,12,MUTED)
    ppt_text(s,"The export is partial. The arena was not fully mapped.",7.68,5.42,3.8,0.52,12,AMBER,True)

    # 6. Nav2 readiness and exploration outcome
    s = ppt_base("Nav2 is integrated; exploration still needs work", "Navigation", 6)
    stats=[("7 / 7","Nav2 lifecycle nodes active"),("0","Hard-lethal cells in stationary footprint"),("4","Frontier goals attempted"),("0","Verified arrivals in latest frontier run")]
    for i,(v,l) in enumerate(stats):
        col=i%2; row=i//2; x=0.75+col*6.0; y=2.05+row*1.68
        ppt_rect(s,x,y,5.5,1.25,PANEL,line="24405F",radius=True)
        ppt_text(s,v,x+0.25,y+0.22,1.65,0.48,26,CYAN if i<2 else AMBER,True)
        ppt_text(s,l,x+2.05,y+0.32,3.08,0.58,13,WHITE,True)
    ppt_text(s,"The explorer acknowledged the operator stop; measured odometry velocity returned to zero.",0.85,5.68,11.7,0.5,13,GREEN,True)

    # 7. Algorithm and tests
    s = ppt_base("Frontier detection is now boundary-aware", "Engineering", 7)
    items=[
        ("MAP-EDGE FRONTIERS","Unknown space beyond the published grid edge can now be considered."),
        ("INDEX SAFETY","Clearance propagation and connected components guard grid boundaries."),
        ("PATH VALIDATION","Nav2 path and full robot footprint remain hard safety gates."),
        ("REGRESSION TESTS","Four new geometry cases; full suite now 105 passed."),
    ]
    for i,(h,b) in enumerate(items):
        col=i%2; row=i//2; x=0.78+col*5.95; y=2.0+row*1.75
        ppt_rect(s,x,y,5.45,1.34,PANEL,line="24405F",radius=True)
        ppt_text(s,h,x+0.22,y+0.22,4.95,0.28,11,CYAN,True)
        ppt_text(s,b,x+0.22,y+0.62,4.92,0.54,13,WHITE)
    ppt_text(s,"Test success validates software paths; it does not establish full-arena autonomy.",0.88,5.82,11.5,0.35,12,AMBER,True)

    # 8. Evidence and AI
    s = ppt_base("Local AI explains evidence — people make decisions", "Incident Center", 8)
    flow=[("OBSERVATIONS","ROS graph, telemetry, logs"),("ANALYSIS","Local Qwen 2.5 via Ollama"),("REVIEW","Possible causes + read-only checks"),("DECISION","Human operator")]
    for i,(h,b) in enumerate(flow):
        x=0.62+i*3.12
        ppt_rect(s,x,2.35,2.55,1.65,PANEL,line="24405F",radius=True)
        ppt_text(s,h,x+0.14,2.7,2.25,0.28,11,CYAN,True,align=PP_ALIGN.CENTER)
        ppt_text(s,b,x+0.16,3.12,2.23,0.62,13,WHITE,align=PP_ALIGN.CENTER)
        if i<3:
            ppt_text(s,"→",x+2.58,2.98,0.42,0.34,20,BLUE,True,align=PP_ALIGN.CENTER)
    ppt_rect(s,0.85,4.7,11.4,1.05,PANEL2,radius=True)
    ppt_text(s,"RoboFix keeps observations separate from possible explanations. It does not execute autonomous repairs.",1.15,5.0,10.8,0.4,15,WHITE,True,align=PP_ALIGN.CENTER)

    # 9. Evaluation / limitations
    s = ppt_base("Measured progress and known limitations", "Evaluation", 9)
    ppt_rect(s,0.75,2.0,5.55,3.85,PANEL,line="24405F",radius=True)
    ppt_text(s,"SUPPORTED EVIDENCE",1.0,2.3,4.8,0.25,11,CYAN,True)
    ppt_text(s,"105 tests passed\\n7/7 Nav2 lifecycle nodes active at preflight\\n75.6% last-reported partial arena estimate\\nOperator stop acknowledged; zero velocity after stop",1.0,2.82,4.85,2.25,15,WHITE)
    ppt_rect(s,6.8,2.0,5.55,3.85,PANEL,line="5A3D3D",radius=True)
    ppt_text(s,"NOT YET VERIFIED",7.05,2.3,4.8,0.25,11,AMBER,True)
    ppt_text(s,"Full-arena exploration\\nReliable frontier goal completion\\nLong-route / multi-obstacle performance\\nPhysical robot operation or hardware safety",7.05,2.82,4.8,2.25,15,WHITE)
    ppt_text(s,"Latest frontier run: 4 goals attempted, 0 verified arrivals. See the trial report for detail.",0.86,6.2,11.6,0.34,11,MUTED,True)

    # 10. Roadmap
    s = ppt_base("Next: make exploration repeatable", "Roadmap", 10)
    steps=[
        ("01","Trace Nav2 aborts with fresh controller, odometry, costmap and action-result logs."),
        ("02","Improve frontier approach-point accessibility without weakening collision checking."),
        ("03","Repeat from a reproducible initial pose and measure completed goals, map coverage and time."),
        ("04","Publish benchmark evidence and limitations with the next verified build."),
    ]
    for i,(n,b) in enumerate(steps):
        y=2.05+i*0.92
        ppt_rect(s,0.85,y,0.82,0.62,BLUE,radius=True)
        ppt_text(s,n,0.96,y+0.17,0.6,0.22,12,DARK,True,align=PP_ALIGN.CENTER)
        ppt_text(s,b,1.95,y+0.1,9.9,0.48,14,WHITE)
    ppt_text(s,"RoboFix Edge 2.0  •  simulation-first robotics research  •  thank you",0.9,6.25,11.2,0.42,15,CYAN,True)
    ppt_text(s,"Evidence captured 4 December 2026. No physical-robot validation is claimed.",0.9,6.74,11.0,0.26,9,MUTED)

    prs.save(PPTX_OUT)

def draw_video_frame(scene, idx, total):
    W,H=1600,900
    im=Image.new("RGB",(W,H),(7,20,38))
    d=ImageDraw.Draw(im)
    f_small=font_for(22); f_label=font_for(24); f_title=font_for(54); f_body=font_for(30); f_metric=font_for(58)
    d.rectangle((0,0,14,H),fill=(46,167,255))
    d.text((70,45),"ROBOFIX  /  EDGE 2.0",font=f_small,fill=(85,221,229))
    d.text((1150,48),scene["section"],font=f_small,fill=(169,187,208))
    d.line((70,100,1530,100),fill=(36,64,95),width=2)
    d.text((70,145),scene["title"],font=f_title,fill=(244,248,255))
    d.rounded_rectangle((70,245,1530,790),radius=25,fill=(16,35,59),outline=(36,64,95),width=2)
    if scene["image"] and Path(scene["image"]).exists():
        with Image.open(scene["image"]) as raw:
            photo=raw.convert("RGB")
        photo=ImageOps.contain(photo,(780,450))
        canvas=Image.new("RGB",(800,470),(12,28,48))
        canvas.paste(photo,((800-photo.width)//2,(470-photo.height)//2))
        im.paste(canvas,(700,282))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((700,282,1500,752),radius=14,outline=(46,167,255),width=3)
        text_x=110;text_y=315;text_w=535
    else:
        text_x=115;text_y=330;text_w=1350
    d.text((text_x,text_y),scene["eyebrow"],font=f_label,fill=(85,221,229))
    body=scene["body"]
    lines=textwrap.wrap(body,width=36 if scene["image"] else 74)
    for j,line in enumerate(lines[:7]):
        d.text((text_x,text_y+72+j*52),line,font=f_body,fill=(244,248,255))
    d.text((80,825),scene["foot"],font=f_small,fill=(169,187,208))
    d.text((1400,825),f"{idx:02d}/{total:02d}",font=f_small,fill=(169,187,208))
    return im

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def create_video():
    # Narrate each scene separately so the slide duration follows the actual
    # generated narration length instead of an arbitrary fixed timing.
    wavs=[]
    durations=[]
    frames=[]
    for i,scene in enumerate(SCENES,1):
        aiff=TMP/f"voice_{i:02d}.aiff"
        wavp=TMP/f"voice_{i:02d}.wav"
        txt=scene["narration"]
        run(["/usr/bin/say","-v","Samantha","-r","165","-o",str(aiff),txt])
        run(["/usr/bin/afconvert","-f","WAVE","-d","LEI16@44100",str(aiff),str(wavp)])
        with wave.open(str(wavp),"rb") as wf:
            durations.append(wf.getnframes()/wf.getframerate())
        wavs.append(wavp)
        frame=draw_video_frame(scene,i,len(SCENES))
        fp=TMP/f"frame_{i:02d}.png"
        frame.save(fp,optimize=True)
        frames.append(fp)

    # Concatenate PCM WAVs; all clips are encoded with identical audio settings.
    audio_out=TMP/"voiceover.wav"
    with wave.open(str(wavs[0]),"rb") as first:
        params=first.getparams()
    with wave.open(str(audio_out),"wb") as out:
        out.setparams(params)
        for wavp in wavs:
            with wave.open(str(wavp),"rb") as src:
                if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (params.nchannels, params.sampwidth, params.framerate):
                    raise RuntimeError("Narration WAV format mismatch")
                out.writeframes(src.readframes(src.getnframes()))

    concat=TMP/"frames.txt"
    with concat.open("w",encoding="utf-8") as f:
        for fp,dur in zip(frames,durations):
            f.write(f"file '{fp.as_posix()}'\n")
            f.write(f"duration {dur:.4f}\n")
        f.write(f"file '{frames[-1].as_posix()}'\n")

    import imageio_ffmpeg
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    silent=TMP/"silent.mp4"
    run([ffmpeg,"-y","-f","concat","-safe","0","-i",str(concat),
         "-fps_mode","cfr","-c:v","libx264","-preset","medium","-crf","20",
         "-pix_fmt","yuv420p","-r","30",str(silent)])
    run([ffmpeg,"-y","-i",str(silent),"-i",str(audio_out),
         "-c:v","copy","-c:a","aac","-b:a","160k","-shortest",
         "-movflags","+faststart",str(VIDEO_OUT)])
    return sum(durations)

def main():
    for p in [DASH,MAP]:
        if not p.exists():
            raise FileNotFoundError(f"Missing required current project image: {p}")
    create_pptx()
    duration=create_video()
    print(f"PPTX: {PPTX_OUT} ({PPTX_OUT.stat().st_size:,} bytes)")
    print(f"MP4: {VIDEO_OUT} ({VIDEO_OUT.stat().st_size:,} bytes)")
    print(f"Narration runtime: {duration:.1f} seconds")
    print(f"Voice: computer-generated Samantha English voice-over")
    print("Scenes:",len(SCENES))

if __name__ == "__main__":
    main()
