from pathlib import Path
from datetime import datetime
import shutil

app = Path("app.py")
source = app.read_text()

anchor = "# Tabs\n"

if source.count(anchor) != 1:
    raise SystemExit("STOP: Could not uniquely find the tabs section.")

if "ROBOFIX_VISUAL_THEME_V1" in source:
    raise SystemExit("The visual theme is already installed.")

backup = Path(
    "app.py.backup_before_visual_theme_"
    + datetime.now().strftime("%Y%m%d_%H%M%S")
)
shutil.copy2(app, backup)

design = r'''# ROBOFIX_VISUAL_THEME_V1
st.markdown(r"""
<style>
:root {
    color-scheme: dark;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background:
        radial-gradient(ellipse at 82% 8%, rgba(0, 126, 255, .15), transparent 34%),
        radial-gradient(ellipse at 8% 40%, rgba(0, 214, 255, .07), transparent 35%),
        linear-gradient(145deg, #050b18 0%, #081427 52%, #050a15 100%) !important;
    color: #eaf3ff;
}

[data-testid="stHeader"] {
    background: rgba(5, 11, 24, .82);
}

.block-container {
    max-width: 1480px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #081427, #050b18);
    border-right: 1px solid rgba(66, 160, 255, .16);
}

h1, h2, h3 {
    color: #edf6ff !important;
    letter-spacing: -.035em;
}

p, label, [data-testid="stMarkdownContainer"] {
    color: #c0cee1;
}

.rf-hero {
    position: relative;
    display: grid;
    grid-template-columns: 1.05fr .95fr;
    align-items: center;
    gap: 16px;
    min-height: 330px;
    overflow: hidden;
    padding: 30px 34px;
    margin: 4px 0 28px 0;
    border: 1px solid rgba(80, 170, 255, .28);
    border-radius: 24px;
    background:
        radial-gradient(ellipse at 78% 50%, rgba(0, 136, 255, .22), transparent 42%),
        linear-gradient(115deg, rgba(10, 27, 51, .98), rgba(5, 15, 31, .94));
    box-shadow: 0 20px 70px rgba(0, 0, 0, .30),
                inset 0 1px rgba(255,255,255,.04);
}

.rf-hero:before {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: .16;
    background-image:
        linear-gradient(rgba(75, 155, 255, .18) 1px, transparent 1px),
        linear-gradient(90deg, rgba(75, 155, 255, .18) 1px, transparent 1px);
    background-size: 34px 34px;
    mask-image: linear-gradient(90deg, transparent, black);
}

.rf-copy {
    position: relative;
    z-index: 2;
}

.rf-kicker {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #75caff;
    font: 700 11px/1.4 monospace;
    letter-spacing: .19em;
    text-transform: uppercase;
}

.rf-dot {
    width: 8px;
    height: 8px;
    display: inline-block;
    border-radius: 50%;
    background: #38e6c1;
    box-shadow: 0 0 13px #38e6c1;
    animation: rf-pulse 2s infinite;
}

.rf-title {
    margin-top: 17px;
    color: #f3f8ff;
    font-size: clamp(38px, 5vw, 66px);
    font-weight: 900;
    line-height: 1;
    letter-spacing: -.07em;
}

.rf-title span {
    color: #4ab8ff;
    text-shadow: 0 0 25px rgba(36, 157, 255, .45);
}

.rf-tagline {
    margin-top: 15px;
    color: #d9e9ff;
    font-size: 20px;
    font-weight: 650;
}

.rf-description {
    max-width: 510px;
    margin-top: 9px;
    color: #91a9c7;
    font-size: 14px;
    line-height: 1.7;
}

.rf-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 23px;
}

.rf-chip {
    padding: 7px 10px;
    border: 1px solid rgba(92, 177, 255, .23);
    border-radius: 8px;
    background: rgba(21, 65, 108, .35);
    color: #b8ddff;
    font: 700 10px/1.2 monospace;
    letter-spacing: .07em;
}

.rf-visual {
    position: relative;
    z-index: 1;
    min-width: 0;
    min-height: 280px;
}

.rf-visual svg {
    display: block;
    width: 100%;
    max-height: 330px;
    overflow: visible;
    filter: drop-shadow(0 12px 22px rgba(0, 0, 0, .24));
}

.rf-orbit {
    transform-origin: 278px 169px;
    animation: rf-orbit 24s linear infinite;
}

.rf-scan-line {
    animation: rf-scan 5s ease-in-out infinite;
}

.rf-float {
    animation: rf-float 5s ease-in-out infinite;
}

.rf-arm {
    transform-box: fill-box;
    transform-origin: 10% 15%;
    animation: rf-arm 4s ease-in-out infinite;
}

.rf-hud {
    position: absolute;
    padding: 9px 12px;
    border: 1px solid rgba(80, 177, 255, .30);
    border-radius: 10px;
    background: rgba(5, 19, 39, .82);
    box-shadow: 0 8px 25px rgba(0,0,0,.18);
    color: #9dcaff;
    font: 10px/1.5 monospace;
    letter-spacing: .07em;
    backdrop-filter: blur(9px);
}

.rf-hud strong {
    display: block;
    color: #e2f3ff;
    font-size: 12px;
}

.rf-hud-one {
    top: 16px;
    right: 1px;
}

.rf-hud-two {
    bottom: 14px;
    left: 0;
}

@keyframes rf-pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 13px #38e6c1; }
    50% { opacity: .45; box-shadow: 0 0 4px #38e6c1; }
}

@keyframes rf-orbit {
    to { transform: rotate(360deg); }
}

@keyframes rf-scan {
    0%, 100% { transform: translateY(-35px); opacity: .2; }
    50% { transform: translateY(65px); opacity: .9; }
}

@keyframes rf-float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-9px); }
}

@keyframes rf-arm {
    0%, 100% { transform: rotate(0deg); }
    50% { transform: rotate(-3deg); }
}

[data-testid="stTabs"] {
    margin-top: 14px;
}

[data-testid="stTabs"] button[role="tab"] {
    color: #91a8c7;
    font-weight: 650;
    border-radius: 10px 10px 0 0;
    padding: 12px 15px;
}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: #70caff;
    background: rgba(27, 91, 148, .20);
}

[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background: #39aaff;
    height: 3px;
}

.stButton > button,
.stDownloadButton > button {
    border: 1px solid rgba(75, 171, 255, .42);
    border-radius: 10px;
    background: linear-gradient(110deg, #1263a8, #147ec4);
    color: #ffffff;
    font-weight: 700;
    transition: .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: #7bcaff;
    background: linear-gradient(110deg, #1879c5, #1699df);
    color: #ffffff;
    box-shadow: 0 0 22px rgba(27, 148, 255, .23);
}

[data-testid="stMetric"] {
    padding: 15px 17px;
    border: 1px solid rgba(85, 158, 226, .20);
    border-radius: 13px;
    background: linear-gradient(145deg, rgba(17, 43, 72, .72), rgba(8, 22, 42, .75));
}

[data-testid="stMetricLabel"] {
    color: #9bb5d5 !important;
}

[data-testid="stMetricValue"] {
    color: #eaf6ff !important;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

[data-testid="stExpander"] {
    border: 1px solid rgba(83, 157, 224, .20);
    border-radius: 12px;
    background: rgba(9, 25, 46, .60);
}

hr {
    border-color: rgba(85, 158, 226, .20);
}

@media (max-width: 760px) {
    .rf-hero {
        grid-template-columns: 1fr;
        padding: 24px 20px;
    }
    .rf-visual {
        min-height: 220px;
    }
    .rf-hud-one {
        right: 0;
    }
}
</style>

<section class="rf-hero">
    <div class="rf-copy">
        <div class="rf-kicker">
            <span class="rf-dot"></span>
            ROBOTICS INTELLIGENCE / LOCAL AI
        </div>
        <div class="rf-title">ROBOFIX <span>AI</span></div>
        <div class="rf-tagline">Observe. Investigate. Verify.</div>
        <div class="rf-description">
            An AI-assisted robotics diagnostics workspace for ROS 2.
            Monitor system signals, investigate incidents and verify
            changes with fresh evidence.
        </div>
        <div class="rf-chips">
            <span class="rf-chip">ROS 2 HUMBLE</span>
            <span class="rf-chip">GAZEBO</span>
            <span class="rf-chip">OLLAMA LOCAL AI</span>
            <span class="rf-chip">EVIDENCE-BASED</span>
        </div>
    </div>

    <div class="rf-visual">
        <svg viewBox="0 0 560 340" role="img"
             aria-label="Decorative illustration of a robot working at a holographic engineering console">
            <defs>
                <linearGradient id="rf-metal" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0" stop-color="#d8f0ff"/>
                    <stop offset=".45" stop-color="#6d9fca"/>
                    <stop offset="1" stop-color="#244969"/>
                </linearGradient>
                <linearGradient id="rf-screen" x1="0" y1="0" x2="1" y2="1">
                    <stop offset="0" stop-color="#153f68"/>
                    <stop offset="1" stop-color="#07172b"/>
                </linearGradient>
                <radialGradient id="rf-core">
                    <stop offset="0" stop-color="#e2fbff"/>
                    <stop offset=".28" stop-color="#47c9ff"/>
                    <stop offset="1" stop-color="#0876c5" stop-opacity=".18"/>
                </radialGradient>
                <filter id="rf-glow">
                    <feGaussianBlur stdDeviation="5" result="blur"/>
                    <feMerge>
                        <feMergeNode in="blur"/>
                        <feMergeNode in="SourceGraphic"/>
                    </feMerge>
                </filter>
            </defs>

            <ellipse cx="278" cy="292" rx="205" ry="20"
                     fill="#087cce" opacity=".12"/>
            <g class="rf-orbit" fill="none" stroke="#36aaff" opacity=".32">
                <ellipse cx="278" cy="165" rx="207" ry="92"
                         stroke-dasharray="5 9"/>
                <ellipse cx="278" cy="165" rx="160" ry="120"
                         stroke-dasharray="2 11"/>
            </g>

            <g opacity=".28" stroke="#3998e3" fill="none">
                <path d="M34 277 H520 M65 292 H480"/>
                <path d="M95 257 V302 M170 257 V302 M245 257 V302
                         M320 257 V302 M395 257 V302 M470 257 V302"/>
                <path d="M60 95 L110 60 H155 M408 78 H472 L505 110"/>
                <circle cx="110" cy="60" r="3" fill="#48baff"/>
                <circle cx="472" cy="78" r="3" fill="#48baff"/>
            </g>

            <g class="rf-scan-line" opacity=".65" filter="url(#rf-glow)">
                <path d="M44 180 H518" stroke="#42c9ff"
                      stroke-width="1.5" stroke-dasharray="5 8"/>
            </g>

            <!-- Holographic workstation -->
            <g>
                <path d="M363 225 L523 208 L533 255 L375 270 Z"
                      fill="url(#rf-screen)" stroke="#48b9ff"
                      stroke-width="1.5"/>
                <path d="M379 232 L512 218" stroke="#49bfff"
                      stroke-width="2" opacity=".8"/>
                <path d="M392 244 L430 239 L430 252 L392 257 Z"
                      fill="#168bd2" opacity=".55"/>
                <path d="M439 237 L493 230" stroke="#51d6ff"
                      stroke-width="2" opacity=".85"/>
                <path d="M442 247 L500 240" stroke="#368fce"
                      stroke-width="2"/>
                <circle cx="505" cy="251" r="4" fill="#4fe4ce"/>
                <path d="M399 268 L393 288 M500 260 L506 281"
                      stroke="#4c94ca" stroke-width="5"/>
            </g>

            <!-- Robot -->
            <g>
                <path d="M268 27 V42" stroke="#78caff" stroke-width="4"
                      stroke-linecap="round"/>
                <circle cx="268" cy="23" r="6" fill="#4bd9ff"
                        filter="url(#rf-glow)"/>

                <rect x="216" y="45" width="105" height="78" rx="24"
                      fill="url(#rf-metal)" stroke="#9cdbff"
                      stroke-width="2"/>
                <rect x="226" y="57" width="85" height="53" rx="17"
                      fill="#071a31" stroke="#4aaaff"
                      stroke-width="1.5"/>
                <g filter="url(#rf-glow)">
                    <circle cx="250" cy="82" r="7" fill="#57d8ff"/>
                    <circle cx="287" cy="82" r="7" fill="#57d8ff"/>
                </g>
                <path d="M253 99 Q268 107 284 99" fill="none"
                      stroke="#5bbcff" stroke-width="2"
                      stroke-linecap="round"/>

                <rect x="254" y="122" width="30" height="18" rx="7"
                      fill="#47799f"/>
                <rect x="202" y="137" width="134" height="104" rx="27"
                      fill="url(#rf-metal)" stroke="#8acfff"
                      stroke-width="2"/>
                <path d="M215 156 Q270 132 324 156"
                      fill="none" stroke="#e2f5ff" opacity=".38"
                      stroke-width="3"/>

                <circle cx="269" cy="187" r="22"
                        fill="#0b2946" stroke="#58caff" stroke-width="2"/>
                <circle cx="269" cy="187" r="14"
                        fill="url(#rf-core)" filter="url(#rf-glow)"/>

                <path d="M224 241 L222 265 L251 265 L255 241"
                      fill="url(#rf-metal)" stroke="#70b9e8"
                      stroke-width="2"/>
                <path d="M285 241 L289 265 L318 265 L311 241"
                      fill="url(#rf-metal)" stroke="#70b9e8"
                      stroke-width="2"/>
                <path d="M216 267 H252 M285 267 H321"
                      stroke="#8acfff" stroke-width="6"
                      stroke-linecap="round"/>

                <!-- Left arm -->
                <path d="M205 157 L174 185 L162 224"
                      fill="none" stroke="#75b4df" stroke-width="17"
                      stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="174" cy="185" r="11"
                        fill="#b8e4ff" stroke="#4a91c6" stroke-width="3"/>
                <path d="M162 224 L150 236 L164 244"
                      fill="none" stroke="#a8d9f8" stroke-width="8"
                      stroke-linecap="round"/>

                <!-- Moving right arm -->
                <g class="rf-arm">
                    <path d="M333 157 L369 179 L406 214"
                          fill="none" stroke="#8ac7eb" stroke-width="17"
                          stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="369" cy="179" r="11"
                            fill="#c5e9ff" stroke="#478bc1" stroke-width="3"/>
                    <circle cx="406" cy="214" r="8"
                            fill="#50c9ff" filter="url(#rf-glow)"/>
                    <path d="M406 214 L419 220 L424 232 M406 214
                             L417 207 L428 208"
                          fill="none" stroke="#b1e2ff" stroke-width="5"
                          stroke-linecap="round"/>
                </g>
            </g>

            <g class="rf-float" fill="#58c9ff" filter="url(#rf-glow)">
                <circle cx="105" cy="145" r="3"/>
                <circle cx="456" cy="135" r="4"/>
                <circle cx="480" cy="175" r="2.5"/>
                <circle cx="138" cy="78" r="2.5"/>
            </g>
        </svg>

        <div class="rf-hud rf-hud-one rf-float">
            PERCEPTION
            <strong>VISION / OBJECTS</strong>
        </div>
        <div class="rf-hud rf-hud-two">
            SYSTEM DIAGNOSTICS
            <strong>ROS GRAPH / TELEMETRY</strong>
        </div>
    </div>
</section>
""", unsafe_allow_html=True)

'''

app.write_text(source.replace(anchor, design + anchor, 1))

print("Futuristic visual theme installed.")
print("Backup:", backup)
