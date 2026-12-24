/* The page of Wattide. One file without dependencies: it draws everything itself and loads nothing. */

const TEXTS = {
  nl: {
    settings: "Instellingen van Wattide", loading: "Laden…", failed: "Wattide geeft nog geen antwoord. Deze pagina probeert het vanzelf opnieuw.",
    now: "Nu", today: "Vandaag", tomorrow: "Morgen",
    hero: "{name} om {time}", heroTomorrow: "{name} morgen om {time}", heroNow: "{name} kan nu aan", heroNowMore: "{name} kunnen nu aan",
    running: "{name} draait tot {time}", any: "Het tijdstip maakt nu weinig uit",
    anySame: "Zet je apparaten aan wanneer het jou uitkomt.",
    anyBody: "Er komt vandaag en morgen te weinig zon om op te wachten. Zet je apparaten aan wanneer het jou uitkomt.",
    nothing: "Vandaag en morgen past er niets", nothingBody: "De tijden die je per apparaat hebt ingesteld laten geen ruimte over.",
    noSun: "Nog geen zonverwachting", noSunBody: "Zodra het weerbericht er is, zie je hier het beste moment.",
    add: "Voeg je eerste apparaat toe", addBody: "Dan zie je hier wanneer je het het best aanzet.", addAction: "Apparaat toevoegen",
    until: "Starten kan tot {time}.", free: "De stroom is dan gratis.", partly: "Een deel van de stroom is dan gratis.", cheaper: "De stroom is dan goedkoper.",
    share: "Dan komt {share} van de stroom van je eigen panelen.",
    moments: "Beste momenten", solar: "Zon", use: "Verbruik", surplus: "Zon over", auto: "{names}, gaat vanzelf", freeHours: "Gratis uren",
    measured: "gemeten", expected: "verwacht", anyMoment: "elk moment", noMoment: "geen moment", runs: "draait",
    whenNow: "Nu", whenAny: "Elk moment", whenNever: "Past niet", whenTomorrow: "Liever morgen", whenRuns: "Draait",
    latest: "uiterlijk {time}", untilTime: "tot {time}",
    whyFree: "gratis stroom", whyPartly: "deels gratis stroom", whySolar: "{share} eigen zon", whyDark: "weinig zon", whyCheaper: "goedkopere stroom", whySame: "maakt weinig verschil", whyPrices: "prijzen niet bekend", noPrices: "De stroomprijzen zijn nog niet bekend", noPricesBody: "Zodra ze er zijn, zie je hier het beste moment.",
    price: "Prijs", saves: "scheelt {money}", savesBody: "Dat scheelt ongeveer {money}.", whyWindow: "door de ingestelde tijden",
    whyNext: "op tijd voor {name}", whyTomorrowFree: "dan is de stroom gratis", whyTomorrowSolar: "dan is er meer zon", unknown: "Nog niet bekend",
    started: "Aangezet", undo: "Toch niet aan", startedOf: "{name} is aangezet", undoOf: "{name} is toch niet aangezet",
    energy: "Energie", course: "Verloop", ofWhich: "tot nu toe {energy}", heat_pump: "Warmtepomp", boiler: "Boiler", rest: "Rest van het huis",
    quality: "Zo goed was de voorspelling", qualityBody: "Gemiddelde afwijking per dag, een dag vooruit",
    qualityDays: "over {days} dagen", qualityDay: "over 1 dag", of: "op {energy}",
    late: "De laatste meting is van {time}. Controleer of je meters nog werken.",
    learning: "Wattide leert je verbruik nog kennen. De eerste dagen is de verwachting ruw.",
    table: "Cijfers per uur", time: "Tijd", weather: "Weergegevens: Open-Meteo.com (CC BY 4.0)", made: "Berekend om {time}",
    chart: "Zon en verbruik per kwartier, gemeten en verwacht. Met de pijltjestoetsen lees je de waarden.", error: "Dat lukte niet. Probeer het nog eens.",
  },
  en: {
    settings: "Settings of Wattide", loading: "Loading…", failed: "Wattide doesn't answer yet. This page keeps trying.",
    now: "Now", today: "Today", tomorrow: "Tomorrow",
    hero: "{name} at {time}", heroTomorrow: "{name} tomorrow at {time}", heroNow: "{name} can start now", heroNowMore: "{name} can start now",
    running: "{name} runs until {time}", any: "The time hardly matters now",
    anySame: "Start your appliances whenever it suits you.",
    anyBody: "There is too little sun today and tomorrow to wait for. Start your appliances whenever it suits you.",
    nothing: "Nothing fits today or tomorrow", nothingBody: "The times you chose for each appliance leave no room.",
    noSun: "No solar forecast yet", noSunBody: "As soon as the weather forecast is there, this shows the best moment.",
    add: "Add your first appliance", addBody: "Then this shows when to turn it on.", addAction: "Add appliance",
    until: "You can start until {time}.", free: "Its power is free then.", partly: "Part of its power is free then.", cheaper: "Power is cheaper then.",
    share: "Then {share} of its power comes from your own panels.",
    moments: "Best moments", solar: "Solar", use: "Use", surplus: "Solar left", auto: "{names}, runs by itself", freeHours: "Free hours",
    measured: "measured", expected: "expected", anyMoment: "any moment", noMoment: "no moment", runs: "running",
    whenNow: "Now", whenAny: "Any moment", whenNever: "Doesn't fit", whenTomorrow: "Better tomorrow", whenRuns: "Running",
    latest: "{time} at the latest", untilTime: "until {time}",
    whyFree: "free power", whyPartly: "partly free power", whySolar: "{share} own solar", whyDark: "little sun", whyCheaper: "cheaper power", whySame: "makes little difference", whyPrices: "prices not known", noPrices: "The electricity prices are not known yet", noPricesBody: "As soon as they are there, this shows the best moment.",
    price: "Price", saves: "saves {money}", savesBody: "That saves about {money}.", whyWindow: "because of the chosen times",
    whyNext: "in time for {name}", whyTomorrowFree: "power is free then", whyTomorrowSolar: "there is more sun then", unknown: "Not known yet",
    started: "Started", undo: "Not started after all", startedOf: "{name} was started", undoOf: "{name} was not started after all",
    energy: "Energy", course: "Hour by hour", ofWhich: "{energy} so far", heat_pump: "Heat pump", boiler: "Boiler", rest: "Rest of the home",
    quality: "How good the forecast was", qualityBody: "Average difference per day, a day ahead",
    qualityDays: "over {days} days", qualityDay: "over 1 day", of: "of {energy}",
    late: "The last reading is from {time}. Check whether your meters still work.",
    learning: "Wattide is still getting to know your use. The forecast is rough in the first days.",
    table: "Figures per hour", time: "Time", weather: "Weather data by Open-Meteo.com (CC BY 4.0)", made: "Calculated at {time}",
    chart: "Solar and use per quarter of an hour, measured and expected. Read the values with the arrow keys.", error: "That didn't work. Try again.",
  },
};

