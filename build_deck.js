const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require("/root/.claude/skills/synced/940a0d19-f842-49b5-9065-6ed16c02ee2a_d26cc064-4067-4e36-8b88-cc778bb33007/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Marsh",
  headFontFace: "Georgia",
  bodyFontFace: "Arial",
  colors: {
    dk1: "000F47", lt1: "FFFFFF", dk2: "7B7974", lt2: "CEECFF",
    accent1: "000F47", accent2: "0B4BFF", accent3: "82BAFF", accent4: "FFBF00",
    accent5: "2F7500", accent6: "B9B6B1", hlink: "004CFF", folHlink: "5E017F",
  },
};
const HEX = { navy: "000F47", blue: "0B4BFF", mid: "82BAFF", pale: "CEECFF", amber: "FFBF00", grey: "7B7974", lgrey: "B9B6B1", wash: "F7F3EE" };

async function icon(Comp, color) {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.author = "Travis Grant";
  pres.company = "Marsh Investments";
  pres.title = "Group Onboarding Engine";
  const C = pres.SchemeColor;

  // ---------- Layouts ----------
  pres.defineSlideMaster({
    title: "MARSH_COVER",
    background: { color: C.background2 },
    objects: [
      { text: { text: "MARSH", options: { x: 0.6, y: 0.4, w: 3, h: 0.5, fontFace: "Arial", fontSize: 22, bold: true, charSpacing: 6, color: C.text1, margin: 0, isTextBox: true } } },
      { rect: { x: 0, y: 4.55, w: 13.333, h: 2.95, fill: { color: C.text1 }, line: { type: "none" } } },
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 9.6, h: 1.9, fontFace: "Georgia", fontSize: 40, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.35, w: 9.6, h: 0.9, fontSize: 16, color: C.text1, valign: "top", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "MARSH_DIVIDER",
    background: { color: C.background2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.6, w: 8.5, h: 1.6, fontFace: "Georgia", fontSize: 44, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.3, w: 7.5, h: 1.2, fontSize: 18, color: C.text1, valign: "top", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "num", type: "body", x: 8.6, y: 3.9, w: 4.2, h: 3.1, fontFace: "Georgia", fontSize: 200, color: C.text1, align: "right", valign: "bottom", margin: 0 }, text: "" } },
      { text: { text: "MARSH", options: { x: 0.6, y: 6.85, w: 2, h: 0.35, fontFace: "Arial", fontSize: 12, bold: true, charSpacing: 4, color: C.text1, margin: 0, isTextBox: true } } },
    ],
  });
  pres.defineSlideMaster({
    title: "MARSH_CONTENT",
    background: { color: C.background1 },
    slideNumber: { x: 12.33, y: 7.0, w: 0.4, h: 0.3, fontFace: "Arial", fontSize: 9, color: C.text2, align: "right" },
    objects: [
      { line: { x: 0.6, y: 6.92, w: 12.13, h: 0, line: { color: C.accent6, width: 0.75 } } },
      { text: { text: "MARSH", options: { x: 0.6, y: 7.0, w: 2, h: 0.3, fontFace: "Arial", fontSize: 11, bold: true, charSpacing: 4, color: C.text1, margin: 0, isTextBox: true } } },
      { text: { text: "© 2026 Marsh. All rights reserved.   Draft for discussion", options: { x: 6.6, y: 7.0, w: 5.6, h: 0.3, fontFace: "Arial", fontSize: 9, color: C.text2, align: "right", margin: 0, isTextBox: true } } },
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.13, h: 0.85, fontFace: "Georgia", fontSize: 30, color: C.text1, align: "left", valign: "top", margin: 0 }, text: "" } },
    ],
  });

  const T = (slide, text) => slide.addText(text, { placeholder: "title" });
  const src = (slide, text, y = 6.5) => slide.addText(text, { x: 0.6, y, w: 12.13, h: 0.35, fontSize: 9, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "Source" });
  const box = (slide, o) => slide.addShape(pres.ShapeType.rect, Object.assign({ line: { type: "none" } }, o));

  const ic = {
    layers: await icon(fa.FaLayerGroup, HEX.navy),
    robot: await icon(fa.FaRobot, HEX.navy),
    shield: await icon(fa.FaShieldAlt, HEX.navy),
    people: await icon(fa.FaUsers, HEX.navy),
    link: await icon(fa.FaLink, HEX.navy),
    check: await icon(fa.FaCheck, "FFFFFF"),
    file: await icon(fa.FaFileAlt, HEX.navy),
    mail: await icon(fa.FaEnvelope, HEX.navy),
    blind: await icon(fa.FaEyeSlash, HEX.navy),
    scale: await icon(fa.FaBalanceScale, HEX.navy),
    arrowR: await icon(fa.FaArrowRight, HEX.grey),
  };
  const betaIc = {
    dash: await icon(fa.FaTachometerAlt, HEX.navy),
    bell: await icon(fa.FaBell, HEX.navy),
    chart: await icon(fa.FaChartLine, HEX.navy),
    folder: await icon(fa.FaFolderOpen, HEX.navy),
    magic: await icon(fa.FaMagic, HEX.navy),
    scale: await icon(fa.FaBalanceScale, HEX.navy),
    swap: await icon(fa.FaExchangeAlt, HEX.navy),
    robot: await icon(fa.FaRobot, HEX.navy),
    play: await icon(fa.FaPlayCircle, HEX.navy),
    friends: await icon(fa.FaUserFriends, HEX.navy),
    clip: await icon(fa.FaClipboardCheck, HEX.navy),
    sign: await icon(fa.FaFileSignature, HEX.navy),
    plug: await icon(fa.FaPlug, HEX.navy),
  };
  const arrowLine = (sl, x, y, w, h, both, nm) => sl.addShape(pres.ShapeType.line, { x, y, w, h, line: { color: HEX.navy, width: 1.75, endArrowType: "triangle", beginArrowType: both ? "triangle" : undefined }, objectName: nm });

  // ---------- 1 Cover ----------
  pres.addSection({ title: "Storyline" });
  let s = pres.addSlide({ masterName: "MARSH_COVER", sectionTitle: "Storyline" });
  s.addText("Group Onboarding Engine: from yes to first dollar", { placeholder: "title" });
  s.addText("One shared front door for every new mandate, with a person signing off each step", { placeholder: "body" });
  s.addText([
    { text: "DRAFT for discussion", options: { bold: true, breakLine: true } },
    { text: "Travis Grant", options: { breakLine: true } },
    { text: "Wealth Distribution, December 2026" },
  ], { x: 9.9, y: 0.4, w: 2.83, h: 0.9, fontSize: 11, color: C.text1, align: "right", valign: "top", margin: 0, isTextBox: true });
  {
    const chevCols = [HEX.blue, HEX.mid, HEX.pale, HEX.blue, HEX.mid, HEX.pale, HEX.amber];
    for (let i = 0; i < 7; i++) {
      s.addShape(i === 0 ? pres.ShapeType.homePlate : pres.ShapeType.chevron, {
        x: 0.6 + i * 1.75, y: 5.35, w: 1.95, h: 1.15,
        fill: { color: chevCols[i], transparency: i === 6 ? 0 : 15 }, line: { type: "none" }, objectName: "Cover chevron " + (i + 1),
      });
    }
  }
  s.addText("Seven stages. One front door. A person signs off every step.", { x: 0.6, y: 4.8, w: 9, h: 0.4, fontSize: 14, color: C.background1, margin: 0, isTextBox: true });
  s.addNotes("This is a short proposal. The main story takes about fifteen minutes; the technical detail for IT and Risk sits in the appendix at the back. The idea is simple: one shared front door for every new mandate, so we get from yes to first funded dollar faster.");

  // ---------- 2 The ask ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Approve a Q1 2027 pilot and give the engine an owner");
  {
    box(s, { x: 0.6, y: 1.5, w: 4.6, h: 4.9, fill: { color: HEX.navy }, objectName: "Engine in one sentence" });
    s.addText([
      { text: "The engine in one sentence", options: { bold: true, fontSize: 16, color: HEX.amber, breakLine: true } },
      { text: "One shared online workspace that takes every new mandate from ‘yes’ to first funded dollar in seven steps: AI drafts the paperwork, a named person signs off each step, and the adviser watches progress in their own portal.", options: { fontSize: 18 } },
    ], { x: 0.9, y: 1.75, w: 4.0, h: 4.4, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 12, isTextBox: true });
    const asks = [
      ["Approve the pilot", "Run Finlinx (from Feb 2027) and Chesterfields through the beta in Q1 2027; report results and a go / no-go."],
      ["Give the engine an owner", "Group Onboarding owns it, measured on time to first dollar and revenue onboarded."],
      ["Name the sign-off owners", "One each in Legal, Investments, Operations and Risk."],
    ];
    asks.forEach(([h, b], i) => {
      const y = 1.5 + i * 1.68;
      s.addText(String(i + 1), { x: 5.6, y, w: 0.8, h: 1.0, fontFace: "Georgia", fontSize: 48, color: C.accent2, valign: "top", margin: 0, isTextBox: true });
      s.addText([{ text: h, options: { bold: true, fontSize: 20, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: 6.5, y: y + 0.05, w: 6.2, h: 1.45, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
    });
  }
  s.addNotes("Here is what I am asking for. First, approve a pilot in the first quarter of 2027 on two live mandates: Finlinx, which starts onboarding in February, and Chesterfields. We run them through the beta alongside today's process and I come back at the end of the quarter with real numbers and a go or no-go. Second, make the Group Onboarding role the owner of this engine, measured on how fast money arrives and how much we onboard, not on tickets closed. Third, name one person in each of Legal, Investments, Operations and Risk to own their sign-off.");

  // ---------- 3 Money at stake ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "We must win $4 of bespoke for every $1 that runs off");
  s.addChart(pres.ChartType.bar, [{ name: "$m per year", labels: ["Back book running off (~40bps)", "Bespoke needed to replace the revenue (~10bps)"], values: [720, 2880] }], {
    x: 0.6, y: 1.45, w: 7.4, h: 4.85, barDir: "bar", chartColors: [HEX.mid, HEX.navy],
    showTitle: true, title: "FUM per year, $m (derived)", titleFontSize: 14, titleColor: HEX.navy, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 16, dataLabelColor: HEX.navy, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "$#,##0\"m\"",
    catAxisLabelColor: HEX.navy, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 60, valAxisMaxVal: 3400,
    objectName: "Run-off vs replacement chart",
  });
  {
    const stats = [["~$2.9m", "revenue lost every year as the back book runs off (derived)"], ["4x", "the dollars of bespoke needed just to stand still (derived)"], ["Speed", "of onboarding, not pipeline alone, now limits growth"]];
    stats.forEach(([n, l], i) => {
      const y = 1.55 + i * 1.6;
      s.addText(n, { x: 8.5, y, w: 4.23, h: 0.75, fontFace: "Georgia", fontSize: 40, color: i === 1 ? C.accent2 : C.text1, margin: 0, valign: "bottom", isTextBox: true });
      s.addText(l, { x: 8.5, y: y + 0.78, w: 4.23, h: 0.7, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true });
    });
  }
  src(s, "Source: Wealth Distribution business economics, Nov 2026 (~$60m net margin revenue on ~$17b AUM; back book ~$3.6b at ~40bps running off ~20% p.a.; bespoke SMA ~$7b at ~10bps). Run-off and replacement figures are derived.");
  s.addNotes("This is the money at stake. Our legacy back book of about 3.6 billion dollars earns about 40 basis points and is running off at about 20 percent a year. That is about 720 million dollars of funds and about 2.9 million dollars of revenue walking out the door every year. Bespoke SMA earns about 10 basis points, a quarter of that margin. So to replace the lost revenue we need about 2.9 billion dollars of new bespoke money every year, four times the dollars that leave. More people on the same paper process cannot do that; a faster process can.");

  // ---------- 4 Cost of delay ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Every month Finlinx slips costs about $50k");
  s.addChart(pres.ChartType.bar, [{ name: "Revenue per month of delay ($k)", labels: ["$100m", "$250m", "$500m", "$600m"], values: [8.3, 20.8, 41.7, 50.0] }], {
    x: 0.6, y: 1.45, w: 7.6, h: 4.85, barDir: "col", chartColors: [HEX.mid, HEX.mid, HEX.mid, HEX.navy],
    showTitle: true, title: "Revenue lost per month of delay, $k (at ~10bps, derived)", titleFontSize: 14, titleColor: HEX.navy, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 16, dataLabelColor: HEX.navy, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "$0.0\"k\"",
    catAxisLabelColor: HEX.navy, catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisTitle: "Mandate size", showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisTitleColor: HEX.grey,
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 50, valAxisMaxVal: 60,
    objectName: "Cost of delay chart",
  });
  box(s, { x: 8.6, y: 1.55, w: 4.13, h: 2.55, fill: { color: HEX.navy }, objectName: "Finlinx callout" });
  s.addText([
    { text: "Finlinx Wealth, Mackay", options: { bold: true, fontSize: 17, breakLine: true } },
    { text: "~$600m bespoke SMA. Slipped from 2026; onboarding now from Feb 2027.", options: { fontSize: 15, breakLine: true } },
    { text: "≈ $50k per month of slip", options: { bold: true, fontSize: 17, color: HEX.amber } },
  ], { x: 8.85, y: 1.7, w: 3.65, h: 2.3, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  box(s, { x: 8.6, y: 4.3, w: 4.13, h: 2.0, fill: { color: HEX.pale }, objectName: "Oxlade callout" });
  s.addText([
    { text: "Oxlade Financial, Brisbane", options: { bold: true, fontSize: 17, breakLine: true } },
    { text: "~$500m via MDA, expected late H2 2027: ≈ $41.7k per month.", options: { fontSize: 15 } },
  ], { x: 8.85, y: 4.45, w: 3.65, h: 1.75, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  src(s, "Derived: FUM × 0.10% ÷ 12. Actual mandate pricing may differ from the ~10bps book average.");
  s.addNotes("The simplest way to price speed. Every 100 million dollars of bespoke at about 10 basis points earns about 100 thousand dollars a year, or about 8 thousand 300 a month. Finlinx is about 600 million, so every month it slips costs us about 50 thousand dollars of revenue that never comes back, and it has already slipped from 2026 to February 2027. Oxlade at about 500 million is about 42 thousand a month. These use the book average of about 10 basis points; actual pricing may differ.");

  // ---------- 5 Market evidence ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "The leader and the platforms are ahead of us on portals");
  {
    const cols = [
      ["Ahead of us", HEX.navy, ["Evidentia / Lonsec: market leader, $40.5b FUM, adviser portal", "BlackRock: Model Evaluator", "HUB24, Netwealth, Macquarie, BT, Praemium"]],
      ["About where we are", HEX.pale, ["Morningstar IM, Russell, Zenith, Atchison", "Mostly PDFs, videos and factsheets on public evidence"]],
      ["Marsh today", "FFF3DA", ["Brochures and product updates", "No adviser portal", "No benchmark named"]],
    ];
    cols.forEach(([h, fill, items], i) => {
      const x = 0.6 + i * 4.12, w = 3.85, dark = i === 0;
      box(s, { x, y: 1.45, w, h: 3.25, fill: { color: fill }, objectName: "Market column " + (i + 1) });
      s.addText(h, { x: x + 0.25, y: 1.6, w: w - 0.5, h: 0.5, fontSize: 19, bold: true, color: dark ? HEX.amber : C.text1, margin: 0, valign: "top", isTextBox: true });
      s.addText(items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })), { x: x + 0.25, y: 2.2, w: w - 0.5, h: 2.35, fontSize: 15, color: dark ? C.background1 : C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
    });
    box(s, { x: 0.6, y: 4.95, w: 7.3, h: 1.4, fill: { color: HEX.wash }, objectName: "ASIC callout" });
    s.addText("54%", { x: 0.85, y: 5.0, w: 1.7, h: 1.3, fontFace: "Georgia", fontSize: 40, color: C.accent2, valign: "middle", margin: 0, isTextBox: true });
    s.addText("of 919 SMA portfolios underperformed their own benchmark after fees over five years. ASIC wants tougher, comparable benchmarks.", { x: 2.6, y: 5.0, w: 5.15, h: 1.3, fontSize: 15, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    box(s, { x: 8.15, y: 4.95, w: 4.58, h: 1.4, fill: { color: HEX.wash }, objectName: "Adviser callout" });
    s.addText("~2/3", { x: 8.4, y: 5.0, w: 1.45, h: 1.3, fontFace: "Georgia", fontSize: 36, color: C.accent2, valign: "middle", margin: 0, isTextBox: true });
    s.addText("of advisers rely on an IC, CIO or licensee for due diligence: our real buyer.", { x: 9.9, y: 5.0, w: 2.7, h: 1.3, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  src(s, "Sources: provider sites; GDG FY26 (ASX); ASIC REP 849 (2 Dec 2026); SSGA. Portals behind a login could be confirmed to exist only; some features [unverified]. Full table in the appendix of the paper.", 6.45);
  s.addNotes("Where we stand. The market leader, Evidentia and Lonsec, BlackRock and all the major platforms are ahead of us on adviser portals. On public evidence, Morningstar Investment Management, Russell, Zenith and Atchison are roughly where we are, with PDFs, videos and factsheets. On 2 December ASIC reported that 54 percent of SMA portfolios with five years of data underperformed their own benchmark after fees, and it wants tougher, comparable benchmarks. And about two-thirds of advisers rely on an investment committee, CIO or licensee for due diligence. So the portal should be built for that governance buyer: speed, governance and honest benchmarks.");

  // ---------- 6 Problem today ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Today every mandate is a hand-built project");
  {
    const probs = [
      [ic.file, "Paper and Excel", "Plans kept in Excel and updated by hand. No dedicated portal."],
      [ic.mail, "Models by email", "Versions get lost; adviser feedback is scattered across inboxes."],
      [ic.blind, "Blind after go-live", "No way to see how trades flow or when rebalancing happens."],
      [ic.scale, "No benchmarks", "Our material names no benchmark or CPI-plus objective."],
    ];
    probs.forEach(([img, h, b], i) => {
      const x = 0.6 + i * 3.08, w = 2.85;
      box(s, { x, y: 1.5, w, h: 3.6, fill: { color: HEX.pale }, objectName: "Problem card " + (i + 1) });
      s.addShape(pres.ShapeType.ellipse, { x: x + 0.3, y: 1.8, w: 0.9, h: 0.9, fill: { color: "FFFFFF" }, line: { type: "none" } });
      s.addImage({ data: img, x: x + 0.52, y: 2.02, w: 0.46, h: 0.46, altText: h });
      s.addText(h, { x: x + 0.3, y: 2.95, w: w - 0.6, h: 0.5, fontSize: 19, bold: true, color: C.text1, valign: "top", margin: 0, isTextBox: true });
      s.addText(b, { x: x + 0.3, y: 3.5, w: w - 0.6, h: 1.45, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    box(s, { x: 0.6, y: 5.35, w: 12.13, h: 1.15, fill: { color: HEX.navy }, objectName: "Outside pressures" });
    s.addText([
      { text: "Meanwhile:  ", options: { bold: true, color: HEX.amber } },
      { text: "platforms are moving up the value chain (HUB24 and Netwealth take ~80% of net flows)  ·  AI is targeting exactly these cost pools  ·  AI-enabled cyber attacks are up 56% in a year" },
    ], { x: 0.85, y: 5.35, w: 11.7, h: 1.15, fontSize: 15, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  }
  src(s, "Sources: Professional Planner (Finura), Jan 2026; Kalkine, 2026; BCG, 2026; IBM Cost of a Data Breach 2026 via Adaptive Security.", 6.58);
  s.addNotes("This is the problem today. Every mandate is run as its own project, by hand. Chesterfields runs from an Excel plan I keep up to date myself. Model versions go back and forth by email, so versions get lost and feedback is scattered. Once a client goes live we cannot see how trades flow or when rebalancing happens. And our public material names no benchmark at all. Around us, the platforms are moving into our space, with HUB24 and Netwealth taking about 80 percent of net flows; AI is going after exactly this kind of work; and AI-driven cyber attacks are rising fast, which matters because onboarding handles identity and payment details.");

  // ---------- 7 Day in the life ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Chesterfields: from inbox to one shared view");
  {
    const rows = [
      ["Getting started", "Notes and emails; plan kept in Excel by hand", "AI turns meeting notes into a mandate record; the plan builds itself"],
      ["Contracts", "Drafts go back and forth by email", "AI checks drafts against our playbook; Legal signs off in one place"],
      ["Model design", "Versions emailed; feedback scattered", "Chesterfields comments on and approves each version in the portal"],
      ["Progress", "Chesterfields sees only what we send", "Chesterfields sees the stage, expected go-live and what we need from it"],
      ["After go-live", "No view of trades or rebalancing", "Trades and rebalancing visible; MPOWER CRM updated automatically"],
    ];
    s.addText("Today", { x: 3.05, y: 1.35, w: 3.9, h: 0.35, fontSize: 16, bold: true, color: C.text2, margin: 0, isTextBox: true });
    s.addText("With the engine", { x: 7.75, y: 1.35, w: 4.9, h: 0.35, fontSize: 16, bold: true, color: C.accent2, margin: 0, isTextBox: true });
    rows.forEach(([lab, b, a], i) => {
      const y = 1.8 + i * 0.92, h = 0.8;
      s.addText(lab, { x: 0.6, y, w: 2.3, h, fontSize: 16, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
      box(s, { x: 2.95, y, w: 4.1, h, fill: { color: HEX.wash }, objectName: "Today " + (i + 1) });
      s.addText(b, { x: 3.1, y, w: 3.8, h, fontSize: 14, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
      s.addImage({ data: ic.arrowR, x: 7.17, y: y + h / 2 - 0.15, w: 0.3, h: 0.3, altText: "becomes" });
      box(s, { x: 7.6, y, w: 5.13, h, fill: { color: HEX.pale }, objectName: "Engine " + (i + 1) });
      s.addText(a, { x: 7.75, y, w: 4.85, h, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    });
  }
  src(s, "WP Invest pipeline up to $1.5bn; typical practices $250–300m. A named Marsh person still signs off every step. Time saved will be measured in the pilot.", 6.5);
  s.addNotes("Let me make it real with Bruce Maloney at WP Invest and Chesterfields, which is moving its SMA to Marsh as investment manager and then onto new models. Bruce's pipeline is up to one and a half billion dollars, so how this first one feels matters. Today, the plan lives in an Excel sheet I update by hand, contracts and model versions go back and forth by email, Bruce only knows what we tell him, and after go-live nobody can see the trades. With the engine, Bruce signs in to his own portal. He sees the stage, the expected go-live date and the short list of things we need from him. He comments on and approves each model version there. Behind the scenes, AI drafts the paperwork, one of our people signs off every step, and our CRM updates itself. He never sees our margin, revenue or internal notes.");

  // ---------- 8 Seven stages ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Seven stages: AI drafts, a named person signs off each");
  {
    const stages = [
      ["Intake and qualify", "Turns notes and emails into a mandate record", "Go / no-go", "Onboarding lead"],
      ["Due diligence", "Pre-fills the checks; flags gaps", "Risk sign-off", "Risk and Compliance"],
      ["Contracts", "Compares drafts with our standard terms", "Legal sign-off", "Legal"],
      ["Investment design", "Drafts the model and committee pack", "Model sign-off", "Investments"],
      ["Platform set-up", "Prepares the platform set-up files", "Set-up confirmed", "Operations"],
      ["Transition and go-live", "Plans back from go-live; drafts client letters", "Go-live sign-off", "Onboarding lead"],
      ["First 90 days", "Drafts monthly updates; flags churn risk", "90-day review", "Relationship owner"],
    ];
    const sw = 1.733;
    stages.forEach(([name, ai, gate, owner], i) => {
      const x = 0.6 + i * sw;
      s.addShape(i === 0 ? pres.ShapeType.homePlate : pres.ShapeType.chevron, { x, y: 1.5, w: sw + 0.12, h: 0.75, fill: { color: i % 2 ? HEX.blue : HEX.navy }, line: { type: "none" }, objectName: "Stage " + (i + 1) });
      s.addText(String(i + 1), { x: x + 0.2, y: 1.5, w: sw - 0.3, h: 0.75, fontFace: "Georgia", fontSize: 22, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
      s.addText(name, { x: x + 0.05, y: 2.35, w: sw - 0.15, h: 0.6, fontSize: 14, bold: true, color: C.text1, valign: "top", margin: 0, isTextBox: true });
      box(s, { x: x + 0.05, y: 3.35, w: sw - 0.15, h: 1.45, fill: { color: HEX.pale }, objectName: "AI drafts " + (i + 1) });
      s.addText(ai, { x: x + 0.15, y: 3.43, w: sw - 0.35, h: 1.32, fontSize: 13, color: C.text1, valign: "top", margin: 0, isTextBox: true });
      s.addShape(pres.ShapeType.rect, { x: x + 0.05, y: 5.2, w: sw - 0.15, h: 1.0, fill: { color: "FFFFFF" }, line: { color: HEX.navy, width: 1.25 }, objectName: "Sign-off " + (i + 1) });
      s.addText([{ text: gate, options: { bold: true, breakLine: true } }, { text: owner }], { x: x + 0.15, y: 5.26, w: sw - 0.35, h: 0.88, fontSize: 12, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    s.addText("AI drafts", { x: 0.65, y: 3.03, w: 4, h: 0.28, fontSize: 14, bold: true, color: C.accent2, margin: 0, isTextBox: true });
    s.addText("A named person signs off", { x: 0.65, y: 4.88, w: 4, h: 0.28, fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
  }
  s.addText("One front door for the group  ·  every signed agreement becomes a template  ·  every stage timed from day one", { x: 0.6, y: 6.38, w: 12.13, h: 0.4, fontSize: 14, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  s.addNotes("This is what the engine does. Every new mandate, from any state, comes in through one front door and moves through the same seven stages: intake, due diligence, contracts, investment design, platform set-up, transition and go-live, and the first 90 days. In each pale box, AI does the first draft: the mandate record, the due diligence checks, a comparison of contract drafts with our standard terms, the model specification, the platform set-up files, the plan and the client letters. In each outlined box, a named person checks it and signs it off before anything moves on. AI drafts; people decide.");

  // ---------- 9 Portal ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Advisers see their own deal, in plain language");
  {
    box(s, { x: 0.6, y: 1.45, w: 7.2, h: 4.95, fill: { color: HEX.navy }, objectName: "Portal frame" });
    s.addText("Adviser portal  ·  WP Invest  ·  Chesterfields", { x: 0.85, y: 1.55, w: 6.8, h: 0.4, fontSize: 14, bold: true, color: C.background1, margin: 0, valign: "middle", isTextBox: true });
    box(s, { x: 0.8, y: 2.05, w: 6.8, h: 4.15, fill: { color: "FFFFFF" }, objectName: "Portal screen" });
    s.addText("Progress through the seven stages", { x: 1.0, y: 2.15, w: 6.4, h: 0.32, fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
    for (let i = 0; i < 7; i++) {
      const x = 1.0 + i * 0.92;
      s.addShape(pres.ShapeType.ellipse, { x: x + 0.2, y: 2.58, w: 0.4, h: 0.4, fill: { color: i < 3 ? HEX.navy : (i === 3 ? HEX.amber : HEX.pale) }, line: { type: "none" }, objectName: "Stage dot " + (i + 1) });
      if (i < 6) s.addShape(pres.ShapeType.line, { x: x + 0.62, y: 2.78, w: 0.5, h: 0, line: { color: HEX.lgrey, width: 1.5 } });
    }
    const tiles = [
      ["Expected go-live", "shown and kept up to date"],
      ["What we need from you", "documents and actions on your side"],
      ["Model design", "compare versions, comment, approve"],
      ["Benchmarks", "three ways, side by side"],
      ["Set-up progress", "platform and data feeds"],
      ["Trades and rebalancing", "status after go-live"],
    ];
    tiles.forEach(([h, b], i) => {
      const x = 1.0 + (i % 3) * 2.17, y = 3.25 + Math.floor(i / 3) * 1.4;
      box(s, { x, y, w: 2.0, h: 1.22, fill: { color: i === 1 ? "FFF3DA" : HEX.wash }, objectName: "Portal tile " + (i + 1) });
      s.addText([{ text: h, options: { bold: true, fontSize: 13, breakLine: true } }, { text: b, options: { fontSize: 12, color: HEX.grey } }], { x: x + 0.12, y: y + 0.08, w: 1.78, h: 1.06, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    });
    s.addText("Illustrative layout", { x: 0.85, y: 6.45, w: 3, h: 0.3, fontSize: 10, color: C.text2, margin: 0, isTextBox: true });
    box(s, { x: 8.15, y: 1.45, w: 4.58, h: 2.6, fill: { color: HEX.pale }, objectName: "Adviser does" });
    s.addText([
      { text: "The adviser can", options: { bold: true, fontSize: 17, breakLine: true } },
      { text: "Track progress without chasing us", options: { bullet: true, breakLine: true } },
      { text: "Clear their to-do list", options: { bullet: true, breakLine: true } },
      { text: "Comment on and approve models", options: { bullet: true } },
    ], { x: 8.4, y: 1.6, w: 4.1, h: 2.35, fontSize: 15, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
    box(s, { x: 8.15, y: 4.25, w: 4.58, h: 2.15, fill: { color: HEX.navy }, objectName: "Never sees" });
    s.addText([
      { text: "The adviser never sees", options: { bold: true, fontSize: 17, color: HEX.amber, breakLine: true } },
      { text: "Our margin, revenue, internal notes or other partners.", options: { fontSize: 15 } },
    ], { x: 8.4, y: 4.4, w: 4.1, h: 1.9, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  }
  s.addNotes("This is what an adviser or licensee sees. One live record, shared, but each side sees only what it should. Bruce sees his own mandates: where Chesterfields is in the seven stages, the expected go-live date, what we need from him, the model versions to comment on and approve, the benchmarks, set-up progress and, after go-live, trade and rebalancing status. He never sees our margin, revenue, internal notes or other partners. That is what makes it more than a spreadsheet: a spreadsheet records what someone typed; this runs the process and keeps everyone looking at the same facts.");

  // ---------- 10 CGT reform (new) ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "From 1 July 2027 CGT changes: transitions must model both");
  {
    const halves = [
      ["Gains up to 30 June 2027", "Today's rules: 50% discount for individuals and trusts, if held 12 months. For assets held on 1 July 2027, this tax is deferred until actual sale.", HEX.wash],
      ["Gains from 1 July 2027", "Cost-base indexation replaces the 50% discount for individuals, trusts and partnerships. Minimum 30% tax for individuals on certain net capital gains.", HEX.pale],
    ];
    halves.forEach(([h, b, fill], i) => {
      const x = 0.6 + i * 6.18, w = 5.95;
      box(s, { x, y: 1.45, w, h: 1.85, fill: { color: fill }, objectName: "CGT period " + (i + 1) });
      s.addText([{ text: h, options: { bold: true, fontSize: 17, color: i ? HEX.blue : HEX.navy, breakLine: true } }, { text: b, options: { fontSize: 14 } }],
        { x: x + 0.25, y: 1.55, w: w - 0.5, h: 1.68, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
    });
    box(s, { x: 0.6, y: 3.45, w: 12.13, h: 0.6, fill: { color: HEX.navy }, objectName: "Reset band" });
    s.addText([{ text: "1 July 2027 reset:  ", options: { bold: true, color: HEX.amber } }, { text: "assets held are treated as sold and reacquired at market value. An apportionment alternative is still being developed." }],
      { x: 0.85, y: 3.45, w: 11.7, h: 0.6, fontSize: 14, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
    const cards = [
      ["Companies", "No discount today; indexation does not apply to them.", false],
      ["Super funds", "Keep the one-third discount, per the sources reviewed [verify].", false],
      ["Finlinx and Oxlade", "Finlinx from Feb 2027, Oxlade late H2 2027: sales may fall either side of 30 June. Model both with the client's tax adviser.", true],
      ["The engine", "Transition analysis shows today's rules and the reform side by side.", false],
    ];
    cards.forEach(([h, b, hi], i) => {
      const x = 0.6 + i * 3.08, w = 2.9;
      box(s, { x, y: 4.2, w, h: 1.6, fill: { color: hi ? "FFF3DA" : "FFFFFF" }, line: { color: hi ? HEX.amber : HEX.lgrey, width: 1.25 }, objectName: "CGT card " + (i + 1) });
      s.addText([{ text: h, options: { bold: true, fontSize: 15, breakLine: true } }, { text: b, options: { fontSize: 12.5 } }],
        { x: x + 0.18, y: 4.28, w: w - 0.36, h: 1.46, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
    });
    s.addText([{ text: "For the adviser to weigh:  ", options: { bold: true } }, { text: "some clients may prefer to realise gains before 30 June 2027. A consideration, not a Marsh recommendation." }],
      { x: 0.6, y: 5.92, w: 12.13, h: 0.45, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  src(s, "Source: ATO, Capital gains tax reform; Treasury Laws Amendment (Tax Reform No. 1) Act 2026, now law. A planning view, not tax advice.", 6.5);
  s.addNotes("One change we must design for. The capital gains tax reform is now law, and it starts on 1 July 2027. For individuals, trusts and partnerships, the 50 percent discount is replaced by indexing the cost base, for gains from that date. Individuals also face a minimum 30 percent tax on certain net capital gains. Companies get no discount, and indexation does not apply to them. Super funds keep their one-third discount, based on the sources we reviewed, which we still need to verify. The important mechanic: anything held on 1 July 2027 is treated as sold and bought back at market value that day. The gain up to then keeps today's rules, including the 50 percent discount if held 12 months, and the tax is deferred until the asset is actually sold. The ATO is still developing an alternative to valuing everything on the day. Why it matters to us: Finlinx onboards from February and Oxlade is expected late in the second half, so sales in either transition can fall either side of 30 June. Each client's tax adviser needs to see both sets of rules, and the engine's transition analysis shows them side by side. Some clients may prefer to realise gains before 30 June 2027. That is for the adviser to weigh with the client, not a recommendation from us.");

  // ---------- 10 Three lenses ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Every model shows three benchmarks, flattering or not");
  {
    const lens3 = [
      ["Against inflation", "CPI + 2, 3 or 4% a year", "The usual objective. ASIC found it the easiest to beat."],
      ["Against the market", "Composite benchmark", "What the same mix of assets earned in standard market indices."],
      ["Against peers", "Peer quartile", "Which quarter of similar portfolios the model falls in."],
    ];
    lens3.forEach(([h, sub, b], i) => {
      const x = 0.6 + i * 2.95, w = 2.75, dark = i === 1;
      box(s, { x, y: 1.5, w, h: 3.9, fill: { color: dark ? HEX.navy : HEX.pale }, objectName: "Lens " + (i + 1) });
      s.addText(String(i + 1), { x: x + 0.25, y: 1.65, w: 0.8, h: 0.8, fontFace: "Georgia", fontSize: 40, color: dark ? HEX.amber : C.accent2, margin: 0, valign: "top", isTextBox: true });
      s.addText([{ text: h, options: { bold: true, fontSize: 18, breakLine: true } }, { text: sub, options: { bold: true, fontSize: 14, color: dark ? HEX.mid : HEX.blue, breakLine: true } }, { text: b, options: { fontSize: 15 } }],
        { x: x + 0.25, y: 2.55, w: w - 0.5, h: 2.7, color: dark ? C.background1 : C.text1, valign: "top", margin: 0, paraSpaceAfter: 8, isTextBox: true });
    });
    box(s, { x: 9.55, y: 1.5, w: 3.18, h: 3.9, fill: { color: HEX.wash }, objectName: "ASIC evidence" });
    s.addText([
      { text: "Why three", options: { bold: true, fontSize: 17, breakLine: true } },
      { text: "64%", options: { fontFace: "Georgia", fontSize: 30, color: HEX.blue, breakLine: true } },
      { text: "of CPI- or cash-plus portfolios beat their target", options: { fontSize: 14, breakLine: true } },
      { text: "65%", options: { fontFace: "Georgia", fontSize: 30, color: HEX.navy, breakLine: true } },
      { text: "on market or peer benchmarks did not", options: { fontSize: 14 } },
    ], { x: 9.75, y: 1.6, w: 2.8, h: 3.7, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
    box(s, { x: 0.6, y: 5.6, w: 12.13, h: 0.8, fill: { color: HEX.navy }, objectName: "Lens rule" });
    s.addText("After fees, over 1, 3 and 5 years. One-click pack for the adviser's investment committee.", { x: 0.85, y: 5.6, w: 11.7, h: 0.8, fontSize: 16, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  }
  src(s, "Source: ASIC REP 849 (2 Dec 2026); RG 234. Index and peer data are licensed: display rights for advisers to be confirmed with Data and Legal [unverified]. Beta data is simulated.", 6.5);
  s.addNotes("Benchmarks, explained simply. ASIC found that portfolios measured against inflation-plus targets mostly beat them, while 65 percent of those measured against the market or their peers did not. So every model shows three yardsticks side by side, even when one is unflattering. One: against inflation, CPI plus 2, 3 or 4 percent a year. Two: against the market, meaning what the same mix of assets would have earned in standard indices. Three: against peers, meaning which quarter of similar portfolios it falls in. Returns are after fees over one, three and five years, and an investment committee can download the whole picture in one click. One caution: index and peer data are licensed, so Data and Legal must confirm we can show them to advisers.");

  // ---------- 11 What it keeps track of ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Everything about a deal hangs off one record");
  {
    box(s, { x: 4.92, y: 1.5, w: 3.5, h: 4.5, fill: { color: HEX.navy }, objectName: "Mandate record" });
    s.addText([
      { text: "The mandate", options: { bold: true, fontSize: 22, fontFace: "Georgia", breakLine: true } },
      { text: "e.g. Chesterfields", options: { fontSize: 15, color: HEX.mid, breakLine: true } },
      { text: "Size, platform and target go-live", options: { fontSize: 15, breakLine: true } },
      { text: "Its revenue, and the revenue at risk for each month it slips", options: { fontSize: 15, color: HEX.amber } },
    ], { x: 5.12, y: 1.5, w: 3.1, h: 4.5, color: C.background1, align: "center", valign: "middle", margin: 0, paraSpaceAfter: 12, isTextBox: true });
    const L = [["The adviser group", "and the licensee it sits under"], ["Every stage", "who signed it off, and when"], ["Documents and contracts", "and the contract check results"]];
    const R = [["Model versions", "and the adviser's feedback"], ["Trades and rebalancing", "after the money is in"], ["A complete history", "each AI draft and each decision"]];
    [L, R].forEach((side, k) => {
      side.forEach(([h, b], i) => {
        const x = k === 0 ? 0.6 : 8.83, y = 1.5 + i * 1.6, w = 3.9, hh = 1.3;
        s.addShape(pres.ShapeType.rect, { x, y, w, h: hh, fill: { color: HEX.pale }, line: { type: "none" }, objectName: (k ? "Right " : "Left ") + (i + 1) });
        s.addText([{ text: h, options: { bold: true, fontSize: 17, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: x + 0.25, y, w: w - 0.5, h: hh, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
        const ly = y + hh / 2;
        s.addShape(pres.ShapeType.line, { x: k === 0 ? 4.5 : 8.42, y: ly, w: 0.42, h: 0, line: { color: HEX.grey, width: 1.5 }, objectName: "Tie " + k + i });
      });
    });
  }
  s.addText("Client personal details stay in Marsh's approved systems; the engine holds the deal and the process.", { x: 0.6, y: 6.25, w: 12.13, h: 0.45, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
  s.addNotes("This is what the engine keeps track of. Everything about a deal is kept against one record, the mandate: the adviser group and its licensee; each of the seven stages and who signed it off and when; the documents and what the contract check found; the model versions and the adviser's feedback; the trades and rebalancing after go-live; and a complete history of every AI draft and every decision. Because it is all in one place, one screen can show where any deal stands and what it is worth, including the revenue at risk for each month it slips. Client personal details stay in our approved systems.");

  // ---------- 12 How it connects ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "The engine keeps our other systems in step");
  {
    box(s, { x: 4.92, y: 1.5, w: 3.5, h: 4.5, fill: { color: HEX.navy }, objectName: "Engine hub" });
    s.addText([
      { text: "Onboarding engine", options: { bold: true, fontSize: 22, fontFace: "Georgia", breakLine: true } },
      { text: "one shared record for every mandate", options: { fontSize: 15 } },
    ], { x: 5.12, y: 1.5, w: 3.1, h: 4.5, color: C.background1, align: "center", valign: "middle", margin: 0, paraSpaceAfter: 10, isTextBox: true });
    const L = [["MPOWER CRM", "Updated automatically: no retyping", true], ["Document store", "Agreements linked to each mandate", true], ["ASIC registers", "Licence checks during due diligence", "in"]];
    const R = [["Platforms", "Told what to set up; send trades back", true], ["Responsible entity", "Product and menu approvals tracked", true], ["Adviser portal", "Shows the adviser progress", "out"]];
    [L, R].forEach((side, k) => {
      side.forEach(([h, b, dir], i) => {
        const x = k === 0 ? 0.6 : 8.83, y = 1.5 + i * 1.6, w = 3.9, hh = 1.3;
        s.addShape(pres.ShapeType.rect, { x, y, w, h: hh, fill: { color: "FFFFFF" }, line: { color: HEX.navy, width: 1.25 }, objectName: "Connection " + h });
        s.addText([{ text: h, options: { bold: true, fontSize: 17, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: x + 0.25, y, w: w - 0.5, h: hh, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
        const ly = y + hh / 2, lx = k === 0 ? 4.52 : 8.44;
        const opt = { color: HEX.navy, width: 1.75 };
        if (dir === true) { opt.beginArrowType = "triangle"; opt.endArrowType = "triangle"; } else opt.endArrowType = "triangle";
        s.addShape(pres.ShapeType.line, { x: lx, y: ly, w: 0.38, h: 0, line: opt, objectName: "Link " + h });
      });
    });
  }
  s.addText("Phases 0–1: upload and email  ·  Phase 2: CRM and documents connected  ·  Phase 3: platform data feeds", { x: 0.6, y: 6.25, w: 12.13, h: 0.45, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true });
  s.addNotes("This is how it connects. The engine does not replace our systems; it keeps them in step. It updates our CRM, MPOWER, automatically, so nobody re-keys the deal. It links agreements in our document store to each mandate. It checks adviser licences against the ASIC registers. It tells the platform what to set up and gets trades and holdings back. It tracks product and menu approvals with the responsible entity. And it shows the adviser progress in their portal. We connect in stages: upload and email for the pilot, CRM and documents in Phase 2, platform feeds in Phase 3.");

  // ---------- 13 Beta ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "The beta is built and ready to pilot on two live mandates");
  {
    const feats = [
      [betaIc.dash, "Command centre", "Revenue and cost of delay", false],
      [betaIc.bell, "Time in stage", "Days vs plan; escalates; inbox", true],
      [betaIc.chart, "Forecast, scenarios", "2027–28 revenue; capacity check", true],
      [betaIc.folder, "Mandate workspace", "Plan, sign-offs, documents", false],
      [betaIc.magic, "AI intake", "Email to mandate record", false],
      [betaIc.scale, "Three-way benchmarks", "With IC pack preview", false],
      [betaIc.swap, "CGT-aware transitions", "3 ways in; today's rules and 2027 reform", true],
      [betaIc.robot, "‘Ask the engine’", "AI answers from live records", true],
      [betaIc.sign, "E-signature", "Agreements and attestation (simulated)", false],
      [betaIc.friends, "Adviser portal preview", "Progress, models, trades", false],
      [betaIc.clip, "Partner DD questionnaire", "24 questions, red flags, attestation", true],
      [betaIc.plug, "Connections and API", "CRM, platforms, RE", false],
    ];
    feats.forEach(([img, h, b, isNew], i) => {
      const x = 0.6 + (i % 4) * 3.08, y = 1.45 + Math.floor(i / 4) * 1.55, w = 2.9, hh = 1.4;
      box(s, { x, y, w, h: hh, fill: { color: isNew ? "FFF3DA" : HEX.pale }, objectName: "Beta tile " + (i + 1) });
      s.addShape(pres.ShapeType.ellipse, { x: x + 0.18, y: y + 0.2, w: 0.6, h: 0.6, fill: { color: "FFFFFF" }, line: { type: "none" } });
      s.addImage({ data: img, x: x + 0.33, y: y + 0.35, w: 0.3, h: 0.3, altText: h });
      s.addText([{ text: h, options: { bold: true, fontSize: 14, breakLine: true } }, { text: b, options: { fontSize: 12, color: HEX.grey } }], { x: x + 0.9, y: y + 0.4, w: w - 1.0, h: hh - 0.48, color: C.text1, valign: "top", margin: 0, isTextBox: true });
      if (isNew) {
        box(s, { x: x + w - 0.72, y: y + 0.08, w: 0.62, h: 0.26, fill: { color: HEX.amber }, objectName: "New tag " + (i + 1) });
        s.addText("NEW", { x: x + w - 0.72, y: y + 0.08, w: 0.62, h: 0.26, fontSize: 10, bold: true, color: C.text1, align: "center", valign: "middle", margin: 0, isTextBox: true });
      }
    });
    s.addImage({ data: betaIc.play, x: 0.6, y: 6.08, w: 0.26, h: 0.26, altText: "Presenter tour" });
    s.addText([{ text: "Presenter tour:  ", options: { bold: true } }, { text: "a “Present” button runs a 15-step guided walk-through with a plain-English caption at each step; arrow keys move between steps." }], { x: 0.98, y: 6.04, w: 11.75, h: 0.34, fontSize: 12, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  }
  src(s, "Amber = added in recent rounds. Seed records use only stated facts; stage progress, holdings, trades and benchmark data are for demonstration. Transition figures are planning estimates, not tax advice.", 6.48);
  s.addNotes("The beta is a working web app, not a mock-up, and it is ready to pilot. Alongside the command centre, mandate workspace, AI intake, three-way benchmarking, adviser portal preview and system connections, here is what it now does. Time in stage: each mandate shows days in its current stage against plan; past plan it escalates to the gate owner's manager, and past 150 percent of plan to the Head of Wealth, with a notifications inbox for approvals, escalations, partner submissions, adviser feedback, signatures and drift breaches. Forecast and scenarios: stage-weighted pipeline revenue, with sliders for cycle time, new mandates, mandate size, margin and team capacity, showing revenue earned in 2027 and 2028 with today's process versus the engine, plus a capacity check. Every input is a labelled assumption. CGT-aware transitions: for a sample portfolio, three ways to move into the model, sell everything, transfer in specie and sell the rest, or in specie with sales staged across 30 June 2027, showing estimated tax, trading cost and how much is in the model on day one, by investor type. From this round it models both today's rules and the July 2027 reform, and records the best-interests reasons for the switch. It is a planning estimate, not tax advice. Ask the engine: plain-English questions answered by AI from the engine's live records, showing which records it read. E-signature: agreements and the partner's questionnaire attestation sent for signature and tracked to executed; simulated in the beta, production would use a service such as DocuSign. Partner due-diligence questionnaire, new this round: 24 questions in seven themes drawn from ASIC guidance, ASFA and REP 849, completed in the portal with a signed attestation; six red-flag rules alert Risk and Compliance, and there is an AI risk summary. And the Present button runs a 15-step guided tour, which is what I am using now. The data is for demonstration until the pilot runs on live mandates.");

  // ---------- 14a Cost and return (round 2, 19 Dec 2026) ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "All three build options pay back by end 2028");
  {
    const hd = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy }, fontSize: 14, valign: "middle" } });
    const lab = (t) => ({ text: t, options: { bold: true, color: C.text1, fontSize: 12, valign: "middle" } });
    const cel = (t, hi) => ({ text: t, options: { color: C.text1, fontSize: 12, valign: "middle", fill: { color: hi ? HEX.pale : "FFFFFF" } } });
    const rows = [
      [hd(""), hd("Extend MPOWER"), hd("Buy a vendor portal"), hd("Build on the prototype")],
      [lab("What it is"), cel("Workflow and partner portal added to the CRM Marsh runs"), cel("General onboarding portal, connected to MPOWER"), cel("The working beta, hardened on Marsh’s Azure", 1)],
      [lab("Cost to build"), cel("$498k"), cel("$254k"), cel("$617k", 1)],
      [lab("Cost to run a year"), cel("$70k"), cel("$119k"), cel("$101k", 1)],
      [lab("Live by (start Feb 2027)"), cel("July 2027"), cel("June 2027"), cel("July 2027", 1)],
      [lab("Revenue gained a year once running"), cel("$427k"), cel("$320k"), cel("$533k", 1)],
      [lab("Pays back"), cel("Dec 2028"), cel("Aug 2028"), cel("Dec 2028", 1)],
      [lab("Watch out"), cel("Benchmarks and tax maths are awkward in low-code"), cel("No benchmarking, tax or due-diligence scoring; data with a third party"), cel("Needs an engineering owner at Marsh", 1)],
    ];
    s.addTable(rows, { x: 0.6, y: 1.45, w: 12.13, colW: [2.9, 3.05, 3.05, 3.13], rowH: 0.46, border: { type: "solid", pt: 0.75, color: "D9DEE8" }, margin: 0.08, fontFace: "Arial" });
    box(s, { x: 0.6, y: 5.82, w: 12.13, h: 0.55, fill: { color: HEX.navy }, objectName: "Hybrid" });
    s.addText([{ text: "Then ~$0.3–0.5m a year. Likely answer: a hybrid.  ", options: { bold: true, color: HEX.amber } }, { text: "MPOWER stays the system of record; the engine does the calculations and partner portal.", options: { color: "FFFFFF" } }], { x: 0.85, y: 5.82, w: 11.7, h: 0.55, fontSize: 13, margin: 0, valign: "middle", isTextBox: true });
  }
  src(s, "Indicative, incl. 20% contingency. Day rates: Outsized via IT Brief Australia (Mar 2026), Talent International (Mar 2026). Power Pages AU$299.30/month per 100 users (Microsoft list, ex GST). Vendor fee a placeholder until quoted; Azure hosting estimated. Benefit = revenue (not profit) from the beta forecast, counted from go-live; excludes staff time saved.", 6.48);
  s.addNotes("What it costs and what we get. I looked at three ways to build this. One, extend MPOWER with Microsoft's own tools and a Power Pages partner portal. Two, buy a general onboarding portal from a vendor and connect it to MPOWER. Three, harden the prototype you have seen into a Marsh-hosted service. Costs use public contractor day rates for financial services and Microsoft list prices, with 20 percent contingency, so treat them as indicative. Vendors don't publish prices, so that subscription is a placeholder until we get a quote. On the beta's forecast, each option roughly pays for itself by the end of 2028 and then adds three to five hundred thousand dollars of revenue a year. That is revenue, not profit, and it leaves out staff time saved, so it is conservative. Building on the prototype costs the most but delivers the most because it already does the wealth-specific work: benchmarking, CGT and due diligence. The likely answer is a hybrid: MPOWER remains the record, the engine does the calculations and the portal. Every number can be moved live on the beta's 'The case' page.");

  // ---------- 14 Roadmap ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Prove it on two mandates in Q1 2027, then scale");
  {
    const phases = [
      ["Phase 0", "Q1 2027", "Baseline and pilot", ["Measure today's cycle times", "Finlinx (from Feb) and Chesterfields", "Clause playbook v1"]],
      ["Phase 1", "Q2 2027", "Playbooks and AI", ["Templates for SMA, MDA, IMA", "AI intake and contract check in daily use", "Futuro as the IMA template"]],
      ["Phase 2", "H2 2027", "Group roll-out", ["Group Onboarding role", "All states, one front door", "Oxlade (~$500m via MDA)"]],
      ["Phase 3", "2028", "Integrate", ["Platform and CRM feeds", "Client portal, live dashboards", "Closes the ‘no portal’ gap"]],
    ];
    s.addShape(pres.ShapeType.line, { x: 0.6, y: 2.25, w: 12.13, h: 0, line: { color: HEX.navy, width: 2 } });
    phases.forEach(([p, when, h, items], i) => {
      const x = 0.6 + i * 3.08, w = 2.85;
      s.addShape(pres.ShapeType.ellipse, { x, y: 2.07, w: 0.36, h: 0.36, fill: { color: i === 0 ? HEX.amber : HEX.navy }, line: { color: "FFFFFF", width: 2 } });
      s.addText([{ text: p + "  ", options: { bold: true, color: HEX.navy } }, { text: when, options: { color: HEX.blue, bold: true } }], { x, y: 1.5, w, h: 0.4, fontSize: 17, margin: 0, isTextBox: true });
      box(s, { x, y: 2.7, w, h: 3.0, fill: { color: i === 0 ? HEX.navy : HEX.pale }, objectName: "Phase card " + (i + 1) });
      const dark = i === 0;
      s.addText(h, { x: x + 0.2, y: 2.85, w: w - 0.4, h: 0.5, fontSize: 18, bold: true, color: dark ? C.background1 : C.text1, margin: 0, valign: "top", isTextBox: true });
      s.addText(items.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < items.length - 1 } })), { x: x + 0.2, y: 3.45, w: w - 0.4, h: 2.15, fontSize: 15, color: dark ? C.background1 : C.text1, valign: "top", margin: 0, paraSpaceAfter: 8, isTextBox: true });
    });
    s.addShape(pres.ShapeType.diamond, { x: 3.17, y: 5.95, w: 0.4, h: 0.4, fill: { color: HEX.amber }, line: { type: "none" }, objectName: "Gate" });
    s.addText("Gate: measured baseline and go / no-go to Luke, end Q1 2027", { x: 3.75, y: 5.9, w: 8.9, h: 0.5, fontSize: 15, bold: true, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  }
  s.addNotes("The roadmap. Phase 0, the first quarter of 2027, measures how long onboarding takes today and pilots the engine on Finlinx and Chesterfields. At the end of the quarter there is a gate: I bring you the measured baseline and a go or no-go. Only then do we build the playbooks and templates in Phase 1, roll it out to all states in the second half of 2027 alongside the Group Onboarding role, with Oxlade as the first large mandate through it, and connect the platforms and CRM in 2028.");

  // ---------- 15 Decision ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Storyline" });
  T(s, "Three decisions get the pilot started in January");
  {
    const decisions = [
      "Approve the Q1 2027 pilot on Finlinx and Chesterfields",
      "Make Group Onboarding the engine's owner, measured on revenue",
      "Name sign-off owners in Legal, Investments, Operations and Risk",
    ];
    decisions.forEach((d, i) => {
      const y = 1.55 + i * 1.25;
      s.addShape(pres.ShapeType.rect, { x: 0.6, y, w: 0.7, h: 0.7, fill: { color: HEX.navy }, line: { type: "none" } });
      s.addImage({ data: ic.check, x: 0.77, y: y + 0.17, w: 0.36, h: 0.36, altText: "Decision" });
      s.addText(d, { x: 1.55, y: y - 0.1, w: 5.4, h: 0.9, fontSize: 18, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    });
    box(s, { x: 7.4, y: 1.45, w: 5.33, h: 3.45, fill: { color: HEX.pale }, objectName: "Next 90 days" });
    s.addText("In return, the next 90 days", { x: 7.7, y: 1.6, w: 4.8, h: 0.45, fontSize: 18, bold: true, color: C.text1, margin: 0, isTextBox: true });
    const steps = [["Jan 2027", "Measure today's cycle times and costs"], ["Feb 2027", "Finlinx starts through the engine"], ["Mar 2027", "Report baseline and results to Luke"]];
    steps.forEach(([m, t], i) => {
      const y = 2.2 + i * 0.85;
      s.addText(m, { x: 7.7, y, w: 1.4, h: 0.7, fontSize: 16, bold: true, color: C.accent2, margin: 0, valign: "top", isTextBox: true });
      s.addText(t, { x: 9.15, y, w: 3.4, h: 0.7, fontSize: 16, color: C.text1, margin: 0, valign: "top", isTextBox: true });
    });
    box(s, { x: 0.6, y: 5.15, w: 12.13, h: 1.3, fill: { color: HEX.navy }, objectName: "Targets" });
    s.addText("What the pilot will test (hypotheses until baselined)", { x: 0.85, y: 5.22, w: 11.6, h: 0.4, fontSize: 14, bold: true, color: HEX.amber, margin: 0, valign: "middle", isTextBox: true });
    [["Halve", "time to first dollar"], ["–40%", "cost per onboarding"], ["2x", "mandates per onboarding person"]].forEach(([n, l], i) => {
      const x = 0.85 + i * 4.0;
      s.addText(n, { x, y: 5.65, w: 1.5, h: 0.7, fontFace: "Georgia", fontSize: 28, color: C.background1, margin: 0, valign: "middle", isTextBox: true });
      s.addText(l, { x: x + 1.55, y: 5.65, w: 2.35, h: 0.7, fontSize: 15, color: C.background1, margin: 0, valign: "middle", isTextBox: true });
    });
  }
  s.addNotes("Three decisions. Approve the pilot. Make the Group Onboarding role the owner of the engine, measured on revenue: the same title can be a cost centre that ticks boxes or a revenue engine that owns the path to first dollar, with decision rights, a modest tooling budget and a reporting line to me or above. And name one sign-off owner in each of Legal, Investments, Operations and Risk. In return: in January we measure how long onboarding takes today, in February Finlinx starts through the engine, and in March I report back. The targets, halving time to first dollar, cutting cost per onboarding by 40 percent and doubling mandates per person, are hypotheses until the pilot measures them.");

  // ---------- Appendix divider ----------
  pres.addSection({ title: "Appendix" });
  s = pres.addSlide({ masterName: "MARSH_DIVIDER", sectionTitle: "Appendix" });
  s.addText("Appendix: for IT and Risk", { placeholder: "title" });
  s.addText("Architecture, data model, API and events, integration methods, rebalancing and governance.", { placeholder: "body" });
  s.addText("A", { placeholder: "num" });
  s.addNotes("The slides from here are the technical detail for IT, Risk and Legal reviewers. They are not needed to make the decision.");

  // ---------- 7a System architecture ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "System architecture: AI drafts, people approve");
  const col = (x, w, title, dark) => {
    box(s, { x, y: 1.45, w, h: 4.3, fill: { color: dark ? HEX.navy : HEX.pale }, objectName: title + " layer" });
    s.addText(title, { x: x + 0.2, y: 1.55, w: w - 0.4, h: 0.4, fontSize: 16, bold: true, color: dark ? C.background1 : C.text1, valign: "middle", margin: 0, isTextBox: true });
  };
  col(0.6, 3.4, "Sources", false);
  col(4.55, 4.25, "Onboarding engine", true);
  col(9.33, 3.4, "Outputs", false);
  ["Adviser emails and meeting notes", "MPOWER CRM", "ASIC registers (AFSL / AR)", "Platform and RE portals", "Document store", "Investment systems"].forEach((t, i) => {
    const y = 2.1 + i * 0.6;
    s.addShape(pres.ShapeType.rect, { x: 0.8, y, w: 3.0, h: 0.5, fill: { color: "FFFFFF" }, line: { type: "none" }, objectName: "Source " + (i + 1) });
    s.addText(t, { x: 0.95, y, w: 2.75, h: 0.5, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  });
  [["AI intake", "Unstructured text to a Mandate record, human-reviewed"], ["Workflow and gates", "Seven stages, checklists, named approvers, audit trail"], ["Plan engine", "Backward schedule, critical path, slippage, revenue at risk"], ["AI clause review", "Drafts checked against the playbook; summary for Legal"], ["Audit and evidence", "Every AI suggestion and human decision logged"]].forEach(([n, b], i) => {
    const y = 2.1 + i * 0.7;
    s.addShape(pres.ShapeType.rect, { x: 4.75, y, w: 3.85, h: 0.6, fill: { color: HEX.blue }, line: { type: "none" }, objectName: "Engine component " + (i + 1) });
    s.addText(String(i + 1), { x: 4.85, y, w: 0.35, h: 0.6, fontFace: "Georgia", fontSize: 18, color: HEX.amber, valign: "middle", margin: 0, isTextBox: true });
    s.addText([{ text: n, options: { bold: true, fontSize: 13, breakLine: true } }, { text: b, options: { fontSize: 10.5 } }], { x: 5.25, y: y + 0.03, w: 3.3, h: 0.56, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  });
  ["Executive dashboard", "Platform set-up files", "IAC packs and monthly updates", "Adviser and client comms", "Time-to-first-dollar metrics"].forEach((t, i) => {
    const y = 2.2 + i * 0.68;
    s.addShape(pres.ShapeType.rect, { x: 9.53, y, w: 3.0, h: 0.5, fill: { color: "FFFFFF" }, line: { type: "none" }, objectName: "Output " + (i + 1) });
    s.addText(t, { x: 9.68, y, w: 2.75, h: 0.5, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addShape(pres.ShapeType.line, { x: 4.02, y: 3.6, w: 0.5, h: 0, line: { color: HEX.navy, width: 2, endArrowType: "triangle" }, objectName: "Arrow in" });
  s.addShape(pres.ShapeType.line, { x: 8.81, y: 3.6, w: 0.5, h: 0, line: { color: HEX.navy, width: 2, endArrowType: "triangle" }, objectName: "Arrow out" });
  box(s, { x: 0.6, y: 5.95, w: 12.13, h: 0.75, fill: { color: HEX.wash }, objectName: "Integration path" });
  s.addText([{ text: "Integration path:  ", options: { bold: true } }, { text: "Phase 0–1 manual upload and email-in  ·  Phase 2 document store and CRM  ·  Phase 3 platform data feeds and APIs where platforms offer them" }],
    { x: 0.8, y: 5.95, w: 11.8, h: 0.75, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Three layers. On the left, the sources we already use: adviser emails and meeting notes, our CRM, ASIC registers for AFSL and AR checks, platform and RE portals, the document store and investment systems. In the middle, the engine's five components: AI intake turns unstructured text into a structured mandate record that a person reviews; workflow and gates run the seven stages with named approvers and an audit trail; the plan engine schedules back from go-live and calculates critical path, slippage and revenue at risk; AI clause review checks drafts against the playbook and writes a summary for Legal; and audit and evidence logs every AI suggestion and human decision. On the right, the outputs: the executive dashboard, platform set-up files, IAC packs and monthly updates, adviser and client communications, and time-to-first-dollar metrics. Integration is staged: manual upload and email-in for the pilot, document store and CRM in Phase 2, platform data feeds in Phase 3.");
  // ---------- 7b Data model ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Data model: every record hangs off the Mandate");
  const EW = 2.7, EH = (n) => 0.48 + 0.19 * n;
  const ent = (x, y, name, fields, main) => {
    s.addShape(pres.ShapeType.rect, { x, y, w: EW, h: EH(fields.length), fill: { color: main ? HEX.navy : "FFFFFF" }, line: { color: HEX.navy, width: main ? 0 : 1 }, objectName: "Entity " + name });
    s.addText([{ text: name, options: { bold: true, fontSize: 13, breakLine: true } }].concat(fields.map((f, j) => ({ text: f, options: { fontSize: 11, color: main ? HEX.pale : HEX.grey, breakLine: j < fields.length - 1 } }))),
      { x: x + 0.15, y: y + 0.08, w: EW - 0.3, h: EH(fields.length) - 0.16, color: main ? C.background1 : C.text1, valign: "top", margin: 0, isTextBox: true });
  };
  const X0 = 0.6, X1 = 3.75, X2 = 6.9, X3 = 10.05;
  const agY = 1.4, mY = agY + EH(4) + 0.3, dY = mY + EH(8) + 0.3, gaY = mY + EH(5) + 0.3, aeY = mY + EH(3) + 0.25, ccY = dY + 0.21;
  ent(X0, 1.4, "Licensee", ["name", "afslStatus", "structure: own AFSL or AR"]);
  ent(X1, agY, "AdviserGroup", ["name, location, principal", "licenseeId", "fuaM", "relationshipOwnerId"]);
  ent(X2, 1.4, "Platform", ["name", "responsibleEntity", "integrationMode"]);
  ent(X0, mY, "StageInstance", ["stage 1–7", "plannedStart, plannedEnd", "actualStart, actualEnd", "floatWeeks", "onCriticalPath"]);
  ent(X1, mY, "Mandate", ["adviserGroupId", "type: SMA, MDA, IMA, wholesale", "fuaM, marginBps", "platformId", "targetGoLive", "projectedGoLive", "currentStage", "ownerId"], true);
  ent(X2, mY, "ModelPortfolio", ["name", "approvedAt", "platformCode"]);
  ent(X0, gaY, "GateApproval", ["stage, approverRole", "approverId", "decision: approved, returned", "at", "evidenceDocumentIds"]);
  ent(X2, aeY, "AuditEvent", ["at, actorId", "action, detail", "aiAssisted: yes or no"]);
  ent(X1, dY, "Document", ["kind, status", "version, ownerId", "location"]);
  ent(X2, ccY, "ClauseCheck", ["documentId, ruleId", "result: met, not met, unclear", "quote, reviewerId"]);
  ent(X3, ccY, "PlaybookRule", ["clause", "standard", "source"]);
  const ln = (x, y, w, h, nm) => s.addShape(pres.ShapeType.line, { x, y, w, h, line: { color: HEX.grey, width: 1.25 }, objectName: "Link " + nm });
  const lab = (x, y, t) => s.addText(t, { x, y, w: 0.45, h: 0.22, fontSize: 10, color: C.text2, align: "center", valign: "middle", margin: 0, isTextBox: true });
  const gapX = (xa) => xa + EW;
  ln(gapX(X0), 1.95, 0.45, 0, "Licensee-AdviserGroup"); lab(gapX(X0), 1.7, "1–n");
  ln(X1 + EW / 2, agY + EH(4), 0, 0.3, "AdviserGroup-Mandate"); lab(X1 + EW / 2 + 0.02, agY + EH(4) + 0.04, "1–n");
  ln(gapX(X0), mY + 0.55, 0.45, 0, "Stage-Mandate"); lab(gapX(X0), mY + 0.3, "7–1");
  ln(X0 + EW / 2, mY + EH(5), 0, 0.3, "Stage-Gate"); lab(X0 + EW / 2 + 0.02, mY + EH(5) + 0.04, "1–1");
  ln(gapX(X1), mY + 0.5, 0.45, 0, "Mandate-Model"); lab(gapX(X1), mY + 0.25, "1–n");
  ln(gapX(X1), aeY + 0.5, 0.45, 0, "Mandate-Audit"); lab(gapX(X1), aeY + 0.25, "1–n");
  const plB = 1.4 + EH(3), elY = plB + (mY - plB) / 2;
  ln(X2 + EW / 2, plB, 0, elY - plB, "Platform-Mandate a"); ln(X1 + EW - 0.45, elY, X2 + EW / 2 - (X1 + EW - 0.45), 0, "Platform-Mandate b"); ln(X1 + EW - 0.45, elY, 0, mY - elY, "Platform-Mandate c");
  lab(X2 + EW / 2 + 0.05, plB + 0.0, "1–n");
  ln(X1 + EW / 2, mY + EH(8), 0, 0.3, "Mandate-Document"); lab(X1 + EW / 2 + 0.02, mY + EH(8) + 0.04, "1–n");
  const dcY = ccY + 0.45;
  ln(gapX(X1), dcY, 0.45, 0, "Document-ClauseCheck"); lab(gapX(X1), dcY - 0.25, "1–n");
  ln(gapX(X2), dcY, 0.45, 0, "ClauseCheck-PlaybookRule"); lab(gapX(X2), dcY - 0.25, "n–1");
  box(s, { x: X3, y: 1.4, w: EW, h: mY - 0.3 - 1.4, fill: { color: HEX.pale }, objectName: "Data model notes" });
  s.addText([
    { text: "The Mandate is the core record", options: { bold: true, fontSize: 13, breakLine: true } },
    { text: "revenue = fuaM × marginBps", options: { fontSize: 11, breakLine: true } },
    { text: "at risk = revenue ÷ 12 per month late", options: { fontSize: 11 } },
  ], { x: X3 + 0.15, y: 1.48, w: EW - 0.3, h: mY - 0.3 - 1.4 - 0.16, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true });
  ent(X3, mY, "ModelVersion", ["modelId, version, status", "publishedAt, note", "allocations, packLocation"]);
  ent(X3, aeY, "ModelComment", ["version, assetClass", "kind, side (Marsh or partner)", "authorId, at, text"]);
  ln(gapX(X2), mY + 0.5, 0.45, 0, "ModelPortfolio-ModelVersion"); lab(gapX(X2), mY + 0.25, "1–n");
  ln(X3 + EW / 2, mY + EH(3), 0, aeY - mY - EH(3), "ModelVersion-ModelComment"); lab(X3 + EW / 2 + 0.02, mY + EH(3) + 0.0, "1–n");
  s.addNotes("Thirteen entities, all hanging off the Mandate. Each model portfolio has versions shared with the adviser, and each version carries the adviser's comments, change requests and approval. Governance: no client-level holdings until Phase 3, and AI outputs are flagged and approved by a person before release. An adviser group sits under a licensee and can have several mandates. Each mandate runs seven stage instances, each closed by one gate approval with a named approver and evidence. Documents belong to the mandate, and each document is checked clause by clause against playbook rules. Each mandate also has its model portfolios, a platform, and an audit trail in which every AI step is flagged. Two derived fields drive the commercial case: revenue is FUM times margin, and revenue at risk is that divided by twelve for each month of slippage. Client-level holdings stay in enterprise systems until Phase 3. The 1–n labels read from the record above or to the left.");
  // ---------- 7c Portal and connectivity ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Integration methods: API where offered, else secure files");
  box(s, { x: 3.35, y: 1.5, w: 2.3, h: 4.7, fill: { color: HEX.navy }, objectName: "Engine hub" });
  s.addText([
    { text: "Onboarding engine", options: { bold: true, fontSize: 16, breakLine: true } },
    { text: "Engine API v1", options: { fontSize: 12, breakLine: true } },
    { text: "REST and JSON", options: { fontSize: 12, breakLine: true } },
    { text: "OAuth 2.0 via Entra ID", options: { fontSize: 12, breakLine: true } },
    { text: "Webhook events out", options: { fontSize: 12 } },
  ], { x: 3.45, y: 1.5, w: 2.1, h: 4.7, color: C.background1, align: "center", valign: "middle", margin: 0, paraSpaceAfter: 4, isTextBox: true });
  const hubBoxes = [
    [0.6, 0, "MPOWER CRM", "Dynamics 365. Two-way: opportunities in; stage, go-live, gates, revenue back. Dataverse API, Power Automate", "both"],
    [0.6, 1, "SharePoint and M365", "Agreements, DD packs and executed versions linked to Document records", "both"],
    [0.6, 2, "ASIC registers", "AFSL and AR checks at due diligence. Lookup, read only", "in"],
    [6.2, 0, "Platforms", "HUB24, Netwealth, Expand, Macquarie, BT Panorama. API, else CSV over SFTP", "both"],
    [6.2, 1, "Responsible entity", "MIAL or platform RE. PDS and menu approvals tracked as integration tasks", "both"],
    [6.2, 2, "Partner portal", "Own mandates only. Entra ID B2B guest access", "out"],
  ];
  hubBoxes.forEach(([x, r, n, b, dir]) => {
    const y = 1.5 + r * 1.65;
    s.addShape(pres.ShapeType.rect, { x, y, w: 2.2, h: 1.4, fill: { color: n === "Partner portal" ? HEX.pale : "FFFFFF" }, line: { color: HEX.navy, width: 1 }, objectName: "Hub " + n });
    s.addText([{ text: n, options: { bold: true, fontSize: 13, breakLine: true } }, { text: b, options: { fontSize: 10.5, color: HEX.grey } }], { x: x + 0.12, y: y + 0.08, w: 1.96, h: 1.24, color: C.text1, valign: "top", margin: 0, isTextBox: true });
    const ly = y + 0.7, left = x < 3;
    const lx = left ? x + 2.2 : 5.65;
    const opt = { color: HEX.navy, width: 1.75 };
    if (dir === "both") { opt.beginArrowType = "triangle"; opt.endArrowType = "triangle"; }
    else if ((dir === "in" && left) || (dir === "out" && !left)) opt.endArrowType = "triangle";
    else opt.beginArrowType = "triangle";
    s.addShape(pres.ShapeType.line, { x: lx, y: ly, w: 0.55, h: 0, line: opt, objectName: "Link " + n });
  });
  box(s, { x: 8.8, y: 1.5, w: 3.93, h: 4.7, fill: { color: HEX.pale }, objectName: "Two audiences" });
  s.addText([
    { text: "Two audiences, one record", options: { bold: true, fontSize: 15, breakLine: true } },
    { text: "Marsh (internal)", options: { bold: true, fontSize: 12, breakLine: true } },
    { text: "Commercials, gates, documents, contract review, integrations, audit.", options: { fontSize: 12, breakLine: true } },
    { text: "Partner portal", options: { bold: true, fontSize: 12, breakLine: true } },
    { text: "e.g. Chesterfields viewing its own onboarding: own mandates only, plain-language progress, expected go-live, what we need from you.", options: { fontSize: 12, breakLine: true } },
    { text: "Partners never see", options: { bold: true, fontSize: 12, breakLine: true } },
    { text: "Margin, revenue, internal notes or other partners.", options: { fontSize: 12, breakLine: true } },
    { text: "Identity", options: { bold: true, fontSize: 12, breakLine: true } },
    { text: "Entra ID B2B guest access, row-level security by partner, every partner view logged.", options: { fontSize: 12 } },
  ], { x: 9.0, y: 1.62, w: 3.55, h: 4.5, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
  s.addText("Why this isn't a spreadsheet: one live record shared with partners, gated workflow with an audit trail, AI on intake and contracts, and system-to-system connectivity.", { x: 0.6, y: 6.32, w: 12.13, h: 0.45, fontSize: 12, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("The engine is one live record that Marsh and its partners share, with different views. Internally we see the commercials, gates, documents, contract review, integrations and audit. A partner such as Bruce Maloney at WP Invest sees only Chesterfields and his own mandates: plain-language progress, expected go-live and what we need from him, never margin, revenue, internal notes or other partners. Around the engine: MPOWER CRM, our Dynamics 365 CRM, two-way through the Dataverse Web API and Power Automate; SharePoint for documents; ASIC registers for due diligence checks; the platforms by API where they offer one, otherwise CSV over SFTP; the responsible entity for PDS and menu approvals; and the partner portal, secured with Entra ID B2B guest access. That is the difference from a spreadsheet.");
  // ---------- 7d Engine API ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Engine API v1: nine endpoints, seven events");
  const apiRows = [
    ["GET", "/v1/mandates", "List, filtered by partner or stage", "Internal"],
    ["GET", "/v1/mandates/{id}", "Full record", "Internal"],
    ["GET", "/v1/mandates/{id}/status", "Partner-safe progress summary", "Portal"],
    ["GET", "/v1/mandates/{id}/plan", "Stage dates, critical path, go-live", "Internal"],
    ["POST", "/v1/mandates", "Create from intake", "Internal"],
    ["POST", "/v1/mandates/{id}/gates/{stage}/approve", "Approve a gate", "Approver"],
    ["PATCH", "/v1/mandates/{id}/documents/{kind}", "Update document status", "Internal"],
    ["PUT", "/v1/mandates/{id}/integrations/{system}", "Update an integration status", "Connectors"],
    ["POST", "/v1/crm/sync/{id}", "Push to MPOWER CRM", "Internal"],
  ];
  const th = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy } } });
  const apiTbl = [[th("Method"), th("Endpoint"), th("Purpose"), th("Scope")]].concat(apiRows.map(([m, e, pu, sc], i) => {
    const f = { color: i % 2 ? "FFFFFF" : HEX.wash };
    return [
      { text: m, options: { bold: true, color: HEX.blue, fill: f } },
      { text: e, options: { fontFace: "Courier New", fontSize: 10.5, color: HEX.navy, fill: f } },
      { text: pu, options: { color: HEX.navy, fill: f } },
      { text: sc, options: { color: HEX.navy, fill: f } },
    ];
  }));
  s.addTable(apiTbl, { x: 0.6, y: 1.45, w: 8.35, colW: [0.75, 3.55, 3.0, 1.05], fontSize: 11, rowH: 0.42, valign: "middle", border: { type: "solid", pt: 0.5, color: HEX.lgrey }, margin: [0.04, 0.08, 0.04, 0.08], objectName: "Endpoint table" });
  box(s, { x: 9.3, y: 1.45, w: 3.43, h: 4.2, fill: { color: HEX.navy }, objectName: "Events panel" });
  const evs = ["mandate.created", "gate.approved", "gate.returned", "document.status_changed", "plan.slipped", "integration.status_changed", "mandate.live"];
  s.addText([{ text: "Events (webhooks)", options: { bold: true, fontSize: 15, fontFace: "Arial", breakLine: true } }]
    .concat(evs.map((e) => ({ text: e, options: { fontFace: "Courier New", fontSize: 12, color: HEX.pale, breakLine: true } })))
    .concat([{ text: "To MPOWER CRM via Power Automate, the portal and email", options: { fontSize: 11, color: HEX.amber } }]),
    { x: 9.5, y: 1.6, w: 3.05, h: 3.95, color: C.background1, valign: "top", margin: 0, paraSpaceAfter: 5, isTextBox: true });
  box(s, { x: 0.6, y: 5.95, w: 12.13, h: 0.7, fill: { color: HEX.pale }, objectName: "API standards" });
  s.addText([{ text: "Standards:  ", options: { bold: true } }, { text: "REST and JSON  ·  OAuth 2.0 client credentials via Entra ID  ·  OpenAPI 3.0 specification ships with the beta (openapi.json)" }],
    { x: 0.8, y: 5.95, w: 11.8, h: 0.7, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("The proposed version 1 API. Nine endpoints cover listing and reading mandates, a partner-safe status call for the portal, the plan, creating a mandate from intake, approving gates, updating documents and integration statuses, and pushing to MPOWER CRM. Seven events go out as webhooks so MPOWER CRM, through Power Automate, the portal and email stay in step without anyone re-keying. It is REST and JSON, secured with OAuth 2.0 client credentials through Entra ID, and an OpenAPI 3.0 specification ships with the beta.");
  // ---------- 7e Model design collaboration ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Model design collaboration: a model room in the portal");
  const mth = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy } } });
  const optRows = [
    ["A. Email and attachments", "Versions lost, feedback scattered, no audit trail", "Status quo"],
    ["B. SharePoint or Teams folder", "Guest admin overhead; comments not tied to versions; no approvals", "Partial"],
    ["C. Engine model room", "Versioned weights, feedback per asset class, logged approval", "Recommended"],
    ["D. Platform model tools", "Platform-owned; our model IP and feedback on a competitor's system", "Not recommended"],
  ];
  s.addTable([[mth("Option"), mth("Key trade-off"), mth("Verdict")]].concat(optRows.map((r, i) => r.map((t, j) => ({ text: t, options: { bold: i === 2 || j === 0, color: i === 2 ? "FFFFFF" : HEX.navy, fill: { color: i === 2 ? HEX.blue : (i % 2 ? "FFFFFF" : HEX.wash) } } })))),
    { x: 0.6, y: 1.45, w: 6.1, colW: [1.75, 2.8, 1.55], fontSize: 12, rowH: 0.8, valign: "middle", border: { type: "solid", pt: 0.5, color: HEX.lgrey }, margin: [0.05, 0.1, 0.05, 0.1], objectName: "Options table" });
  s.addText("How the model room works", { x: 7.3, y: 1.4, w: 5.4, h: 0.4, fontSize: 15, bold: true, color: C.text1, margin: 0, isTextBox: true });
  const steps2 = [["1  Publish version", "From the engine or via API: weights + pack"], ["2  Portal shows it", "Side by side with the previous version"], ["3  Adviser responds", "Comment, change request or approval, per asset class"], ["4  AI feedback summary", "Themes and change requests feed the next version"]];
  steps2.forEach(([n, b], i) => {
    const y = 1.95 + i * 0.85;
    s.addShape(pres.ShapeType.rect, { x: 7.3, y, w: 3.9, h: 0.65, fill: { color: i === 2 ? HEX.pale : "FFFFFF" }, line: { color: HEX.navy, width: 1 }, objectName: "Model step " + (i + 1) });
    s.addText([{ text: n, options: { bold: true, fontSize: 13, breakLine: true } }, { text: b, options: { fontSize: 11, color: HEX.grey } }], { x: 7.42, y: y + 0.04, w: 3.7, h: 0.57, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
    if (i < 3) s.addShape(pres.ShapeType.line, { x: 9.25, y: y + 0.65, w: 0, h: 0.2, line: { color: HEX.navy, width: 1.5, endArrowType: "triangle" } });
  });
  s.addShape(pres.ShapeType.line, { x: 7.05, y: 1.95 + 3 * 0.85 + 0.33, w: 0.25, h: 0, line: { color: HEX.grey, width: 1.25 }, objectName: "Loop a" });
  s.addShape(pres.ShapeType.line, { x: 7.05, y: 2.28, w: 0, h: 3 * 0.85, line: { color: HEX.grey, width: 1.25 }, objectName: "Loop b" });
  s.addShape(pres.ShapeType.line, { x: 7.05, y: 2.28, w: 0.24, h: 0, line: { color: HEX.grey, width: 1.25, endArrowType: "triangle" }, objectName: "Loop c" });
  s.addShape(pres.ShapeType.line, { x: 11.2, y: 1.95 + 2 * 0.85 + 0.33, w: 0.3, h: 0, line: { color: HEX.navy, width: 1.5, endArrowType: "triangle" }, objectName: "Approve arrow" });
  box(s, { x: 11.5, y: 1.95 + 2 * 0.85, w: 1.23, h: 0.65, fill: { color: HEX.navy }, objectName: "Approved" });
  s.addText("Approved, logged", { x: 11.55, y: 1.95 + 2 * 0.85, w: 1.13, h: 0.65, fontSize: 11, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  box(s, { x: 0.6, y: 5.75, w: 12.13, h: 0.85, fill: { color: HEX.pale }, objectName: "Model events" });
  s.addText([{ text: "Events:  ", options: { bold: true } }, { text: "model.version_published  ·  model.feedback_received  ·  model.approved  →  Teams or email, MPOWER CRM activity, partner portal" }],
    { x: 0.8, y: 5.75, w: 11.8, h: 0.85, fontSize: 13, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("Modelling portfolios is a large part of onboarding, and today iterations and adviser feedback travel by email. We looked at four options. Email is the status quo and loses versions and feedback. A SharePoint or Teams folder helps with documents but needs guest access per client, and comments are not tied to versions or asset classes, with no captured approval. Platform model tools keep our model IP and adviser feedback on a competitor's system. The recommendation is a model room inside the engine's partner portal: the investment team publishes a version, the adviser sees it side by side with the previous one, comments or raises change requests per asset class, and approves it as an explicit, logged action. AI summarises the feedback into themes for the next version, and events reach Teams or email and MPOWER CRM.");
  // ---------- 7e2 Three lenses and REP 849 ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Three-lens benchmarking and ASIC REP 849");
  box(s, { x: 0.6, y: 1.45, w: 4.6, h: 5.15, fill: { color: HEX.wash }, objectName: "REP 849" });
  s.addText("ASIC REP 849, 2 December 2026", { x: 0.8, y: 1.55, w: 4.2, h: 0.4, fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
  [["54%", "of 919 SMA portfolios underperformed their own benchmark after fees over 5 years"], ["64% vs 65%", "CPI/cash-plus portfolios mostly beat their benchmark; 65% on market or peer benchmarks did not"], [">$190b", "in SMAs; licensee portfolios chose easier benchmarks"]].forEach(([n, l], i) => {
    const y = 2.05 + i * 1.05;
    s.addText(n, { x: 0.8, y, w: 1.6, h: 0.9, fontFace: "Georgia", fontSize: i === 1 ? 20 : 26, color: i === 0 ? C.accent2 : C.text1, valign: "middle", margin: 0, isTextBox: true });
    s.addText(l, { x: 2.45, y, w: 2.6, h: 0.9, fontSize: 11, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([{ text: "RG 234 rules:  ", options: { bold: true } }, { text: "compare with a benchmark (.73); no affiliate benchmarks unless widely recognised (.75); 1/3/5-year standard periods (.93–.97); net of fees (.47); no selective comparisons (.89)." }],
    { x: 0.8, y: 5.25, w: 4.2, h: 1.25, fontSize: 11, color: C.text1, valign: "top", margin: 0, isTextBox: true });
  const lenses = [
    ["1  Objective", "CPI + x% p.a.", "x selectable: 2, 3 or 4%. Valid, but easier to beat in 2020–25."],
    ["2  Composite SAA", "APRA-style indices", "Model SAA on S&P/ASX 300, MSCI ACWI ex Aus, FTSE EPRA Nareit Dev (hgd), FTSE Dev Core Infra (hgd), AusBond Composite, Global Agg (hgd), AusBond Bank Bill."],
    ["3  Peer quartile", "Morningstar or FE peers", "Multisector category or risk-profile peer group, with the growth / defensive split."],
  ];
  lenses.forEach(([h, sub, b2], i) => {
    const x = 5.5 + i * 2.44;
    box(s, { x, y: 1.45, w: 2.29, h: 4.2, fill: { color: i === 1 ? HEX.navy : HEX.pale }, objectName: "Lens " + (i + 1) });
    const dark = i === 1;
    s.addText([{ text: h, options: { bold: true, fontSize: 14, breakLine: true } }, { text: sub, options: { fontSize: 12, bold: true, color: dark ? HEX.amber : HEX.blue, breakLine: true } }, { text: b2, options: { fontSize: 11 } }],
      { x: x + 0.15, y: 1.6, w: 2.0, h: 3.9, color: dark ? C.background1 : C.text1, valign: "top", margin: 0, paraSpaceAfter: 8, isTextBox: true });
  });
  box(s, { x: 5.5, y: 5.85, w: 7.23, h: 0.75, fill: { color: HEX.navy }, objectName: "Lens rule" });
  s.addText("All three lenses shown side by side, even when one is unflattering.", { x: 5.7, y: 5.85, w: 6.9, h: 0.75, fontSize: 13, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("ASIC's report of 2 December found that 54 percent of 919 SMA portfolios with five years of data underperformed their own benchmark after fees. Portfolios on CPI-plus or cash-plus objectives mostly beat them, while 65 percent of those on market or peer benchmarks did not, and licensee portfolios tended to choose easier benchmarks. RG 234 requires a benchmark comparison, standard periods, after-fee returns and no selective comparisons. Our answer is three lenses on every model: the CPI-plus objective, a composite of the model's strategic weights on the APRA performance-test style indices, and a peer quartile from Morningstar or FE, all shown together.");
  // ---------- 7e3 Benchmark overlay in the portal ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Benchmarking in the portal: evidence for the IC");
  const bcards = [
    ["Metrics", "After-fee returns over RG 234 periods: 1, 3, 5 years p.a. and since inception, labelled as model returns. Volatility, maximum drawdown, tracking error."],
    ["Benchmark statement", "Why each benchmark was chosen, consistent with RG 234.75 and .89. Saved against the mandate with the adviser's selection."],
    ["One-click IC pack", "Performance across all three lenses, changes and rationale, risk metrics and the benchmark statement."],
    ["Model library", "Holdings, SAA and ranges, objective, named benchmark, fees, platform availability and TMD."],
  ];
  bcards.forEach(([h, b2], i) => {
    const x = 0.6 + (i % 2) * 4.15, y = 1.45 + Math.floor(i / 2) * 2.15;
    box(s, { x, y, w: 3.95, h: 1.95, fill: { color: i === 2 ? HEX.navy : HEX.pale }, objectName: "Bench card " + (i + 1) });
    s.addText([{ text: h, options: { bold: true, fontSize: 15, breakLine: true } }, { text: b2, options: { fontSize: 12 } }], { x: x + 0.2, y: y + 0.12, w: 3.55, h: 1.71, color: i === 2 ? C.background1 : C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  });
  box(s, { x: 9.0, y: 1.45, w: 3.73, h: 4.1, fill: { color: "FFF3DA" }, objectName: "Licensing caution" });
  s.addText([
    { text: "Data licensing caution", options: { bold: true, fontSize: 15, breakLine: true } },
    { text: "Index data (MSCI, S&P DJI, Bloomberg, FTSE) and Morningstar or FE peer data are licensed. Showing them to external advisers usually needs a display or redistribution licence. Whether Marsh's institutional licences cover this is unverified: check with Data and Legal before launch.", options: { fontSize: 12 } },
  ], { x: 9.2, y: 1.6, w: 3.35, h: 3.8, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true });
  box(s, { x: 0.6, y: 5.85, w: 12.13, h: 0.75, fill: { color: HEX.wash }, objectName: "Benchmark API" });
  s.addText([{ text: "API:  ", options: { bold: true } }, { text: "GET /v1/benchmarks  ·  GET /v1/mandates/{id}/performance?benchmarks=…  ·  PUT /v1/mandates/{id}/benchmarks", options: { fontFace: "Courier New" } }],
    { x: 0.8, y: 5.85, w: 11.8, h: 0.75, fontSize: 12, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addNotes("What the investment committee gets in the portal. After-fee returns over the RG 234 standard periods, labelled as model returns, with volatility, maximum drawdown and tracking error. A benchmark statement explaining each choice. A one-click IC pack that brings the three lenses, changes and rationale and risk metrics together. And a model library with holdings, SAA and ranges, objective, named benchmark, fees, platform availability and TMD. One caution: index and peer data are licensed, and showing them to external advisers usually needs a display licence, so Data and Legal must confirm before launch. In the beta all paths are simulated and CPI is assumed at 2.5 percent.");
  // ---------- 7f Rebalancing ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Rebalancing and trade visibility after go-live");
  box(s, { x: 0.6, y: 1.45, w: 12.13, h: 1.75, fill: { color: HEX.wash }, objectName: "Drift monitor" });
  s.addText([{ text: "Drift monitor", options: { bold: true, fontSize: 15, breakLine: true } }, { text: "Actual vs target weight by asset class. A breach of the tolerance band raises drift.breached and a rebalance proposal; so does an approved new model version.", options: { fontSize: 12 } }],
    { x: 0.85, y: 1.55, w: 5.4, h: 1.55, color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addShape(pres.ShapeType.line, { x: 6.8, y: 2.4, w: 5.6, h: 0, line: { color: HEX.grey, width: 1.25 }, objectName: "Drift scale" });
  s.addShape(pres.ShapeType.rect, { x: 8.3, y: 2.18, w: 2.0, h: 0.44, fill: { color: HEX.pale }, line: { color: HEX.mid, width: 1 }, objectName: "Tolerance band" });
  s.addShape(pres.ShapeType.line, { x: 9.3, y: 2.1, w: 0, h: 0.6, line: { color: HEX.navy, width: 2.5 }, objectName: "Target" });
  s.addShape(pres.ShapeType.ellipse, { x: 11.2, y: 2.25, w: 0.3, h: 0.3, fill: { color: HEX.amber }, line: { type: "none" }, objectName: "Actual" });
  s.addText("tolerance band, e.g. ±2 pp", { x: 8.0, y: 1.75, w: 2.6, h: 0.3, fontSize: 11, color: C.text2, align: "center", margin: 0, isTextBox: true });
  s.addText("target", { x: 8.8, y: 2.75, w: 1.0, h: 0.3, fontSize: 11, color: C.text1, align: "center", margin: 0, isTextBox: true });
  s.addText("actual: breach", { x: 10.7, y: 2.75, w: 1.3, h: 0.3, fontSize: 11, color: C.text1, align: "center", margin: 0, isTextBox: true });
  const life = [["Proposed", "Trade list to target: turnover, cost, CGT flag"], ["Approved", "Investments signs off"], ["Sent to platform", "Model change issued for execution"], ["Executed", "Platform confirms executions"], ["Settled", "Holdings updated"]];
  const lw = 12.13 / 5;
  life.forEach(([n, c], i) => {
    const x = 0.6 + i * lw;
    s.addShape(i === 0 ? pres.ShapeType.homePlate : pres.ShapeType.chevron, { x, y: 3.5, w: lw + 0.1, h: 0.8, fill: { color: i === 4 ? HEX.navy : (i % 2 ? HEX.blue : HEX.navy) }, line: { type: "none" }, objectName: "Trade step " + (i + 1) });
    s.addText(n, { x: x + 0.3, y: 3.5, w: lw - 0.5, h: 0.8, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
    s.addText(c, { x: x + 0.15, y: 4.42, w: lw - 0.3, h: 0.7, fontSize: 12, color: C.text1, align: "center", valign: "top", margin: 0, isTextBox: true });
  });
  s.addText("Each step timestamped and logged. The partner sees status, not commercials.", { x: 0.6, y: 5.12, w: 12.13, h: 0.35, fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
  box(s, { x: 0.6, y: 5.6, w: 12.13, h: 1.05, fill: { color: HEX.pale }, objectName: "Freshness and events" });
  s.addText([
    { text: "Real time, honestly:  ", options: { bold: true } },
    { text: "near-real-time where a platform offers APIs or events; otherwise daily holdings and transaction files. The engine shows feed freshness either way.", options: { breakLine: true } },
    { text: "Events:  ", options: { bold: true } },
    { text: "drift.breached  ·  rebalance.proposed  ·  rebalance.approved  ·  trade.executed  ·  trade.settled" },
  ], { x: 0.8, y: 5.6, w: 11.8, h: 1.05, fontSize: 12, color: C.text1, valign: "middle", margin: 0, paraSpaceAfter: 4, isTextBox: true });
  s.addNotes("Once models are built, we currently have no way to see how trades flow or how rebalancing happens. The engine extends past go-live. A drift monitor compares actual with target weights by asset class against tolerance bands, for example plus or minus two percentage points. A breach, or an approved new model version, produces a rebalance proposal: a trade list back to target with turnover, estimated cost and a CGT flag for taxable accounts. The trade then moves through five logged steps: proposed, approved by Investments, sent to the platform, executed and settled. The partner sees the status but not the commercials. On real time: platforms execute SMA model changes; where they offer APIs or event notifications we get near-real-time executions and holdings, otherwise daily files, and the engine shows which.");
  // ---------- 11 Risks ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Risk controls: a human signs off every gate");
  const risks = [
    [ic.robot, "AI governance", "Human sign-off at every gate. No AI output reaches a client or counterparty without review. Full audit trail. Aligned to the AICD / UTS HTI Director’s Guide to AI Governance v2 and ASIC’s focus on licensee AI governance."],
    [ic.shield, "Data and cyber", "Client data stays in approved enterprise tools, never public AI. AI-enabled attacks are rising, so payment and identity steps carry mandatory verification."],
    [ic.people, "Change and adoption", "Legal, Investments and Operations co-own their gates. Start with two pilots, not a big-bang roll-out."],
    [ic.link, "Platform dependency", "Platforms are partners and competitors. Model IP and client relationship data stay in Marsh systems."],
  ];
  risks.forEach(([img, h, b], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.6 + col * 6.17, y = 1.5 + row * 2.5, w = 5.96;
    box(s, { x, y, w, h: 2.3, fill: { color: HEX.pale }, objectName: "Risk " + (i + 1) });
    s.addShape(pres.ShapeType.ellipse, { x: x + 0.3, y: y + 0.3, w: 0.75, h: 0.75, fill: { color: "FFFFFF" }, line: { type: "none" } });
    s.addImage({ data: img, x: x + 0.475, y: y + 0.475, w: 0.4, h: 0.4, altText: h });
    s.addText(h, { x: x + 1.3, y: y + 0.3, w: w - 1.55, h: 0.45, fontSize: 18, bold: true, color: C.text1, margin: 0, isTextBox: true });
    s.addText(b, { x: x + 1.3, y: y + 0.8, w: w - 1.55, h: 1.4, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true });
  });
  s.addNotes("Four risks and how the design handles them. AI governance: a named human signs every gate and nothing AI-drafted goes out without review, consistent with the AICD and UTS Human Technology Institute guide updated in June 2026 and ASIC's attention to licensee AI governance. Data and cyber: enterprise tools only and mandatory verification. Adoption: the other functions co-own their gates and we start with two pilots. Platform dependency: keep model IP and relationship data in Marsh systems.");
  // ---------- 14 Sources ----------
  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Sources: business case and engine");
  const sources = [
    "Internal: Wealth Distribution business economics (Nov 2026): ~$60m net margin revenue, ~$17b AUM, back book ~$3.6b at ~40bps running off ~20% p.a., bespoke SMA ~$7b at ~10bps.",
    "Internal: Travis Grant 2027 account plans and engagement notes: Finlinx Wealth, Oxlade Financial, WP Invest / Chesterfields, Futuro distribution agreement; platform threat strategy paper (Nov 2026).",
    "BCG (2026), AI and the future economics of wealth management. bcg.com/publications/2026/ai-and-the-future-economics-of-wealth-management",
    "Professional Planner (Jan 2026), Platform ‘oligopoly’ predicted for HUB24 and Netwealth (Finura advice tech predictions). professionalplanner.com.au",
    "Kalkine (2026), HUB24: the wealth platform stock investors keep chasing (HUB24 and Netwealth ~80% of net flows). kalkine.com.au",
    "Adaptive Security (2026), How to prevent AI-powered cyberattacks, citing IBM Cost of a Data Breach Report 2026. adaptivesecurity.com",
    "Gilbert + Tobin (Jul 2026), Boardroom brief: AICD and UTS HTI A Director’s Guide to AI Governance, version 2 (29 June 2026). gtlaw.com.au",
    "Derived figures (run-off revenue, replacement FUM, revenue per month of delay) are arithmetic on the internal figures above. Targets are hypotheses until baselined.",
  ];
  s.addText(sources.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < sources.length - 1 } })), { x: 0.6, y: 1.45, w: 12.13, h: 5.2, fontSize: 12, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 7, isTextBox: true });
  s.addNotes("Sources for the business case, engine and market forces figures. Internal figures are from our own November 2026 business economics and my account plans; external figures are cited with publication. Market evidence sources continue on the next slide.");

  s = pres.addSlide({ masterName: "MARSH_CONTENT", sectionTitle: "Appendix" });
  T(s, "Sources: market evidence and regulation");
  const sources2 = [
    "ASIC REP 849, Separately managed accounts and vertically integrated models (2 Dec 2026). download.asic.gov.au/media/pughlkfy/rep849-published-2-dec-2026.pdf",
    "ASIC media release 26-298MR, ASIC flags conflict risks in burgeoning separately managed account market (2 Dec 2026). asic.gov.au",
    "ASIC RG 234, Advertising financial products and services (updated 9 June 2026). download.asic.gov.au/media/cvcjdpy5/rg234-published-09-june-2026.pdf",
    "APRA investment indices (YFYS performance test benchmarks). apra.gov.au/investment-indices",
    "Evidentia / Lonsec: Lonsec managed accounts and Managed Accounts Portal FAQ. lonsec.com.au/managed-accounts; support.lonsec.com.au",
    "BlackRock Australia, model portfolios and Model Evaluator. blackrock.com/au/financial-professionals/solutions/model-portfolios",
    "ASX filings, FY26 results: HUB24 (18 Aug 2026), Netwealth (26 Aug 2026), Generation Development Group (27 Aug 2026). announcements.asx.com.au",
    "SSGA / Investment Trends 2026 Managed Accounts Report; SSGA, From growth to governance. ssga.com/au",
    "MSCI index terms of use (redistribution and display). msci.com/legal/index-terms",
    "ATO, Capital gains tax reform. ato.gov.au/individuals-and-families/investments-and-assets/capital-gains-tax/capital-gains-tax-reform",
    "Treasury Laws Amendment (Tax Reform No. 1) Act 2026 (now law), ATO legal database. ato.gov.au/law/view/fulldocument?filename=PAC20260049",
    "Adviser demand: Financial Newswire (selection drivers); Money Management, IMAP webinar (bespoke take-up); Investment Trends 2025 Adviser Technology Needs. [unverified] marks features that could not be confirmed publicly.",
  ];
  s.addText(sources2.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < sources2.length - 1 } })), { x: 0.6, y: 1.45, w: 12.13, h: 5.2, fontSize: 12, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 7, isTextBox: true });
  s.addNotes("Sources for the market evidence, benchmarking and regulatory slides: ASIC's December 2026 report and media release, RG 234, the ATO's capital gains tax reform page and the Tax Reform No. 1 Act, the APRA indices, provider pages, the FY26 ASX filings of HUB24, Netwealth and Generation Development Group, SSGA and Investment Trends, and MSCI's index terms. Anything marked unverified could not be confirmed from public sources.");

  const out = "/home/claude/onboarding/Group_Onboarding_Engine_Deck.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})().catch((e) => { console.error(e); process.exit(1); });
