// build_ppt.js - presentation for Project 4: Student Performance Factors (Python + Statistics)
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const R = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "data", "key_results.json")));
const OUT = path.join(__dirname, "..", "presentation", "Student_Performance_Statistics_Presentation.pptx");
fs.mkdirSync(path.dirname(OUT), { recursive: true });

const THEME = {
  name: "Chalk and Ink", headFontFace: "Century Schoolbook", bodyFontFace: "Calibri",
  colors: { dk1: "1B2A3A", lt1: "FFFFFF", dk2: "1D3557", lt2: "EEF4F3",
    accent1: "1D3557", accent2: "2A9D8F", accent3: "E76F51", accent4: "8C97A3", accent5: "BFD8D4", accent6: "F4A261",
    hlink: "1C6FB5", folHlink: "6B4E9B" },
};
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "What Drives Student Exam Scores?"; pres.author = "Data Analytics Portfolio";
const C = pres.SchemeColor;
const HEAD = "Century Schoolbook";

pres.defineSlideMaster({
  title: "Title Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 9.0, h: 1.6, fontSize: 44, bold: true, color: C.background1, fontFace: HEAD, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 9.0, h: 1.0, fontSize: 20, color: C.accent5, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Content", background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 28, bold: true, color: C.text2, fontFace: HEAD, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Project 4 · Student Performance Factors · Python + Statistics", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent4, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "Closing Dark", background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 30, bold: true, color: C.background1, fontFace: HEAD, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

const chartBase = () => ({
  catAxisLabelColor: "1B2A3A", valAxisLabelColor: "8C97A3", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: "1B2A3A",
  valGridLine: { color: "E2E8EC", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
  titleFontFace: "+mn-lt", titleFontSize: 13, titleColor: "1B2A3A", showTitle: true,
});
function card(slide, x, y, w, h, head, lines, name, opts = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: name + " card" });
  slide.addText([{ text: head, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    ...lines.map((t, i) => ({ text: t, options: { bullet: true, fontSize: opts.size || 15, color: C.text1, paraSpaceBefore: 8, breakLine: i < lines.length - 1 } }))],
  { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.4, valign: "top", isTextBox: true, objectName: name + " text" });
}
function badge(slide, x, y, label, fill, name, w = 0.55) {
  slide.addShape(pres.shapes.OVAL, { x, y, w, h: w, fill: { color: fill }, line: { type: "none" }, objectName: name });
  slide.addText(String(label), { x, y, w, h: w, align: "center", valign: "middle", bold: true, fontSize: 15, color: C.background1, margin: 0, isTextBox: true, objectName: name + " label" });
}
function stat(slide, x, y, w, num, label, color, name) {
  slide.addText([{ text: num, options: { fontSize: 44, bold: true, color, fontFace: HEAD, breakLine: true } }, { text: label, options: { fontSize: 15, color: C.text1 } }],
    { x, y, w, h: 1.5, valign: "top", margin: 0, isTextBox: true, objectName: name });
}
const f2 = v => v.toFixed(2);

// 1 title
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "Title Dark", sectionTitle: "Introduction" });
s.addText("What Drives Student Exam Scores?", { placeholder: "title" });
s.addText("Python + Statistics  ·  6,604 students, 20 factors  ·  Data Analytics Portfolio, Project 4", { placeholder: "body" });
[["t", "t-test"], ["F", "ANOVA"], ["χ²", "Chi-square"], ["β", "Regression"]].forEach(([sym, lab], i) => {
  const x = 10.4 + (i % 2) * 1.35, y = 2.3 + Math.floor(i / 2) * 1.5;
  badge(s, x, y, sym, i % 2 ? C.accent3 : C.accent2, "title badge " + i, 1.0);
  s.addText(lab, { x: x - 0.2, y: y + 1.02, w: 1.4, h: 0.35, align: "center", fontSize: 12, color: C.accent5, margin: 0, isTextBox: true });
});
s.addNotes("This project uses statistics to separate the factors that really change exam scores from the ones that only look like they matter.");

// 2 question & toolkit
s = pres.addSlide({ masterName: "Content", sectionTitle: "Introduction" });
s.addText("Where should a school spend its improvement budget?", { placeholder: "title" });
s.addText("A school group has limited money for interventions: tutoring, attendance drives, parent programmes, internet access. Statistics tells us which factors have a real effect, how large it is, and how confident we can be.",
  { x: 0.6, y: 1.5, w: 5.4, h: 2.2, fontSize: 17, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "context" });
