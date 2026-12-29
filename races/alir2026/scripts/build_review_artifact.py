#!/usr/bin/env python3
"""Build the review page: what was wrong in Max's log, then the five dashboard charts.

    .venv/bin/python races/alir2026/scripts/build_review_artifact.py <out.html>

The charts run from the real module files. The three data exhibits are computed
here from the raw exports, so they show the faults as logged.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from clean_expedition import EDT, FINISH, GUN, clean, load_raw, wrap

R = pathlib.Path(__file__).resolve().parents[3]
RACE = R / "races/alir2026"
plotly = (R / "starter/shell/vendor/plotly-basic-2.35.2.min.js").read_text()
maxdata = (RACE / "modules/maxdata.js").read_text()
mods = {m: (RACE / f"modules/{m}.js").read_text()
        for m in ["maxtruth", "maxwind", "maxfcst", "maxpolar", "maxsails"]}


def exhibits():
    raw = load_raw(str(RACE / "raw/max"))
    yb = pd.read_csv(RACE / "raw/alir2026_tracks_clean.csv")
    yb = yb[yb.boat_name == "Max"].copy()
    yb["t"] = pd.to_datetime(yb.epoch, unit="s") - EDT
    yb = yb.set_index("t").sort_index()

    def separation(track):
        e = track.dropna(subset=["Lat"])
        e = e[~e.index.duplicated()][["Lat", "Lon"]]
        q = yb[(yb.index >= GUN) & (yb.index <= FINISH)]
        near = np.abs((e.index[e.index.get_indexer(q.index, method="nearest")] - q.index).total_seconds())
        q = q[near <= 5]
        z = e.reindex(e.index.union(q.index)).interpolate("time").reindex(q.index)
        return 1852 * np.hypot((z.Lat - q.lat) * 60, (z.Lon - q.lon) * 60 * np.cos(np.radians(q.lat)))

    logged = raw[~raw["tail"]].sort_values("t", kind="stable").set_index("t")
    fixed = clean(raw.copy(), report=lambda *_: None)
    before, after = separation(logged), separation(fixed)
    win = slice("2026-07-23 17:00", "2026-07-24 07:00")
    pts = lambda s: [{"t": t.strftime("%Y-%m-%d %H:%M:%S"), "m": round(float(v))} for t, v in s[win].items()]
    w = raw[(raw.t >= "2026-07-25 07:03:40") & (raw.t <= "2026-07-25 07:03:52")].sort_values("t")
    gps = pd.to_datetime(w["GPS time"], unit="D", origin="1899-12-30") - EDT
    tail = [{"t": r.t.strftime("%H:%M:%S.%f")[:-3], "sog": None if pd.isna(r.SOG) else round(float(r.SOG), 1),
             "gps": "" if pd.isna(g) else g.strftime("%a %d %b %H:%M:%S"), "real": not bool(r.tail_)}
            for r, g in zip(w.rename(columns={"tail": "tail_"}).itertuples(), gps)]
    race = logged[(logged.index >= GUN) & (logged.index <= FINISH)]
    h = race.HDG.dropna()
    dt = h.index.to_series().diff().dt.total_seconds()
    step = wrap(h.diff())[(dt > 0) & (dt < 3)].abs()
    n, _ = np.histogram(step.clip(0, 34), bins=34, range=(0, 34))
    m = fixed.SOG > 3
    crab = wrap(fixed.HDG_mag - fixed.COG_mag)
    f = fixed.HdgRepaired == 1
    return {"before": pts(before), "after": pts(after), "tail": tail,
            "steps": [{"b": i, "n": int(k)} for i, k in enumerate(n)],
            "crab": [round(float(x), 1) for x in (crab[~f & m].median(), wrap(crab[f & m] - 26).median(), crab[f & m].median())],
            "rows": len(fixed), "repaired": int(f.sum()), "slow": int(fixed.TimeFixed.sum()),
            "p95": [round(float(before.quantile(.95))), round(float(after.quantile(.95)))]}


qa = exhibits()
STATIONS = [
    ("maxtruth", "C29", None), ("maxwind", "C1 · C2", None),
    ("maxfcst", "C7 to C10", "Are these five forecast files all that were downloaded? If there were more, this chart is incomplete."),
    ("maxpolar", "C14 · C15", "Where did the design speeds come from: the builder, Expedition, or tuning on the boat? The file does not say."),
    ("maxsails", "C15 · C16", None),
]

station_html = "\n".join(f"""
    <section class="station">
      <div class="rail"><span class="eyebrow">{eb}</span></div>
      <div class="body">
        <h3 id="title-{mid}"></h3>
        <div class="plate"><div id="plot-{mid}" class="plot"></div></div>
        <p class="shipnote" id="note-{mid}"></p>
        {f'<aside class="ask"><span class="asklabel">Question for you</span><p>{ask}</p></aside>' if ask else ''}
      </div>
    </section>""" for mid, eb, ask in STATIONS)

HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Max — the instrument layer</title>
<meta name="claude:search" content="Review page for one yacht's instrument log from the 2026 Around Long Island Regatta. Shows three faults found in the log and how they were fixed, then five interactive charts: tracker check, wind, forecasts, boat speed by wind angle, and boat speed by recommended sail.">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
:root{{
  --water:#EEF4F6; --paper:#FBFCFB; --card:#FFFFFF; --ink:#17293A; --ink2:#4C6274;
  --grid:#D9E4E9; --magenta:#C2187E; --gold:#B98A00; --green:#2E7D4F; --rule:#B9CBD4;
  --edge:#DCE6EA; --inset:#F4F8F9;
  --mono:"SF Mono",SFMono-Regular,Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;
}}
@media (prefers-color-scheme:dark){{
  :root{{ --water:#0E1922; --paper:#132230; --card:#16283A; --ink:#DCE8EF; --ink2:#9DB2C0;
    --grid:#22384A; --rule:#33556B; --edge:#22384A; --inset:#122232; --magenta:#F06BB8; }}
}}
:root[data-theme="dark"]{{ --water:#0E1922; --paper:#132230; --card:#16283A; --ink:#DCE8EF;
  --ink2:#9DB2C0; --grid:#22384A; --rule:#33556B; --edge:#22384A; --inset:#122232; --magenta:#F06BB8; }}
:root[data-theme="light"]{{ --water:#EEF4F6; --paper:#FBFCFB; --card:#FFFFFF; --ink:#17293A;
  --ink2:#4C6274; --grid:#D9E4E9; --rule:#B9CBD4; --edge:#DCE6EA; --inset:#F4F8F9; --magenta:#C2187E; }}
*{{box-sizing:border-box}}
body{{background:var(--water);color:var(--ink);font-family:var(--sans);
  line-height:1.62;-webkit-font-smoothing:antialiased;margin:0;padding:0 20px 96px}}
.wrap{{max-width:1080px;margin:0 auto}}
.eyebrow{{font-family:var(--mono);font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--ink2)}}
h1{{font-size:clamp(30px,4.6vw,46px);line-height:1.1;letter-spacing:-.022em;margin:.35em 0 .18em;text-wrap:balance;font-weight:600}}
h2{{font-size:clamp(20px,2.6vw,26px);letter-spacing:-.012em;margin:0 0 .3em;font-weight:600;text-wrap:balance}}
h3{{font-size:clamp(17px,2.1vw,21px);letter-spacing:-.01em;margin:0 0 .2em;font-weight:600;text-wrap:balance}}
p{{margin:0 0 .85em;max-width:68ch}}
a{{color:var(--magenta)}}
.masthead{{padding:64px 0 28px;border-bottom:1px solid var(--edge)}}
.sub{{font-size:17px;color:var(--ink2);max-width:60ch}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;
  background:var(--edge);border:1px solid var(--edge);margin:30px 0 0}}
.fact{{background:var(--paper);padding:13px 15px}}
.fact b{{display:block;font-family:var(--mono);font-size:20px;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
.fact span{{font-family:var(--mono);font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2)}}
.part{{padding:56px 0 8px}}
.part .eyebrow{{color:var(--magenta)}}
.station{{display:grid;grid-template-columns:78px 1fr;gap:0;padding:34px 0;border-top:1px solid var(--edge)}}
.rail{{padding-top:5px}}
.body{{min-width:0}}
.lede{{color:var(--ink2);font-size:15.5px;margin-bottom:1em}}
.plate{{background:#FFFFFF;border:1px solid var(--edge);padding:10px 8px 6px;
  overflow-x:auto;position:relative}}
.plot{{width:100%}}
.shipnote{{font-size:13.2px;line-height:1.6;color:var(--ink2);margin-top:.9em;max-width:none}}
.shipnote b{{color:var(--ink)}}
.ask{{background:var(--inset);border-left:2px solid var(--magenta);padding:13px 16px;margin-top:16px}}
.ask p{{margin:0;font-size:14px}}
.asklabel{{display:block;font-family:var(--mono);font-size:9.5px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--magenta);margin-bottom:5px}}
.qa{{display:grid;grid-template-columns:1fr;gap:0}}
.verdict{{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 0}}
.chip{{font-family:var(--mono);font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;
  border:1px solid var(--rule);padding:4px 9px;color:var(--ink2)}}
.chip.kept{{border-color:var(--green);color:var(--green)}}
.chip.cut{{border-color:var(--gold);color:var(--gold)}}
table{{border-collapse:collapse;font-family:var(--mono);font-size:12.5px;width:100%;
  font-variant-numeric:tabular-nums}}
th,td{{text-align:left;padding:6px 10px;border-bottom:1px solid var(--edge)}}
th{{font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2);font-weight:400}}
.scroller{{overflow-x:auto}}
.open li{{margin-bottom:.7em;max-width:66ch}}
footer{{border-top:1px solid var(--edge);margin-top:52px;padding-top:22px;font-size:13px;color:var(--ink2)}}
code{{font-family:var(--mono);font-size:12.5px;background:var(--inset);padding:1px 5px}}
@media (max-width:720px){{ .station{{grid-template-columns:1fr;gap:10px}} .rail{{padding-top:0}} }}
@media (prefers-reduced-motion:reduce){{ *{{animation:none!important;transition:none!important}} }}
:focus-visible{{outline:2px solid var(--magenta);outline-offset:2px}}
</style></head><body>
<div class="wrap">
  <header class="masthead">
    <span class="eyebrow">ALIR 2026 · Max · Pogo 50 · private</span>
    <h1>The instrument layer</h1>
    <p class="sub">What was wrong in Max’s instrument log, then the five dashboard charts built from it.
      Corrected on 29 December 2026. An earlier version of this page described a “second boat” running through
      the whole log and called 6,664 rows false. That was wrong: 230 were.</p>
    <div class="facts">
      <div class="fact"><b>{qa['rows']:,}</b><span>rows kept</span></div>
      <div class="fact"><b>{qa['slow']:,}</b><span>rows re-timed</span></div>
      <div class="fact"><b>{qa['repaired']:,}</b><span>headings repaired</span></div>
      <div class="fact"><b>1,981</b><span>rows removed</span></div>
      <div class="fact"><b>4 m 23 s</b><span>longest gap</span></div>
    </div>
  </header>

  <div class="part"><h2>Three faults in the log</h2></div>

  <section class="station">
    <div class="rail"><span class="eyebrow">Clock</span></div>
    <div class="body">
      <h3>For eight hours the log’s clock ran two minutes slow</h3>
      <div class="plate"><div id="plot-clock" class="plot" style="height:340px"></div></div>
      <p class="shipnote">Each dot is one tracker fix: how far it sits from where Max’s log put her at that
        time. After a drop-out on Thursday at 20:13, the log came back <b>126.7 seconds behind</b> and stayed
        there until Friday 04:01, so the log and the tracker disagreed by up to 560 m. The log’s own GPS clock
        shows the same offset. Moving those {qa['slow']:,} rows brings 95% of fixes within {qa['p95'][1]} m
        (it was {qa['p95'][0]} m).</p>
    </div>
  </section>

  <section class="station">
    <div class="rail"><span class="eyebrow">Date</span></div>
    <div class="body">
      <h3>Four minutes of Sunday, stamped as Saturday</h3>
      <div class="plate"><div id="plot-tail" class="plot" style="height:320px"></div></div>
      <p class="shipnote">The last 230 rows of Saturday’s file are stamped 07:03 to 07:07 that morning, in among
        the real ones. Their GPS clock reads <b>Sunday 26 July, 10:52</b>, with the boat barely moving. They
        carry an old waypoint, which made 17 real waypoint changes look like more than 400. Removed.</p>
    </div>
  </section>

  <section class="station">
    <div class="rail"><span class="eyebrow">Compass</span></div>
    <div class="body">
      <h3>The compass kept dropping 26 degrees</h3>
      <div class="plate"><div id="plot-flick" class="plot" style="height:340px"></div></div>
      <p class="shipnote">How much the heading changed from one second to the next. Normal steering is the group on
        the left. The group at 24 to 28° is the fault: the reading drops, usually for about two seconds, and
        comes back. It affects <b>{100*qa['repaired']/qa['rows']:.1f}%</b> of readings, and GPS course does not
        change with it. Repairing it also repaired wind direction, which is worked out from heading. Wind
        <b>angle</b> does not use the compass, so the boat-speed charts were not affected.</p>
      <div class="scroller"><table>
        <tr><th>Readings</th><th>Heading minus course</th></tr>
        <tr><td>Normal</td><td>{qa['crab'][0]:+.1f}°</td></tr>
        <tr><td>During the fault</td><td>{qa['crab'][1]:+.1f}°</td></tr>
        <tr><td>After repair</td><td>{qa['crab'][2]:+.1f}°</td></tr>
      </table></div>
      <p class="shipnote">Separately, Expedition logged all directions as <b>magnetic</b>, about 13° higher than
        true. They are now converted to true, which matters when comparing with forecasts and tide tables.</p>
    </div>
  </section>

  <div class="part"><h2>The five charts</h2>
    <p>These run from the dashboard’s own chart files, with the captions it uses.</p>
  </div>
{station_html}

  <footer>
    <p>Built by <code>build_review_artifact.py</code> from <code>races/alir2026/raw/max/</code>.</p>
  </footer>
</div>

<script>{plotly}</script>
<script>{maxdata}</script>
<script>
const QA = {json.dumps(qa)};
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
<script>{mods['maxtruth']}</script>
<script>{mods['maxwind']}</script>
<script>{mods['maxfcst']}</script>
<script>{mods['maxpolar']}</script>
<script>{mods['maxsails']}</script>
<script>
/* ---- the three data exhibits (this page only) ---- */
const LEG={{orientation:'h',x:0,y:1.04,yanchor:'bottom',font:{{size:10,family:MONO}}}};
const W=id=>document.getElementById(id).clientWidth;
function clockChart(){{
  const mk=(rows,name,col)=>({{type:'scatter',mode:'markers',name,x:rows.map(d=>d.t),y:rows.map(d=>d.m),
    marker:{{size:6.5,color:col,line:{{color:'#FDFEFD',width:1}}}},hovertemplate:'%{{x}}<br>%{{y}} m apart<extra>'+name+'</extra>'}});
  Plotly.newPlot('plot-clock',[mk(QA.before,'as logged','#B25B12'),mk(QA.after,'clock corrected','#2D5FA8')],
    {{...BASE(),width:W('plot-clock'),height:340,autosize:false,margin:{{...BASE().margin,t:24,b:52}},
     xaxis:{{...GAX,type:'date',title:{{text:'Time of the tracker fix (EDT)',font:AXFONT}}}},
     yaxis:{{...GAX,rangemode:'tozero',title:{{text:'Log vs tracker (metres)',font:AXFONT}}}},
     showlegend:true,legend:LEG}},PLOTCFG);
}}
function tailChart(){{
  const g=QA.tail.map((d,i)=>({{...d,i}})).filter(d=>d.sog!=null);
  const mk=(rows,name,col,sym)=>({{type:'scatter',mode:'markers',name,x:rows.map(d=>d.i),y:rows.map(d=>d.sog),
    marker:{{size:10,color:col,symbol:sym}},customdata:rows.map(d=>[d.t,d.gps]),
    hovertemplate:'stamped %{{customdata[0]}}<br>GPS clock %{{customdata[1]}}<br>%{{y}} kt<extra></extra>'}});
  Plotly.newPlot('plot-tail',[mk(g.filter(d=>d.real),'Saturday, under way','#2D5FA8','circle'),
      mk(g.filter(d=>!d.real),'Sunday, at rest','#B25B12','x')],
    {{...BASE(),width:W('plot-tail'),height:320,autosize:false,margin:{{...BASE().margin,t:24}},
     xaxis:{{...GAX,showticklabels:false,title:{{text:'12 seconds of rows, in stamped order',font:AXFONT}}}},
     yaxis:{{...GAX,range:[-0.4,8],title:{{text:'Speed over ground (kt)',font:AXFONT}}}},
     showlegend:true,legend:LEG}},PLOTCFG);
}}
function flickChart(){{
  const s=QA.steps;
  Plotly.newPlot('plot-flick',
    [{{type:'bar',x:s.map(d=>d.b+0.5),y:s.map(d=>d.n),width:0.85,
      marker:{{color:s.map(d=>d.b>=22&&d.b<30?'#B25B12':'#41505E'),line:{{color:'#FDFEFD',width:1}}}},
      customdata:s.map(d=>d.b+'–'+(d.b+1)),hovertemplate:'%{{customdata}}°<br>%{{y}} times<extra></extra>'}}],
    {{...BASE(),width:W('plot-flick'),height:340,autosize:false,margin:{{...BASE().margin,t:24}},
     annotations:[
      {{xref:'x',yref:'paper',x:26,y:0.97,yanchor:'top',showarrow:false,
        text:'the fault',font:{{size:10,color:'#B25B12',family:MONO}}}},
      {{xref:'x',yref:'paper',x:4,y:0.97,yanchor:'top',xanchor:'left',showarrow:false,
        text:'normal steering',font:{{size:10,color:'#41505E',family:MONO}}}}],
     xaxis:{{...GAX,range:[0,34],dtick:4,title:{{text:'Heading change in one second (°)',font:AXFONT}}}},
     yaxis:{{...GAX,type:'log',dtick:1,title:{{text:'Times it happened (log scale)',font:AXFONT}}}},
     showlegend:false}},PLOTCFG);
}}
/* ---- render the shipped modules ---- */
function draw(){{
  clockChart(); tailChart(); flickChart();
  for(const id of Object.keys(REG)){{
    const m=REG[id], out=m.build(CTX), el=document.getElementById('plot-'+id);
    /* Modules own their geometry (I15): the module declares section.height and
       the container obeys it. Plotly is then told the resolved pixel height, so
       the div and the drawing cannot disagree — measuring them apart was the
       bug that put captions on top of charts. */
    el.style.height=m.section.height;
    Plotly.newPlot('plot-'+id,out.traces,
      {{...out.layout,width:el.clientWidth,height:el.clientHeight,autosize:false}},PLOTCFG);
    document.getElementById('title-'+id).textContent=m.section.title;
    const n=document.getElementById('note-'+id);
    if(n) n.innerHTML=m.section.note;
  }}
}}
draw();
let t; addEventListener('resize',()=>{{clearTimeout(t);t=setTimeout(draw,220);}});
</script>
</body></html>
"""
out = pathlib.Path(sys.argv[1])
out.write_text(HTML)
print("wrote", out, round(len(HTML) / 1e6, 2), "MB", {k: v for k, v in qa.items() if not isinstance(v, list) or len(v) < 5})
