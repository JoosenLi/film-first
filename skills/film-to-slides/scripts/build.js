// Build the deck from deck/spec.json.   usage: FILM_DIR=project node build.js
// Writes deck/stage1.pptx and deck/anim.json; post.py then adds the theme colours, the transitions and the click animations.
// Everything that is text is a native, editable text box; pictures carry only what must move.
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const W = process.env.FILM_DIR || process.cwd();
const { meta, slides } = JSON.parse(fs.readFileSync(W + '/deck/spec.json', 'utf8'));

(async () => {
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE';                                   // 13.333 x 7.5 in
  pres.theme = { headFontFace: meta.font, bodyFontFace: meta.font };
  pres.title = meta.title; pres.author = meta.author || '';
  const C = pres.SchemeColor;                                    // scheme colours: text1/text2/background1/background2/accent1..6
  const num = { x: 12.25, y: 6.98, w: 0.8, h: 0.4, fontSize: 16, color: C.text2, align: 'right' };   // page numbers you can read from the back
  pres.defineSlideMaster({ title: 'Content', background: { color: C.background1 }, slideNumber: num, objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.42, y: 0.2, w: 6.0, h: 0.34, fontSize: 13, bold: false, color: C.text2, align: 'left', valign: 'middle', margin: 0 }, text: 'Chapter' } } ] });
  pres.defineSlideMaster({ title: 'Title', background: { color: C.background1 }, slideNumber: num, objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 1.0, y: 2.55, w: 11.333, h: 1.15, fontSize: 54, bold: false, color: C.text1, align: 'center', valign: 'middle', margin: 0 }, text: 'Title' } } ] });
  const HEAD = { x: 0.9, y: 0.62, w: 11.533, h: 0.5, fontSize: 22, color: C.text1, align: 'center', valign: 'middle', margin: 0, isTextBox: true };
  const runs = r => r.map(([text, color]) => ({ text, options: { color: C[color || 'text1'] } }));
  const anim = [];   // per slide: { auto, clicks: [{ enter, exit, after }] }

  slides.forEach((sl, si) => {
    const isTitle = sl.layout === 'Title';
    const section = sl.chapter || (si === 0 ? 'Opening' : 'Closing');
    pres.addSection({ title: section });
    const s = pres.addSlide({ masterName: isTitle ? 'Title' : 'Content', sectionTitle: section });
    const clicks = [], notes = [], labels = [], until = {};
    let prevPic = null, prevHead = null, auto = null;
    if (!isTitle) s.addText(sl.chapter, { placeholder: 'title' });
    if (isTitle) {
      s.addText(sl.title_runs ? runs(sl.title_runs) : (meta.title_runs ? runs(meta.title_runs) : meta.title), { placeholder: 'title' });
      if (sl.subtitle) s.addText(sl.subtitle, { x: 1.0, y: 3.85, w: 11.333, h: 0.5, fontSize: 20, color: C.text2, align: 'center', valign: 'middle', margin: 0, isTextBox: true, objectName: 'Subtitle' });
      if (sl.link) s.addText([{ text: (sl.link_label || '') + '  ', options: { color: C.text2 } }, { text: sl.link, options: { color: C.text1, hyperlink: { url: 'https://' + sl.link } } }],
        { x: 1.0, y: 4.75, w: 11.333, h: 0.5, fontSize: 20, fontFace: 'Courier New', align: 'center', valign: 'middle', margin: 0, isTextBox: true, objectName: 'Link' });
    }
    if (sl.fixed_head) s.addText(sl.fixed_head, Object.assign({}, HEAD, { objectName: 'Head' }));
    const titleAt = isTitle ? (sl.title_at || 0) : -1;           // click state at which the title enters (0 = it is simply there)

    sl.states.forEach((st, k) => {
      const enter = [], exit = []; let after = null;
      const alt = st.head || st.bullet || sl.fixed_head || 'film clip';
      if (st.file) {
        const nm = `Pic ${k}`;
        s.addImage({ path: st.file, x: st.box.x, y: st.box.y, w: st.box.w, h: st.box.h, objectName: nm, altText: (st.pic === 'still' ? 'Still: ' : 'Animation: ') + alt });
        enter.push(nm); if (prevPic && !sl.accumulate) exit.push(prevPic); prevPic = nm;   // the old picture leaves: never a still under a moving one
        if (st.settle_file) {      // a build that changes the layout plays once; then the finished layout takes its place, by itself
          const sn = `Settled ${k}`;
          s.addImage({ path: st.settle_file, x: st.box.x, y: st.box.y, w: st.box.w, h: st.box.h, objectName: sn, altText: 'Finished layout: ' + alt });
          after = { delay: Math.round(st.dur * 1000 + 300), enter: [sn], exit: [nm] };
          prevPic = sn;
        }
        if (st.frame) {
          const fn = `Frame ${k}`;
          s.addShape(pres.shapes.RECTANGLE, { x: st.box.x - 0.04, y: st.box.y - 0.04, w: st.box.w + 0.08, h: st.box.h + 0.08, fill: { type: 'none' }, line: { color: C[st.frame], width: 1.25 }, objectName: fn });
          enter.push(fn);
        }
        if (st.label) {
          const ln = `Label ${k}`;
          s.addText(st.label[0], { x: st.box.x - 2.75, y: st.box.y + st.box.h / 2 - 0.25, w: 2.5, h: 0.5, fontSize: 20, color: C[st.label[1] || 'text1'], align: 'right', valign: 'middle', margin: 0, isTextBox: true, objectName: ln });
          enter.push(ln); labels.push(ln);
        }
      } else if (st.pic === null && prevPic) { exit.push(prevPic); prevPic = null; }
      if (st.head) {
        const nm = `Head ${k}`;
        s.addText(st.head, Object.assign({}, HEAD, { objectName: nm }));
        enter.push(nm); if (prevHead) exit.push(prevHead); prevHead = nm;
      } else if (isTitle && k === titleAt && prevHead) { exit.push(prevHead); prevHead = null; }
      if (isTitle && k === titleAt && k > 0) { enter.push('@title'); if (sl.subtitle) enter.push('Subtitle'); if (sl.link) enter.push('Link'); }
      if (st.bullet) {             // a checklist that grows by one native line per click
        const nm = `Rule ${k}`;
        s.addText([{ text: '✓  ', options: { color: C.accent4 } }, { text: st.bullet, options: { color: C.text1 } }],
          { x: sl.bullet_x || 7.6, y: (sl.bullet_y || 2.45) + 0.72 * k, w: 13.0 - (sl.bullet_x || 7.6), h: 0.5, fontSize: 22, align: 'left', valign: 'middle', margin: 0, isTextBox: true, objectName: nm });
        enter.push(nm);
      }
      (st.natives || []).forEach((n, j) => {
        const nm = `Native ${k}-${j}`;
        const base = { x: n.x, y: n.y, w: n.w, h: n.h, fontSize: n.size, color: C[n.color || 'text1'], align: n.align || 'center', valign: 'middle', margin: 0, objectName: nm };
        if (n.mono) base.fontFace = 'Courier New';
        if (n.chip) s.addText(n.text, Object.assign(base, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.2, fill: { color: C.background2 }, line: { color: C.accent6, width: 1.25 } }));
        else s.addText(n.text, Object.assign(base, { isTextBox: true }));
        enter.push(nm);
        if (n.until !== null && n.until !== undefined) (until[n.until] = until[n.until] || []).push(nm);
      });
      (until[k] || []).forEach(n => exit.push(n));
      if (sl.labels_exit_at === k) labels.forEach(n => exit.push(n));
      if (k > 0) clicks.push({ enter, exit, after }); else auto = after;
      notes.push((k === 0 ? '' : '[click]  ') + (st.note || ''));
    });
    // references: tiny, at the bottom of the slide they belong to
    if (sl.refs) s.addText(sl.refs, { x: 0.42, y: 7.08, w: 11.4, h: 0.26, fontSize: 9, italic: true, color: C.text2, align: 'left', valign: 'middle', margin: 0, isTextBox: true, objectName: 'References' });
    notes.push(si === slides.length - 1 ? '[end]' : '[click → next slide]');
    s.addNotes(notes.join('\n\n'));
    anim.push({ auto, clicks });
  });
  await pres.writeFile({ fileName: W + '/deck/stage1.pptx' });
  fs.writeFileSync(W + '/deck/anim.json', JSON.stringify(anim, null, 1));
  console.log('wrote', W + '/deck/stage1.pptx');
})();
