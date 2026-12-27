/* The page of Wattide. One file without dependencies: it draws everything itself and loads nothing. */

// With the version of this file, because browsers keep both.
import(`./wattide-costs.js${new URL(import.meta.url).search}`);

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
    moments: "Vandaag en morgen", plan: "Planning", solar: "Zon", use: "Verbruik", surplus: "Zon over", auto: "{names}, gaat vanzelf", freeHours: "Gratis voor {names}",
    measured: "gemeten", expected: "verwacht",
    whenNow: "Nu", whenAny: "Elk moment", whenNever: "Past niet", whenTomorrow: "Liever morgen", whenRuns: "Draait", whenNot: "Niet", runs: "draait",
    after_first: "een dag na {name}", other_first: "dan {name}", wash: "de was", dry: "drogen", not_yet: "draaide {when} nog", not_yet_until: "weer vanaf {when}", skipped: "overgeslagen", done: "vandaag al opgewarmd", whenDone: "Klaar", machineOn: "start vanzelf, tenzij je bediening op afstand weer uitzet", machineOff: "start vanzelf als je hem vult en bediening op afstand aanzet", plug: "Wattide schakelt, elke dag minstens {hours} uur aan", plugUntil: "stekker aan tot {time}", byHand: "met de hand bediend, morgen weer automatisch", paused: "schakelen staat op pauze", pause: "Pauzeren", resume: "Weer automatisch", pauseOf: "Schakelen van {name} pauzeren", resumeOf: "{name} weer automatisch schakelen",
    delay: "{hours} uur uitstellen", delayStart: "start dan om {time}", delayMaybe: "bijvoorbeeld {hours} uur uitstellen", delayNone: "nu aanzetten, zonder uitstel", delayNeedless: "uitstellen hoeft niet", delayFrom: "uitstellen kan vanaf {time}", delayHero: "Stel nu {hours} uur uit, dan start hij om {time}.",
    skip: "Vandaag niet", unskip: "Toch vandaag", skipOf: "{name} vandaag niet", unskipOf: "{name} toch vandaag", last: "Laatst aan: {when}", often: "ongeveer {times} keer per week",
    then: "Morgen om {time}: {name}.",
    latest: "uiterlijk {time}", untilTime: "tot {time}",
    whyFree: "gratis stroom", whyPartly: "deels gratis stroom", whySolar: "{share} eigen zon", whyDark: "weinig zon", whyCheaper: "goedkopere stroom", whySame: "maakt weinig verschil", whyPrices: "prijzen niet bekend", noPrices: "De stroomprijzen zijn nog niet bekend", noPricesBody: "Zodra ze er zijn, zie je hier het beste moment.",
    price: "Prijs", saves: "scheelt {money}", savesBody: "Dat scheelt ongeveer {money}.", whyWindow: "door de ingestelde tijden",
    whyNext: "op tijd voor {name}", whyTomorrowFree: "dan is de stroom gratis", whyTomorrowSolar: "dan is er meer zon", unknown: "Nog niet bekend",
    started: "Aangezet", undo: "Toch niet aan", startedOf: "{name} is aangezet", undoOf: "{name} is toch niet aangezet",
    course: "Verloop", week: "Je week", weekBody: "Waar je stroom vandaan komt, in kWh per dag", ownSun: "Eigen zon", grid: "Van het net",
    alwaysOn: "Altijd aan", alwaysOnBody: "sluipverbruik, ongeveer {energy} per jaar", perDay: "Verbruik per dag", perDayBody: "gemiddeld over {days} dagen", sunUsed: "Zelf gebruikte zon", sunUsedBody: "{used} van {all} opgewekt",
    biggest: "Grootste verbruiker", biggestBody: "{share} van je verbruik", heat_pump: "Warmtepomp", boiler: "Boiler", rest: "Rest van het huis",
    earned: "Wat het je oplevert", earnedSaved: "Wattide bespaarde je {money} sinds {day}", earnedSame: "Het moment maakte sinds {day} weinig uit", earnedLess: "Je apparaten kostten sinds {day} {money} meer dan op een willekeurig moment", earnedNone: "Nog geen beurten om mee te rekenen", earnedNoPrice: "Nog geen bedragen, want je stroomprijs is niet ingevuld",
    earnedBody: "Vergeleken met een willekeurig moment op dezelfde dag, tussen 7 en 23 uur.", earnedMost: "Met achteraf gezien steeds het beste moment was het {money} geweest.",
    turn: "1 beurt", turns: "{count} beurten", dayOne: "1 dag", dayMore: "{count} dagen",
    period: "Periode", this_week: "Deze week", last_week: "Vorige week", this_month: "Deze maand", last_month: "Vorige maand", sunDirect: "Zelf gebruikte zon", sunWorth: "Bespaard door panelen", momentWorth: "Bespaard door moment", ofAll: "{share} van opwek",
    earnedMonths: "Zelf gebruikte zon per maand, in euro's",
    earnedUntil: "Bijgewerkt tot en met {day}.", earnedPrices: "Gerekend met je stroomprijzen van nu.", earnedOverlap: "De twee bedragen overlappen, dus tel ze niet op.", earnedRules: "Voor 2026 is ook zonder salderen gerekend, zoals vanaf 1 januari 2027. In 2026 zelf scheelde het daardoor minder.", earnedGuess: "Zonder eigen meter, dus met geschat verbruik: {names}.",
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
    moments: "Today and tomorrow", plan: "Plan", solar: "Solar", use: "Use", surplus: "Solar left", auto: "{names}, runs by itself", freeHours: "Free for {names}",
    measured: "measured", expected: "expected",
    whenNow: "Now", whenAny: "Any moment", whenNever: "Doesn't fit", whenTomorrow: "Better tomorrow", whenRuns: "Running", whenNot: "No", runs: "running",
    after_first: "the day after {name}", other_first: "{name} that day", wash: "washing", dry: "drying", not_yet: "ran {when}", not_yet_until: "again from {when}", skipped: "skipped", done: "warm already today", whenDone: "Done", machineOn: "starts by itself, unless you turn remote control off again", machineOff: "starts by itself once you fill it and turn on remote control", plug: "Switched by Wattide, on for at least {hours} hours a day", plugUntil: "plug on until {time}", byHand: "used by hand, automatic again tomorrow", paused: "switching is paused", pause: "Pause", resume: "Automatic again", pauseOf: "Pause the switching of {name}", resumeOf: "Switch {name} automatically again",
    delay: "delay by {hours} h", delayStart: "starts at {time}", delayMaybe: "for example, delay by {hours} h", delayNone: "turn it on now, without a delay", delayNeedless: "no need to delay it", delayFrom: "can be delayed from {time}", delayHero: "Delay it by {hours} h now, and it starts at {time}.",
    skip: "Not today", unskip: "Today after all", skipOf: "{name} not today", unskipOf: "{name} today after all", last: "Last started: {when}", often: "about {times} times a week",
    then: "Tomorrow at {time}: {name}.",
    latest: "{time} at the latest", untilTime: "until {time}",
    whyFree: "free power", whyPartly: "partly free power", whySolar: "{share} own solar", whyDark: "little sun", whyCheaper: "cheaper power", whySame: "makes little difference", whyPrices: "prices not known", noPrices: "The electricity prices are not known yet", noPricesBody: "As soon as they are there, this shows the best moment.",
    price: "Price", saves: "saves {money}", savesBody: "That saves about {money}.", whyWindow: "because of the chosen times",
    whyNext: "in time for {name}", whyTomorrowFree: "power is free then", whyTomorrowSolar: "there is more sun then", unknown: "Not known yet",
    started: "Started", undo: "Not started after all", startedOf: "{name} was started", undoOf: "{name} was not started after all",
    course: "Hour by hour", week: "Your week", weekBody: "Where your power comes from, in kWh per day", ownSun: "Own solar", grid: "From the grid",
    alwaysOn: "Always on", alwaysOnBody: "standby, about {energy} a year", perDay: "Use per day", perDayBody: "average over {days} days", sunUsed: "Own solar used", sunUsedBody: "{used} of {all} produced",
    biggest: "Biggest user", biggestBody: "{share} of your use", heat_pump: "Heat pump", boiler: "Boiler", rest: "Rest of the home",
    earned: "What it brings you", earnedSaved: "Wattide saved you {money} since {day}", earnedSame: "The moment made little difference since {day}", earnedLess: "Since {day} your appliances cost {money} more than at any moment", earnedNone: "No turns to calculate with yet", earnedNoPrice: "No amounts yet, because your power price is not filled in",
    earnedBody: "Compared with any moment on the same day, between 7:00 and 23:00.", earnedMost: "With the very best moment each time it would have been {money}.",
    turn: "1 turn", turns: "{count} turns", dayOne: "1 day", dayMore: "{count} days",
    period: "Period", this_week: "This week", last_week: "Last week", this_month: "This month", last_month: "Last month", sunDirect: "Own solar used", sunWorth: "Saved by your panels", momentWorth: "Saved by the moment", ofAll: "{share} of output",
    earnedMonths: "Own solar used per month, in euros",
    earnedUntil: "Up to and including {day}.", earnedPrices: "Calculated with your power prices of now.", earnedOverlap: "The two amounts overlap, so don't add them up.", earnedRules: "2026 is also calculated without net metering, as from 1 January 2027. In 2026 itself it therefore saved less.", earnedGuess: "Without a meter of its own, so with an estimated use: {names}.",
    quality: "How good the forecast was", qualityBody: "Average difference per day, a day ahead",
    qualityDays: "over {days} days", qualityDay: "over 1 day", of: "of {energy}",
    late: "The last reading is from {time}. Check whether your meters still work.",
    learning: "Wattide is still getting to know your use. The forecast is rough in the first days.",
    table: "Figures per hour", time: "Time", weather: "Weather data by Open-Meteo.com (CC BY 4.0)", made: "Calculated at {time}",
    chart: "Solar and use per quarter of an hour, measured and expected. Read the values with the arrow keys.", error: "That didn't work. Try again.",
  },
};