s.addText([{ text: "Hypothesis framing", options: { bold: true, color: C.text2, breakLine: true } },
  { text: "H0: the factor has no effect on mean score", options: { breakLine: true } }, { text: "H1: it does  ·  α = 0.05, Holm-corrected" }],
{ x: 0.6, y: 3.9, w: 5.4, h: 1.3, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "hypothesis" });
const tools = [["Describe", "Distribution, normality, CLT, confidence intervals"], ["Relate", "Pearson / Spearman correlation"],
  ["Compare", "t-tests, ANOVA, Tukey HSD, chi-square"], ["Model", "Multiple regression, VIF, diagnostics"], ["Plan", "Power analysis for a pilot"]];
tools.forEach(([h, d], i) => {
  const y = 1.5 + i * 1.05;
  badge(s, 6.9, y + 0.12, i + 1, i === 3 ? C.accent2 : C.text2, "tool " + i);
  s.addText([{ text: h, options: { bold: true, fontSize: 17, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 14, color: C.accent4 } }],
    { x: 7.65, y, w: 5, h: 0.8, valign: "middle", margin: 0, isTextBox: true, objectName: "tool text " + i });
});
s.addNotes("State the decision this analysis supports, then the five stages of the statistical workflow.");

// 3 data
pres.addSection({ title: "Data" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Data" });
s.addText("Cleaning before testing: bad data gives wrong p-values", { placeholder: "title" });
const cl = [["45", "duplicate students removed"], ["3", "impossible scores (>100) dropped"], ["6", "out-of-range attendance / sleep → median"],
  ["237", "missing categoricals → mode (<2% each)"], ["6 → 2", "gender and internet labels standardised"], ["6,604", "clean students, 0 nulls"]];
cl.forEach(([n, l], i) => {
  const col = i % 3, row = Math.floor(i / 3), x = 0.6 + col * 4.1, y = 1.55 + row * 2.0;
  const dark = i === 5;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.8, h: 1.7, fill: { color: dark ? C.text2 : C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "clean card " + i });
  s.addText(n, { x: x + 0.25, y: y + 0.15, w: 3.3, h: 0.85, fontSize: 38, bold: true, color: dark ? C.accent5 : C.text2, fontFace: HEAD, margin: 0, isTextBox: true });
  s.addText(l, { x: x + 0.25, y: y + 1.0, w: 3.3, h: 0.55, fontSize: 15, color: dark ? C.background1 : C.text1, margin: 0, isTextBox: true });
});
s.addText("Synthetic data with the same 20 columns as Kaggle's Student Performance Factors. Effects were built in with known sizes, so we can check that the tests recover the truth.",
  { x: 0.6, y: 5.7, w: 12.1, h: 0.8, fontSize: 14, color: C.accent4, margin: 0, isTextBox: true });
s.addNotes("Scores above 100 were dropped rather than capped: the target itself can't be trusted, so imputing it would bias every test.");

// 4 distribution
pres.addSection({ title: "Findings" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Average score 72.4, known to within ±0.1 points", { placeholder: "title" });
const bins = ["55-60", "60-64", "64-68", "68-72", "72-76", "76-80", "80-85", "85-90", "90-100"];
const counts = [9, 160, 1019, 2313, 2060, 851, 129, 17, 46];
s.addChart(pres.charts.BAR, [{ name: "Students", labels: bins, values: counts }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "col", barGapWidthPct: 15, chartColors: ["1D3557"],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0",
  title: "Distribution of exam scores (students per band)", objectName: "histogram" });
stat(s, 8.7, 1.6, 4.0, `${f2(R.ci_t[0])} – ${f2(R.ci_t[1])}`, "95% confidence interval for the mean (t and bootstrap agree)", C.accent2, "ci stat");
card(s, 8.6, 3.4, 4.1, 3.3, "Not perfectly normal", [
  `Right skew (${R.skew.toFixed(2)}) from a small high-achiever group`,
  "Shapiro-Wilk rejects normality",
  "n = 6,604, so the CLT keeps t-tests and ANOVA valid; non-parametric checks agree",
], "normality", { size: 14 });
s.addNotes("Explain why a failed normality test doesn't block the t-tests: with large n, the sampling distribution of the mean is normal (Central Limit Theorem).");

// 5 correlation
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Attendance is the strongest driver; sleep has none", { placeholder: "title" });
const corr = Object.entries(R.corr).sort((a, b) => b[1] - a[1]);
s.addChart(pres.charts.BAR, [{ name: "r", labels: corr.map(c => c[0].replace(/_/g, " ")), values: corr.map(c => c[1]) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "bar", catAxisOrientation: "maxMin", catAxisLabelPos: "low",
  chartColors: corr.map(c => c[1] > 0.3 ? "2A9D8F" : c[1] > 0.06 ? "1D3557" : "8C97A3"),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMinVal: -0.1, valAxisMaxVal: 0.6,
  title: "Pearson correlation with exam score", objectName: "corr chart" });
card(s, 8.6, 1.5, 4.1, 5.2, "What the r values say", [
  "Attendance r = 0.51 and study hours r = 0.37: moderate, highly significant",
  "Previous scores and tutoring: weak but real",
  "Sleep hours r ≈ 0 (p = 0.68): no relationship",
  "Spearman ρ gives the same ranking, so outliers aren't driving it",
], "corr");
s.addNotes("Correlation isn't causation, and the regression later controls for the other factors.");

// 6 t-tests
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Private schools and gender make no difference", { placeholder: "title" });
const tt = R.ttests;
const tLab = { Internet_Access: "Internet access", Extracurricular_Activities: "Extracurricular", Learning_Disabilities: "No learning disability", Gender: "Female vs male", School_Type: "Private vs public" };
s.addChart(pres.charts.BAR, [{ name: "Difference", labels: tt.map(t => tLab[t.factor]), values: tt.map(t => t.mean_diff) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "bar", catAxisOrientation: "maxMin", catAxisLabelPos: "low",
  chartColors: tt.map(t => t.decision === "Reject H0" ? "2A9D8F" : "8C97A3"),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.00;-0.00", valAxisMinVal: -0.4, valAxisMaxVal: 1.2,
  title: "Mean score difference in points (teal = significant after Holm)", objectName: "ttest chart" });
card(s, 8.6, 1.5, 4.1, 5.2, "Welch t-test + Mann-Whitney", [
  "Internet +0.91, extracurricular +0.48, no disability +0.62 (all p < 0.01)",
  `Gender and school type: p = ${tt[3].p_holm.toFixed(2)}, so we fail to reject H0`,
  "Effect sizes are small (Cohen's d ≤ 0.2): real, but modest on their own",
], "ttest");
s.addNotes("Two results matter here: what's significant, and what isn't. The school-type null result is useful for parents and policy.");

// 7 ANOVA
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Home support: each step up adds about one point", { placeholder: "title" });
s.addChart(pres.charts.LINE, [
  { name: "Parental involvement", labels: ["Low", "Medium", "High"], values: [71.23, 72.41, 73.16] },
  { name: "Access to resources", labels: ["Low", "Medium", "High"], values: [71.36, 72.27, 73.26] },
], { ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, chartColors: ["1D3557", "2A9D8F"], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 10,
  showLegend: true, legendPos: "b", legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: "1B2A3A",
  showValue: false, valAxisMinVal: 70.5, valAxisMaxVal: 73.8, valAxisLabelFormatCode: "0.0",
  title: "Mean exam score by level", objectName: "anova chart" });
card(s, 8.6, 1.5, 4.1, 5.2, "One-way ANOVA", [
  `Resources F = ${R.anova[0].F.toFixed(0)}, parental involvement F = ${R.anova[1].F.toFixed(0)}, both p < 0.001`,
  "Levene p > 0.05, so the equal-variance assumption holds",
  "Tukey HSD: all three pairs differ; Low → High ≈ +1.9 points",
  "η² ≈ 0.02 each: important, but one factor among many",
], "anova", { size: 14 });
s.addNotes("ANOVA tells us at least one group differs; Tukey HSD tells us which ones. Here all pairs do.");

// 8 chi-square
s = pres.addSlide({ masterName: "Content", sectionTitle: "Findings" });
s.addText("Motivation helps, but barely predicts top scores", { placeholder: "title" });
const mr = R.motivation_rate;
s.addChart(pres.charts.BAR, [{ name: "High achievers", labels: ["Low", "Medium", "High"], values: [mr.Low, mr.Medium, mr.High] }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 6.6, h: 5.2, barDir: "col", chartColors: ["8C97A3", "2A9D8F", "1D3557"],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"%"', valAxisMinVal: 0, valAxisMaxVal: 40, valAxisLabelFormatCode: '0"%"',
  title: "% of students scoring 75+ by motivation level", objectName: "chi chart" });
stat(s, 7.7, 1.6, 2.4, `${R.chi2[1].toFixed(3)}`, "p-value, chi-square (2 df)", C.accent2, "chi p");
stat(s, 10.3, 1.6, 2.4, `${R.chi2[2].toFixed(2)}`, "Cramér's V (weak)", C.accent3, "chi v");
card(s, 7.6, 3.5, 5.1, 3.2, "Significant is not the same as important", [
  "The association is real (p < 0.01) but very weak",
  "With 6,600 students, even tiny effects become significant",
  "Always report the effect size next to the p-value",
], "chi", { size: 14 });
s.addNotes("Classic interview point: statistical significance versus practical significance.");

// 9 regression
pres.addSection({ title: "Model" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Model" });
s.addText("One regression model explains 56% of score variation", { placeholder: "title" });
[[`${(R.r2 * 100).toFixed(1)}%`, "R², share of variance explained"], [R.rmse.toFixed(2), "RMSE, typical error in points"], ["< 1.01", "VIF, no multicollinearity"], ["24 / 27", "terms significant at 5%"]].forEach(([n, l], i) => {
  const x = 0.6 + i * 3.08;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.55, w: 2.85, h: 1.9, fill: { color: i === 0 ? C.text2 : C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "reg kpi " + i });
  s.addText(n, { x: x + 0.2, y: 1.7, w: 2.45, h: 0.95, align: "center", fontSize: 38, bold: true, fontFace: HEAD, color: i === 0 ? C.accent5 : C.text2, margin: 0, isTextBox: true });
  s.addText(l, { x: x + 0.2, y: 2.65, w: 2.45, h: 0.6, align: "center", fontSize: 14, color: i === 0 ? C.background1 : C.text1, margin: 0, isTextBox: true });
});
card(s, 0.6, 3.75, 6.0, 2.95, "Model checks passed", [
  "Residuals centred on zero with constant spread",
  "Not significant: gender, school type, sleep (all CIs cross 0)",
  "Recovered coefficients match the true built-in effects",
], "reg checks", { size: 14 });
card(s, 6.75, 3.75, 5.95, 2.95, "Reading a coefficient", [
  "Attendance β = 0.21: +1 percentage point → +0.21 exam points, holding everything else fixed",
  "Distance 'Far' β = −1.22: the biggest negative factor",
], "reg read", { size: 14 });
s.addNotes("The remaining 44% is individual variation that these factors don't capture, which is normal for education data.");

// 10 interventions
s = pres.addSlide({ masterName: "Content", sectionTitle: "Model" });
s.addText("Attendance and parent engagement give the biggest lift", { placeholder: "title" });
const sc = R.scenarios;
s.addChart(pres.charts.BAR, [{ name: "Gain", labels: sc.map(x => x.intervention), values: sc.map(x => x.expected_gain_points) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 8.4, h: 5.2, barDir: "bar", catAxisOrientation: "maxMin", catAxisLabelPos: "low", catAxisLabelFontSize: 11,
  chartColors: sc.map((x, i) => i < 3 ? "1D3557" : x.expected_gain_points > 0.1 ? "2A9D8F" : "8C97A3"),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.00;-0.00", valAxisMinVal: -0.5, valAxisMaxVal: 2.5,
  title: "Expected exam-score gain per intervention (points)", objectName: "scenario chart" });
card(s, 9.3, 1.5, 3.4, 5.2, "Turning β into action", [
  "+10 pts attendance ≈ +2.1",
  "Low → High parent involvement ≈ +2.0",
  "+5 study hrs/week ≈ +1.5",
  "Extra sleep ≈ 0, not worth funding",
], "scenario", { size: 14 });
s.addNotes("This slide links the regression to budget decisions. Combine with cost per student to rank by return on investment.");

// 11 power
s = pres.addSlide({ masterName: "Content", sectionTitle: "Model" });
s.addText("A tutoring pilot needs about 263 students per group", { placeholder: "title" });
const pw = R.power;
s.addChart(pres.charts.BAR, [{ name: "Students", labels: pw.map(p => "+" + p.target_gain_points + " pts"), values: pw.map(p => p.students_per_group) }], {
  ...chartBase(), x: 0.6, y: 1.5, w: 7.6, h: 5.2, barDir: "col", chartColors: pw.map(p => p.target_gain_points === 1 ? "E76F51" : "1D3557"),
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", valAxisMinVal: 0, valAxisMaxVal: 1200, valAxisLabelFormatCode: "#,##0",
  catAxisTitle: "Smallest gain we want to detect", showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisTitleColor: "8C97A3",
  title: "Students needed per group (α = 0.05, power = 80%)", objectName: "power chart" });
card(s, 8.6, 1.5, 4.1, 5.2, "Why plan the sample size?", [
  "Score SD is 4.6, so a 1-point gain is a small effect (d = 0.22)",
  "A single class of 40 would very likely miss a real gain",
  "Run the pilot across ~6–7 classes per arm, or target +2 points (67 per arm)",
], "power");
s.addNotes("Power analysis avoids running an expensive pilot that can't show a result either way.");

// 12 recommendations
pres.addSection({ title: "Recommendations" });
s = pres.addSlide({ masterName: "Closing Dark", sectionTitle: "Recommendations" });
s.addText("Four evidence-based recommendations", { placeholder: "title" });
const recs = [
  ["Attendance first", "Early-warning alerts below 80% attendance plus parent SMS nudges. Biggest single lever (+2.1 pts per 10 points of attendance)."],
  ["Engage parents", "Termly parent workshops and a home-learning kit for low-resource families. Low → High worth about +2 pts each."],
  ["Support far-away students", "Transport help or hybrid study for the 10% living far away (−1.2 pts) and internet access for the 8% without it (+0.9)."],
  ["Test before scaling", "Pilot tutoring with ~263 students per arm. Don't fund sleep or 'private school' assumptions: no effect found."],
];
recs.forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.55 + Math.floor(i / 2) * 2.65;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 5.95, h: 2.4, fill: { color: "28466E" }, line: { type: "none" }, rectRadius: 0.12, objectName: "rec card " + i });
  badge(s, x + 0.3, y + 0.3, i + 1, C.accent2, "rec badge " + i);
  s.addText(h, { x: x + 1.05, y: y + 0.28, w: 4.6, h: 0.6, fontSize: 19, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true });
  s.addText(d, { x: x + 0.3, y: y + 1.0, w: 5.35, h: 1.25, fontSize: 15, color: C.accent5, valign: "top", margin: 0, isTextBox: true });
});
s.addNotes("Close on actions, each tied to a statistical result from earlier in the deck.");

// 13 skills
s = pres.addSlide({ masterName: "Content", sectionTitle: "Recommendations" });
s.addText("Statistics skills shown in this project", { placeholder: "title" });
const sk = [["Descriptive", "Skew, kurtosis, normality tests, CLT"], ["Inference", "t and bootstrap confidence intervals"], ["Testing", "Welch t, Mann-Whitney, ANOVA, Kruskal, χ²"],
  ["Effect sizes", "Cohen's d, η², Cramér's V, Holm correction"], ["Modelling", "OLS regression, dummy coding, VIF, residuals"], ["Design", "Power analysis and sample size"]];
sk.forEach(([h, d], i) => {
  const col = i % 3, row = Math.floor(i / 3), x = 0.6 + col * 4.1, y = 1.8 + row * 2.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.8, h: 1.8, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.12, objectName: "skill " + i });
  badge(s, x + 0.25, y + 0.25, i + 1, i % 2 ? C.accent2 : C.text2, "skill badge " + i);
  s.addText(h, { x: x + 0.95, y: y + 0.25, w: 2.7, h: 0.55, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true });
  s.addText(d, { x: x + 0.25, y: y + 0.95, w: 3.3, h: 0.7, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true });
});
s.addNotes("Map these to the statistics requirements in data analyst job descriptions.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