const ICONS = { washing_machine: "mdi:washing-machine", dryer: "mdi:tumble-dryer", dishwasher: "mdi:dishwasher", car: "mdi:car-electric", other: "mdi:power-plug" };
const PARTS = ["heat_pump", "boiler"];
const SETTINGS = "/config/integrations/integration/wattide";
const SLOT = 900;
const HOUR = 3600;
const LATE = 2 * HOUR;
/** Waiting for tomorrow is worth it when it saves this much (kWh). */
const WORTH_WAITING = 0.2;
/** Smaller amounts (€) are not worth reading. */
const WORTH_NAMING = 0.05;

const STYLE = `
:host { display: block; min-height: 100%; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif); font-size: 14px; line-height: 1.45; -webkit-font-smoothing: antialiased;
  --sun: var(--energy-solar-color, #ff9800); --home: #4a90d9; --run: #14919b; --card: var(--ha-card-background, var(--card-background-color, #fff));
  --muted: var(--secondary-text-color); --line: var(--divider-color); --round: var(--ha-card-border-radius, 12px); }
:host { --on: #fff; }
:host([dark]) { --home: #5ba3ec; --run: #45c1ca; --on: #04252a; }
[hidden] { display: none; }
* { box-sizing: border-box; }
.bar { position: sticky; top: 0; z-index: 3; display: flex; align-items: center; height: var(--header-height, 56px); padding: 0 12px;
  background: var(--app-header-background-color, var(--primary-background-color)); color: var(--app-header-text-color, inherit);
  border-bottom: var(--app-header-border-bottom, 1px solid var(--line)); font-size: 20px; }
.bar span { flex: 1; padding: 0 12px; }
.icon { display: inline-flex; padding: 12px; border-radius: 50%; color: inherit; }
main { max-width: 1120px; margin: 0 auto; padding: 32px 24px 48px; display: flex; flex-direction: column; gap: 24px; }
h1 { margin: 0; font-size: clamp(28px, 4.6vw, 44px); line-height: 1.12; font-weight: 500; letter-spacing: -.02em; overflow-wrap: anywhere; text-wrap: balance; }
h2 { margin: 0; font-size: 16px; font-weight: 500; }
p { margin: 0; }
.hero { display: flex; flex-direction: column; gap: 10px; padding: 8px 0; }
.hero p { font-size: 17px; color: var(--muted); max-width: 76ch; text-wrap: pretty; }
.note { display: flex; gap: 10px; align-items: center; padding: 12px 16px; border-radius: var(--round); background: color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); }
.card { background: var(--card); border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--line)); border-radius: var(--round); padding: 20px; min-width: 0; }
.head { display: flex; flex-wrap: wrap; gap: 6px 20px; align-items: baseline; justify-content: space-between; margin-bottom: 14px; }
.keys { display: flex; flex-wrap: wrap; gap: 4px 16px; color: var(--muted); font-size: 13px; }
.key { display: inline-flex; align-items: center; gap: 7px; }
.key i { width: 16px; height: 0; border-top: 2.5px solid var(--c); border-radius: 2px; }
.key i.dash { width: 20px; height: 2px; border: 0; background: repeating-linear-gradient(90deg, var(--c) 0 4px, transparent 4px 8px); }
.key i.fill { height: 11px; border: 0; background: color-mix(in srgb, var(--c) 34%, transparent); border-radius: 3px; }
.key i.box { height: 11px; border: 1.5px solid var(--c); border-radius: 3px; }
.chart { position: relative; outline: none; touch-action: pan-y; }
.chart:focus-visible { box-shadow: 0 0 0 2px var(--primary-color); border-radius: 8px; }
svg { display: block; width: 100%; overflow: visible; font-family: inherit; }
svg text { fill: var(--muted); font-size: 12px; }
svg .strong { fill: var(--primary-text-color); font-weight: 500; }
svg .on { fill: var(--on); font-weight: 600; }
.tip { position: absolute; top: 0; pointer-events: none; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px;
  box-shadow: 0 6px 24px rgba(0,0,0,.18); font-size: 13px; min-width: 168px; z-index: 2; }
.tip b { display: block; font-weight: 500; margin-bottom: 4px; }
.tip div { display: flex; gap: 8px; justify-content: space-between; }
.num { font-variant-numeric: tabular-nums; }
.grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); }
.app { display: flex; flex-direction: column; gap: 16px; }
.name { display: flex; align-items: center; gap: 12px; font-size: 17px; font-weight: 500; overflow-wrap: anywhere; }
.name ha-icon { color: var(--run); --mdc-icon-size: 26px; flex: none; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; flex: 1; }
.two small, .muted { color: var(--muted); font-size: 13px; }
.when { font-size: 22px; font-weight: 500; line-height: 1.25; }
.when.soft { font-size: 17px; line-height: 27px; color: var(--muted); }
button { font: inherit; font-weight: 500; min-height: 40px; padding: 0 16px; border-radius: 20px; border: 1px solid var(--line); background: none; color: var(--primary-text-color); cursor: pointer; align-self: flex-start; }
button:hover { background: color-mix(in srgb, var(--primary-text-color) 6%, transparent); }
button[disabled] { opacity: .5; cursor: default; }
button:focus-visible, a:focus-visible, summary:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
a.go { display: inline-flex; align-items: center; min-height: 44px; padding: 0 22px; border-radius: 22px; background: var(--primary-color); color: var(--text-primary-color, #fff); text-decoration: none; font-weight: 500; align-self: flex-start; margin-top: 8px; }
.days { display: grid; gap: 28px 40px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); }
.day { display: flex; flex-direction: column; gap: 12px; }
.day > span { font-weight: 500; }
.row { display: grid; grid-template-columns: 76px 1fr auto; gap: 12px; align-items: center; }
.track { display: flex; gap: 2px; height: 14px; min-width: 3px; border-radius: 7px; overflow: hidden; }
.track i { min-width: 2px; }
.kwh { font-size: 16px; font-weight: 500; text-align: right; }
.under { grid-column: 2 / -1; margin-top: -8px; }
.trust { display: grid; gap: 16px 32px; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
.trust strong { display: block; font-size: 20px; font-weight: 500; }
footer { display: flex; flex-wrap: wrap; gap: 4px 24px; justify-content: space-between; color: var(--muted); font-size: 13px; }
details { color: var(--muted); }
summary { cursor: pointer; padding: 8px 0; }
.scroll { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; color: var(--primary-text-color); }
th, td { text-align: right; padding: 6px 8px; border-bottom: 1px solid var(--line); font-weight: 400; white-space: nowrap; }
th { color: var(--muted); font-size: 13px; }
th:first-child, td:first-child { text-align: left; padding-left: 0; }
@media (max-width: 600px) { main { padding: 20px 12px 32px; gap: 16px; } .card { padding: 16px 14px; } .hero { padding: 4px 4px 8px; } }
`;