const ICONS = { washing_machine: "mdi:washing-machine", dryer: "mdi:tumble-dryer", dishwasher: "mdi:dishwasher", car: "mdi:car-electric", boiler: "mdi:water-boiler", other: "mdi:power-plug" };
const PARTS = ["heat_pump", "boiler"];
const SETTINGS = "/config/integrations/integration/wattide";
const SLOT = 900;
const HOUR = 3600;
const LATE = 2 * HOUR;
const RELOAD = 15 * 60_000;
/** Waiting for tomorrow is worth it when it saves this much (kWh). */
const WORTH_WAITING = 0.2;
/** Smaller amounts (€) are not worth reading. */
const WORTH_NAMING = 0.05;

const STYLE = `
:host { display: block; min-height: 100%; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif); font-size: 14px; line-height: 1.45; -webkit-font-smoothing: antialiased;
  --sun: var(--energy-solar-color, #ff9800); --home: #4a90d9; --run: #14919b; --a0: #7c4ddb; --a1: #d13d83; --a2: #0b8a96; --a3: #a0522d; --a4: #64748b; --free: #3f9b52; --card: var(--ha-card-background, var(--card-background-color, #fff));
  --muted: var(--secondary-text-color); --line: var(--divider-color); --round: var(--ha-card-border-radius, 12px); }
:host([dark]) { --home: #5ba3ec; --run: #45c1ca; --a0: #ab8bff; --a1: #ff7ab8; --a2: #45d0dc; --a3: #e0a07a; --a4: #a8b5c7; --free: #7fce8e; }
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
svg .name { font-weight: 600; paint-order: stroke; stroke: var(--card); stroke-width: 4px; stroke-linejoin: round; }
.tip { position: absolute; top: 0; pointer-events: none; background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px;
  box-shadow: 0 6px 24px rgba(0,0,0,.18); font-size: 13px; min-width: 168px; z-index: 2; }
.tip b { display: block; font-weight: 500; margin-bottom: 4px; }
.tip div { display: flex; gap: 8px; justify-content: space-between; }
.num { font-variant-numeric: tabular-nums; }
.plan { display: grid; }
.item { display: grid; grid-template-columns: minmax(150px, 1.3fr) 1fr 1fr 240px; gap: 12px 20px; align-items: center; padding: 16px 0; border-top: 1px solid var(--line); }
.item:first-child { border-top: 0; padding-top: 0; }
.item:last-child { padding-bottom: 0; }
.name { display: flex; align-items: center; gap: 12px; font-size: 16px; font-weight: 500; overflow-wrap: anywhere; }
.name ha-icon { color: var(--c); --mdc-icon-size: 26px; flex: none; }
.name small { display: block; font-weight: 400; }
small, .muted { color: var(--muted); font-size: 13px; }
.when { font-size: 20px; font-weight: 500; line-height: 1.3; }
.when.soft { font-size: 16px; line-height: 26px; color: var(--muted); }
.delay, .delayMaybe { font-weight: 500; }
.acts { display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-end; }
button { font: inherit; font-weight: 500; min-height: 40px; padding: 0 16px; border-radius: 20px; border: 1px solid var(--line); background: none; color: var(--primary-text-color); cursor: pointer; align-self: flex-start; }
button:hover { background: color-mix(in srgb, var(--primary-text-color) 6%, transparent); }
button[disabled] { opacity: .5; cursor: default; }
button:focus-visible, a:focus-visible, summary:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
a.go { display: inline-flex; align-items: center; min-height: 44px; padding: 0 22px; border-radius: 22px; background: var(--primary-color); color: var(--text-primary-color, #fff); text-decoration: none; font-weight: 500; align-self: flex-start; margin-top: 8px; }
.bars { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: clamp(4px, 1.6vw, 18px); margin-top: 16px; }
.bar1 { display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0; }
.bar1 b { font-weight: 500; font-size: 13px; }
.bar1 .muted { white-space: nowrap; font-size: 12px; }
.column { display: flex; flex-direction: column; justify-content: flex-end; gap: 2px; width: 100%; max-width: 56px; height: 150px; }
.column i { background: var(--c); border-radius: 3px; min-height: 2px; }
.column i:first-child { border-radius: 8px 8px 3px 3px; }
.soon i { background: color-mix(in srgb, var(--c) 22%, transparent); border: 1.5px dashed var(--c); }
.key i.solid { height: 11px; border: 0; background: var(--c); border-radius: 3px; }
.trust { display: grid; gap: 16px 32px; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
.trust strong { display: block; font-size: 24px; font-weight: 500; letter-spacing: -.01em; }
.trust.big { margin-top: 24px; padding-top: 20px; border-top: 1px solid var(--line); }
.say { font-size: 22px; line-height: 1.25; font-weight: 500; margin: 8px 0 4px; }
.gap { margin-top: 20px; }
h3 { font-size: 14px; font-weight: 500; margin: 24px 0 0; }
.months .column { height: 110px; }
.earned th { white-space: normal; vertical-align: bottom; }
.earned td { vertical-align: top; }
.earned td small { display: block; }
.earned tr:last-child td { border-bottom: 0; }
@media (max-width: 600px) { .earned th, .earned td { padding-left: 4px; padding-right: 4px; } .earned th:first-child, .earned td:first-child { padding-left: 0; } .earned small { white-space: normal; } }
footer { display: flex; flex-wrap: wrap; gap: 4px 24px; justify-content: space-between; color: var(--muted); font-size: 13px; }
details { color: var(--muted); }
summary { cursor: pointer; padding: 8px 0; }
.scroll { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; color: var(--primary-text-color); }
th, td { text-align: right; padding: 6px 8px; border-bottom: 1px solid var(--line); font-weight: 400; white-space: nowrap; }
th { color: var(--muted); font-size: 13px; }
th:first-child, td:first-child { text-align: left; padding-left: 0; }
@media (max-width: 600px) { main { padding: 20px 12px 32px; gap: 16px; } .card { padding: 16px 14px; } .hero { padding: 4px 4px 8px; }
  .item { grid-template-columns: 1fr 1fr; } .item .name, .item .acts { grid-column: 1 / -1; } .acts { justify-content: flex-start; } .far { display: none; } }
@media (min-width: 601px) { .near { display: none; } }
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
const lacksPrices = ({ no_prices: none }) => !!none;
/** With one price all day a line adds nothing. */
const pricesDiffer = ({ points }) => new Set(points.map((p) => p.price).filter((price) => price !== undefined && price !== null)).size > 1;
/** Heats once a day whatever happens, so its time counts on a grey day too, and nobody has to turn it on. */
const isBoiler = (item) => item.kind === "boiler";
const shown = (item, advice) => matters(advice) || isRunning(advice) || (isBoiler(item) && advice?.start !== undefined);
const color = (i) => `var(--a${i % 5})`;
const add = (sum, more) => sum + more;

/** Tomorrow is clearly better, and nothing today depends on it. */
function better(item, all) {
  const { today, tomorrow } = item;
  if (isBoiler(item) || item.waits.today || item.waits.tomorrow) return false;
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

/** Forecasts are averages, so round corners are more honest than steps. The total stays the same. */
function smooth(values) {
  let now = values;
  for (let i = 0; i < 2; i++) now = now.map((v, n) => (v === null ? null : ((now[n - 1] ?? v) + 2 * v + (now[n + 1] ?? v)) / 4));
  return now;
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
      const data = await this._hass.callWS({ type: "wattide/page" });
      for (const item of data.appliances) if (isBoiler(item)) item.name = this._t("boiler");
      this._data = data;
      this._failed = false;
    } catch {
      this._failed = true; // what is on the screen stays there
    }
    this._render();
    if (!this._failed && Date.now() - (this._askedEarned ?? 0) > RELOAD) this._loadEarned();
  }

  /** Reads a year, so the page doesn't wait for it. The figures change once a day. */
  async _loadEarned() {
    this._askedEarned = Date.now();
    try {
      this._earned = await this._hass.callWS({ type: "wattide/earned" });
      this._render();
    } catch {
      this._askedEarned = 0; // with the next round
    }
  }

  _tell(item, started) { return this._send(item, { type: "wattide/started", appliance: item.id, started }); }
  _skip(item, skip) { return this._send(item, { type: "wattide/skip", appliance: item.id, skip }); }

  async _send(item, message) {
    this._busy.add(item.id);
    this._error = null;
    this._render();
    try {
      await this._hass.callWS(message);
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

  /** "today", "yesterday" or the day of the week. */
  _day(ts) {
    const text = this._format({ weekday: "long" }).format(ts * 1000);
    const days = (at) => this._format({ dateStyle: "short" }).format(at * 1000);
    if (days(ts) === days(this._data.now)) return this._t("today").toLowerCase();
    if (days(ts) === days(this._data.midnight + 12 * HOUR)) return this._t("tomorrow").toLowerCase();
    return this._data.now - ts > 6 * 24 * HOUR ? this._format({ day: "numeric", month: "long" }).format(ts * 1000) : text;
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
    const typing = this._own?.typing;
    const main = el("main", {}, this._data ? this._page(this._data) : el("p", { class: "muted", role: "status" }, this._t(this._failed ? "failed" : "loading")));
    this.shadowRoot.replaceChildren(el("style", {}, STYLE), bar, main);
    if (open) this.shadowRoot.querySelector("details").open = true;
    typing?.focus({ preventScroll: true });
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
      el("section", { class: "card" }, el("div", { class: "head" }, el("h2", {}, this._t("moments")), this._keys(data)),
        el("div", { class: "chart", tabindex: "0", role: "img", "aria-label": this._t("chart"), "data-key": "chart",
          onpointermove: (e) => this._point(e), onpointerdown: (e) => this._point(e), onpointerleave: () => this._read(null),
          onkeydown: (e) => this._key(e), onblur: () => this._read(null) })),
      some && el("section", { class: "card" }, el("div", { class: "head" }, el("h2", {}, this._t("plan"))),
        el("div", { class: "plan" }, this._order(data).map((item) => this._appliance(item, data, data.appliances.indexOf(item))))),
      this._week(data),
      this._earnings(),
      this._quality(data),
      this._costs(),
      this._table(data),
      el("footer", {}, el("span", {}, this._t("made", { time: this._time(data.made) })), el("span", {}, this._t("weather"))),
    ].filter(Boolean);
  }

  /** Contracts and a battery, in a file of its own. It stays the same element, so nothing typed gets lost. */
  _costs() {
    this._own ??= document.createElement("wattide-costs");
    customElements.whenDefined("wattide-costs").then(() => { this._own.hass = this._hass; });
    return this._own;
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
    const { now, source } = data;
    // What people have to do comes first. The boiler only when there is nothing else.
    const byHand = data.appliances.filter((item) => !isBoiler(item));
    const all = byHand.length ? byHand : data.appliances;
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
    // Who dries tomorrow what is washed today.
    const next = all.find((item) => item.waits.today?.reason === "after_first" && matters(item.tomorrow));
    const name = this._names(same.map(({ item }) => item.name));
    const until = Math.min(...same.map((one) => one.advice.latest));
    return say(
      this._sentence(this._t(soon ? (same.length > 1 ? "heroNowMore" : "heroNow") : day ? "heroTomorrow" : "hero", { name, time: this._time(advice.start) })),
      same.length === 1 && this._delayHero(best, data),
      until - advice.start >= SLOT && this._t("until", { time: this._time(until) }),
      same.every((one) => allFree(one.advice)) ? this._t("free")
        : same.length > 1 || advice.reason === "before_next" ? null
        : isCheap(advice) ? this._t("cheaper") : usesFree(advice) ? this._t("partly") : this._t("share", { share: this._share(advice.share) }),
      day === 0 && next && this._t("then", { name: next.name.toLowerCase(), time: this._time(next.tomorrow.start) }),
      same.length === 1 && advice.saves >= WORTH_NAMING && this._t("savesBody", { money: this._money(advice.saves) }),
    );
  }

  /** What comes first is on top. */
  _order({ appliances, end }) {
    const first = (item) => [item.today, item.tomorrow].find((advice) => shown(item, advice))?.start ?? end;
    return [...appliances].sort((a, b) => first(a) - first(b));
  }

  _appliance(item, data, i) {
    const waits = better(item, data.appliances);
    const running = isRunning(item.today);
    const skipped = item.waits.today?.reason === "skipped";
    const busy = this._busy.has(item.id);
    const button = (key, act) => el("button", { "data-key": `${item.id}-${key}`, disabled: busy, "aria-label": this._t(`${key}Of`, { name: item.name }), onclick: act }, this._t(key));
    const about = [
      item.last && !running && this._t("last", { when: `${this._day(item.last)} ${this._time(item.last)}` }),
      item.per_week && this._t("often", { times: this._number(item.per_week, item.per_week % 1 ? 1 : 0) }),
      item.machine && !running && this._t(item.machine.loaded ? "machineOn" : "machineOff"),
      ...this._plug(item.plug),
    ].filter(Boolean);
    const stopped = item.plug?.paused || item.plug?.by_hand;
    return el("article", { class: "item", style: { "--c": color(i) } },
      el("div", { class: "name" }, el("ha-icon", { icon: ICONS[item.kind] ?? ICONS.other }), el("div", {}, item.name, about.map((text) => el("small", {}, text)))),
      el("div", {}, el("small", {}, this._t("today")), this._when(item, "today", data, waits)),
      el("div", {}, el("small", {}, this._t("tomorrow")), this._when(item, "tomorrow", data, false)),
      // A machine tells by itself when it runs, and starts only after someone filled it.
      !isBoiler(item) && !item.machine && el("div", { class: "acts" },
        !(running && item.metered) && button(running ? "undo" : "started", () => this._tell(item, !running)),
        !running && (skipped || !item.waits.today) && button(skipped ? "unskip" : "skip", () => this._skip(item, !skipped))),
      item.plug && el("div", { class: "acts" }, button(stopped ? "resume" : "pause", () => this._send(item, { type: "wattide/boiler", automatic: !!stopped }))),
      this._error === item.id && el("p", { class: "muted", role: "alert" }, this._t("error")));
  }

  /** What the plug of the boiler does. */
  _plug(plug) {
    if (!plug) return [];
    if (plug.paused) return [this._t("paused")];
    if (plug.by_hand) return [this._t("byHand")];
    return [this._t("plug", { hours: this._number(plug.hours, plug.hours % 1 ? 1 : 0) }), plug.until && this._t("plugUntil", { time: this._time(plug.until) })];
  }

  _wait(item, data, { reason, until }) {
    const other = data.appliances.find(({ id, follows }) => id === item.follows || follows === item.id);
    const word = { washing_machine: "wash", dryer: "dry" }[other?.kind];
    const name = word ? this._t(word) : other?.name ?? "";
    if (reason === "not_yet" && item.last) {
      const day = Date.parse(`${until}T12:00:00Z`) / 1000;
      return this._t(until ? "not_yet_until" : "not_yet", { when: this._day(until ? day : item.last) });
    }
    return this._t(reason, { name });
  }

  /** A time, or that any time will do, with the reason in a few words. */
  _when(item, day, data, waits) {
    const [advice, wait] = [item[day], item.waits[day]];
    const say = (soft, answer, ...why) => [el("div", { class: `when num${soft ? " soft" : ""}` }, answer), ...why.filter(Boolean).map((text) => el("div", { class: "muted num" }, text))];
    if (wait) return say(true, this._t(wait.reason === "done" ? "whenDone" : "whenNot"), this._wait(item, data, wait));
    if (!advice) return say(true, this._t("unknown"), lacksPrices(data) && this._t("whyPrices"));
    if (isRunning(advice)) return say(false, this._t("whenRuns"), this._t("untilTime", { time: this._time(advice.end) }));
    if (waits) return say(true, this._t("whenTomorrow"), this._t(isCheap(item.tomorrow) ? "whyCheaper" : usesFree(item.tomorrow) ? "whyTomorrowFree" : "whyTomorrowSolar"));
    if (advice.start === undefined) return say(true, this._t("whenNever"), this._t("whyWindow"));
    if (!matters(advice)) {
      const why = this._t(advice.reason === "low_solar" && data.panels ? "whyDark" : "whySame");
      if (isBoiler(item)) return say(false, this._time(advice.start), why);
      const answer = say(true, this._t("whenAny"), why);
      if (!item.delay?.[day]) return answer;
      if (day === "today") return [...answer, el("div", { class: "muted" }, this._t("delayNeedless"))];
      // Only when it no longer fits today, a delay is the way to start it by itself tomorrow. Then any that fits will do.
      return [...answer, ...(item.today?.reason === "no_window" ? this._delay(item.delay.tomorrow, data, "delayMaybe") : [])];
    }
    const next = advice.reason === "before_next" && data.appliances.find(({ after }) => after === item.id);
    const soon = advice.start - data.now < SLOT;
    const [answer, ...why] = say(false, soon ? this._t("whenNow") : this._time(advice.start),
      advice.latest - advice.start >= SLOT && this._t("latest", { time: this._time(advice.latest) }),
      next ? this._t("whyNext", { name: next.name }) : this._t(isCheap(advice) ? "whyCheaper" : allFree(advice) ? "whyFree" : usesFree(advice) ? "whyPartly" : "whySolar", { share: this._share(advice.share) }),
      advice.saves >= WORTH_NAMING && this._t("saves", { money: this._money(advice.saves) }));
    return [answer, ...(soon ? [] : this._delay(item.delay?.[day], data)), ...why];
  }

  _hours(wait) { return this._number(wait / HOUR, wait % HOUR ? 1 : 0); }

  /** What to set on an appliance that only has a button to delay it. Counts from now, so it changes while you wait. */
  _delay(delay, data, key = "delay") {
    if (!delay) return [];
    const line = (kind, text) => el("div", { class: `${kind} num` }, text);
    if (delay.from) return [line("muted", this._t("delayFrom", { time: `${this._day(delay.from)} ${this._time(delay.from)}` }))];
    if (!delay.wait) return [line("delay", this._t("delayNone"))];
    return [line(key, this._t(key, { hours: this._hours(delay.wait) })), line("muted", this._t("delayStart", { time: this._time(data.now + delay.wait) }))];
  }

  _delayHero({ item, day }, data) {
    const wait = item.delay?.[day ? "tomorrow" : "today"]?.wait;
    return wait && this._t("delayHero", { hours: this._hours(wait), time: this._time(data.now + wait) });
  }

  /** Seven days that were measured, and two that are expected, with what they are good for. */
  _week(data) {
    const { week, days, panels, always_on: idle, midnight } = data;
    if (!week.length && !days.some((day) => day.complete)) return null;
    const sums = (of) => week.map(of).reduce(add, 0);
    const [use, solar, direct] = [sums((d) => d.use), sums((d) => d.solar), sums((d) => d.direct)];
    const tile = (key, value, body) => el("div", {}, el("span", { class: "muted" }, this._t(key)), el("strong", {}, value), el("span", { class: "muted" }, body));
    const parts = PARTS.filter((kind) => week.length && week.every((d) => d.parts[kind] !== undefined)).map((kind) => [kind, sums((d) => d.parts[kind])]);
    const [most] = parts.sort((a, b) => b[1] - a[1]);
    const tiles = [
      week.length > 0 && tile("perDay", this._kwh(use / week.length), this._t("perDayBody", { days: week.length })),
      idle && tile("alwaysOn", this._power(idle), this._t("alwaysOnBody", { energy: `${this._number(Math.round(idle * 0.0876) * 100, 0)} kWh` })),
      most && most[1] / use > 0.1 && tile("biggest", this._t(most[0]), this._t("biggestBody", { share: this._share(most[1] / use) })),
      panels && solar > 0.5 && tile("sunUsed", this._share(direct / solar), this._t("sunUsedBody", { used: this._kwh(direct), all: this._kwh(solar) })),
    ].filter(Boolean);
    const key = (kind, paint, text) => el("span", { class: "key" }, el("i", { class: kind, style: { "--c": paint } }), text);
    return el("section", { class: "card" },
      el("div", { class: "head" }, el("h2", {}, this._t("week")), el("div", { class: "keys" },
        panels && key("solid", "var(--sun)", this._t("ownSun")), key("solid", "var(--home)", this._t("grid")), key("box", "var(--muted)", this._t("expected")))),
      el("p", { class: "muted" }, this._t("weekBody")),
      this._bars([
        ...week.map((d) => ({ ...d, label: this._format({ weekday: "short" }).format((d.start + 12 * HOUR) * 1000) })),
        ...days.map((d, i) => ({ ...d, expected: true, start: midnight, short: this._format({ weekday: "short" }).format((midnight + (i ? 12 : -12) * HOUR) * 1000), label: this._t(i ? "tomorrow" : "today") })).filter((d) => d.complete),
      ]),
      tiles.length > 0 && el("div", { class: "trust big num" }, tiles));
  }

  /** What well chosen moments and the sun saved. Two things: the panels would have done theirs without Wattide. */
  _earnings() {
    const found = this._earned;
    if (!found || found.problem) return null;
    const { priced, saved, most, appliances, periods, months, since, until, estimated } = found;
    if (!appliances.length && !periods.length) return null;
    const date = (ts) => this._format({ day: "numeric", month: "long" }).format(ts * 1000);
    const words = { money: this._money(Math.abs(saved)), day: date(since) };
    const title = !priced ? "earnedNoPrice" : !appliances.length ? "earnedNone" : Math.abs(saved) < 0.05 ? "earnedSame" : saved > 0 ? "earnedSaved" : "earnedLess";
    const name = (one) => (isBoiler(one) ? this._t("boiler") : one.name);
    // A boiler heats in pieces, so its days say more.
    const often = (one) => (isBoiler(one) ? this._t(one.days === 1 ? "dayOne" : "dayMore", { count: one.days }) : this._t(one.turns === 1 ? "turn" : "turns", { count: one.turns }));
    const sunny = periods.some(({ sun }) => sun);
    const timed = periods.some((one) => one.saved !== null);
    const columns = [sunny && "sunDirect", sunny && priced && "sunWorth", timed && "momentWorth"].filter(Boolean);
    const cell = { sunDirect: ({ sun }) => sun && [this._kwh(sun.direct), sun.solar >= 0.05 && el("small", {}, this._t("ofAll", { share: this._share(sun.direct / sun.solar) }))],
      sunWorth: ({ sun }) => sun && this._money(sun.worth), momentWorth: (one) => one.saved !== null && this._money(one.saved) };
    return el("section", { class: "card" },
      el("div", { class: "head" }, el("h2", {}, this._t("earned"))),
      el("p", { class: "say" }, this._t(title, words)),
      appliances.length > 0 && el("p", { class: "muted" }, [this._t("earnedBody"), most - saved >= 0.05 && this._t("earnedMost", { money: this._money(most) })].filter(Boolean).join(" ")),
      appliances.length > 0 && el("div", { class: "trust num gap" }, appliances.map((one) => el("div", {}, el("span", { class: "muted" }, name(one)), el("strong", {}, this._money(one.saved)), el("span", { class: "muted" }, often(one))))),
      columns.length > 0 && el("div", { class: "scroll gap" }, el("table", { class: "num earned" },
        el("thead", {}, el("tr", {}, ["period", ...columns].map((key) => el("th", { scope: "col" }, this._t(key))))),
        el("tbody", {}, periods.map((one) => el("tr", {}, el("td", {}, this._t(one.period)), columns.map((key) => el("td", {}, cell[key](one) || "–"))))))),
      priced && months.length > 1 && this._earnedMonths(months),
      el("p", { class: "muted gap" }, [this._t("earnedUntil", { day: date(until - 12 * HOUR) }), priced && this._t("earnedPrices"), priced && sunny && timed && this._t("earnedOverlap"),
        priced && found.net_metering && this._t("earnedRules"), estimated.length > 0 && this._t("earnedGuess", { names: this._names(estimated.map((one) => one.toLowerCase())) })].filter(Boolean).join(" ")));
  }

  _earnedMonths(months) {
    const most = Math.max(...months.map(({ worth }) => worth), 1);
    const called = (month, style) => new Intl.DateTimeFormat(this._hass.language, { month: style, timeZone: "UTC" }).format(Date.parse(`${month}-15`));
    return [el("h3", {}, this._t("earnedMonths")), el("div", { class: "bars num months" }, months.map(({ month, worth, direct }) => {
      const told = `${called(month, "long")}: ${this._money(worth)}, ${this._kwh(direct)}`;
      return el("div", { class: "bar1", role: "img", title: told, "aria-label": told }, el("b", {}, this._number(worth, 0)),
        el("div", { class: "column" }, el("i", { style: { height: `${(worth / most) * 100}%`, "--c": "var(--sun)" } })),
        el("span", { class: "muted far" }, called(month, "short")), el("span", { class: "muted near" }, called(month, "narrow")));
    }))];
  }

  _bars(days) {
    const most = Math.max(...days.map((d) => d.use), 1);
    return el("div", { class: "bars num" }, days.map((d) => {
      const own = Math.min(d.direct, d.use);
      const part = (kwh, paint) => kwh > 0.005 && el("i", { style: { height: `${(kwh / most) * 100}%`, "--c": paint } });
      return el("div", { class: `bar1${d.expected ? " soon" : ""}`, title: `${d.label}: ${this._t("ownSun")} ${this._kwh(own)}, ${this._t("grid")} ${this._kwh(d.use - own)}` },
        el("b", {}, this._number(d.use, 1)), el("div", { class: "column" }, part(own, "var(--sun)"), part(d.use - own, "var(--home)")), d.short ? [el("span", { class: "muted far" }, d.label), el("span", { class: "muted near" }, d.short)] : el("span", { class: "muted" }, d.label));
    }));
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
    const key = (kind, paint, text) => el("span", { class: "key" }, el("i", { class: kind, style: { "--c": paint } }), text);
    const planned = appliances.some(isBoiler);
    const names = PARTS.filter((kind) => !(planned && kind === "boiler") && points.some((p) => p.parts[kind])).map((kind, i) => (i ? this._t(kind).toLowerCase() : this._t(kind)));
    const free = appliances.filter((item) => item.free).map(({ name }) => name.toLowerCase());
    return el("div", { class: "keys" },
      panels && key("", "var(--sun)", this._t("solar")), key("", "var(--home)", this._t("use")),
      points.some((p) => p.ts > now && p.solar > p.use) && key("fill", "var(--sun)", this._t("surplus")),
      names.length > 0 && key("fill", "var(--home)", this._t("auto", { names: this._names(names) })),
      free.length > 0 && key("fill", "var(--free)", this._t("freeHours", { names: this._names(free) })),
      key("dash", "var(--muted)", this._t("expected")));
  }

  /** What the planned boiler takes. It has a line of its own, so the others leave it out. */
  _boiler(p) { return this._data.appliances.some(isBoiler) ? p.parts.boiler ?? 0 : 0; }

  /** What each appliance adds to the use, quarter by quarter, on top of those before it. */
  _humps() {
    const around = 3 * SLOT; // so that it rises and falls
    const { appliances, points, now, end } = this._data;
    const base = new Map(points.map((p) => [p.ts, Math.max((p.use ?? 0) - this._boiler(p), 0)]));
    const found = [];
    appliances.forEach((item, i) => {
      for (const advice of [item.today, item.tomorrow]) {
        if (!shown(item, advice)) continue;
        if (advice === item.today && better(item, appliances)) continue;
        const slots = points.filter((p) => !p.measured && p.ts + SLOT > now && p.ts >= advice.start - around && p.ts < advice.end + around && p.ts < end).map((p) => p.ts);
        if (slots.length < 2) continue;
        const adds = slots.map((ts) => item.power[Math.floor((ts - advice.start) / SLOT)] ?? 0);
        const low = slots.map((ts) => base.get(ts));
        const high = low.map((w, n) => w + adds[n]);
        slots.forEach((ts, n) => base.set(ts, high[n]));
        found.push({ item, advice, paint: color(i), slots, low, high });
      }
    });
    return found;
  }

  _drawChart() {
    const box = this.shadowRoot.querySelector(".chart");
    const width = this._width ?? box?.clientWidth;
    if (!box || !width || !this._data) return;
    const { points, appliances, now, from, midnight, end } = this._data;
    const small = width < 620;
    const humps = this._humps();
    const left = pricesDiffer(this._data) ? 56 : 46, right = 6, plot = small ? 270 : 330;
    const strip = pricesDiffer(this._data) ? 64 : 0;
    const flags = this._flags(humps, (ts) => left + ((ts - from) / (end - from)) * (width - left - right), left, width - right);
    const above = Math.max(0, ...flags.map(({ row }) => row + 1)) * 20;
    const top = 26 + strip;
    const bottom = top + above + plot;
    const x = (ts) => left + ((ts - from) / (end - from)) * (width - left - right);
    const ticks = axis(Math.max(...points.flatMap((p) => [p.solar ?? 0, p.use ?? 0]), ...humps.flatMap(({ high }) => high)));
    const y = (watts) => bottom - (watts / ticks.at(-1)) * (plot - 12);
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
    const free = new Map(appliances.flatMap((item) => this._freeHours(item)).map((hours) => [hours.join(), hours]));
    for (const [a, b] of free.values()) {
      if (b > from && a < end) inside.append(draw("rect", { x: x(a), y: top, width: x(b) - x(a), height: bottom - top, fill: "var(--free)", opacity: .13 }));
    }

    if (strip) this._prices(svg, inside, 26, { x, small, left, width: width - right });

    // Lines through the middle of each quarter
    const at = ([ts, watts]) => [x(ts + SLOT / 2), y(watts)];
    const area = (piece, low) => {
      const over = piece.map(at);
      const under = piece.map(([ts], n) => [over[n][0], y(low(ts))]).reverse();
      return `${curve(over)}L${curve(under).slice(1)}Z`;
    };
    const soft = { solar: smooth(points.map((p) => p.solar)), use: smooth(points.map((p) => (p.use === null || p.measured ? p.use : Math.max(p.use - this._boiler(p), 0)))) };
    const drawn = points.map((p, i) => (p.measured ? p : { ...p, solar: soft.solar[i], use: soft.use[i] }));
    const byTime = new Map(drawn.map((p) => [p.ts, p]));
    // The use of devices that nobody switches on
    const automatic = (p) => (Object.keys(p.parts).length ? Math.min(Object.values(p.parts).reduce(add, 0) - this._boiler(p), p.use ?? Infinity) : null);
    // What the boiler took already
    const heated = (p) => (p.measured && p.use !== null && this._boiler(p) >= 100 ? p.use : null);
    for (const piece of pieces(points, heated)) inside.append(draw("path", { d: area(piece, (ts) => Math.max(byTime.get(ts).use - this._boiler(byTime.get(ts)), 0)), fill: color(appliances.findIndex(isBoiler)), opacity: .28 }));
    for (const piece of pieces(drawn, automatic)) inside.append(draw("path", { d: area(piece, () => 0), fill: "var(--home)", opacity: .2 }));
    for (const piece of pieces(drawn, (p) => (p.solar === null || p.use === null ? null : Math.max(p.solar, p.use)))) {
      if (piece.some(([ts, watts]) => watts > byTime.get(ts).use)) inside.append(draw("path", { d: area(piece, (ts) => byTime.get(ts).use), fill: "url(#sun)" }));
    }
    for (const { paint, slots, low, high } of humps) {
      const over = smooth(high).map((w, n) => [slots[n], w]);
      const under = new Map(smooth(low).map((w, n) => [slots[n], w]));
      inside.append(draw("path", { d: area(over, (ts) => under.get(ts)), fill: paint, opacity: .28 }),
        draw("path", { d: curve(over.map(at)), fill: "none", stroke: paint, "stroke-width": 2.25, "stroke-dasharray": "2 6", "stroke-linecap": "round" }));
    }
    for (const [of, color] of [["use", "var(--home)"], ["solar", "var(--sun)"]]) {
      const style = { fill: "none", stroke: color, "stroke-width": 2.5, "stroke-linejoin": "round", "stroke-linecap": "round" };
      for (const piece of pieces(drawn, (p) => (p.measured ? p[of] : null))) inside.append(draw("path", { d: curve(piece.map(at)), ...style }));
      // The dashed part starts where the readings end, so they touch.
      const last = points.findLastIndex((p) => p.measured);
      for (const piece of pieces(drawn.slice(Math.max(last, 0)), (p) => p[of])) inside.append(draw("path", { d: curve(piece.map(at)), ...style, "stroke-width": 2, "stroke-dasharray": "2 6" }));
    }

    for (const { hump, row, at: place, flip, words } of flags) {
      const height = top + row * 20 + 15;
      const { paint, slots, high, advice } = hump;
      const next = Math.max(slots.findIndex((ts) => ts >= Math.max(advice.start, now) - SLOT / 2), 0);
      const line = smooth(high);
      const foot = y((line[Math.max(next - 1, 0)] + line[next]) / 2); // a value belongs to the middle of its quarter
      svg.append(draw("line", { x1: place, x2: place, y1: height - 11, y2: foot, stroke: paint, "stroke-width": 1.5 }),
        draw("text", { x: place + (flip ? -7 : 7), y: height, "text-anchor": flip ? "end" : "start", class: "name", style: `fill: ${paint}` }, words));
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

  /** A name and a time at the start of each appliance, in rows so that they never lie on each other. */
  _flags(humps, x, left, right) {
    const { now } = this._data;
    const rows = [];
    return [...humps].sort((a, b) => a.advice.start - b.advice.start).map((hump) => {
      const { item, advice } = hump;
      const name = item.name.length > 18 ? `${item.name.slice(0, 17)}…` : item.name;
      const words = isRunning(advice) ? `${name} ${this._t("runs")}` : `${this._time(advice.start)} ${name}`;
      const at = x(Math.max(advice.start, now));
      const long = words.length * 6.8 + 14;
      const flip = at + long > right && at - long > left;
      const [from, to] = flip ? [at - long, at] : [at, at + long];
      let row = 0;
      while (rows.some((other) => other.row === row && other.from < to && from < other.to)) row++;
      rows.push({ row, from, to });
      return { hump, row, at, flip, words };
    });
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
    this._cursor.append(draw("line", { x1: at, x2: at, y1: top, y2: bottom, stroke: "var(--muted)", "stroke-dasharray": "3 3" }));
    for (const [of, color] of [["use", "var(--home)"], ["solar", "var(--sun)"]]) {
      if (p[of] !== null) this._cursor.append(draw("circle", { cx: at, cy: y(p[of]), r: 4.5, fill: color, stroke: "var(--card)", "stroke-width": 2 }));
    }
    const row = (color, label, watts, kind = "") => el("div", {}, el("span", { class: "key" }, el("i", { class: kind, style: { "--c": color } }), label), el("span", {}, this._power(watts)));
    this._tip.replaceChildren(
      el("b", {}, `${this._time(p.ts)}–${this._time(p.ts + SLOT)}, ${this._t(p.measured ? "measured" : "expected")}`),
      ...(this._data.panels ? [row("var(--sun)", this._t("solar"), p.solar)] : []), row("var(--home)", this._t("use"), p.use),
      ...PARTS.filter((kind) => p.parts[kind] !== undefined && (p.measured || kind !== "boiler" || !this._boiler(p))).map((kind) => row("var(--home)", this._t(kind), p.parts[kind], "fill")),
      ...this._humps().filter(({ slots, low, high }) => slots.includes(p.ts) && high[slots.indexOf(p.ts)] > low[slots.indexOf(p.ts)])
        .map(({ item, paint, slots, low, high }) => row(paint, item.name, high[slots.indexOf(p.ts)] - low[slots.indexOf(p.ts)], "fill")),
      ...(pricesDiffer(this._data) && p.price !== undefined ? [el("div", {}, el("span", {}, this._t("price")), el("span", {}, this._money(p.price)))] : []));
    const wide = this._tip.offsetWidth;
    this._tip.style.left = `${at + 14 + wide > width ? Math.max(at - 14 - wide, 0) : at + 14}px`;
    this._tip.style.top = `${top}px`;
  }
}

if (!customElements.get("wattide-panel")) customElements.define("wattide-panel", WattidePanel);
