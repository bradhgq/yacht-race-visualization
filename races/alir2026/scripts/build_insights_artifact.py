#!/usr/bin/env python3
"""Assemble the full-catalogue insights page: all 30 charts, one per C-id.

    .venv/bin/python races/alir2026/scripts/build_insights_artifact.py <insights.json> <out.html>

The five shipped dashboard modules render through their real module code (the
registerModule shim, as in build_review_artifact.py); the other 25 charts are
built here from insights.json. Every panel carries its catalogue id, a status
chip, and a caption stating evidence class and confidence — the catalogue's
honesty rules travel with the pixels.
"""
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
RACE = pathlib.Path(__file__).resolve().parents[1]

def main(insights_path, out_path):
    plotly = (R / "starter/shell/vendor/plotly-basic-2.35.2.min.js").read_text()
    maxdata = (RACE / "modules/maxdata.js").read_text()
    mods = {m: (RACE / f"modules/{m}.js").read_text()
            for m in ["maxwind", "maxpolar", "maxsails", "maxtruth", "maxfcst"]}
    insights = pathlib.Path(insights_path).read_text()
    js = (pathlib.Path(__file__).parent / "insights_charts.js").read_text()

    CARDS = [
        ("A", "Wind truth — the layer the tracker never had",
         "The rest of the dashboard takes its wind from buoys and models. These are measurements at the boat.", [
            ("C1", "SHIPPED", "module:maxwind", "", ""),
            ("C2", "CANDIDATE", "c2", "The wind through the dawn park",
             "Each dot is five minutes of wind direction between 04:00 (centre) and 12:00 (edge) on Friday; shade is strength. The wind came from every direction except the quarter between south and west, and was under 3 kt for 38% of the time. <b>[fact]</b> Measured; directions are true. That the shifting, not just the light wind, cost time is <b>[inference]</b>."),
            ("C3", "CANDIDATE", "c3", "Wind on deck vs true wind",
             "Each dot is two minutes: true wind across, wind felt on deck up, shade is boat speed. Above the diagonal the boat’s own speed adds wind; below it, the boat is running away from it. At 8 kt of true wind the crew felt about 13 kt sailing upwind and about 5 kt running. <b>[fact]</b> Measured."),
            ("C4", "CANDIDATE", "c4", "Was her wind the buoys’ wind?",
             "Hourly wind at Max against the three stations the rest of the dashboard uses. On average the two ocean buoys match her, but in any one hour they typically differ by 1.5 to 2 kt. Kings Point, at the far western end of the Sound, read 2.7 kt lower. <b>[fact]</b> for the differences. Three stations and one boat cannot map the wind in between."),
            ("C5", "CANDIDATE", "c5", "Sea temperature along the course",
             "About 23 °C in the harbor, down to 18.3 °C near Montauk on Friday evening, and about 21 °C in the Sound. <b>[fact]</b> Measured. This does not show that the water affected the wind."),
            ("C6", "CANDIDATE", "c6", "Barometer, with its gaps",
             "Logged on only 29% of readings, between 1018 and 1023 hPa. The breaks are real gaps. It shows no large pressure change in the hours it covers, and nothing more. <b>[fact]</b>"),
        ]),
        ("B", "The forecasts loaded into Expedition",
         "The dashboard’s other forecast chart scores archived models against buoys. These score the five "
         "files the navigator downloaded and loaded into Expedition, against the wind Max measured. The navigator "
         "also used other sources online, which were not recorded. So these charts say how the files did, not "
         "what the navigator knew.", [
            ("C7", "CANDIDATE", "c7", "How the forecast files scored",
             "Average error against the wind Max measured, using hours with 6 kt or more. Solid bars are the average miss (below zero means too little wind); pale bars are the typical size of the miss. All three models were too low, and GFS was closest. Direction was typically off by 17° for GFS, 18° for HRRR-X and 40° for ECMWF. <b>[fact]</b> for these 43 hours; far too few to rank the models in general."),
            ("C7–C9", "SHIPPED", "module:maxfcst", "", ""),
            ("C8", "CANDIDATE", "c8", "The park lasted longer than these files had it",
             "Measured wind (line) against every value the files held for those hours (diamonds). They did show a light patch around 05:00. From 07:00 to 11:00 most had 4 to 7.6 kt while Max had 1.8 to 3.7, and the wind did not fill until about noon. <b>[fact]</b> for Max’s position; it says nothing about the other boats."),
            ("C9", "CANDIDATE", "c9", "The forecast that was 150° out",
             "For 05:00 Saturday the ECMWF file had 1.6 kt from 243°. Max measured 8.4 kt from 033°. Arrows point where the wind is going. <b>[fact]</b> Directions are true. An earlier version said 162°, because it compared a magnetic reading with a true forecast."),
            ("C10", "CANDIDATE", "c10", "What the five files covered",
             "When each file was downloaded (diamond) and the hours it covers (bar). Shading marks the race. The grey bar is the file with only half a wind. <b>[fact]</b> for the files. It does not show how current the navigator’s information was. <b>Correction:</b> an earlier version charted the age of the newest forecast on board. Other sources were in use, so that is withdrawn."),
            ("C11", "CANDIDATE", "c11", "Did older forecasts do worse?",
             "Size of the wind-speed error against hours since download. There is no fitted line on purpose: 80 points from one race cannot separate the age of a forecast from the weather it was covering. <b>[inference]</b>, low confidence."),
            ("C12", "CANDIDATE", "c12", "The file with half a wind",
             "What each file contains; 10u and 10v are the two halves of the wind. EX_HRRR_0027 is complete, but holds only one of the two wind components, so it cannot give a wind speed or direction. <b>[fact]</b> Worth checking the request settings before the next race."),
            ("C13", "CANDIDATE", "c13", "HRRR-X at 06:00 Friday",
             "The forecast wind field with Max’s track and position. At this hour the model was right at the boat: 4.2 kt forecast, 4.3 kt measured. It went wrong later in the morning, which C8 shows. <b>[fact]</b>"),
        ]),
        ("C", "Performance against the polar",
         "Boat speed, reduced by 6% to correct the log (an estimate), against the Pogo 50’s design speeds at "
         "the angle actually sailed.", [
            ("C14", "CANDIDATE", "c14", "Share of target speed, by wind",
             "Median share of the Pogo 50’s design speed: 36% below 4 kt, rising to 89% above 12 kt. The two pale bars are set apart because design speeds are optimistic in very light air and say little about the sailing. <b>[fact]</b> for the arithmetic."),
            ("C15", "SHIPPED", "module:maxpolar", "", ""),
            ("C16", "SHIPPED", "module:maxsails", "", ""),
            ("C17", "CANDIDATE", "c17", "Measured speeds against the design",
             "Max’s median speed at each wind angle (solid) against the design speed (dotted), one colour per wind band. The gap is widest with the wind behind the beam. Angles with under five minutes of data are left blank. <b>[fact]</b> The source of the design speeds is not recorded."),
            ("C18", "CANDIDATE", "c18", "Share of target speed, through the race",
             "Half-hour medians, only where the wind was 6 kt or more, so the line breaks in light air. The best stretch was Thursday from 17:00 to 19:30, at 89 to 94%. From Friday evening on it was mostly 60 to 80%. Wind and wind angle drive much of this, so reading it as effort is <b>[inference]</b>."),
            ("C19", "CANDIDATE", "c19", "Heel and share of target speed",
             "Each dot is two minutes with 6 kt or more. Upwind and reaching, more heel goes with a higher share of target, but both rise with the wind, so this does not show that heeling more is faster. Running, there is no relationship. <b>[inference]</b>"),
            ("C20", "CANDIDATE", "c20", "Three ways to measure the distance",
             "Miles through the water, miles over the ground, and progress along the course. Max sailed about 227 nm to cover the 206 nm course. The first two lines match because the boat-speed correction was chosen to make them match, so that is not independent evidence. <b>[fact]</b> for distance over ground."),
        ]),
        ("D", "Current and tide",
         "The current is worked out from the difference between movement over the ground and through the "
         "water. It depends on the boat-speed correction, and on a compass that seems to sit about 4° off, "
         "and on a boat that slips sideways. On a fast reach those can add half a knot to a knot across the track.", [
            ("C21", "CANDIDATE", "c21", "Plum Gut: weaker ebb than predicted",
             "The current Max felt against NOAA’s prediction for the gate. The table applies at the gate, so only the bold points, within 1.5 nm of it, are a fair comparison. There the ebb peaked at about 0.9 kt, while the prediction ran from 1.0 to 1.7 kt. <b>[inference]</b>: her figure comes from boat speed, heading and GPS, and allowing for errors in all three, her peak was between 0.6 and 1.1 kt, still weaker than predicted. <b>Correction:</b> an earlier version said the ebb was 2.7 times stronger than predicted. That was wrong."),
            ("C22", "SPECULATIVE", "c22", "Estimated current along the course",
             "Arrows show the direction and strength of the estimated current every 30 minutes. It is worked out from boat speed, heading and GPS, so sideways slip and compass error show up as current too. The arrows pointing across the track along the south shore are largely that: allowing for it cuts them by a third to a half. <b>[inference]</b> <b>Correction:</b> an earlier version said the current ran over 1.5 kt for about 12 hours. That figure does not hold up and is withdrawn."),
            ("C23", "SPECULATIVE", "c23", "Plum Gut: the fleet and Max’s reading",
             "Each boat that crossed before 04:00 Saturday, placed on the predicted current, with Max’s own reading as the star. Hers was about 0.4 kt weaker than predicted. One reading cannot correct the prediction for boats that crossed hours earlier or later. <b>[inference]</b>, speculative."),
        ]),
        ("E", "Maneuvers, helm and the plan",
         "What the deck and the navigator were doing. Two of these describe individual people’s work and are "
         "for the crew only.", [
            ("C24", "CANDIDATE", "c24", "Every tack and gybe",
             "35 tacks and 7 gybes. 25 of the tacks came in the first three hours, beating out of the harbor; there were none at all on Thursday evening’s reach. A maneuver counts only if the wind stayed on the new side for 90 seconds. <b>[fact]</b> under that rule. <b>Correction:</b> an earlier version counted 87, mostly wind-angle flicker in light air."),
            ("C25", "CANDIDATE", "c25", "What a tack cost",
             "Boat speed through each maneuver as a share of the speed beforehand; the band is the middle half. A typical tack dropped to 82% and was back to full speed in about a minute and a half. The gybe line dips further, but it rests on only 5 gybes, too few to compare. <b>[inference]</b>"),
            ("C26", "PRIVATE", "c26", "Share of target speed by watch",
             "Each three-hour watch, gold for the owner’s and grey for the other. Watches with no bar had almost no wind of 6 kt or more. Watch times come from memory <b>[recall]</b>. The lowest watches are also the ones where the chart called for a downwind sail and the wind was lighter, so this cannot separate the crew from the conditions. For the crew only."),
            ("C27", "PRIVATE", "c27", "The navigator’s waypoints",
             "Which mark the navigation computer was set to. Montauk was loaded for almost 26 hours. On Saturday, from 05:58 to 06:29, the mark changed ten times (gold band), then stayed on one point for 3 h 45 min. <b>[fact]</b> for the sequence. Why it changed is not recorded. For the crew only."),
            ("C28", "CANDIDATE", "c28", "Depth under the boat",
             "The shallowest reading every five minutes, with shallow water at the top. The minimum was 4.5 m, close to the beach on Friday at 14:30. <b>[fact]</b> Measured; the sensor’s offset is unknown."),
        ]),
        ("F", "Instrument × fleet",
         "One boat’s instruments against 52 boats’ tracks.", [
            ("C29", "SHIPPED", "module:maxtruth", "", ""),
            ("C30", "CANDIDATE", "c30", "Max’s wind and the fleet’s progress",
             "Wind at Max (magenta) and the fleet’s median speed toward the finish (grey), both in knots. They rise and fall together over the race (correlation 0.7), most clearly on Friday. Both follow the same weather, so this does not mean one explains the other for any single boat. <b>[inference]</b>"),
        ]),
    ]

    def card_html(cid, status, kind, title, caption):
        chip = {"SHIPPED": "chip ship", "CANDIDATE": "chip", "BLOCKED": "chip block",
                "PRIVATE": "chip priv", "SPECULATIVE": "chip spec"}[status]
        if kind.startswith("module:"):
            mid = kind.split(":")[1]
            return f'''
      <article class="card" id="card-{mid}">
        <div class="cardhead"><span class="eyebrow">{cid}</span><span class="{chip}">{status}</span></div>
        <h3 id="title-{mid}"></h3>
        <div class="plate"><div id="plot-{mid}" class="plot"></div></div>
        <p class="cap" id="note-{mid}"></p>
      </article>'''
        return f'''
      <article class="card" id="card-{kind}">
        <div class="cardhead"><span class="eyebrow">{cid}</span><span class="{chip}">{status}</span></div>
        <h3>{title}</h3>
        <div class="plate"><div id="plot-{kind}" class="plot"></div></div>
        <p class="cap">{caption}</p>
      </article>'''

    sections = ""
    for letter, name, blurb, cards in CARDS:
        inner = "\n".join(card_html(*c) for c in cards)
        sections += f'''
    <section class="group">
      <div class="grouphead"><span class="eyebrow">Section {letter}</span>
        <h2>{name}</h2><p class="blurb">{blurb}</p></div>
      {inner}
    </section>'''

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Max — the full catalogue, 30 insights</title>
<meta name="claude:search" content="Thirty interactive charts from one yacht's instrument log in the 2026 Around Long Island Regatta: wind, forecasts, boat speed against design targets, tidal current, tacks and gybes, and comparison with the fleet tracker. Each chart has a caption and a confidence label.">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
:root{{
  --water:#EEF4F6; --paper:#FBFCFB; --ink:#17293A; --ink2:#4C6274; --grid:#D9E4E9;
  --magenta:#C2187E; --gold:#B98A00; --green:#2E7D4F; --rule:#B9CBD4; --edge:#DCE6EA;
  --inset:#F4F8F9;
  --mono:"SF Mono",SFMono-Regular,Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;
}}
@media (prefers-color-scheme:dark){{
  :root{{ --water:#0E1922; --paper:#132230; --ink:#DCE8EF; --ink2:#9DB2C0; --grid:#22384A;
    --rule:#33556B; --edge:#22384A; --inset:#122232; --magenta:#F06BB8; }}
}}
:root[data-theme="dark"]{{ --water:#0E1922; --paper:#132230; --ink:#DCE8EF; --ink2:#9DB2C0;
  --grid:#22384A; --rule:#33556B; --edge:#22384A; --inset:#122232; --magenta:#F06BB8; }}
:root[data-theme="light"]{{ --water:#EEF4F6; --paper:#FBFCFB; --ink:#17293A; --ink2:#4C6274;
  --grid:#D9E4E9; --rule:#B9CBD4; --edge:#DCE6EA; --inset:#F4F8F9; --magenta:#C2187E; }}
*{{box-sizing:border-box}}
body{{background:var(--water);color:var(--ink);font-family:var(--sans);line-height:1.6;
  margin:0;padding:0 18px 90px;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1060px;margin:0 auto}}
.eyebrow{{font-family:var(--mono);font-size:10.5px;letter-spacing:.17em;text-transform:uppercase;color:var(--ink2)}}
h1{{font-size:clamp(28px,4.4vw,44px);line-height:1.08;letter-spacing:-.02em;margin:.3em 0 .2em;font-weight:600;text-wrap:balance}}
h2{{font-size:clamp(19px,2.5vw,25px);margin:.15em 0 .2em;font-weight:600;letter-spacing:-.012em;text-wrap:balance}}
h3{{font-size:clamp(16px,2vw,19px);margin:.35em 0 .55em;font-weight:600;letter-spacing:-.008em;text-wrap:balance}}
p{{margin:0 0 .8em;max-width:70ch}}
.masthead{{padding:56px 0 26px;border-bottom:1px solid var(--edge)}}
.sub{{font-size:16.5px;color:var(--ink2);max-width:62ch}}
.legendrow{{display:flex;gap:9px;flex-wrap:wrap;margin-top:18px}}
.group{{padding-top:44px}}
.grouphead{{margin-bottom:6px}}
.grouphead .eyebrow{{color:var(--magenta)}}
.blurb{{color:var(--ink2);font-size:14.5px}}
.card{{border-top:1px solid var(--edge);padding:26px 0 10px}}
.cardhead{{display:flex;gap:10px;align-items:center}}
.chip{{font-family:var(--mono);font-size:9.5px;letter-spacing:.12em;border:1px solid var(--rule);
  padding:2.5px 8px;color:var(--ink2);text-transform:uppercase}}
.chip.ship{{border-color:var(--green);color:var(--green)}}
.chip.block{{border-color:#A33B3B;color:#A33B3B}}
.chip.priv{{border-color:var(--gold);color:var(--gold)}}
.chip.spec{{border-color:#7A3E9D;color:#7A3E9D}}
.plate{{background:#FFFFFF;border:1px solid var(--edge);padding:8px 6px 4px;overflow-x:auto;position:relative}}
.plot{{width:100%}}
.cap{{font-size:13px;line-height:1.6;color:var(--ink2);margin-top:.8em;max-width:none}}
.cap b{{color:var(--ink)}}
.fail{{font-family:var(--mono);font-size:12px;color:#A33B3B;padding:18px}}
footer{{border-top:1px solid var(--edge);margin-top:50px;padding-top:20px;font-size:13px;color:var(--ink2)}}
code{{font-family:var(--mono);font-size:12px;background:var(--inset);padding:1px 5px}}
:focus-visible{{outline:2px solid var(--magenta);outline-offset:2px}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;transition:none!important}}}}
</style></head><body>
<div class="wrap">
  <header class="masthead">
    <span class="eyebrow">ALIR 2026 · Max · Pogo 50 · crew-only cut</span>
    <h1>The full catalogue — 30 insights</h1>
    <p class="sub">One chart for each idea in the catalogue. Five are already in the dashboard; the rest are
      candidates. Corrected on 29 December 2026: the log’s clock, compass and directions were fixed, and
      several findings changed. Those charts say what changed.</p>
    <div class="legendrow">
      <span class="chip ship">SHIPPED</span><span class="chip">CANDIDATE</span>
      <span class="chip priv">PRIVATE</span>
      <span class="chip spec">SPECULATIVE</span>
    </div>
  </header>
  {sections}
  <footer>
    <p>Labels: [fact] is taken directly from the data, [inference] is a judgment, [recall] is from memory.
      Data: <code>races/alir2026/raw/max/</code>, cleaned by <code>clean_expedition.py</code>. Fleet
      numbers come from the race pipeline.</p>
  </footer>
</div>
<script>{plotly}</script>
<script>{maxdata}</script>
<script>const INS = {insights};</script>
<script>
const MONO='SF Mono, Menlo, Consolas, monospace';
const AXFONT={{family:MONO,size:10.5,color:'#4C6274'}};
const narrow=()=>window.matchMedia('(max-width:760px)').matches;
function BASE(){{return{{paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'#FDFEFD',
  font:{{family:'-apple-system, Helvetica Neue, Arial',size:12,color:'#17293A'}},
  margin:narrow()?{{l:44,r:10,t:8,b:40}}:{{l:56,r:16,t:8,b:40}},hovermode:'closest',
  hoverlabel:{{align:'left',bgcolor:'#17293A',bordercolor:'#17293A',font:{{size:11.5,color:'#fff'}}}},
  legend:{{orientation:'h',y:-0.14,font:{{size:11}}}}}};}}
const GAX={{gridcolor:'#E3ECEF',zerolinecolor:'#B9CBD4',tickfont:AXFONT,linecolor:'#B9CBD4'}};
const PLOTCFG={{responsive:true,displaylogo:false,displayModeBar:false}};
const REG={{}};
function registerModule(m){{REG[m.id]=m;}}
const CTX={{h:{{BASE,GAX,AXFONT,narrow}},cfg:{{time:{{tzLabel:'EDT'}}}}}};
</script>
<script>{mods['maxwind']}</script>
<script>{mods['maxpolar']}</script>
<script>{mods['maxsails']}</script>
<script>{mods['maxtruth']}</script>
<script>{mods['maxfcst']}</script>
<script>{js}</script>
</body></html>
"""
    pathlib.Path(out_path).write_text(html)
    print(f"wrote {out_path}  {len(html)/1e6:.2f} MB")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