/** Makes an element. Text always goes in as text, because people choose names themselves. */
function el(tag, props = {}, ...children) {
  const made = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith("on")) made.addEventListener(key.slice(2), value);
    else if (key === "style") for (const [name, to] of Object.entries(value)) made.style.setProperty(name, to);
    else made.setAttribute(key, value === true ? "" : value);
  }
  made.append(...children.flat().filter((child) => child !== null && child !== undefined && child !== false && child !== ""));
  return made;
}

function draw(tag, props = {}, ...children) {
  const made = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(props)) if (value !== undefined && value !== null) made.setAttribute(key, value);
  made.append(...children.flat());
  return made;
}

/** Only when the time matters. On a dark day a precise time would suggest more than we know. */
const matters = (a) => !!a && a.start !== undefined && !["low_solar", "any_time", "no_window", "running"].includes(a.reason);
const isRunning = (a) => !!a && a.reason === "running";
const usesFree = (a) => a.grid - a.paid >= 0.05;
const allFree = (a) => usesFree(a) && a.paid < 0.005;
/** Cheap power is why, and not the sun or free hours. */
const isCheap = (a) => a.reason === "cheaper" || (a.reason === "start_now" && a.share < 0.1 && a.cost !== undefined && !usesFree(a));
/** Changing prices, of which none are known now. */
const lacksPrices = ({ appliances, source }) => source !== "none" && appliances.length > 0 && appliances.every(({ today, tomorrow }) => !today && !tomorrow);
/** With one price all day a line adds nothing. */
const pricesDiffer = ({ points }) => new Set(points.map((p) => p.price).filter((price) => price !== undefined && price !== null)).size > 1;
const add = (sum, more) => sum + more;

/** Tomorrow is clearly better, and nothing today depends on it. */
function better(item, all) {
  const { today, tomorrow } = item;
  if (!today || today.follows_run || matters(today) || isRunning(today) || !matters(tomorrow)) return false;
  // Wet laundry can't wait for the dryer until tomorrow, so what belongs together waits together.
  const pair = all.filter((other) => other !== item && (other.after === item.id || other.id === item.after));
  if (pair.some((other) => matters(other.today) || isRunning(other.today))) return false;
  return today.reason === "no_window" || (today.cost !== undefined && tomorrow.cost !== undefined ? today.cost - tomorrow.cost >= WORTH_NAMING : today.paid - tomorrow.paid >= WORTH_WAITING);
}

/** A smooth line through the points that never goes above or below them. */
function curve(points) {
  if (!points.length) return "";
  const n = points.length;
  const slope = points.slice(1).map(([x, y], i) => (y - points[i][1]) / (x - points[i][0]));
  const tangent = points.map((_, i) => {
    if (i === 0) return slope[0] ?? 0;
    if (i === n - 1) return slope[n - 2];
    const [a, b] = [slope[i - 1], slope[i]];
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  });
  let path = `M${points[0][0].toFixed(1)},${points[0][1].toFixed(1)}`;
  for (let i = 1; i < n; i++) {
    const [x0, y0] = points[i - 1];
    const [x1, y1] = points[i];
    const third = (x1 - x0) / 3;
    path += `C${(x0 + third).toFixed(1)},${(y0 + tangent[i - 1] * third).toFixed(1)} ${(x1 - third).toFixed(1)},${(y1 - tangent[i] * third).toFixed(1)} ${x1.toFixed(1)},${y1.toFixed(1)}`;
  }
  return path;
}

/** Pieces without a gap. Where a reading is missing the line stops. */
function pieces(points, of) {
  const found = [];
  let before = null;
  for (const p of points) {
    const value = of(p);
    if (value === null || value === undefined) { before = null; continue; }
    if (before === null || p.ts - before > SLOT) found.push([]);
    found.at(-1).push([p.ts, value]);
    before = p.ts;
  }
  return found;
}

function axis(highest) {
  const top = Math.max(highest, 400);
  const size = 10 ** Math.floor(Math.log10(top) - 1);
  const step = [1, 2, 5, 10, 20, 50].map((n) => n * size).find((n) => top / n <= 4);
  return Array.from({ length: Math.ceil(top / step) + 1 }, (_, i) => i * step);
}

class WattidePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._at = null;
    this._busy = new Set();
  }

  set hass(hass) {
    const first = !this._hass;
    const changed = this._hass?.language !== hass.language || this._hass?.themes?.darkMode !== hass.themes?.darkMode;
    this._hass = hass;
    this.toggleAttribute("dark", !!hass.themes?.darkMode);
    if (this._menu) this._menu.hass = hass;
    if (first) this._load();
    else if (changed) this._render();
  }

  set narrow(narrow) {
    this._narrow = narrow;
    if (this._menu) this._menu.narrow = narrow;
  }

  connectedCallback() {
    this._timer = setInterval(() => this._load(), 60_000);
    this._visible = () => { if (!document.hidden) this._load(); };
    document.addEventListener("visibilitychange", this._visible);
    this._sizes = new ResizeObserver(([entry]) => {
      const width = Math.round(entry.contentRect.width);
      if (width && width !== this._width) { this._width = width; this._drawChart(); }
    });
    if (this._hass) this._load();
    this._render();
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    document.removeEventListener("visibilitychange", this._visible);
    this._sizes.disconnect();
  }

  async _load() {
    if (!this._hass) return;
    try {
      this._data = await this._hass.callWS({ type: "wattide/page" });
      this._failed = false;
    } catch {
      this._failed = true; // what is on the screen stays there
    }
    this._render();
  }

  async _tell(item, started) {
    this._busy.add(item.id);
    this._error = null;
    this._render();
    try {
      await this._hass.callWS({ type: "wattide/started", appliance: item.id, started });
    } catch {
      this._error = item.id;
    }
    this._busy.delete(item.id);
    await this._load();
  }

  // ------------------------------------------------------------------ words and figures

  _t(key, values = {}) {
    const texts = TEXTS[this._hass?.language?.split("-")[0]] ?? TEXTS.en;
    return texts[key].replace(/\{(\w+)\}/g, (_, name) => values[name] ?? "");
  }

  _format(options) {
    return new Intl.DateTimeFormat(this._hass.language, { timeZone: this._hass.config.time_zone, ...options });
  }

  _time(ts) {
    return this._format({ hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(ts * 1000);
  }

  _number(value, digits) {
    return new Intl.NumberFormat(this._hass.language, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
  }

  _kwh(value) { return `${this._number(value, 1)} kWh`; }
  _power(watts) { return watts === null || watts === undefined ? "–" : watts < 1000 ? `${Math.round(watts)} W` : `${this._number(watts / 1000, 1)} kW`; }
  _money(euros, digits = 2) { return new Intl.NumberFormat(this._hass.language, { style: "currency", currency: "EUR", minimumFractionDigits: digits, maximumFractionDigits: digits }).format(euros); }
  _share(share) { return new Intl.NumberFormat(this._hass.language, { style: "percent", maximumFractionDigits: 0 }).format(share); }
  _names(names) { return new Intl.ListFormat(this._hass.language).format(names); }

  /** Names in the middle of a sentence. */
  _sentence(text) { return text.charAt(0).toUpperCase() + text.slice(1); }

  // ------------------------------------------------------------------ the page

  _render() {
    if (!this._hass) return;
    const open = this.shadowRoot.querySelector("details")?.open;
    const focus = this.shadowRoot.activeElement?.dataset?.key;
    if (!this._menu) {
      this._menu = el("ha-menu-button");
      this._menu.hass = this._hass;
      this._menu.narrow = this._narrow;
    }
    const bar = el("div", { class: "bar" }, this._menu, el("span", {}, "Wattide"),
      this._hass.user?.is_admin && this._link({ class: "icon", href: SETTINGS, title: this._t("settings"), "aria-label": this._t("settings") }, el("ha-icon", { icon: "mdi:cog" })));
    const main = el("main", {}, this._data ? this._page(this._data) : el("p", { class: "muted", role: "status" }, this._t(this._failed ? "failed" : "loading")));
    this.shadowRoot.replaceChildren(el("style", {}, STYLE), bar, main);
    if (open) this.shadowRoot.querySelector("details").open = true;
    if (focus) this.shadowRoot.querySelector(`[data-key="${CSS.escape(focus)}"]`)?.focus({ preventScroll: true });
    this._sizes?.disconnect();
    const box = this.shadowRoot.querySelector(".chart");
    if (box) { this._drawChart(); this._sizes?.observe(box); }
  }

  /** Links inside Home Assistant go without loading everything again. */
  _link(props, ...children) {
    return el("a", { ...props, onclick: (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey) return;
      event.preventDefault();
      history.pushState(null, "", props.href);
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    } }, ...children);
  }

  _page(data) {
    const some = data.appliances.length > 0;
    return [
      this._hero(data),
      ...this._notes(data),
      el("section", { class: "card" }, el("div", { class: "head" }, el("h2", {}, this._t(some ? "moments" : "course")), this._keys(data)),
        el("div", { class: "chart", tabindex: "0", role: "img", "aria-label": this._t("chart"), "data-key": "chart",
          onpointermove: (e) => this._point(e), onpointerdown: (e) => this._point(e), onpointerleave: () => this._read(null),
          onkeydown: (e) => this._key(e), onblur: () => this._read(null) })),
      some && el("section", { class: "grid", "aria-label": this._t("moments") }, data.appliances.map((item) => this._appliance(item, data))),
      this._energy(data),
      this._quality(data),
      this._table(data),
      el("footer", {}, el("span", {}, this._t("made", { time: this._time(data.made) })), el("span", {}, this._t("weather"))),
    ].filter(Boolean);
  }

  _notes(data) {
    const note = (icon, text) => el("div", { class: "note", role: "status" }, el("ha-icon", { icon }), el("span", {}, text));
    const { last_reading: last, now } = data;
    return [
      last !== null && now - last > LATE && note("mdi:alert-outline", this._t("late", { time: this._format({ weekday: "long", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(last * 1000) })),
      (last === null || !data.use_learned) && note("mdi:school-outline", this._t("learning")),
    ].filter(Boolean);
  }

  /** The answer in one sentence: what to do first, or that it doesn't matter. */
  _hero(data) {
    const say = (title, ...body) => el("header", { class: "hero" }, el("h1", {}, title), body.filter(Boolean).length > 0 && el("p", {}, body.filter(Boolean).join(" ")));
    const { appliances: all, now, source } = data;
    if (!all.length) {
      const hero = say(this._t("add"), this._t("addBody"));
      if (this._hass.user?.is_admin) hero.append(this._link({ class: "go", href: SETTINGS }, this._t("addAction")));
      return hero;
    }
    const runs = all.filter(({ today }) => isRunning(today));
    const moments = [
      ...all.filter(({ today }) => matters(today)).map((item) => ({ item, advice: item.today, day: 0 })),
      ...all.filter((item) => !runs.includes(item) && matters(item.tomorrow)).map((item) => ({ item, advice: item.tomorrow, day: 1 })),
    ].sort((a, b) => a.day - b.day || a.advice.start - b.advice.start);
    const [best] = moments;
    if (!best) {
      if (runs[0]) return say(this._t("running", { name: runs[0].name, time: this._time(runs[0].today.end) }));
      if (lacksPrices(data)) return say(this._t("noPrices"), this._t("noPricesBody"));
      if (source === "none" && data.panels) return say(this._t("noSun"), this._t("noSunBody"));
      if (all.every(({ today, tomorrow }) => today?.start === undefined && tomorrow?.start === undefined)) return say(this._t("nothing"), this._t("nothingBody"));
      return say(this._t("any"), this._t(data.panels && all.some(({ today, tomorrow }) => [today, tomorrow].some((a) => a?.reason === "low_solar")) ? "anyBody" : "anySame"));
    }
    const same = moments.filter(({ advice, day }) => day === best.day && advice.start === best.advice.start);
    const { advice, day } = best;
    const soon = day === 0 && advice.start - now < SLOT;
    const name = this._names(same.map(({ item }) => item.name));
    const until = Math.min(...same.map((one) => one.advice.latest));
    return say(
      this._sentence(this._t(soon ? (same.length > 1 ? "heroNowMore" : "heroNow") : day ? "heroTomorrow" : "hero", { name, time: this._time(advice.start) })),
      until - advice.start >= SLOT && this._t("until", { time: this._time(until) }),
      same.every((one) => allFree(one.advice)) ? this._t("free")
        : same.length > 1 || advice.reason === "before_next" ? null
        : isCheap(advice) ? this._t("cheaper") : usesFree(advice) ? this._t("partly") : this._t("share", { share: this._share(advice.share) }),
      same.length === 1 && advice.saves >= WORTH_NAMING && this._t("savesBody", { money: this._money(advice.saves) }),
    );
  }

  _appliance(item, data) {
    const waits = better(item, data.appliances);
    const running = isRunning(item.today);
    const key = running ? "undo" : "started";
    return el("article", { class: "card app" },
      el("div", { class: "name" }, el("ha-icon", { icon: ICONS[item.kind] ?? ICONS.other }), item.name),
      el("div", { class: "two" },
        el("div", {}, el("small", {}, this._t("today")), this._when(item, item.today, data, waits)),
        el("div", {}, el("small", {}, this._t("tomorrow")), this._when(item, item.tomorrow, data, false))),
      el("button", { "data-key": item.id, disabled: this._busy.has(item.id), "aria-label": this._t(`${key}Of`, { name: item.name }), onclick: () => this._tell(item, !running) }, this._t(key)),
      this._error === item.id && el("p", { class: "muted", role: "alert" }, this._t("error")));
  }

  /** A time, or that any time will do, with the reason in a few words. */
  _when(item, advice, data, waits) {
    const say = (soft, answer, ...why) => [el("div", { class: `when num${soft ? " soft" : ""}` }, answer), ...why.filter(Boolean).map((text) => el("div", { class: "muted num" }, text))];
    if (!advice) return say(true, this._t("unknown"), lacksPrices(data) && this._t("whyPrices"));
    if (isRunning(advice)) return say(false, this._t("whenRuns"), this._t("untilTime", { time: this._time(advice.end) }));
    if (waits) return say(true, this._t("whenTomorrow"), this._t(isCheap(item.tomorrow) ? "whyCheaper" : usesFree(item.tomorrow) ? "whyTomorrowFree" : "whyTomorrowSolar"));
    if (advice.start === undefined) return say(true, this._t("whenNever"), this._t("whyWindow"));
    if (!matters(advice)) return say(true, this._t("whenAny"), this._t(advice.reason === "low_solar" && data.panels ? "whyDark" : "whySame"));
    const next = advice.reason === "before_next" && data.appliances.find(({ after }) => after === item.id);
    return say(false, advice.start - data.now < SLOT ? this._t("whenNow") : this._time(advice.start),
      advice.latest - advice.start >= SLOT && this._t("latest", { time: this._time(advice.latest) }),
      next ? this._t("whyNext", { name: next.name }) : this._t(isCheap(advice) ? "whyCheaper" : allFree(advice) ? "whyFree" : usesFree(advice) ? "whyPartly" : "whySolar", { share: this._share(advice.share) }),
      advice.saves >= WORTH_NAMING && this._t("saves", { money: this._money(advice.saves) }));
  }

  _energy({ days, panels }) {
    if (!days.some((day) => day.complete)) return null;
    const most = Math.max(...days.flatMap((day) => [day.use, day.solar]), 0.1);
    const track = (total, parts) => el("div", { class: "track", style: { width: `${(total / most) * 100}%` } },
      parts.filter(([kwh]) => kwh > 0.005).map(([kwh, color]) => el("i", { style: { flex: `${kwh} 0 0`, background: color } })));
    const faint = (color, percent) => `color-mix(in srgb, ${color} ${percent}%, transparent)`;
    return el("section", { class: "card" }, el("div", { class: "head" }, el("h2", {}, this._t("energy"))),
      el("div", { class: "days" }, days.map((day, i) => {
        if (!day.complete) return null;
        const parts = PARTS.filter((kind) => day.parts[kind] > 0.05).map((kind, n) => [kind, day.parts[kind], faint("var(--home)", 72 - n * 26)]);
        const rest = Math.max(day.use - parts.map(([, kwh]) => kwh).reduce(add, 0), 0);
        const sofar = (kwh) => i === 0 && kwh >= 0.05 && el("div", { class: "under muted num" }, this._t("ofWhich", { energy: this._kwh(kwh) }));
        return el("div", { class: "day" }, el("span", {}, this._t(i ? "tomorrow" : "today")),
          panels && el("div", { class: "row" }, el("span", {}, this._t("solar")), track(day.solar, [[day.solar_measured, "var(--sun)"], [day.solar - day.solar_measured, faint("var(--sun)", 50)]]),
            el("span", { class: "kwh num" }, this._kwh(day.solar)), sofar(day.solar_measured)),
          el("div", { class: "row" }, el("span", {}, this._t("use")), track(day.use, [[rest, "var(--home)"], ...parts.map(([, kwh, color]) => [kwh, color])]),
            el("span", { class: "kwh num" }, this._kwh(day.use)), sofar(day.use_measured),
            parts.length > 0 && el("div", { class: "under keys num", style: { "margin-top": "0" } },
              [["rest", rest, "var(--home)"], ...parts].map(([kind, kwh, color]) => el("span", { class: "key" }, el("i", { class: "box", style: { background: color, "border-color": "transparent", width: "11px" } }), `${this._t(kind)} ${this._number(kwh, 1)}`)))));
      })));
  }

  _quality({ quality }) {
    const known = ["solar", "use", ...PARTS].filter((of) => quality[of]);
    if (!known.length) return null;
    return el("section", { class: "card" }, el("div", { class: "head" }, el("h2", {}, this._t("quality")), el("span", { class: "muted" }, this._t("qualityBody"))),
      el("div", { class: "trust num" }, known.map((of) => {
        const { days, error, measured } = quality[of];
        return el("div", {}, el("span", { class: "muted" }, this._t(of)), el("strong", {}, this._kwh(error)),
          el("span", { class: "muted" }, `${this._t("of", { energy: this._kwh(measured) })}, ${this._t(days === 1 ? "qualityDay" : "qualityDays", { days })}`));
      })));
  }

  _table({ points, now, panels }) {
    const columns = panels ? ["solar", "use"] : ["use"];
    const priced = pricesDiffer(this._data);
    const hours = new Map();
    for (const p of points) {
      const hour = Math.floor(p.ts / HOUR) * HOUR;
      if (hour >= now - 4 * HOUR) hours.set(hour, [...(hours.get(hour) ?? []), p]);
    }
    const mean = (list, of) => (list.some((p) => p[of] === null) ? null : list.map((p) => p[of]).reduce(add, 0) / list.length);
    return el("details", {}, el("summary", {}, this._t("table")), el("div", { class: "scroll" }, el("table", { class: "num" },
      el("thead", {}, el("tr", {}, ["time", ...columns].concat(priced ? ["price"] : []).map((key) => el("th", { scope: "col" }, this._t(key))), el("th"))),
      el("tbody", {}, [...hours].map(([hour, list]) => el("tr", {},
        el("td", {}, this._format({ weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(hour * 1000)),
        columns.map((of) => el("td", {}, this._power(mean(list, of)))), priced && el("td", {}, list.every((p) => p.price !== undefined) ? this._money(mean(list, "price")) : "–"),
        el("td", { class: "muted" }, this._t(list.every((p) => p.measured) ? "measured" : "expected"))))))));
  }

  // ------------------------------------------------------------------ the chart

  _keys({ points, appliances, now, panels }) {
    const key = (kind, color, text) => el("span", { class: "key" }, el("i", { class: kind, style: { "--c": color } }), text);
    const names = PARTS.filter((kind) => points.some((p) => p.parts[kind])).map((kind, i) => (i ? this._t(kind).toLowerCase() : this._t(kind)));
    return el("div", { class: "keys" },
      panels && key("", "var(--sun)", this._t("solar")), key("", "var(--home)", this._t("use")),
      points.some((p) => p.ts > now && p.solar > p.use) && key("fill", "var(--sun)", this._t("surplus")),
      names.length > 0 && key("fill", "var(--home)", this._t("auto", { names: this._names(names) })),
      appliances.some(({ free }) => free) && key("box", "var(--run)", this._t("freeHours")),
      key("dash", "var(--muted)", this._t("expected")));
  }

  _drawChart() {
    const box = this.shadowRoot.querySelector(".chart");
    const width = this._width ?? box?.clientWidth;
    if (!box || !width || !this._data) return;
    const { points, appliances, now, from, midnight, end } = this._data;
    const small = width < 620;
    const names = Math.max(0, ...appliances.map(({ name }) => Math.min(name.length, 22) * 7.4));
    const left = small ? (pricesDiffer(this._data) ? 52 : 44) : Math.max(60, names + 14), right = 6, lane = small ? 50 : 42, plot = small ? 190 : 250;
    const lanes = 26 + appliances.length * lane + (appliances.length ? 14 : 0);
    const strip = pricesDiffer(this._data) ? 64 : 0;
    const top = lanes + strip;
    const bottom = top + plot;
    const x = (ts) => left + ((ts - from) / (end - from)) * (width - left - right);
    const ticks = axis(Math.max(...points.flatMap((p) => [p.solar ?? 0, p.use ?? 0])));
    const y = (watts) => bottom - (watts / ticks.at(-1)) * (plot - 8);
    const svg = draw("svg", { height: bottom + 28, viewBox: `0 0 ${width} ${bottom + 28}`, "aria-hidden": "true" });
    this._scale = { x, y, top, bottom, left, right, width };

    svg.append(draw("defs", {},
      draw("linearGradient", { id: "sun", x1: 0, x2: 0, y1: 0, y2: 1 }, draw("stop", { offset: 0, "stop-color": "var(--sun)", "stop-opacity": .5 }), draw("stop", { offset: 1, "stop-color": "var(--sun)", "stop-opacity": .06 })),
      draw("clipPath", { id: "in" }, draw("rect", { x: left, y: 0, width: width - left - right, height: bottom + 2 }))));

    // Hours, days and power
    const step = [3, 6, 12].find((h) => ((end - from) / HOUR / h) * 52 < width - left) * HOUR;
    const text = (at, height, words, more = {}) => draw("text", { x: at, y: height, ...more }, words);
    for (let ts = Math.ceil(from / HOUR) * HOUR; ts < end; ts += HOUR) {
      const clock = this._time(ts);
      if (Number(clock.slice(0, 2)) * HOUR % step || clock.slice(3) !== "00") continue;
      if (x(ts) > left + 14 && x(ts) < width - 18) svg.append(text(x(ts), bottom + 20, clock, { "text-anchor": "middle" }));
    }
    for (const [i, watts] of ticks.entries()) {
      svg.append(draw("line", { x1: left, x2: width - right, y1: y(watts), y2: y(watts), stroke: "var(--line)" }));
      svg.append(text(left - 8, y(watts) + 4, `${this._number(watts / 1000, ticks[1] % 1000 ? 1 : 0)}${i === ticks.length - 1 ? " kW" : ""}`, { "text-anchor": "end" }));
    }
    svg.append(draw("line", { x1: x(midnight), x2: x(midnight), y1: 4, y2: bottom, stroke: "var(--line)" }));
    if (x(midnight) - x(now) > 80) svg.append(text(x(midnight) - 8, 14, this._t("today"), { "text-anchor": "end" }));
    svg.append(text(x(midnight) + 8, 14, this._t("tomorrow")));

    const inside = draw("g", { "clip-path": "url(#in)" });
    svg.append(inside);
    appliances.forEach((item, i) => this._lane(svg, inside, item, 26 + i * lane, { x, small, bottom, width: width - right }));

    if (strip) this._prices(svg, inside, lanes, { x, small, left, width: width - right });

    // Lines through the middle of each quarter
    const at = ([ts, watts]) => [x(ts + SLOT / 2), y(watts)];
    const area = (piece, low) => {
      const over = piece.map(at);
      const under = piece.map(([ts], n) => [over[n][0], y(low(ts))]).reverse();
      return `${curve(over)}L${curve(under).slice(1)}Z`;
    };
    const byTime = new Map(points.map((p) => [p.ts, p]));
    // The use of devices that nobody switches on
    const automatic = (p) => (Object.keys(p.parts).length ? Math.min(Object.values(p.parts).reduce(add, 0), p.use ?? Infinity) : null);
    for (const piece of pieces(points, automatic)) inside.append(draw("path", { d: area(piece, () => 0), fill: "var(--home)", opacity: .2 }));
    for (const piece of pieces(points, (p) => (p.solar === null || p.use === null ? null : Math.max(p.solar, p.use)))) {
      if (piece.some(([ts, watts]) => watts > byTime.get(ts).use)) inside.append(draw("path", { d: area(piece, (ts) => byTime.get(ts).use), fill: "url(#sun)" }));
    }
    for (const [of, color] of [["use", "var(--home)"], ["solar", "var(--sun)"]]) {
      const style = { fill: "none", stroke: color, "stroke-width": 2.5, "stroke-linejoin": "round", "stroke-linecap": "round" };
      for (const piece of pieces(points, (p) => (p.measured ? p[of] : null))) inside.append(draw("path", { d: curve(piece.map(at)), ...style }));
      // The dashed part starts where the readings end, so they touch.
      const last = points.findLastIndex((p) => p.measured);
      for (const piece of pieces(points.slice(Math.max(last, 0)), (p) => p[of])) inside.append(draw("path", { d: curve(piece.map(at)), ...style, "stroke-width": 2, "stroke-dasharray": "2 6" }));
    }

    svg.append(draw("line", { x1: x(now), x2: x(now), y1: 20, y2: bottom, stroke: "var(--primary-text-color)", "stroke-width": 1.5 }),
      text(x(now), 14, this._t("now"), { "text-anchor": "middle", class: "strong" }));
    this._cursor = draw("g");
    svg.append(this._cursor);
    this._tip = el("div", { class: "tip num", hidden: true });
    box.replaceChildren(svg, this._tip);
    if (this._at !== null) this._read(this._at);
  }

  /** What power costs, on its own scale above the chart. Dashed where the price is an estimate. */
  _prices(svg, inside, top, { x, small, left, width }) {
    const { points, prices_until: until, from, end } = this._data;
    const known = points.filter((p) => p.price !== undefined && p.price !== null);
    const shown = known.filter((p) => p.ts >= from && p.ts < end).map((p) => p.price);
    const [low, high] = [Math.min(...shown), Math.max(...shown)];
    const y = (price) => top + 40 - ((price - low) / (high - low || 1)) * 34;
    const text = (at, height, words, more) => draw("text", { x: at, y: height, "text-anchor": "end", ...more }, words);
    if (!small) svg.append(draw("text", { x: 0, y: top + 24, class: "strong" }, this._t("price")));
    svg.append(text(left - 8, y(high) + 4, this._money(high)), text(left - 8, y(low) + 4, this._money(low)));
    svg.append(draw("line", { x1: left, x2: width, y1: y(low), y2: y(low), stroke: "var(--line)" }));
    const line = (list, more) => {
      let path = "", before = null;
      for (const p of list) {
        path += `${before && p.ts - before.ts <= SLOT ? "L" : "M"}${x(p.ts).toFixed(1)},${y(p.price).toFixed(1)}H${x(p.ts + SLOT).toFixed(1)}`;
        before = p;
      }
      if (path) inside.append(draw("path", { d: path, fill: "none", stroke: "var(--primary-text-color)", "stroke-width": 1.75, "stroke-linejoin": "round", ...more }));
    };
    const sure = until ?? Infinity;
    line(known.filter((p) => p.ts < sure), {});
    line(known.filter((p) => p.ts >= sure), { "stroke-dasharray": "2 5", "stroke-linecap": "round" });
  }

  /** One appliance: its best moments, how far they can shift, and its free hours. */
  _lane(svg, inside, item, top, { x, small, bottom, width }) {
    const { now, end } = this._data;
    const high = 26, y = top + (small ? 18 : 6);
    const text = (at, words, more) => draw("text", { x: at, y: y + 17, ...more }, words);
    const bar = (from, to, more) => draw("rect", { x: x(from), y, width: Math.max(x(to) - x(from), 3), height: high, rx: 8, ...more });
    const runs = [item.today, item.tomorrow].filter((advice) => matters(advice) || isRunning(advice));
    for (const [a, b] of this._freeHours(item)) {
      if (b > now && a < end) inside.append(bar(Math.max(a, now), Math.min(b, end), { fill: "none", stroke: "var(--run)", "stroke-width": 1.2, "stroke-opacity": .6 }));
    }
    for (const run of runs) {
      const shift = run.latest ? run.latest - run.start : 0;
      inside.append(draw("rect", { x: x(run.start), y: y + high, width: Math.max(x(run.end) - x(run.start), 3), height: bottom - y - high, fill: "var(--run)", opacity: .055 }));
      if (shift) inside.append(bar(run.start, run.end + shift, { fill: "var(--run)", opacity: .25 }));
      inside.append(bar(run.start, run.end, { fill: "var(--run)" }));
      const words = isRunning(run) ? this._t("runs") : this._time(run.start);
      const room = x(run.end) - x(run.start);
      if (room > 44) inside.append(text(x(Math.max(run.start, now)) + 9, words, { class: "on" }));
      else inside.append(text(Math.min(x(run.end + shift) + 6, width - 34), words, { class: "strong" }));
    }
    const any = [item.today, item.tomorrow].some((advice) => ["low_solar", "any_time"].includes(advice?.reason));
    const name = item.name.length > 22 ? `${item.name.slice(0, 21)}…` : item.name;
    const label = small ? { x: x(now) + 8, y: top + 12 } : { x: 0, y: y + 17 };
    svg.append(draw("text", { ...label, class: "strong" }, name));
    if (!runs.length) svg.append(draw("text", { x: x(now) + 8, y: y + 17 }, this._t(any ? "anyMoment" : item.today || item.tomorrow ? "noMoment" : "unknown")));
  }

  _freeHours({ free }) {
    if (!free) return [];
    const { midnight, end } = this._data;
    const tomorrow = end - midnight; // 23 or 25 hours long when the clock changes
    const seconds = (clock) => { const [h, m] = clock.split(":").map(Number); return h * HOUR + m * 60; };
    const [from, to] = free.map(seconds);
    return [midnight - 2 * 24 * HOUR, midnight - 24 * HOUR, midnight, midnight + tomorrow].map((day) => [day + from, day + to + (to <= from ? 24 * HOUR : 0)]);
  }

  _point(event) {
    const box = event.currentTarget.getBoundingClientRect();
    const { left, right, width } = this._scale;
    const { from, end } = this._data;
    const share = (event.clientX - box.left - left) / (width - left - right);
    this._read(from + Math.min(Math.max(share, 0), 1) * (end - from));
  }

  _key(event) {
    const by = { ArrowLeft: -SLOT, ArrowRight: SLOT }[event.key];
    if (event.key === "Escape") this._read(null);
    if (!by) return;
    event.preventDefault();
    const { from, end, now } = this._data;
    this._read(Math.min(Math.max((this._at ?? now) + by, from), end - SLOT));
  }

  /** Shows the values at a moment. */
  _read(ts) {
    this._at = ts;
    if (!this._cursor) return;
    this._cursor.replaceChildren();
    const p = ts === null ? null : this._data.points.find((one) => one.ts <= ts && ts < one.ts + SLOT);
    this._tip.toggleAttribute("hidden", !p);
    if (!p) return;
    const { x, y, top, bottom, width } = this._scale;
    const at = x(p.ts + SLOT / 2);
    this._cursor.append(draw("line", { x1: at, x2: at, y1: top - 6, y2: bottom, stroke: "var(--muted)", "stroke-dasharray": "3 3" }));
    for (const [of, color] of [["use", "var(--home)"], ["solar", "var(--sun)"]]) {
      if (p[of] !== null) this._cursor.append(draw("circle", { cx: at, cy: y(p[of]), r: 4.5, fill: color, stroke: "var(--card)", "stroke-width": 2 }));
    }
    const row = (color, label, watts, kind = "") => el("div", {}, el("span", { class: "key" }, el("i", { class: kind, style: { "--c": color } }), label), el("span", {}, this._power(watts)));
    this._tip.replaceChildren(
      el("b", {}, `${this._time(p.ts)}–${this._time(p.ts + SLOT)}, ${this._t(p.measured ? "measured" : "expected")}`),
      ...(this._data.panels ? [row("var(--sun)", this._t("solar"), p.solar)] : []), row("var(--home)", this._t("use"), p.use),
      ...PARTS.filter((kind) => p.parts[kind] !== undefined).map((kind) => row("var(--home)", this._t(kind), p.parts[kind], "fill")),
      ...(pricesDiffer(this._data) && p.price !== undefined ? [el("div", {}, el("span", {}, this._t("price")), el("span", {}, this._money(p.price)))] : []));
    const wide = this._tip.offsetWidth;
    this._tip.style.left = `${at + 14 + wide > width ? Math.max(at - 14 - wide, 0) : at + 14}px`;
    this._tip.style.top = `${top}px`;
  }
}

if (!customElements.get("wattide-panel")) customElements.define("wattide-panel", WattidePanel);
