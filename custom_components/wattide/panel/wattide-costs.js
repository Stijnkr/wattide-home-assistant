/* What contracts and a home battery would have cost. Part of the page of Wattide, and loads nothing either. */

const TEXTS = {
  nl: {
    contracts: "Vast of dynamisch contract", battery: "Loont een thuisbatterij?",
    loading: "Je kosten worden berekend…", failed: "De kosten zijn nu niet te berekenen. Herlaad de pagina om het nog eens te proberen.",
    no_prices: "De stroomprijzen van het afgelopen jaar zijn nu niet op te halen. Wattide probeert het vanzelf opnieuw.",
    no_readings: "Er zijn nog geen metingen van je stroommeter om mee te rekenen.", few_days: "Er zijn nog te weinig metingen. Na vier weken zie je hier de vergelijking.",
    more: "Dynamisch was {money} duurder geweest", less: "Dynamisch was {money} goedkoper geweest", same: "Vast en dynamisch kosten bij jou ongeveer evenveel",
    unknown: "Dynamisch is goedkoper als je nu meer dan {price} per kWh betaalt", isDynamic: "Een vast contract is goedkoper onder {price} per kWh",
    over: "Berekend met wat je zelf verbruikte in de afgelopen {days} dagen: {bought} van het net en {returned} teruggeleverd.",
    part: "Er ontbreekt nog een deel van het jaar, dus dit kan nog veranderen.",
    own: "Jouw contract", dynamic: "Dynamisch", perMonth: "Kosten per maand", month: "Maand",
    price: "Je prijs per kWh (€)", feedIn: "Wat je krijgt voor teruglevering per kWh (€)", save: "Bewaren", saving: "Bewaren…",
    formHelp: "Inclusief btw en energiebelasting. Trek terugleverkosten af van wat je krijgt. Weet je dat bedrag niet, laat het dan leeg.",
    wrong: "Vul een prijs in tussen 0 en 2 euro, zoals 0,30.", error: "Bewaren lukte niet. Probeer het nog eens.",
    free: "Je gratis uren zijn niet meegerekend, en dat is in het voordeel van je huidige contract. Een beurt van {names} in die uren bespaart {money}.",
    freeUnknown: "Je gratis uren zijn niet meegerekend. Die zijn in het voordeel van je huidige contract.",
    rules: "Zonder salderen, zoals vanaf 1 januari 2027. Dynamisch is de beursprijs met btw plus {surcharge} per kWh voor belasting en leverancier. Vaste kosten per maand tellen niet mee, en wat je kunt verschuiven naar goedkope uren ook niet.",
    assumed: "Voor teruglevering is {price} per kWh aangenomen.",
    noBattery: "Een thuisbatterij verdient zich bij jou nu niet terug", maybeBattery: "Een thuisbatterij loont bij jou alleen als hij goedkoop is", yesBattery: "Een thuisbatterij kan zich bij jou terugverdienen",
    noBatteryDynamic: "Ook met een dynamisch contract verdient een thuisbatterij zich niet terug", maybeBatteryDynamic: "Met een dynamisch contract loont een thuisbatterij alleen als hij goedkoop is", yesBatteryDynamic: "Met een dynamisch contract kan een thuisbatterij zich terugverdienen",
    at: "Betaal voor {size} hooguit {money}. Dan heb je hem in {years} jaar terug.", atDynamic: "Met een dynamisch contract is dat hooguit {money} voor {size}.",
    size: "Batterij", cost: "Kost ongeveer", nowSaves: "Met jouw contract", dynamicSaves: "Met dynamisch", year: "{money} per jaar", back: "terug in {years} jaar", long: "terug in meer dan 30 jaar", never: "niet terug te verdienen",
    batteryRules: "Bij jouw contract bewaart de batterij alleen zonnestroom die over is. Bij dynamisch handelt hij ook op de prijs, en is dit het hoogst haalbare: in het echt is het minder. Slijtage telt niet mee. De batterijprijzen zijn richtprijzen van december 2026, met btw en installatie. De laagste prijs is bij 2,5 en 5 kWh voor een model met stekker.",
    waitYear: "Voor advies over een thuisbatterij is bijna een jaar aan metingen nodig. Nu zijn het er {days} dagen.",
  },
  en: {
    contracts: "Fixed or dynamic contract", battery: "Is a home battery worth it?",
    loading: "Calculating your costs…", failed: "The costs can't be calculated now. Load the page again to retry.",
    no_prices: "The prices of the past year can't be fetched now. Wattide tries again by itself.",
    no_readings: "There are no readings of your power meter yet.", few_days: "There are too few readings yet. After four weeks this shows the comparison.",
    more: "Dynamic would have been {money} more", less: "Dynamic would have been {money} less", same: "Fixed and dynamic cost you about the same",
    unknown: "Dynamic is cheaper if you now pay more than {price} per kWh", isDynamic: "A fixed contract is cheaper below {price} per kWh",
    over: "Calculated with your own use over the past {days} days: {bought} from the grid and {returned} fed in.",
    part: "Part of the year is still missing, so this can change.",
    own: "Your contract", dynamic: "Dynamic", perMonth: "Costs per month", month: "Month",
    price: "Your price per kWh (€)", feedIn: "What you get per kWh fed in (€)", save: "Save", saving: "Saving…",
    formHelp: "With VAT and energy tax. Take feed-in costs off what you get. If you don't know that amount, leave it empty.",
    wrong: "Fill in a price between 0 and 2 euros, such as 0.30.", error: "Saving didn't work. Try again.",
    free: "Your free hours are not counted, which is in favour of your current contract. A turn of {names} in those hours saves {money}.",
    freeUnknown: "Your free hours are not counted. They are in favour of your current contract.",
    rules: "Without net metering, as from 1 January 2027. Dynamic is the exchange price with VAT plus {surcharge} per kWh for tax and supplier. Fixed costs per month are not counted, nor what you could move to cheap hours.",
    assumed: "For power fed in, {price} per kWh was assumed.",
    noBattery: "A home battery doesn't earn itself back for you now", maybeBattery: "A home battery is only worth it for you if it is cheap", yesBattery: "A home battery can earn itself back for you",
    noBatteryDynamic: "Even with a dynamic contract a home battery doesn't earn itself back", maybeBatteryDynamic: "With a dynamic contract a home battery is only worth it if it is cheap", yesBatteryDynamic: "With a dynamic contract a home battery can earn itself back",
    at: "Pay at most {money} for {size}. Then you have it back in {years} years.", atDynamic: "With a dynamic contract that is at most {money} for {size}.",
    size: "Battery", cost: "Costs about", nowSaves: "With your contract", dynamicSaves: "With dynamic", year: "{money} a year", back: "back in {years} years", long: "back in more than 30 years", never: "never earned back",
    batteryRules: "With your contract the battery only keeps solar power that is left over. With dynamic it also trades on the price, and this is the most it can reach: in practice it is less. Wear is not counted. Battery prices are indications of December 2026, with VAT and installation. The lowest price for 2.5 and 5 kWh is for a model with a plug.",
    waitYear: "Advice on a home battery needs almost a year of readings. Now there are {days} days.",
  },
};

