/* The corroboration panel — C29.

   EVIDENCE MODULE: values ride MAXDATA. Class: MEASURED (Max's 1 Hz GPS)
   against OFFICIAL (the YB tracker fixes this page is built from, and the RC's
   amended finish time).

   Only tracker fixes with an instrument fix within 5 seconds are compared, so
   nothing is interpolated across a logger gap. An earlier version showed a tail
   out to 600 m and blamed "fast reaching legs". That was wrong: the instrument
   clock ran 126.7 s slow from Thursday 20:15 to Friday 04:01. With the clock
   corrected the tail is gone.

   The finish uses the line itself (SI: due west from the Glen Cove light to a
   vessel ~0.075 nm off), not the closest approach to the light. */
"use strict";

registerModule({
  id: 'maxtruth',
  deps: [],
  section: {
    kind: 'plot',
    height: 'min(430px, 95vw)',
    title: 'Does the tracker tell the truth?',
    note: '<b>Yes. Max’s own GPS and the YB tracker agree to a median of 6 metres, and 95% of fixes ' +
      'are within 12.</b> Distances and speeds for the whole fleet on this page rest on tracker ' +
      'positions like these. Each bar counts tracker fixes by how far they sit from where Max’s ' +
      'instruments put her at the same second. ' +
      '<b>The finish agrees too.</b> Max’s official time was first entered as 12:38:03 and amended by ' +
      'the Race Committee to <b>11:57:18</b>. Her GPS crosses the finish line at <b>11:56:58</b>, ' +
      '20 seconds earlier. ' +
      'Evidence class: <b>measured vs official</b>. The comparison also exposed a slow clock in Max’s ' +
      'log on the first night, now corrected.',
  },
  build(ctx) {
    const { h } = ctx;
    const MONO = 'SF Mono, Menlo, monospace';
    const T = (typeof MAXDATA !== 'undefined' && MAXDATA.truth) || null;
    if (!T || !T.hist) return { traces: [], layout: h.BASE() };
    const F = MAXDATA.finish;
    const nrw = h.narrow();
    const last = T.hist.length - 1;            // final bin collects everything at 20 m or more

    const traces = [{
      type: 'bar',
      x: T.hist.map(b => b.m + 0.5), y: T.hist.map(b => b.n), width: 0.9,
      marker: { color: '#41505E', line: { color: '#FDFEFD', width: 1 } },
      customdata: T.hist.map(b => b.m === last ? '20 m or more' : `${b.m}–${b.m + 1} m`),
      hovertemplate: '%{customdata}<br>%{y} tracker fixes<extra></extra>',
      name: 'tracker fixes',
    }];

    const shapes = [{
      type: 'line', xref: 'x', yref: 'paper', x0: T.medianM, x1: T.medianM, y0: 0, y1: 1,
      line: { color: '#C2187E', width: 1.6, dash: 'dot' },
    }];

    const annotations = [
      { xref: 'x', yref: 'paper', x: T.medianM, xanchor: nrw ? 'right' : 'left', y: 1, yanchor: 'top',
        showarrow: false, text: ` median ${T.medianM} m `,
        font: { size: 10, color: '#C2187E', family: MONO } },
      { xref: 'paper', yref: 'paper', x: 0.99, xanchor: 'right', y: nrw ? 1 : 0.86, yanchor: 'top',
        showarrow: false, align: 'right',
        text: `95% within ${Math.round(T.p95M)} m · largest ${T.maxM} m<br>` +
          `${T.n} of ${T.nInRace} fixes compared<br><br>` +
          `<b>GPS crosses the line ${F.crossing.slice(11)}</b><br>` +
          `official ${F.officialLocal.slice(11)}`,
        font: { size: 9.5, color: '#4C6274', family: MONO } },
    ];

    const layout = {
      ...h.BASE(),
      margin: { ...h.BASE().margin, t: 18 },
      shapes, annotations,
      xaxis: { ...h.GAX, range: [0, last + 1], zeroline: false,
        tickvals: [0, 5, 10, 15, 20], ticktext: ['0', '5', '10', '15', '20+'],
        title: { text: 'Distance between instruments and tracker (metres)', font: h.AXFONT } },
      yaxis: { ...h.GAX, range: [0, nrw ? 132 : 92],          // narrow: headroom for the notes
        title: { text: 'Tracker fixes', font: h.AXFONT } },
      showlegend: false,
    };
    return { traces, layout };
  },
});
