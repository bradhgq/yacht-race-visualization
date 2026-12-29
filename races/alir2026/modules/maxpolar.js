/* The polar report card — C14 + C15.

   EVIDENCE MODULE: values ride MAXDATA. Class: MEASURED boat speed (k=0.940)
   against the Pogo 50 design VPP, interpolated at the ACTUAL sailed TWA, so a
   boat forced onto a course angle is judged at the angle she sailed.

   FORM: magnitude by category -> bars, one axis, sorted by the course's own
   order (close-hauled to dead downwind) rather than by value, because the
   SHAPE is the finding: strong upwind and reaching, weak between 90 and 150,
   where the single largest block of time sits.

   THE FENCE: only TWS >= 6 kt is scored here. VPP polars are notoriously
   optimistic in drifting conditions — below 6 kt she scores 36-54%, which is a
   judgment of the polar, not of the crew. The sub-6 kt rows are stated in the
   note as context and deliberately NOT plotted as if they were performance. */
"use strict";

registerModule({
  id: 'maxpolar',
  deps: [],
  section: {
    kind: 'plot',
    height: 'min(500px, 105vw)',
    title: 'Sailed to her numbers? — by point of sail',
    note: '<b>Upwind and reaching, Max sailed at 84–90% of the Pogo 50’s design speed. Between 90° and ' +
      '150° off the wind that fell to 71–73%, and 13 of the 25.6 hours scored were there.</b> ' +
      'Each bar is the median share of target speed at the angle actually sailed; the tooltip gives the ' +
      'hours. Over those 25.6 hours Max covered <b>172 nm against a target of 223 nm</b>, 22.9% short. ' +
      '<i>Only wind of 6 kt or more is scored.</i> Design speeds are optimistic in very light air ' +
      '(36% of target below 4 kt, 54% at 4–6 kt), so those hours say little about the sailing. Above ' +
      '6 kt the share rises with the wind: 69%, 77%, 83%, <b>89%</b>. ' +
      'Boat speed is reduced by 6% to correct the log, which is an estimate. The source of the design ' +
      'speeds is not recorded in the file.',
  },
  build(ctx) {
    const { h } = ctx;
    const MONO = 'SF Mono, Menlo, monospace';
    const P = (typeof MAXDATA !== 'undefined' && MAXDATA.polarPos) || [];
    if (!P.length) return { traces: [], layout: h.BASE() };
    const T = MAXDATA.polarTotal;

    /* Sequential-by-magnitude would imply the categories are ordered by value;
       they are not — they are ordered by point of sail. So: one accent hue for
       the weak band that carries the finding, the shell's recessive slate for
       the rest. Identity is carried by the axis label, never by colour alone. */
    const WEAK = '#B25B12', OK = '#41505E';
    const isWeak = d => d.pct < 75;   // the 71-73% band the note names

    const traces = [{
      type: 'bar', orientation: 'h',
      y: P.map(d => d.k + '°'), x: P.map(d => d.pct),
      marker: {
        color: P.map(d => isWeak(d) ? WEAK : OK),
        line: { color: '#FDFEFD', width: 2 },
      },
      customdata: P.map(d => [d.hours, d.act, d.tgt]),
      text: P.map(d => d.pct + '%'),
      textposition: 'outside', cliponaxis: false,
      textfont: { size: 10, family: MONO, color: '#4C6274' },
      hovertemplate: 'TWA %{y}<br><b>%{x}% of target</b><br>' +
        '%{customdata[1]:.1f} kt sailed vs %{customdata[2]:.1f} kt target<br>' +
        '%{customdata[0]:.1f} h spent here<extra></extra>',
      name: '% of target',
    }];

    const annotations = [{
      xref: 'paper', yref: 'paper', x: 1, xanchor: 'right', y: 1.02, yanchor: 'bottom',
      showarrow: false,
      text: h.narrow() ? `${T.sailed} of ${T.target} nm target · ${T.deficit}% short`
        : `${T.hours} h scored · ${T.sailed} nm sailed vs ${T.target} nm target · ${T.deficit}% short`,
      font: { size: 9.5, color: '#4C6274', family: MONO },
    }];

    const layout = {
      ...h.BASE(),
      margin: { ...h.BASE().margin, t: 30, l: h.narrow() ? 62 : 78 },
      bargap: 0.42,          // thin marks (dataviz): bars should not fill their slot
      annotations,
      xaxis: {
        ...h.GAX, range: [0, 104], dtick: 20, ticksuffix: '%',
        title: { text: 'Median % of VPP target (TWS ≥ 6 kt only)', font: h.AXFONT },
      },
      yaxis: {
        ...h.GAX, type: 'category', autorange: 'reversed',
        title: { text: h.narrow() ? '|TWA|' : 'Point of sail (|TWA|)', font: h.AXFONT },
        tickfont: { ...h.AXFONT, size: 10 },
      },
      showlegend: false,
    };
    return { traces, layout };
  },
});