const STYLE = `
:host { display: flex; flex-direction: column; gap: inherit; }
* { box-sizing: border-box; }
[hidden] { display: none; }
.card { background: var(--card); border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--line)); border-radius: var(--round); padding: 20px; min-width: 0; display: flex; flex-direction: column; gap: 14px; }
h2 { margin: 0; font-size: 16px; font-weight: 500; }
h3 { margin: 0; font-size: 14px; font-weight: 500; }
p { margin: 0; max-width: 80ch; text-wrap: pretty; }
.say { font-size: 22px; line-height: 1.25; font-weight: 500; }
.muted { color: var(--muted); font-size: 13px; }
.num { font-variant-numeric: tabular-nums; }
.pair { display: flex; flex-wrap: wrap; gap: 12px 40px; }
.pair strong { display: block; font-size: 20px; font-weight: 500; }
.key { display: inline-flex; align-items: center; gap: 7px; color: var(--muted); font-size: 13px; }
.key i { width: 11px; height: 11px; border-radius: 3px; background: var(--c); }
form { display: flex; flex-wrap: wrap; gap: 12px 16px; align-items: flex-end; }
label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--muted); }
input { font: inherit; font-size: 16px; min-height: 40px; width: 160px; padding: 0 12px; border-radius: 8px; border: 1px solid var(--line); background: none; color: var(--primary-text-color); }
button { font: inherit; font-weight: 500; min-height: 40px; padding: 0 18px; border-radius: 20px; border: 1px solid var(--line); background: none; color: var(--primary-text-color); cursor: pointer; }
button[disabled] { opacity: .5; cursor: default; }
input:focus-visible, button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.months { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; }
.month { display: flex; flex-direction: column; gap: 6px; text-align: center; font-size: 12px; color: var(--muted); min-width: 0; }
.bars { display: flex; gap: 2px; justify-content: center; height: 130px; position: relative; }
.bars i { position: absolute; width: min(42%, 16px); border-radius: 3px; background: var(--c); }
.bars i:first-child { right: calc(50% + 1px); }
.bars i:last-child { left: calc(50% + 1px); }
.bars i:only-child { left: 50%; right: auto; transform: translateX(-50%); }
.scroll { overflow-x: auto; }
p:empty { display: none; }
table { width: 100%; border-collapse: collapse; color: var(--primary-text-color); }
th, td { text-align: left; padding: 10px 16px 10px 0; border-bottom: 1px solid var(--line); font-weight: 400; vertical-align: top; }
tr:last-child td { border-bottom: 0; }
th { color: var(--muted); font-size: 13px; }
td small { display: block; color: var(--muted); font-size: 13px; }
@media (max-width: 600px) { .card { padding: 16px 14px; } .say { font-size: 19px; } .month { font-size: 11px; } .months { gap: 2px; } th, td { padding-right: 10px; } }
`;

