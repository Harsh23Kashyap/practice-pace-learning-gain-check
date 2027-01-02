import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

type Grouping = "clusters" | "time";
interface Study extends StudyData {
  n: number;
  clusters: { sizes: number[]; kw_h: number; kw_p: number; eta2: number; high_gain_index: number; high_gain_mean: number };
  time_bins: { sizes: number[]; means: number[]; kw_h: number; kw_p: number; eta2: number };
  delta_eta2: number;
  delta_ci95: [number, number];
  seed2_ci95: [number, number];
  outcome: string;
}

const PREFS = "practice-pace-learning-gain-check-prefs";
const state = readPrefs(PREFS, { grouping: "clusters" as Grouping, group: 4 });
const f3 = (x: number) => x.toFixed(3);

const GROUPINGS: Record<Grouping, { label: string; setting: string; claims: string[]; names: string[] }> = {
  clusters: {
    label: "Paper's clusters",
    setting: "4-feature k-means clusters, released code run here",
    claims: ["C3", "C7"],
    names: ["Cluster A", "Cluster B", "Cluster C", "Cluster D", "Cluster E, high gain"],
  },
  time: {
    label: "Time groups",
    setting: "5 equal groups by mean time between actions, our extension",
    claims: ["C4", "C5"],
    names: ["Fastest", "Fast", "Middle", "Slow", "Slowest"],
  },
};

function sizes(d: Study, g: Grouping): number[] { return g === "clusters" ? d.clusters.sizes : d.time_bins.sizes; }

function groupMean(d: Study, g: Grouping, i: number): string {
  if (g === "time") return f3(d.time_bins.means[i]);
  return i === d.clusters.high_gain_index ? f3(d.clusters.high_gain_mean) : "not reported for this cluster";
}

function stats(d: Study, g: Grouping) {
  const s = g === "clusters" ? d.clusters : d.time_bins;
  return { h: s.kw_h.toFixed(2), p: g === "clusters" ? s.kw_p.toFixed(5) : f3(s.kw_p), eta2: f3(s.eta2) };
}

const compactPracticeInterval = matchMedia("(max-width: 760px)");

function intervalChart(d: Study): string {
  const compact = compactPracticeInterval.matches;
  const lo = -0.1, hi = 0.5, w = compact ? 260 : 560, x = (v: number) => 24 + ((v - lo) / (hi - lo)) * (w - 48);
  const row = (ci: [number, number], y: number, mark: string, label: string) =>
    `<line x1="${x(ci[0])}" x2="${x(ci[1])}" y1="${y}" y2="${y}" class="${mark}" stroke-width="4"/>` +
    `<text x="${compact ? 24 : x(ci[1])}" y="${y - 12}" class="lbl" text-anchor="${compact ? "start" : "end"}">${label}</text>`;
  const ticks = (compact ? [-0.1, 0, 0.2, 0.5] : [-0.1, 0, 0.1, 0.2, 0.3, 0.4, 0.5]).map((v) =>
    `<line x1="${x(v)}" x2="${x(v)}" y1="120" y2="126" class="axis"/>` +
    `<text x="${x(v)}" y="142" class="lbl" text-anchor="middle">${v === 0 ? "0" : v.toFixed(1)}</text>`).join("");
  return `<svg class="${compact ? "compact-practice" : ""}" viewBox="0 0 ${w} 152" role="img" aria-labelledby="chart-title chart-desc">
    <title id="chart-title">Difference in eta squared, clusters minus time groups</title>
    <desc id="chart-desc">Point estimate ${f3(d.delta_eta2)}. First seed 95% interval from ${f3(d.delta_ci95[0])} to ${f3(d.delta_ci95[1])}. Second seed interval from ${f3(d.seed2_ci95[0])} to ${f3(d.seed2_ci95[1])}. Both cross zero.</desc>
    <line x1="${x(0)}" x2="${x(0)}" y1="18" y2="120" class="zero"/>
    ${row(d.delta_ci95, 50, "accent", "first seed")}
    <circle cx="${x(d.delta_eta2)}" cy="50" r="6" class="dot"/>
    ${row(d.seed2_ci95, 90, "muted", "second seed")}
    <line x1="24" x2="${w - 24}" y1="120" y2="120" class="axis"/>
    ${ticks}
  </svg>`;
}