/** Contracts that differ less than this are as good. */
const SAME_SHARE = 0.02;
const RELOAD = 15 * 60_000;

/** Makes an element. Text always goes in as text. */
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

class WattideCosts extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
  }

  set hass(hass) {
    const changed = this._hass?.language !== hass.language;
    this._hass = hass;
    if (changed) this._render();
    // The page gives this often. The figures change once a day.
    if (!this._busy && Date.now() - (this._asked ?? 0) > RELOAD) this._load();
  }

  /** The page draws itself again every minute, which must not disturb someone who is typing. */
  get typing() { return this.shadowRoot.activeElement; }

  async _load() {
    this._busy = true;
    this._asked = Date.now();
    try {
      const data = await this._hass.callWS({ type: "wattide/costs" });
      const same = JSON.stringify(data) === JSON.stringify(this._data);
      this._data = data;
      if (same && !this._failed) return;
      this._failed = false;
    } catch {
      this._failed = !this._data;
    } finally {
      this._busy = false;
    }
    this._render();
  }

  async _save(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const [price, feedIn] = ["price", "feed_in"].map((name) => form.elements[name].value.trim().replace(",", "."));
    const fits = (text, low) => text !== "" && Number(text) >= low && Number(text) <= 2;
    const say = form.querySelector("[role=alert]");
    if (!fits(price, 0.01) || (feedIn && !fits(feedIn, -1))) { say.textContent = this._t("wrong"); return; }
    const button = form.querySelector("button");
    say.textContent = "";
    button.disabled = true;
    button.textContent = this._t("saving");
    try {
      await this._hass.callWS({ type: "wattide/contract", price: Number(price), ...(feedIn && { feed_in: Number(feedIn) }) });
      // Wattide loads again with the new price, and doesn't answer until then.
      for (let i = 0; i < 10 && !this._data?.own; i++) {
        await new Promise((done) => setTimeout(done, 1500));
        await this._load();
      }
      if (this._data?.own) return;
    } catch { /* said below */ }
    say.textContent = this._t("error");
    button.disabled = false;
    button.textContent = this._t("save");
  }

  // ------------------------------------------------------------------ words and figures

  _t(key, values = {}) {
    const texts = TEXTS[this._hass?.language?.split("-")[0]] ?? TEXTS.en;
    return texts[key].replace(/\{(\w+)\}/g, (_, name) => values[name] ?? "");
  }

  _number(value, digits) { return new Intl.NumberFormat(this._hass.language, { maximumFractionDigits: digits }).format(value); }
  _money(euros, digits = 0) { return new Intl.NumberFormat(this._hass.language, { style: "currency", currency: "EUR", minimumFractionDigits: digits, maximumFractionDigits: digits }).format(euros); }
  _kwh(value) { return `${this._number(value, value < 20 ? 1 : 0)} kWh`; }
  _names(names) { return new Intl.ListFormat(this._hass.language, { type: "disjunction" }).format(names); }

  // ------------------------------------------------------------------ the cards

  _render() {
    if (!this._hass) return;
    const data = this._data;
    const card = (title, ...body) => el("section", { class: "card" }, el("h2", {}, this._t(title)), ...body);
    const wait = data?.problem ?? (this._failed ? "failed" : "loading");
    const cards = data && !data.problem
      ? [card("contracts", ...this._contracts(data)), this._battery(data, card)]
      : [card("contracts", el("p", { class: "muted", role: "status" }, this._t(wait)))];
    this.shadowRoot.replaceChildren(el("style", {}, STYLE), ...cards.filter(Boolean));
  }

  _contracts(data) {
    const { own, dynamic, days, contract } = data;
    const price = this._money(data.even_price ?? 0, 2);
    const differs = own === null ? 0 : dynamic - own;
    const title = contract === "dynamic" ? this._t("isDynamic", { price })
      : own === null ? this._t("unknown", { price })
      : Math.abs(differs) < SAME_SHARE * Math.abs(own) ? this._t("same")
      : this._t(differs > 0 ? "more" : "less", { money: this._money(Math.abs(differs)) });
    const figure = (of, color, euros) => el("div", {}, el("span", { class: "key" }, el("i", { style: { "--c": color } }), this._t(of)), el("strong", {}, this._money(euros)));
    return [
      el("p", { class: "say" }, title),
      el("p", {}, this._t("over", { days, bought: this._kwh(data.bought), returned: this._kwh(data.returned) }), !data.whole_year && ` ${this._t("part")}`),
      own === null && contract === "fixed" && this._hass.user?.is_admin && this._form(),
      el("div", { class: "pair num" }, own !== null && figure("own", "var(--home)", own), figure(contract === "dynamic" ? "own" : "dynamic", "var(--run)", dynamic)),
      ...this._months(data),
      el("p", { class: "muted" }, [
        this._free(data), this._t("rules", { surcharge: this._money(data.surcharge, 2) }),
        contract !== "dynamic" && data.feed_in_assumed && data.returned >= 1 && this._t("assumed", { price: this._money(data.feed_in, 2) }),
      ].filter(Boolean).join(" ")),
    ].filter(Boolean);
  }

  _free({ free, price, contract }) {
    if (!free.length || contract === "dynamic") return "";
    if (price === null) return this._t("freeUnknown");
    const amounts = free.map(({ kwh }) => kwh * price);
    const [low, high] = [Math.min(...amounts), Math.max(...amounts)].map((euros) => this._money(euros, 2));
    return this._t("free", { names: this._names(free.map(({ name }) => name)), money: low === high ? low : `${low}–${high}` });
  }

  _form() {
    const field = (name, words) => el("label", {}, this._t(words), el("input", { name, inputmode: "decimal", autocomplete: "off" }));
    return el("form", { onsubmit: (event) => this._save(event), novalidate: true },
      field("price", "price"), field("feed_in", "feedIn"), el("button", { type: "submit" }, this._t("save")),
      el("p", { class: "muted", style: { "flex-basis": "100%" } }, this._t("formHelp")), el("p", { role: "alert" }));
  }

  _months({ months, contract }) {
    if (months.length < 2) return [];
    const series = months.some((month) => month.own !== undefined) ? [["own", "var(--home)"], ["dynamic", "var(--run)"]] : [["dynamic", "var(--run)"]];
    const all = months.flatMap((month) => series.map(([of]) => month[of]));
    const [low, high] = [Math.min(0, ...all), Math.max(1, ...all)];
    const share = (euros) => (euros / (high - low)) * 100;
    const name = (month, style) => new Intl.DateTimeFormat(this._hass.language, { month: style, timeZone: "UTC" }).format(Date.parse(`${month}-15`));
    const label = (of) => this._t(contract === "dynamic" ? "own" : of);
    return [el("h3", {}, this._t("perMonth")), el("div", { class: "months num" }, months.map((month) => {
      const told = series.map(([of]) => `${label(of)} ${this._money(month[of])}`).join(", ");
      return el("div", { class: "month", role: "img", title: `${name(month.month, "long")}: ${told}`, "aria-label": `${name(month.month, "long")}: ${told}` },
        el("div", { class: "bars" }, series.map(([of, color]) => el("i", { style: { "--c": color, height: `${Math.max(Math.abs(share(month[of])), 0.8)}%`, bottom: `${share(Math.min(month[of], 0) - low)}%` } }))),
        el("span", {}, name(month.month, "narrow")));
    }))];
  }

  _battery(data, card) {
    const { batteries, whole_year: whole, own, contract, life_years: years, days } = data;
    if (!batteries) return !whole && card("battery", el("p", { class: "muted" }, this._t("waitYear", { days })));
    const columns = [own !== null && "own", "dynamic"].filter(Boolean);
    /** The size that comes closest to paying for itself. */
    const best = (of) => batteries.reduce((a, b) => (b[of].saves / b.low > a[of].saves / a.low ? b : a));
    const main = columns[0];
    const row = best(main);
    const worth = (one, of) => ({ size: `${this._number(one.size, 1)} kWh`, money: this._money(Math.floor((one[of].saves * years) / 50) * 50), years });
    const verdict = batteries.some((one) => one[main].verdict === "yes") ? "yes" : row[main].verdict;
    const title = `${verdict}Battery${main === "dynamic" && contract !== "dynamic" ? "Dynamic" : ""}`;
    const back = (euros, one) => {
      if (euros <= 0) return this._t("never");
      const [from, to] = [one.low / euros, one.high / euros].map(Math.round);
      return from > 30 ? this._t("long") : this._t("back", { years: to > 30 ? `${from}–30+` : `${from}–${to}` });
    };
    const named = { own: "nowSaves", dynamic: contract === "dynamic" ? "nowSaves" : "dynamicSaves" };
    return card("battery",
      el("p", { class: "say" }, this._t(title)),
      el("p", {}, row[main].saves > 0 && this._t("at", worth(row, main)), main === "own" && best("dynamic").dynamic.saves > 0 && ` ${this._t("atDynamic", worth(best("dynamic"), "dynamic"))}`),
      el("div", { class: "scroll" }, el("table", { class: "num" },
        el("thead", {}, el("tr", {}, ["size", "cost", ...columns.map((of) => named[of])].map((key) => el("th", { scope: "col" }, this._t(key))))),
        el("tbody", {}, batteries.map((one) => el("tr", {},
          el("td", {}, `${this._number(one.size, 1)} kWh`), el("td", {}, `${this._money(one.low)}–${this._number(one.high, 0)}`),
          columns.map((of) => el("td", {}, this._t("year", { money: this._money(one[of].saves) }), el("small", {}, back(one[of].saves, one))))))))),
      el("p", { class: "muted" }, this._t("batteryRules")));
  }
}

if (!customElements.get("wattide-costs")) customElements.define("wattide-costs", WattideCosts);