function render(d: Study): void {
  compactPracticeInterval.onchange = () => { document.querySelector("#practice-interval")!.innerHTML = intervalChart(d); };
  if (!(state.grouping in GROUPINGS)) state.grouping = "clusters";
  if (state.group < 0 || state.group > 4) state.group = 0;
  app.innerHTML = `
    <section id="workbench" aria-labelledby="wb-title" class="sheet">
      <h2 id="wb-title">Register: the same ${d.n} participants, grouped two ways</h2>
      <div class="toggle" role="group" aria-label="Grouping">
        ${(Object.keys(GROUPINGS) as Grouping[]).map((g) => `<button type="button" data-grouping="${g}" aria-pressed="false">${GROUPINGS[g].label}</button>`).join("")}
      </div>
      <p id="setting" class="setting-line"></p>
      <ol id="rows" class="rows"></ol>
      <div id="evidence" class="evidence" aria-live="polite"></div>
      <div class="play">
        <button type="button" id="play">Tick the register</button>
        <button type="button" id="pause">Pause</button>
        <span id="playstate" class="muted-text">paused</span>
      </div>
      <h3 class="setting">Compare: clusters minus time groups, our extension</h3>
      <p id="compare"></p>
      <figure class="chart"><div id="practice-interval">${intervalChart(d)}</div><figcaption>Paired bootstrap intervals for the difference, ${d.n} participants. Both seeds cross zero, so the result is ${d.outcome}.</figcaption></figure>
      <button type="button" id="export">Export comparison card</button>
    </section>`;

  const rows = app.querySelector<HTMLOListElement>("#rows")!;
  const paint = (ticked = 5) => {
    const g = state.grouping;
    app.querySelectorAll<HTMLButtonElement>("[data-grouping]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.grouping === g)));
    app.querySelector("#setting")!.textContent = `Setting: ${GROUPINGS[g].setting}.`;
    rows.innerHTML = sizes(d, g).map((n, i) => `<li><button type="button" class="row${i < ticked ? " ticked" : ""}" data-group="${i}" aria-pressed="${i === state.group}">
        <span class="row-name">${GROUPINGS[g].names[i]}</span><span class="row-n">${n} participants</span>
        <span class="boxes" aria-hidden="true">${"<i></i>".repeat(n)}</span></button></li>`).join("");
    const s = stats(d, g);
    app.querySelector("#evidence")!.innerHTML = `<h3 class="setting">${GROUPINGS[g].names[state.group]}, ${GROUPINGS[g].label.toLowerCase()}</h3>
      <dl class="pair-list">
        <dt>Participants</dt><dd id="ev-n">${sizes(d, g)[state.group]} of ${d.n}</dd>
        <dt>Mean NLG</dt><dd id="ev-mean">${groupMean(d, g, state.group)}</dd>
        <dt>Whole grouping</dt><dd id="ev-stats">H(4) = ${s.h}, p = ${s.p}, eta squared ${s.eta2}</dd>
        <dt>Claims</dt><dd>${GROUPINGS[g].claims.join(", ")}</dd>
      </dl>`;
    app.querySelector("#compare")!.innerHTML = `Clusters eta squared ${f3(d.clusters.eta2)} against time groups ${f3(d.time_bins.eta2)}: difference ${f3(d.delta_eta2)}, 95% interval [${f3(d.delta_ci95[0])}, ${f3(d.delta_ci95[1])}].`;
  };

  app.addEventListener("click", (ev) => {
    const t = (ev.target as HTMLElement).closest<HTMLButtonElement>("button");
    if (!t) return;
    if (t.dataset.grouping) { state.grouping = t.dataset.grouping as Grouping; state.group = state.grouping === "clusters" ? d.clusters.high_gain_index : 0; }
    else if (t.dataset.group) state.group = Number(t.dataset.group);
    else return;
    writePrefs(PREFS, state);
    paint();
  });

  const playstate = app.querySelector<HTMLElement>("#playstate")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const pb = new Playback(6, 600, (i) => paint(i), (s) => { playstate.textContent = s; });
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; playstate.textContent = "all groups shown"; }
  playBtn.addEventListener("click", () => { pb.reset(); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const g = state.grouping;
    downloadJson(`practice-pace-learning-gain-check-comparison-${g}-${state.group}.json`, {
      selection: { grouping: g, group_index: state.group, group_name: GROUPINGS[g].names[state.group], participants: sizes(d, g)[state.group], n: d.n },
      grouping_stats: { kw_h: (g === "clusters" ? d.clusters : d.time_bins).kw_h, kw_p: (g === "clusters" ? d.clusters : d.time_bins).kw_p, eta2: (g === "clusters" ? d.clusters : d.time_bins).eta2 },
      comparison: { delta_eta2: d.delta_eta2, delta_ci95: d.delta_ci95, outcome: d.outcome },
    }, d, [...GROUPINGS[g].claims, "C1"]);
  });

  paint();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
