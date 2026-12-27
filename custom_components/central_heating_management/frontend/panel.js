/* Central Heating Management - sidebar panel. Plain web component, no build step. */

const API = "central_heating_management";

const css = `
:host{display:block;min-height:100vh;background:var(--primary-background-color);color:var(--primary-text-color);
  font-family:var(--ha-font-family-body,var(--paper-font-body1_-_font-family,Roboto,sans-serif));font-size:14px;line-height:1.45;
  --line:var(--divider-color,#e0e0e0);--soft:var(--secondary-text-color,#727272);--accent:var(--primary-color,#03a9f4);
  --heat:var(--state-climate-heat-color,#ff8100);--card:var(--ha-card-background,var(--card-background-color,#fff));
  --bad:var(--error-color,#db4437);--track:var(--secondary-background-color,#e5e5e5)}
*{box-sizing:border-box}
[hidden]{display:none!important}
header{position:sticky;top:0;z-index:2;background:var(--app-header-background-color,var(--accent));color:var(--app-header-text-color,#fff);
  padding-top:env(safe-area-inset-top)}
.bar{display:flex;align-items:center;gap:8px;height:56px;padding:0 12px}
.bar h1{font-size:20px;font-weight:400;margin:0 4px}
.menu{width:44px;height:44px;border:0;background:none;color:inherit;cursor:pointer;padding:10px;border-radius:50%}
nav{display:flex;padding:0 12px}
nav button{border:0;background:none;color:inherit;font:inherit;font-weight:500;padding:12px 16px;cursor:pointer;opacity:.75;border-bottom:2px solid transparent}
nav button[aria-selected=true]{opacity:1;border-color:currentColor}
main{max-width:1200px;margin:0 auto;padding:16px 16px calc(32px + env(safe-area-inset-bottom))}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:16px;align-items:start}
.card{background:var(--card);border:1px solid var(--ha-card-border-color,var(--line));border-radius:var(--ha-card-border-radius,12px);padding:16px}
.card h2{font-size:18px;font-weight:500;margin:0;overflow-wrap:anywhere}
.values{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0 12px}
.values span{display:block;color:var(--soft);font-size:12px}
.values b{font-size:26px;font-weight:400;font-variant-numeric:tabular-nums;white-space:nowrap}
.values small{font-size:14px;color:var(--soft)}
.track{position:relative;height:8px;border-radius:4px;background:var(--track)}
.fill{height:100%;border-radius:4px;background:var(--heat);transition:width .4s}
.tick{position:absolute;top:-3px;width:2px;height:14px;margin-left:-1px;background:var(--primary-text-color)}
.status{color:var(--soft);margin:10px 0 0}
.note{margin:12px 0 0;padding:10px 12px;border-left:3px solid var(--bad);background:var(--track);border-radius:4px;overflow-wrap:anywhere}
.channels{margin:12px 0 0;padding:0;list-style:none;border-top:1px solid var(--line)}
.channels li{display:flex;justify-content:space-between;gap:12px;padding:6px 0 0;color:var(--soft)}
.channels li span:first-child{overflow-wrap:anywhere}
.channels li span:last-child{white-space:nowrap;font-variant-numeric:tabular-nums}
.modes{display:flex;margin-top:14px;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.modes button{flex:1;border:0;background:none;color:inherit;font:inherit;padding:10px 4px;cursor:pointer;min-height:40px}
.modes button+button{border-left:1px solid var(--line)}
.modes button[aria-pressed=true]{background:var(--accent);color:var(--text-primary-color,#fff);font-weight:500}
.slider{display:flex;align-items:center;gap:12px;margin-top:12px}
input[type=range]{flex:1;min-width:0;accent-color:var(--accent);height:32px}
.slider output{width:44px;text-align:right;font-variant-numeric:tabular-nums}
.btn{border:0;border-radius:8px;font:inherit;font-weight:500;padding:10px 16px;min-height:40px;cursor:pointer;background:var(--accent);color:var(--text-primary-color,#fff)}
.btn.plain{background:none;color:var(--accent)}
.btn.danger{background:none;color:var(--bad)}
.btn:disabled{opacity:.5;cursor:default}
button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:12px}
.push{margin-left:auto}
.list{padding:0;overflow:hidden}
.item{display:flex;flex-wrap:wrap;align-items:center;gap:4px 16px;padding:12px 16px;border-bottom:1px solid var(--line)}
.item:last-child{border:0}
.item>div{flex:1;min-width:200px;overflow-wrap:anywhere}
.item p{margin:2px 0 0;color:var(--soft)}
.empty{max-width:520px;margin:48px auto;text-align:center}
.empty h2{font-weight:400;font-size:22px;margin:0 0 8px}
.empty p{color:var(--soft);margin:0 0 20px}
.empty .row{justify-content:center}
label{display:block;font-weight:500}
.field{margin:0 0 18px}
.hint{color:var(--soft);margin:4px 0 0;font-weight:400}
input[type=text],input[type=number],select{display:block;width:100%;margin-top:6px;padding:10px 12px;min-height:44px;font:inherit;font-weight:400;font-size:16px;
  color:var(--primary-text-color);background:var(--card);border:1px solid var(--line);border-radius:8px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
fieldset{border:0;padding:0;margin:0 0 18px;min-width:0}
legend{font-weight:500;padding:0;margin-bottom:6px}
.picks{border:1px solid var(--line);border-radius:8px;max-height:260px;overflow:auto}
.pick{display:flex;gap:12px;align-items:center;padding:8px 12px;min-height:44px;font-weight:400;cursor:pointer;border-bottom:1px solid var(--line)}
.pick:last-child{border:0}
.pick.off{cursor:default;color:var(--soft)}
.pick input{width:18px;height:18px;flex:none;accent-color:var(--accent)}
.pick span{overflow-wrap:anywhere;flex:1}
.pick small{display:block;color:var(--soft)}
dialog{width:min(560px,calc(100vw - 24px));max-height:calc(100dvh - 24px);border:0;border-radius:16px;padding:24px;overflow:auto;background:var(--card);color:inherit}
dialog::backdrop{background:rgba(0,0,0,.5)}
dialog h2{margin:0 0 20px;font-size:22px;font-weight:400}
.error{color:var(--bad);margin:0 0 12px}
.settings{max-width:640px}
nav{overflow-x:auto;scrollbar-width:none}
nav button{white-space:nowrap}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.chips button{border:1px solid var(--line);background:var(--card);color:inherit;font:inherit;padding:8px 16px;min-height:40px;border-radius:20px;cursor:pointer}
.chips button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:var(--text-primary-color,#fff)}
.wide{grid-column:1/-1}
.title{display:block;width:100%;border:0;background:none;padding:0;color:inherit;font:inherit;text-align:left;cursor:pointer}
.dial{position:relative;max-width:260px;margin:8px auto 0}
.dial svg{display:block;width:100%}
.dial .base,.dial .arc{fill:none;stroke-width:14;stroke-linecap:round}
.dial .base{stroke:var(--track)}
.dial .arc{stroke:var(--heat);transition:stroke-dasharray .3s}
.dial.idle .arc{opacity:.55}
.dial.off .arc{stroke:var(--soft)}
.dial .in{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;pointer-events:none}
.dial .in>*{pointer-events:auto}
.dial .act{color:var(--soft)}
.dial .big{font-size:38px;line-height:1.2;font-variant-numeric:tabular-nums}
.dial .big small{font-size:16px;color:var(--soft)}
.step{display:flex;gap:20px;justify-content:center;position:absolute;left:0;right:0;bottom:0}
.step button{width:44px;height:44px;border-radius:50%;border:1px solid var(--soft);background:var(--card);color:inherit;font-size:22px;line-height:1;cursor:pointer}
.graph{margin-top:16px}
.graph .head{display:flex;align-items:baseline;gap:8px}
.graph .head b{font-size:24px;font-weight:400;font-variant-numeric:tabular-nums}
.graph .head span{color:var(--soft)}
.plot{position:relative;height:90px;margin-top:6px;touch-action:pan-y}
.plot.tall{height:220px}
.plot svg{position:absolute;inset:0;width:100%;height:100%}
.plot path,.plot line{fill:none;stroke-width:2;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.plot .g{stroke:var(--line);stroke-width:1}
.plot .lab{position:absolute;left:0;font-size:11px;color:var(--soft);background:var(--card);padding-right:4px;transform:translateY(-50%)}
.plot .hair{position:absolute;top:0;bottom:0;width:1px;background:var(--soft);pointer-events:none}
.plot .tip{position:absolute;top:0;padding:6px 10px;border-radius:6px;background:var(--card);border:1px solid var(--line);box-shadow:0 2px 6px rgba(0,0,0,.2);font-size:12px;white-space:nowrap;pointer-events:none;z-index:1}
.key{display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;margin-top:8px;color:var(--soft)}
.facts{margin:12px 0 0;padding:0;list-style:none}
.facts li{display:flex;justify-content:space-between;gap:12px;padding:8px 0 0;margin-top:8px;border-top:1px solid var(--line)}
.facts li span:last-child{font-variant-numeric:tabular-nums;white-space:nowrap}
.facts li span:first-child{color:var(--soft)}
.facts .alarm span{color:var(--bad)!important;font-weight:500}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-weight:500;color:var(--soft);padding:4px 8px 4px 0}
td{padding:6px 8px 6px 0;border-top:1px solid var(--line);font-variant-numeric:tabular-nums}
tr.now td{font-weight:500}
tr.now td:first-child{box-shadow:inset 3px 0 var(--heat);padding-left:10px}
td input[type=number]{margin:0;min-width:74px}
td select{margin:0;min-width:132px}
.form{max-width:720px}
.form h3{font-size:16px;font-weight:500;margin:24px 0 12px}
.form h3:first-child{margin-top:0}
.check{display:flex;gap:12px;align-items:center;margin-bottom:18px;cursor:pointer}
.check input{width:20px;height:20px;flex:none;accent-color:var(--accent)}
@media(prefers-reduced-motion:reduce){.fill{transition:none}}
`;

/** Create an element. Text always goes in as text, never as HTML. */
function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null) continue;
    if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else if (key in el && !key.startsWith("aria")) el[key] = value;
    else el.setAttribute(key, value);
  }
  el.append(...children.flat().filter((c) => c !== null && c !== undefined));
  return el;
}

const setText = (el, text) => {
  if (el.textContent !== text) el.textContent = text;
};

const STATUS = {
  starting: "Starting",
  ok: "Following the thermostat",
  manual: "Fixed level, thermostat ignored",
  monitor: "Display only, the valve is not controlled",
  off: "Thermostat is off, valve closed",
  cooling: "Thermostat is cooling, valve closed",
  frost: "Frost protection, valve open",
  sensor_missing: "Thermostat unavailable, keeping the last level",
  emergency: "Thermostat unavailable, using the emergency level",
  no_setpoint: "The thermostat reports no set temperature",
};

const MODES = [
  ["auto", "Auto"],
  ["manual", "Manual"],
  ["monitor", "Monitor"],
];

const SETTINGS = [
  ["proportional_band", "Proportional band (K)", 0.5, 20, 0.5,
    "Temperature difference that changes the level by 100 %. Smaller reacts more strongly."],
  ["base_level", "Level at the set temperature (%)", 0, 100, 1,
    "Level while a room has exactly its set temperature."],
  ["reset_time", "Slow correction (minutes)", 0, 1440, 1,
    "Adjusts the level when a room stays too warm or too cold. Smaller corrects faster, 0 turns it off."],
  ["min_change", "Smallest change (%)", 1, 50, 1, "Smaller level changes are not sent to the channel."],
  ["write_interval", "Time between changes (minutes)", 1, 240, 1,
    "Shortest time between two regular changes of a channel. Changes at the thermostat are sent at once."],
  ["sensor_timeout", "Thermostat timeout (minutes)", 1, 1440, 1,
    "How long the last level is kept when a thermostat is unavailable."],
  ["emergency_level", "Emergency level (%)", 0, 100, 1, "Level used after the thermostat timeout."],
  ["frost_temperature", "Frost protection (°C)", 3, 15, 0.5,
    "Below this temperature the valve opens even if the thermostat is off."],
];

const CURVE_STATUS = {
  disabled: "Heating curve is off",
  ok: "Heating curve is active",
  off: "Heating is off, the curve waits until it is on again",
  no_outdoor: "No outdoor temperature, keeping the last setting",
  unavailable: "Heating unavailable, keeping the last setting",
  not_configured: "Heating or outdoor sensor is missing in the setup",
  error: "The heating did not accept the setting",
};

const KINDS = { heat_pump: "Heat pump", gas_boiler: "Gas boiler", other: "Other heat source" };

const HVAC = { heat: "Heating", auto: "Auto", cool: "Cooling", heat_cool: "Heating/cooling", off: "Off" };
const label = (text) => {
  const known = HVAC[text] || String(text).replace(/_/g, " ");
  return known.charAt(0).toUpperCase() + known.slice(1);
};

const HOURS = 24;
const HISTORY_REFRESH = 5 * 60 * 1000;
// Colors of a room temperature, as in the temperature graphs people know.
const THRESHOLDS = [[15, "#2196F3"], [23, "#4CAF50"], [27, "#FFC107"], [30, "#F44336"]];
const SERIES = { light: ["#257de0", "#f47230", "#00b894"], dark: ["#338ced", "#e76624", "#00a888"] };

function svg(tag, attributes = {}, ...children) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) el.setAttribute(key, value);
  el.append(...children);
  return el;
}

// Devices report numbers like 3276.7 for a missing sensor.
const temperature = (value) => {
  const result = number(value);
  return result !== null && result > -80 && result < 300 ? result : null;
};
const number = (value) => (value === null || value === undefined || value === "" || !Number.isFinite(Number(value)) ? null : Number(value));

class CentralHeatingManagementPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "floors";
    this._setup = "rooms";
    this._floor = null;
    this._live = [];
    this._pending = new Map();
    this._history = new Map();
    this._cards = new Map();
    this._data = null;
    this._options = null;
    this._build();
  }

  set hass(hass) {
    const connection = this._hass?.connection;
    const before = this._hass?.states;
    this._hass = hass;
    if (before && before !== hass.states)
      for (const item of this._live)
        if (item.entities.some((id) => before[id] !== hass.states[id])) item.update();
    if (connection !== hass.connection) this._subscribe();
    const admin = !!hass.user?.is_admin;
    if (admin !== this._admin) {
      this._admin = admin;
      for (const button of this._nav.children)
        button.hidden = !admin && ["setup", "settings"].includes(button.dataset.tab);
      this._render();
    }
  }

  set narrow(narrow) {
    this._menu.hidden = !narrow;
  }

  connectedCallback() {
    if (this._hass) this._subscribe();
    if (this._live.length) this._startGraphs();
  }

  disconnectedCallback() {
    clearTimeout(this._graphTimer);
    this._unsubscribe();
  }

  _ws(type, data = {}) {
    return this._hass.connection.sendMessagePromise({ type: `${API}/${type}`, ...data });
  }

  async _subscribe() {
    this._unsubscribe();
    const token = (this._token = {});
    try {
      const unsub = await this._hass.connection.subscribeMessage(
        (data) => {
          if (this._token !== token) return;
          if (!data.running) return this._retry();
          this._data = data;
          this._problem.hidden = true;
          this._render();
        },
        { type: `${API}/subscribe` }
      );
      if (this._token === token) this._unsub = unsub;
      else unsub().catch(() => {});
    } catch (err) {
      if (this._token !== token) return;
      this._problem.textContent = `No connection to the integration: ${err.message || err.code || err}`;
      this._problem.hidden = false;
      this._retry();
    }
  }

  _retry() {
    clearTimeout(this._timer);
    this._timer = setTimeout(() => this.isConnected && this._subscribe(), 3000);
  }

  _unsubscribe() {
    clearTimeout(this._timer);
    this._token = null;
    this._unsub?.()?.catch?.(() => {});
    this._unsub = null;
  }

  /* ---------------------------------------------------------------- frame */

  _build() {
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("fill", "currentColor");
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "M3 6h18v2H3zm0 5h18v2H3zm0 5h18v2H3z");
    icon.append(path);
    this._menu = h("button", {
      className: "menu", "aria-label": "Open the sidebar", hidden: true,
      onclick: () => this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })),
    }, icon);
    this._nav = h("nav", { role: "tablist" },
      [["floors", "Floors"], ["rooms", "Rooms"], ["sources", "Heat sources"], ["setup", "Setup"], ["settings", "Settings"]].map(([id, label]) =>
        h("button", { role: "tab", "data-tab": id, onclick: () => this._open(id) }, label)));
    this._problem = h("p", { className: "note", role: "alert", hidden: true });
    this._page = h("div");
    this._dialog = h("dialog");
    this.shadowRoot.append(
      h("style", {}, css),
      h("header", {}, h("div", { className: "bar" }, this._menu, h("h1", {}, "Central Heating Management")), this._nav),
      h("main", {}, this._problem, this._page),
      this._dialog
    );
  }

  _open(tab) {
    this._tab = tab;
    this._shown = null;
    this._live = [];
    this._render();
  }

  /** Data arrives every few seconds, so pages are only rebuilt when they have to be. */
  _render() {
    if (!this._data) {
      if (!this._page.firstChild) this._page.append(h("p", { className: "status" }, "Loading…"));
      return;
    }
    for (const button of this._nav.children)
      button.setAttribute("aria-selected", String(button.dataset.tab === this._tab));
    const tab = !this._admin && ["setup", "settings"].includes(this._tab) ? "floors" : this._tab;
    if (this._layout !== this._data.layout_version) this._loadFloors();
    for (const item of this._live) item.data?.();
    if (tab === "floors") this._renderFloors();
    else if (tab === "sources") this._renderSources();
    else if (tab === "rooms") this._renderRooms();
    else if (tab === "setup") this._renderSetup();
    else if (this._shown !== "settings") this._renderSettings();
  }

  /* ---------------------------------------------------------------- rooms */

  _renderRooms() {
    const { rooms } = this._data;
    if (!rooms.length) {
      if (this._shown !== "rooms-empty" + this._admin) {
        this._shown = "rooms-empty" + this._admin;
        this._page.replaceChildren(this._emptyState());
      }
      return;
    }
    if (this._shown !== "rooms") {
      this._live = [];
      this._shown = "rooms";
      this._cards.clear();
      this._grid = h("div", { className: "grid" });
      this._page.replaceChildren(this._grid);
    }
    const ids = rooms.map((room) => room.config.id);
    for (const [id, card] of this._cards)
      if (!ids.includes(id) || card.admin !== this._admin) {
        card.el.remove();
        this._cards.delete(id);
      }
    rooms.forEach((room, index) => {
      let card = this._cards.get(room.config.id);
      if (!card) this._cards.set(room.config.id, (card = this._createCard(room.config.id)));
      card.update(room);
      if (this._grid.children[index] !== card.el)
        this._grid.insertBefore(card.el, this._grid.children[index] || null);
    });
  }

  _emptyState() {
    if (!this._admin)
      return h("div", { className: "empty" }, h("h2", {}, "No rooms yet"),
        h("p", {}, "An administrator has to set up the rooms first."));
    return h("div", { className: "empty" },
      h("h2", {}, "No rooms yet"),
      h("p", {}, "Choose an area, its Bosch thermostat and the FALMOT channels that heat it."),
      h("div", { className: "row" },
        h("button", { className: "btn", onclick: () => this._editRoom() }, "Add room"),
        h("button", { className: "btn plain", onclick: () => this._importRooms() }, "Add one per Bosch thermostat")));
  }

  _temperature(value) {
    if (value === null || value === undefined) return "–";
    const language = this._hass.locale?.language || this._hass.language || "en";
    return new Intl.NumberFormat(language, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(value);
  }

  _createCard(id) {
    const value = (label) => {
      const number = h("b");
      const unit = h("small");
      return { number, unit, el: h("div", {}, h("span", {}, label), number, " ", unit) };
    };
    const title = h("h2");
    const current = value("Actual");
    const target = value("Set");
    const level = value("Level");
    const fill = h("div", { className: "fill" });
    const tick = h("div", { className: "tick" });
    const status = h("p", { className: "status" });
    const note = h("p", { className: "note", role: "alert", hidden: true });
    const channels = h("ul", { className: "channels" });
    let dragging = false;
    const output = h("output");
    const range = h("input", {
      type: "range", min: 0, max: 100, step: 1, "aria-label": "Manual level in percent",
      oninput: () => { dragging = true; setText(output, `${range.value} %`); },
      onchange: async () => {
        await this._setMode(id, "manual", Number(range.value));
        dragging = false;
      },
    });
    const slider = h("div", { className: "slider" }, range, output);
    const modes = h("div", { className: "modes", role: "group", "aria-label": "Mode" },
      MODES.map(([mode, label]) =>
        h("button", { "data-mode": mode, onclick: () => this._setMode(id, mode) }, label)));
    modes.hidden = !this._admin;

    const update = (room) => {
      const { mode } = room.config;
      setText(title, room.config.name);
      setText(current.number, this._temperature(room.current_temperature));
      setText(target.number, this._temperature(room.target_temperature));
      setText(current.unit, room.current_temperature === null ? "" : this._data.unit);
      setText(target.unit, room.target_temperature === null ? "" : this._data.unit);
      setText(level.number, room.level === null ? "–" : String(Math.round(room.level)));
      setText(level.unit, room.level === null ? "" : "%");
      fill.style.width = `${room.level ?? 0}%`;
      const wanted = room.target_level;
      const differs = wanted !== null && room.level !== null && Math.abs(wanted - room.level) >= 1;
      tick.hidden = wanted === null;
      tick.style.left = `${wanted ?? 0}%`;
      setText(status, (STATUS[room.status] || room.status) + (differs ? ` · ${Math.round(wanted)} % requested` : ""));
      const text = this._problemText(room);
      note.hidden = !text;
      setText(note, text);
      channels.hidden = room.channels.length < 2;
      channels.replaceChildren(...(channels.hidden ? [] : room.channels.map((channel) =>
        h("li", {}, h("span", {}, channel.name),
          h("span", {}, channel.level === null ? "–" : `${Math.round(channel.level)} %`)))));
      for (const button of modes.children)
        button.setAttribute("aria-pressed", String(button.dataset.mode === mode));
      slider.hidden = mode !== "manual" || !this._admin;
      if (!dragging) {
        range.value = room.config.manual_level;
        setText(output, `${room.config.manual_level} %`);
      }
    };
    const el = h("section", { className: "card" }, title,
      h("div", { className: "values" }, current.el, target.el, level.el),
      h("div", { className: "track" }, fill, tick), status, note, channels, modes, slider);
    return { el, update, admin: this._admin };
  }

  _problemText(room) {
    if (!room.channels.length) return "No channel is assigned to this room.";
    const by = (status) => room.channels.filter((channel) => channel.status === status);
    const names = (list) => list.map((channel) => channel.name).join(", ");
    const lines = [];
    if (by("unavailable").length) lines.push(`Unavailable: ${names(by("unavailable"))}.`);
    if (room.config.mode !== "monitor") {
      if (by("read_only").length)
        lines.push(`Can't be controlled: ${names(by("read_only"))}. The FALMOT needs firmware 1.6 or later.`);
      if (by("not_holding").length)
        lines.push(`Did not take over the level several times in a row: ${names(by("not_holding"))}. ` +
          "It is sent again every 10 minutes. If this message stays, check the radio connection of the FALMOT in OpenCCU and that no wall thermostat is linked to the channel.");
      for (const channel of by("error")) lines.push(`${channel.name}: ${channel.error}`);
    }
    return lines.join(" ");
  }

  async _setMode(roomId, mode, manualLevel) {
    const data = { room_id: roomId, mode };
    if (manualLevel !== undefined) data.manual_level = manualLevel;
    try {
      await this._ws("room/set_mode", data);
    } catch (err) {
      this._problem.textContent = `The mode could not be changed: ${err.message}`;
      this._problem.hidden = false;
    }
  }

  /* --------------------------------------------------------------- floors */

  async _loadFloors() {
    const version = (this._layout = this._data.layout_version);
    clearTimeout(this._floorTimer);
    this._floorTimer = setTimeout(async () => {
      try {
        const floors = await this._ws("floors");
        if (version !== this._layout) return;
        this._floors = floors;
        this._render();
      } catch (err) {
        this._layout = null;
      }
    }, this._floors ? 1000 : 0);
  }

  _name(entityId) {
    return this._hass.states[entityId]?.attributes.friendly_name || entityId;
  }

  _moreInfo(entityId) {
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } }));
  }

  _renderFloors() {
    if (!this._floors) {
      if (this._shown !== "floors-loading") {
        this._shown = "floors-loading";
        this._page.replaceChildren(h("p", { className: "status" }, "Loading…"));
      }
      return;
    }
    const floors = this._floors
      .map((floor) => ({ ...floor, areas: floor.areas.filter((area) => area.temperature) }))
      .filter((floor) => floor.areas.length);
    const current = floors.find((floor) => floor.floor_id === this._floor) || floors[0];
    const key = `floors${JSON.stringify([floors.map((f) => f.name), current, this._data.rooms.map((r) => [r.config.id, r.config.channels]), this._data.sources.map((s) => [s.config.name, s.config.areas])])}`;
    if (this._shown === key) return;
    this._shown = key;
    this._live = [];
    if (!current) {
      this._page.replaceChildren(h("div", { className: "empty" }, h("h2", {}, "No temperatures on any floor"),
        h("p", {}, "Assign your areas to floors in Home Assistant, or choose a temperature for an area under Setup > Floor views.")));
      return;
    }
    this._page.replaceChildren(
      h("div", { className: "chips", role: "group", "aria-label": "Floor" }, floors.map((floor) =>
        h("button", { "aria-pressed": String(floor === current), onclick: () => { this._floor = floor.floor_id; this._render(); } }, floor.name))),
      h("div", { className: "grid" }, current.areas.map((area) => this._areaCard(area))));
    this._startGraphs();
  }

  _areaCard(area) {
    const { climate, temperature } = area;
    const card = h("section", { className: "card" }, h("h2", {}, area.name));
    const source = this._data.sources.find((item) => item.config.areas.includes(area.area_id));
    if (source) card.append(h("p", { className: "status", style: "margin:2px 0 0" }, `Heated by ${source.config.name}`));
    if (climate) card.append(this._dial({ regulation: climate, actual: temperature === climate ? null : temperature }));
    card.append(this._graph([{ entity: temperature, name: "Temperature" }], { thresholds: true }));
    const facts = h("ul", { className: "facts" });
    const fact = (entityId, name, format) => {
      const value = h("span");
      const row = h("li", {}, h("span", {}, name), value);
      const update = () => {
        const state = this._hass.states[entityId];
        const [text, alarm] = format(state);
        setText(value, text);
        row.className = alarm ? "alarm" : "";
      };
      update();
      this._live.push({ entities: [entityId], update });
      facts.append(row);
    };
    const plain = (state) => {
      const value = number(state?.state);
      return [value === null ? "–" : `${Math.round(value)} ${state.attributes.unit_of_measurement || ""}`];
    };
    if (area.humidity) fact(area.humidity, "Humidity", plain);
    for (const entityId of area.air) fact(entityId, "Air quality", plain);
    for (const entityId of area.smoke)
      fact(entityId, "Smoke detector", (state) =>
        state?.state === "on" ? ["Smoke detected", true] : [state?.state === "off" ? "No smoke" : "–"]);
    const room = this._data.rooms.find((item) => item.config.id === area.room_id);
    if (room)
      for (const channel of room.config.channels)
        fact(channel, `Valve ${this._name(channel)}`, plain);
    if (facts.children.length) card.append(facts);
    return card;
  }

  /* ------------------------------------------------- dial and set point */

  /** What a circuit shows. Without own entities the regulation provides both temperatures. */
  _read({ regulation, actual, target }) {
    const state = this._hass.states[regulation];
    const attributes = state?.attributes || {};
    const own = (id, name) => temperature(id ? this._hass.states[id]?.state : attributes[name]);
    const setter = target || regulation;
    const domain = (setter || "").split(".")[0];
    const source = target ? this._hass.states[target]?.attributes || {} : attributes;
    const available = regulation ? !!state && !["unavailable", "unknown"].includes(state.state)
      : own(actual, "") !== null || own(target, "") !== null;
    return {
      available,
      mode: state?.state,
      action: attributes.hvac_action,
      actual: actual && actual.startsWith("climate.")
        ? number(this._hass.states[actual]?.attributes.current_temperature) : own(actual, "current_temperature"),
      target: own(target, "temperature"),
      setter,
      canSet: available && ["climate", "water_heater", "number"].includes(domain),
      min: number(target ? source.min : source.min_temp) ?? (regulation ? 5 : 20),
      max: number(target ? source.max : source.max_temp) ?? (regulation ? 30 : 80),
      step: number(target ? source.step : source.target_temp_step) || (domain === "climate" ? 0.5 : 1),
      modes: attributes.hvac_modes || attributes.operation_list || [],
    };
  }

  async _call(domain, service, data) {
    try {
      await this._hass.callService(domain, service, data);
      return true;
    } catch (err) {
      this._problem.textContent = `Home Assistant did not accept the change: ${err.message}`;
      this._problem.hidden = false;
      return false;
    }
  }

  _dial(circuit) {
    const RADIUS = 84;
    const LENGTH = 2 * Math.PI * RADIUS * 0.75;
    const ring = (className) => svg("circle", {
      class: className, cx: 100, cy: 100, r: RADIUS, transform: "rotate(135 100 100)",
      "stroke-dasharray": `${LENGTH} 1000`,
    });
    const arc = ring("arc");
    const action = h("span", { className: "act" });
    const big = h("span", { className: "big" });
    const actual = h("span", { className: "act" });
    const change = (direction) => {
      const now = this._read(circuit);
      const start = this._pending.get(now.setter)?.value ?? now.target;
      if (start === null) return;
      const value = Math.min(now.max, Math.max(now.min, Math.round((start + direction * now.step) * 10) / 10));
      const old = this._pending.get(now.setter);
      clearTimeout(old?.timer);
      const entry = { value };
      this._pending.set(now.setter, entry);
      // Send once after the last tap, and keep showing the wish until the device reports it.
      entry.timer = setTimeout(async () => {
        const domain = now.setter.split(".")[0];
        const done = domain === "number"
          ? await this._call("number", "set_value", { entity_id: now.setter, value })
          : await this._call(domain, "set_temperature", { entity_id: now.setter, temperature: value });
        setTimeout(() => {
          if (this._pending.get(now.setter) === entry) this._pending.delete(now.setter);
          update();
        }, done ? 15000 : 0);
      }, 800);
      update();
    };
    const less = h("button", { "aria-label": "Lower set temperature", onclick: () => change(-1) }, "−");
    const more = h("button", { "aria-label": "Raise set temperature", onclick: () => change(1) }, "+");
    const steps = h("div", { className: "step" }, less, more);
    const el = h("div", { className: "dial" },
      svg("svg", { viewBox: "0 0 200 200", "aria-hidden": "true" }, ring("base"), arc),
      h("div", { className: "in" }, action, big, actual), steps);
    const update = () => {
      const now = this._read(circuit);
      const wish = this._pending.get(now.setter);
      if (wish && now.target === wish.value) this._pending.delete(now.setter);
      const target = wish ? wish.value : now.target;
      const share = target === null ? 0 : Math.min(1, Math.max(0, (target - now.min) / (now.max - now.min || 1)));
      arc.setAttribute("stroke-dasharray", `${share * LENGTH} 1000`);
      arc.style.visibility = share > 0 ? "" : "hidden";
      const off = !now.available || now.mode === "off";
      el.className = `dial ${off ? "off" : now.action === "idle" ? "idle" : ""}`;
      setText(action, !now.available ? "Unavailable" : now.mode ? label(now.action || now.mode) : "Set");
      big.replaceChildren(this._temperature(target), " ", h("small", {}, target === null ? "" : this._data.unit));
      setText(actual, `Actual ${this._temperature(now.actual)}${now.actual === null ? "" : ` ${this._data.unit}`}`);
      steps.hidden = !now.canSet || now.target === null;
    };
    update();
    this._live.push({ entities: [circuit.regulation, circuit.actual, circuit.target].filter(Boolean), update });
    return el;
  }

  /* --------------------------------------------------------------- graphs */

  _value(entity, attribute, state) {
    if (attribute) return number(state?.attributes?.[attribute]);
    if (entity.startsWith("climate.") || entity.startsWith("water_heater."))
      return number(state?.attributes?.current_temperature);
    return entity.startsWith("number.") || entity.startsWith("sensor.") ? temperature(state?.state) : number(state?.state);
  }

  /** One load for all graphs of the page. Values since then come from the live states. */
  async _loadHistory(items) {
    const start = Date.now() - HOURS * 3600 * 1000;
    const plain = new Set();
    const full = new Set();
    for (const { entity, attribute } of items)
      (attribute || /^(climate|water_heater)\./.test(entity) ? full : plain).add(entity);
    const load = async (ids, attributes) => ids.size ? this._hass.callWS({
      type: "history/history_during_period", start_time: new Date(start).toISOString(),
      entity_ids: [...ids], minimal_response: !attributes, no_attributes: !attributes, significant_changes_only: false,
    }) : {};
    const [a, b] = await Promise.all([load(plain, false), load(full, true)]);
    const raw = { ...a, ...b };
    for (const { entity, attribute } of items) {
      const points = [];
      let attributes = {};
      for (const row of raw[entity] || []) {
        if (row.a) attributes = row.a;
        const value = this._value(entity, attribute, { state: row.s, attributes });
        const time = Math.max(start, (row.lu ?? row.lc) * 1000);
        const last = points[points.length - 1];
        if (!last || last[1] !== value) points.push([time, value]);
      }
      this._history.set(`${entity}|${attribute || ""}`, points);
    }
  }

  async _startGraphs() {
    clearTimeout(this._graphTimer);
    const live = this._live;
    const items = live.flatMap((item) => item.series || []);
    if (!items.length) return;
    try {
      await this._loadHistory(items);
    } catch (err) {
      /* Without the recorder the graphs start empty. */
    }
    if (this._live !== live || !this.isConnected) return;
    for (const item of live) item.draw?.();
    this._graphTimer = setTimeout(() => this._live === live && this._startGraphs(), HISTORY_REFRESH);
  }

  _graph(series, { thresholds = false, tall = false } = {}) {
    const colors = SERIES[this._hass.themes?.darkMode ? "dark" : "light"];
    const plot = h("div", { className: `plot${tall ? " tall" : ""}`, role: "img" });
    const big = h("b");
    const range = h("span");
    const legend = h("div", { className: "legend" });
    const el = h("div", { className: "graph" },
      series.length === 1 ? h("div", { className: "head" }, big, range) : null, plot, series.length > 1 ? legend : null);
    const text = (value) => (value === null ? "–" : `${this._temperature(value)} ${this._data.unit}`);
    const now = (item) => this._value(item.entity, item.attribute, this._hass.states[item.entity]);
    const draw = () => {
      const end = Date.now();
      const start = end - HOURS * 3600 * 1000;
      const lines = series.map((item) => {
        const points = (this._history.get(`${item.entity}|${item.attribute || ""}`) || []).filter((p) => p[0] >= start);
        return [...points, [end, now(item)]];
      });
      if (series.length === 1) setText(big, text(now(series[0])));
      else legend.replaceChildren(...series.map((item, index) =>
        h("span", {}, h("i", { className: "key", style: `background:${colors[index]}` }), `${item.name} ${text(now(item))}`)));
      const values = lines.flat().map((p) => p[1]).filter((v) => v !== null);
      if (!values.length) {
        plot.replaceChildren();
        setText(range, "");
        return;
      }
      const lowest = Math.min(...values);
      const highest = Math.max(...values);
      const pad = Math.max(0.3, (2 - (highest - lowest)) / 2, (highest - lowest) * 0.08);
      const low = lowest - pad;
      const high = highest + pad;
      const x = (time) => ((time - start) / (end - start)) * 1000;
      const y = (value) => 100 - ((value - low) / (high - low)) * 100;
      if (series.length === 1) setText(range, `${this._temperature(lowest)} to ${text(highest)} in ${HOURS} h`);
      plot.setAttribute("aria-label", series.map((item, index) => {
        const own = lines[index].map((p) => p[1]).filter((v) => v !== null);
        return `${item.name}: now ${text(now(item))}, ${text(own.length ? Math.min(...own) : null)} to ${text(own.length ? Math.max(...own) : null)} in ${HOURS} hours`;
      }).join(". "));
      const id = `t${Math.random().toString(36).slice(2)}`;
      const picture = svg("svg", { viewBox: "0 0 1000 100", preserveAspectRatio: "none" });
      if (thresholds) {
        const celsius = (value) => (this._data.unit === "°F" ? value * 1.8 + 32 : value);
        const gradient = svg("linearGradient", { id, gradientUnits: "userSpaceOnUse", x1: 0, x2: 0, y1: y(celsius(THRESHOLDS[0][0])), y2: y(celsius(THRESHOLDS[3][0])) });
        for (const [value, color] of THRESHOLDS)
          gradient.append(svg("stop", { offset: (value - THRESHOLDS[0][0]) / (THRESHOLDS[3][0] - THRESHOLDS[0][0]), "stop-color": color }));
        picture.append(gradient);
      }
      const marks = tall ? [0, 1, 2, 3, 4].map((i) => lowest + ((highest - lowest) * i) / 4) : [lowest, highest];
      const ticks = highest - lowest < 0.05 ? [lowest] : marks;
      for (const value of ticks) picture.append(svg("line", { class: "g", x1: 0, x2: 1000, y1: y(value), y2: y(value) }));
      lines.forEach((points, index) => {
        let path = "";
        let previous = null;
        for (const [time, value] of points) {
          if (value === null) previous = null;
          else {
            // Values hold until the next report, so the line moves in steps.
            path += previous === null ? `M${x(time)} ${y(value)}` : `L${x(time)} ${y(previous)}L${x(time)} ${y(value)}`;
            previous = value;
          }
        }
        picture.append(svg("path", { d: path, stroke: thresholds ? `url(#${id})` : colors[index] }));
      });
      const hair = h("div", { className: "hair", hidden: true });
      const tip = h("div", { className: "tip", hidden: true });
      plot.replaceChildren(picture, ...ticks.map((value) =>
        h("span", { className: "lab", style: `top:${y(value)}%` }, `${this._temperature(value)}°`)), hair, tip);
      plot.onpointermove = (event) => {
        const box = plot.getBoundingClientRect();
        const share = Math.min(1, Math.max(0, (event.clientX - box.left) / box.width));
        const time = start + share * (end - start);
        hair.hidden = tip.hidden = false;
        hair.style.left = `${share * 100}%`;
        tip.replaceChildren(
          h("div", {}, new Date(time).toLocaleTimeString(this._hass.locale?.language || "en", { hour: "2-digit", minute: "2-digit" })),
          ...lines.map((points, index) => {
            let value = null;
            for (const p of points) if (p[0] <= time) value = p[1];
            return h("div", {}, series.length > 1 ? h("i", { className: "key", style: `background:${colors[index]}` }) : null,
              h("strong", {}, text(value)), series.length > 1 ? ` ${series[index].name}` : "");
          }));
        tip.style.left = share < 0.5 ? `calc(${share * 100}% + 10px)` : "";
        tip.style.right = share < 0.5 ? "" : `calc(${(1 - share) * 100}% + 10px)`;
      };
      plot.onpointerleave = () => { hair.hidden = tip.hidden = true; };
    };
    draw();
    this._live.push({ entities: series.map((item) => item.entity), update: draw, draw, series });
    return el;
  }

  /* ------------------------------------------------------------ heat pump */

  _renderSources() {
    const { sources } = this._data;
    const current = sources.find((source) => source.config.id === this._source) || sources[0];
    const key = `sources${JSON.stringify([sources.map((s) => s.config.name), current?.config, this._floors])}`;
    if (this._shown === key) return;
    this._shown = key;
    this._live = [];
    if (!current) {
      this._page.replaceChildren(this._noSources());
      return;
    }
    const { id, name, heating, hot_water: water, outdoor_sensor: outdoor, curve, curve_enabled: curveOn, details, areas } = current.config;
    const latest = () => this._data.sources.find((source) => source.config.id === id) || current;
    const cards = [];
    if (this._used(heating)) cards.push(this._circuitCard("Heating", heating));
    if (this._used(water)) cards.push(this._circuitCard("Hot water", water));

    if (curveOn) {
      const now = h("b");
      const status = h("p", { className: "status" });
      const note = h("p", { className: "note", role: "alert", hidden: true });
      const withMode = !heating.target?.startsWith("number.");
      const rows = curve.map((step, index) => h("tr", {}, h("td", {}, this._range(curve, index)),
        h("td", {}, `${step.temperature} ${this._data.unit}`), withMode ? h("td", {}, label(step.hvac_mode)) : null));
      const update = () => {
        const state = latest();
        setText(now, state.outdoor === null ? "–" : `${this._temperature(state.outdoor)} ${this._data.unit}`);
        setText(status, CURVE_STATUS[state.status] || state.status);
        note.hidden = !state.error;
        setText(note, state.error || "");
        rows.forEach((row, index) => { row.className = index === state.step ? "now" : ""; });
      };
      update();
      this._live.push({ entities: [], update, data: update });
      cards.push(h("section", { className: "card" }, h("h2", {}, "Heating curve"),
        h("div", { className: "graph" }, h("div", { className: "head" }, now, h("span", {}, "outdoors"))), status, note,
        h("table", { style: "margin-top:12px" }, h("thead", {}, h("tr", {}, ["Outdoors", "Heating", ...(withMode ? ["Mode"] : [])].map((t) => h("th", {}, t)))), h("tbody", {}, rows))));
    }

    if (details.length || (outdoor && !curveOn)) {
      const facts = h("ul", { className: "facts" }, [...(outdoor && !curveOn ? [outdoor] : []), ...details].map((entityId) => {
        const value = h("span");
        const update = () => setText(value, this._plainState(entityId));
        update();
        this._live.push({ entities: [entityId], update });
        return h("li", {}, h("span", {}, this._name(entityId)), value);
      }));
      cards.push(h("section", { className: "card" }, h("h2", {}, "Status"), facts));
    }

    const known = (this._floors || []).flatMap((floor) => floor.areas).filter((area) => areas.includes(area.area_id));
    const rows = known.map((area) => {
      const actual = h("td");
      const set = h("td");
      const update = () => {
        setText(actual, this._temperature(area.temperature ? temperature(this._value(area.temperature, null, this._hass.states[area.temperature])) : null));
        setText(set, this._temperature(area.climate ? number(this._hass.states[area.climate]?.attributes.temperature) : null));
      };
      update();
      this._live.push({ entities: [area.temperature, area.climate].filter(Boolean), update });
      return h("tr", {}, h("td", {}, area.name), actual, set);
    });
    cards.push(h("section", { className: "card" }, h("h2", {}, "Areas"), rows.length
      ? h("table", { style: "margin-top:12px" }, h("thead", {}, h("tr", {}, ["Area", `Actual (${this._data.unit})`, `Set (${this._data.unit})`].map((t) => h("th", {}, t)))), h("tbody", {}, rows))
      : h("p", { className: "status" }, "No area is assigned to this heat source yet.")));

    const series = [];
    const add = (circuit, title) => {
      if (circuit.target) series.push({ entity: circuit.target, name: `${title} set` });
      else if (circuit.regulation) series.push({ entity: circuit.regulation, attribute: "temperature", name: `${title} set` });
      if (circuit.actual) series.push({ entity: circuit.actual, name: `${title} actual` });
      else if (circuit.regulation) series.push({ entity: circuit.regulation, attribute: "current_temperature", name: `${title} actual` });
    };
    if (outdoor) series.push({ entity: outdoor, name: "Outdoors" });
    if (this._used(heating)) add(heating, "Heating");
    else add(water, "Hot water");
    if (series.length)
      cards.push(h("section", { className: "card wide" }, h("h2", {}, "Last 24 hours"), this._graph(series, { tall: true })));
    this._page.replaceChildren(
      sources.length > 1 ? h("div", { className: "chips", role: "group", "aria-label": "Heat source" }, sources.map((source) =>
        h("button", { "aria-pressed": String(source === current), onclick: () => { this._source = source.config.id; this._render(); } }, source.config.name)))
        : h("h2", { style: "font-weight:400;margin:0 0 16px" }, name),
      h("div", { className: "grid" }, cards));
    this._startGraphs();
  }

  _noSources() {
    return h("div", { className: "empty" }, h("h2", {}, "No heat sources yet"),
      h("p", {}, "Add your heat pump, gas boiler or whatever heats your home, and assign the areas it heats."),
      this._admin ? h("div", { className: "row" }, h("button", { className: "btn", onclick: () => { this._openSetup("sources"); this._editSource(null); } }, "Add heat source")) : null);
  }

  _used(circuit) {
    return !!(circuit.regulation || circuit.actual || circuit.target);
  }

  _plainState(entityId) {
    const state = this._hass.states[entityId];
    if (!state || ["unavailable", "unknown"].includes(state.state)) return "–";
    if (this._hass.formatEntityState) return this._hass.formatEntityState(state);
    return `${label(state.state)} ${state.attributes.unit_of_measurement || ""}`.trim();
  }

  _range(curve, index) {
    const from = index ? curve[index - 1].below : null;
    const to = curve[index].below;
    const unit = this._data.unit;
    if (from === null && to === null) return "Always";
    if (from === null) return `Below ${to} ${unit}`;
    if (to === null) return `${from} ${unit} and above`;
    return `${from} to ${to} ${unit}`;
  }

  _circuitCard(title, circuit) {
    if (!circuit.regulation) return h("section", { className: "card" }, h("h2", {}, title), this._dial(circuit));
    const domain = circuit.regulation.split(".")[0];
    const select = h("select", {
      "aria-label": `${title} mode`,
      onchange: () => domain === "climate"
        ? this._call("climate", "set_hvac_mode", { entity_id: circuit.regulation, hvac_mode: select.value })
        : this._call("water_heater", "set_operation_mode", { entity_id: circuit.regulation, operation_mode: select.value }),
    });
    const update = () => {
      const now = this._read(circuit);
      if (select.options.length !== now.modes.length)
        select.replaceChildren(...now.modes.map((mode) => h("option", { value: mode }, label(mode))));
      select.value = now.mode;
      select.disabled = !now.available;
      select.hidden = !now.modes.length;
    };
    update();
    this._live.push({ entities: [circuit.regulation], update });
    return h("section", { className: "card" }, h("h2", {}, title), this._dial(circuit), select);
  }

  /* ------------------------------------------------- setup of the new parts */

  _openSetup(section) {
    this._setup = section;
    this._open("setup");
  }

  _setupTabs() {
    return h("div", { className: "chips", role: "group", "aria-label": "Setup section" },
      [["rooms", "Rooms"], ["sources", "Heat sources"], ["views", "Floor views"]].map(([id, text]) =>
        h("button", { "aria-pressed": String(this._setup === id || (id === "sources" && ["source", "curve"].includes(this._setup))), onclick: () => this._openSetup(id) }, text)));
  }

  /** A select that keeps a chosen entity even if it is missing at the moment. */
  _entitySelect(groups, value, first) {
    const known = groups.some(([, list]) => list.some((item) => item.entity_id === value));
    const el = h("select", {}, first === null ? null : h("option", { value: "" }, first),
      value && !known ? h("option", { value }, `${value} (not found)`) : null,
      groups.filter(([, list]) => list.length).map(([title, list]) => {
        const options = list.map((item) => h("option", { value: item.entity_id }, item.name));
        return title ? h("optgroup", { label: title }, options) : options;
      }).flat());
    el.value = value || "";
    return el;
  }

  _saveRow(save) {
    const message = h("p", { className: "status", role: "status", style: "margin:0" });
    const button = h("button", { className: "btn", onclick: async () => {
      button.disabled = true;
      try {
        const wrong = await save();
        setText(message, wrong || "Saved");
      } catch (err) {
        setText(message, `Not saved: ${err.message}`);
      }
      button.disabled = false;
    } }, "Save");
    return h("div", { className: "row" }, button, message);
  }

  async _setupSources() {
    const { sources } = this._data;
    if (!sources.length) return this._noSources();
    const areas = this._floors.flatMap((floor) => floor.areas);
    const names = (ids) => areas.filter((area) => ids.includes(area.area_id)).map((area) => area.name).join(", ");
    const mapped = new Set(sources.flatMap((source) => source.config.areas));
    const open = areas.filter((area) => area.climate && !mapped.has(area.area_id));
    return h("div", {},
      h("div", { className: "row", style: "margin-bottom:16px" },
        h("button", { className: "btn", onclick: () => this._editSource(null) }, "Add heat source")),
      open.length ? h("p", { className: "status", style: "margin:0 0 16px" }, `Areas with a thermostat but without a heat source: ${open.map((area) => area.name).join(", ")}`) : null,
      h("div", { className: "card list" }, sources.map(({ config }) => h("div", { className: "item" },
        h("div", {}, h("h2", {}, config.name),
          h("p", {}, KINDS[config.kind]),
          h("p", {}, config.areas.length ? `Areas: ${names(config.areas)}` : "No areas assigned")),
        this._curveEntity(config) ? h("button", { className: "btn plain", "aria-label": `Heating curve of ${config.name}`,
          onclick: () => { this._editing = config.id; this._openSetup("curve"); } }, `Heating curve: ${config.curve_enabled ? "on" : "off"}`) : null,
        h("button", { className: "btn plain", "aria-label": `Edit ${config.name}`, onclick: () => this._editSource(config.id) }, "Edit")))));
  }

  _curveEntity({ heating }) {
    return [heating.target, heating.regulation].find((id) => id && ["number", "climate"].includes(id.split(".")[0])) || null;
  }

  _editSource(id) {
    this._editing = id;
    this._openSetup("source");
  }

  _back(name) {
    return h("div", { className: "row", style: "margin-bottom:16px" },
      h("button", { className: "btn plain", style: "padding-left:0", onclick: () => this._openSetup("sources") }, "Back to heat sources"),
      name ? h("strong", {}, name) : null);
  }

  async _setupSource() {
    const options = await this._loadOptions();
    if (!options) return null;
    const old = this._data.sources.find((source) => source.config.id === this._editing)?.config;
    const none = { regulation: null, actual: null, target: null };
    const field = (text, input, hint) =>
      h("div", { className: "field" }, h("label", {}, text, input), hint ? h("p", { className: "hint" }, hint) : null);

    const device = this._entitySelect([["", options.source_devices.map((item) => ({ entity_id: item.device_id, name: item.name }))]],
      old?.device_id, options.source_devices.length ? "Choose a device" : "No heat pump or boiler found");
    const body = h("div");
    let form = null;

    // Entities of the chosen device come first, everything else stays available below.
    const build = (config, own) => {
      const mine = new Set(own.map((item) => item.entity_id));
      const groups = (lists) => {
        const all = lists.flat();
        return [["This device", all.filter((item) => mine.has(item.entity_id))], ["All others", all.filter((item) => !mine.has(item.entity_id))]];
      };
      const circuit = (part, regulations) => ({
        regulation: this._entitySelect(groups([regulations]), config[part].regulation, "Nothing, display only"),
        actual: this._entitySelect(groups([options.temperature_sensors]), config[part].actual, 'From "Controlled by"'),
        target: this._entitySelect(groups([options.setpoints, options.temperature_sensors]), config[part].target, 'From "Controlled by"'),
      });
      const name = h("input", { type: "text", maxLength: 100, value: config.name || "" });
      const kind = h("select", {}, Object.entries(KINDS).map(([value, text]) => h("option", { value }, text)));
      kind.value = config.kind;
      const heating = circuit("heating", options.regulations.filter((item) => item.entity_id.startsWith("climate.")));
      const water = circuit("hot_water", options.regulations);
      const outdoor = this._entitySelect(groups([options.temperature_sensors]), config.outdoor_sensor, "Not used");

      const pick = (id, text, selected, small) => h("label", { className: "pick" },
        h("input", { type: "checkbox", checked: selected.has(id), onchange: (event) => event.target.checked ? selected.add(id) : selected.delete(id) }),
        h("span", {}, text, small ? h("small", {}, small) : null));
      const areas = new Set(config.areas);
      const owner = new Map(this._data.sources.filter((source) => source.config.id !== old?.id)
        .flatMap((source) => source.config.areas.map((area) => [area, source.config.name])));
      const areaLists = this._floors.filter((floor) => floor.areas.length).map((floor) => {
        const list = h("div", { className: "picks", style: "margin-bottom:12px" });
        const draw = () => list.replaceChildren(...floor.areas.map((area) =>
          pick(area.area_id, area.name, areas, owner.has(area.area_id) ? `Now heated by ${owner.get(area.area_id)}, will be moved` : "")));
        draw();
        return h("fieldset", { style: "margin-bottom:8px" }, h("legend", { style: "width:100%" }, h("span", { className: "row" }, floor.name,
          h("button", { className: "btn plain push", "aria-label": `Choose all areas with a thermostat on ${floor.name}`, onclick: () => {
            for (const area of floor.areas) if (area.climate) areas.add(area.area_id);
            draw();
          } }, "All with thermostat"))), list);
      });
      const details = new Set(config.details);
      const shown = [...own];
      for (const id of details) if (!mine.has(id)) shown.push({ entity_id: id, name: this._name(id) });
      const read = (part) => Object.fromEntries(Object.entries(part).map(([key, el]) => [key, el.value || null]));

      form = h("div", {},
        field("Name", name), field("Type", kind),
        h("h3", {}, "Heating"),
        field("Controlled by", heating.regulation, "A climate entity of this heat source, not of a room. Choose nothing if it only has sensors."),
        field("Actual temperature", heating.actual), field("Set temperature", heating.target),
        h("h3", {}, "Hot water"),
        field("Controlled by", water.regulation),
        field("Actual temperature", water.actual), field("Set temperature", water.target),
        h("h3", {}, "Outdoors"), field("Outdoor temperature", outdoor, "Needed for the heating curve."),
        h("h3", {}, "Areas heated by it"), areaLists,
        shown.length ? [h("h3", {}, "Also show"), h("div", { className: "picks", style: "margin-bottom:18px" },
          shown.map((item) => pick(item.entity_id, item.name, details, this._plainState(item.entity_id))))] : null,
        h("div", { className: "row" }, this._saveRow(async () => {
          if (!name.value.trim()) return "Enter a name.";
          const source = {
            name: name.value, kind: kind.value, device_id: device.value || null, heating: read(heating), hot_water: read(water),
            outdoor_sensor: outdoor.value || null, areas: [...areas], details: [...details],
          };
          if (!this._used(source.heating) && !this._used(source.hot_water)) return "Choose at least one temperature for heating or hot water.";
          if (old) source.id = old.id;
          const { id } = await this._ws("source/save", { source });
          this._source = id;
          this._openSetup("sources");
          return "";
        }), old ? h("button", { className: "btn danger push", onclick: () => this._confirmDeleteSource(old) }, "Delete") : null));
      body.replaceChildren(form);
    };

    const propose = async (fresh) => {
      if (!device.value) return;
      let found;
      try {
        found = await this._ws("source/propose", { device_id: device.value });
      } catch (err) {
        body.replaceChildren(h("p", { className: "error", role: "alert" }, err.message));
        return;
      }
      build(fresh ? { ...found, areas: old?.areas || [] } : old, found.entities);
    };
    device.addEventListener("change", () => propose(true));
    if (old?.device_id) await propose(false);
    else if (old) build(old, []);
    return h("div", {}, this._back(old?.name), h("div", { className: "card form" },
      field("Device", device, "Choosing a device fills in everything below. For a gateway, the devices behind it are included."),
      old ? null : h("button", { className: "btn plain", style: "padding-left:0", onclick: () => {
        device.value = "";
        build({ name: "", kind: "other", heating: none, hot_water: none, outdoor_sensor: null, areas: [], details: [] }, []);
      } }, "My device is not in the list"),
      body));
  }

  _confirmDeleteSource(config) {
    const error = h("p", { className: "error", role: "alert", hidden: true });
    this._show([h("h2", {}, `Delete ${config.name}?`),
      h("p", {}, "The device keeps its current settings. Its heating curve and areas are removed here."), error,
      h("div", { className: "row" },
        h("button", { className: "btn plain push", onclick: () => this._dialog.close() }, "Cancel"),
        h("button", { className: "btn danger", onclick: async () => {
          try {
            await this._ws("source/delete", { source_id: config.id });
            this._dialog.close();
            this._openSetup("sources");
          } catch (err) {
            setText(error, err.message);
            error.hidden = false;
          }
        } }, "Delete heat source"))]);
  }

  /** Automations that also set the temperature of the heat pump. */
  async _rivals(regulation) {
    if (!regulation) return [];
    const device = this._hass.entities?.[regulation]?.device_id;
    const related = await Promise.all([
      this._hass.callWS({ type: "search/related", item_type: "entity", item_id: regulation }),
      device ? this._hass.callWS({ type: "search/related", item_type: "device", item_id: device }) : {},
    ]);
    const ids = [...new Set(related.flatMap((result) => result.automation || []))]
      .filter((id) => this._hass.states[id]?.state === "on");
    const found = await Promise.all(ids.map(async (id) => {
      const { config } = await this._hass.callWS({ type: "automation/config", entity_id: id });
      return /climate\.set_temperature|number\.set_value/.test(JSON.stringify(config)) ? id : null;
    }));
    return found.filter(Boolean);
  }

  async _setupCurve() {
    const config = this._data.sources.find((source) => source.config.id === this._editing)?.config;
    if (!config) return this._setupSources();
    const withMode = !config.heating.target?.startsWith("number.");
    const unit = this._data.unit;
    const available = this._hass.states[config.heating.regulation]?.attributes.hvac_modes || [];
    const modes = ["heat", "auto", "cool", "heat_cool"].filter((mode) =>
      available.length ? available.includes(mode) : mode !== "heat_cool");
    const enabled = h("input", { type: "checkbox", checked: config.curve_enabled });
    let steps = config.curve.map((step) => ({ ...step }));
    const body = h("tbody");
    const draw = () => body.replaceChildren(...steps.map((step, index) => {
      const last = index === steps.length - 1;
      const input = (key, text, attributes) => h("input", {
        type: "number", step: 0.5, value: step[key] ?? "", "aria-label": `${text}, step ${index + 1}`, ...attributes,
        oninput: (event) => { step[key] = number(event.target.value); },
        onchange: () => draw(),
      });
      const mode = h("select", { "aria-label": `Mode, step ${index + 1}`, onchange: () => { step.hvac_mode = mode.value; } },
        [...new Set([...modes, step.hvac_mode])].map((value) => h("option", { value }, label(value))));
      mode.value = step.hvac_mode;
      const from = index ? steps[index - 1].below : null;
      return h("tr", {},
        h("td", {}, from === null ? "–" : `${from} ${unit}`),
        h("td", {}, last ? "and above" : input("below", "Outdoors below")),
        h("td", {}, input("temperature", "Heating temperature")), withMode ? h("td", {}, mode) : null,
        h("td", {}, last || steps.length < 2 ? "" : h("button", {
          className: "btn danger", "aria-label": `Remove step ${index + 1}`,
          onclick: () => { steps = steps.filter((other) => other !== step); draw(); },
        }, "Remove")));
    }));
    draw();
    const add = h("button", { className: "btn plain", onclick: () => {
      const last = steps[steps.length - 1];
      const before = steps[steps.length - 2];
      steps.splice(steps.length - 1, 0, { ...last, below: before && before.below !== null ? before.below + 5 : 0 });
      draw();
    } }, "Add step");

    const warning = h("div", { className: "note", hidden: true, style: "margin:0 0 18px" });
    const check = async () => {
      let rivals = [];
      try {
        rivals = await this._rivals(this._curveEntity(config));
      } catch (err) {
        /* Only a hint, the curve works without it. */
      }
      warning.hidden = !rivals.length;
      warning.replaceChildren(
        h("p", { style: "margin:0 0 8px" }, "These automations also set the temperature of this heat source. Turn them off when you use the curve, so that only one of them decides:"),
        h("ul", { style: "margin:0 0 8px" }, rivals.map((id) => h("li", {}, this._name(id)))),
        h("button", { className: "btn", onclick: async () => {
          if (await this._call("automation", "turn_off", { entity_id: rivals })) warning.hidden = true;
        } }, `Turn off ${rivals.length} ${rivals.length === 1 ? "automation" : "automations"}`));
    };
    check();
    return h("div", {}, this._back(`Heating curve of ${config.name}`), h("div", { className: "card form" },
      config.outdoor_sensor ? null : h("p", { className: "note", style: "margin:0 0 18px" }, "First choose an outdoor temperature for this heat source under Edit."),
      warning,
      h("label", { className: "check" }, enabled, "Set the heating from the outdoor temperature"),
      h("p", { className: "hint", style: "margin:-8px 0 18px" }, "The heating is set whenever the outdoor temperature changes. A manual change lasts until then. If the heating is off, it stays off."),
      h("div", { style: "overflow-x:auto" }, h("table", {}, h("thead", {}, h("tr", {},
        ["Outdoors from", `To below (${unit})`, `Heating (${unit})`, ...(withMode ? ["Mode"] : []), ""].map((text) => h("th", {}, text)))), body)),
      h("div", { style: "margin:8px 0 18px" }, add),
      this._saveRow(async () => {
        if (steps.some((step, index) => step.temperature === null || (index < steps.length - 1 && step.below === null)))
          return "Fill in every temperature.";
        if (steps.some((step, index) => index && index < steps.length - 1 && step.below <= steps[index - 1].below))
          return "The outdoor temperatures have to rise from step to step.";
        await this._ws("source/save", { source: { id: config.id, curve_enabled: enabled.checked, curve: steps } });
        return "";
      })));
  }

  async _setupViews() {
    const options = await this._loadOptions();
    if (!options) return null;
    const selects = new Map();
    const sections = this._floors.filter((floor) => floor.areas.length).flatMap((floor) => [
      h("h3", {}, floor.name),
      ...floor.areas.map((area) => {
        const automatic = area.automatic ? `Automatic: ${this._name(area.automatic)}` : "Automatic: none found, not shown";
        const select = this._entitySelect([["Temperature sensors", options.temperature_sensors], ["Thermostats", options.thermostats]],
          area.override === "none" ? null : area.override, automatic);
        select.insertBefore(h("option", { value: "none" }, "Don't show this area"), select.children[1] || null);
        select.value = area.override || "";
        selects.set(area.area_id, select);
        return h("div", { className: "field" }, h("label", {}, area.name, select));
      }),
    ]);
    return h("div", { className: "card form" },
      h("p", { className: "hint", style: "margin:0 0 18px" }, "Every area with a temperature appears on its floor. Areas with a thermostat also get a dial. Change a temperature here if the automatic choice is wrong."),
      sections,
      this._saveRow(() => this._ws("views/save", {
        views: Object.fromEntries([...selects].filter(([, el]) => el.value).map(([id, el]) => [id, el.value])),
      }).then(() => "")));
  }

  /* ---------------------------------------------------------------- setup */

  _renderSetup() {
    if (this._setup !== "rooms") {
      if (this._shown === `setup-${this._setup}`) return;
      if (!this._floors) return;
      this._shown = `setup-${this._setup}`;
      const body = h("div", {}, h("p", { className: "status" }, "Loading…"));
      this._page.replaceChildren(this._setupTabs(), body);
      const build = { sources: "_setupSources", source: "_setupSource", curve: "_setupCurve", views: "_setupViews" }[this._setup];
      this[build]().then((content) => content && body.replaceChildren(content));
      return;
    }
    const key = "setup" + JSON.stringify(this._data.rooms.map((room) => [room.config, room.channels.map((c) => c.name)]));
    if (this._shown === key) return;
    this._shown = key;
    if (!this._data.rooms.length) {
      this._page.replaceChildren(this._setupTabs(), this._emptyState());
      return;
    }
    const name = (entityId) => this._hass.states[entityId]?.attributes.friendly_name || entityId;
    this._page.replaceChildren(
      this._setupTabs(),
      h("div", { className: "row", style: "margin-bottom:16px" },
        h("button", { className: "btn", onclick: () => this._editRoom() }, "Add room"),
        h("button", { className: "btn plain", onclick: () => this._importRooms() }, "Add one per Bosch thermostat")),
      h("div", { className: "card list" }, this._data.rooms.map((room) =>
        h("div", { className: "item" },
          h("div", {}, h("h2", {}, room.config.name),
            h("p", {}, `Thermostat: ${name(room.config.thermostat)}`),
            h("p", {}, room.channels.length
              ? `Channels: ${room.channels.map((channel) => channel.name).join(", ")}` : "No channels assigned")),
          h("button", { className: "btn plain", "aria-label": `Edit ${room.config.name}`,
            onclick: () => this._editRoom(room.config) }, "Edit")))));
  }

  async _loadOptions() {
    try {
      return await this._ws("options");
    } catch (err) {
      this._problem.textContent = `Devices could not be loaded: ${err.message}`;
      this._problem.hidden = false;
      return null;
    }
  }

  async _importRooms() {
    const options = await this._loadOptions();
    if (!options) return;
    const used = new Set(this._data.rooms.map((room) => room.config.thermostat));
    const areas = new Map(options.areas.map((area) => [area.area_id, area.name]));
    const taken = new Set(this._data.rooms.map((room) => room.config.area_id));
    const missing = [];
    const skipped = [];
    for (const thermostat of options.thermostats) {
      if (!thermostat.bosch || !thermostat.has_temperature || used.has(thermostat.entity_id)) continue;
      if (areas.has(thermostat.area_id) && !taken.has(thermostat.area_id)) {
        taken.add(thermostat.area_id);
        missing.push(thermostat);
      } else skipped.push(thermostat);
    }
    const skippedNote = skipped.length
      ? h("p", { className: "hint", style: "margin-bottom:20px" },
        `Not included, because they have no area or their area already has a room: ${skipped.map((t) => t.name).join(", ")}.`)
      : null;
    const close = () => this._dialog.close();
    const error = h("p", { className: "error", role: "alert", hidden: true });
    const add = h("button", { className: "btn", onclick: async () => {
      add.disabled = true;
      try {
        for (const thermostat of missing)
          await this._ws("room/save", { room: { area_id: thermostat.area_id, thermostat: thermostat.entity_id, channels: [] } });
        close();
        this._open("setup");
      } catch (err) {
        setText(error, err.message);
        error.hidden = false;
        add.disabled = false;
      }
    } }, `Add ${missing.length} ${missing.length === 1 ? "room" : "rooms"}`);
    this._show(missing.length
      ? [h("h2", {}, "Add one room per Bosch thermostat"),
        h("ul", {}, missing.map((thermostat) => h("li", {}, areas.get(thermostat.area_id)))), skippedNote,
        h("p", { className: "hint", style: "margin-bottom:20px" }, "You assign the channels afterwards with Edit."), error,
        h("div", { className: "row" }, h("button", { className: "btn plain push", onclick: close }, "Cancel"), add)]
      : [h("h2", {}, "Nothing to add"),
        skippedNote || h("p", {}, options.thermostats.some((t) => t.bosch)
          ? "Every Bosch thermostat already has a room."
          : "No Bosch thermostat was found. Check that the Bosch SHC integration is set up."),
        h("div", { className: "row" }, h("button", { className: "btn push", onclick: close }, "Close"))]);
  }

  _show(content) {
    this._dialog.replaceChildren(...content.filter(Boolean));
    if (!this._dialog.open) this._dialog.showModal();
  }

  async _editRoom(room) {
    const options = await this._loadOptions();
    if (!options) return;
    const owner = new Map();
    for (const other of this._data.rooms)
      if (other.config.id !== room?.id)
        for (const entityId of other.config.channels) owner.set(entityId, other.config.name);

    const select = (list, value, first) => {
      const known = list.some((item) => item.entity_id === value);
      const option = (item) => h("option", { value: item.entity_id }, item.label || item.name);
      const bosch = list.filter((item) => item.bosch);
      const others = list.filter((item) => !item.bosch);
      const el = h("select", {}, h("option", { value: "" }, first),
        value && !known ? option({ entity_id: value, name: `${value} (not found)` }) : null,
        bosch.length ? h("optgroup", { label: "Bosch SHC" }, bosch.map(option)) : null,
        others.length ? h("optgroup", { label: "Other" }, others.map(option)) : null);
      el.value = value || "";
      return el;
    };

    const taken = new Set(this._data.rooms.filter((other) => other.config.id !== room?.id)
      .map((other) => other.config.area_id));
    const areaNames = new Map(options.areas.map((item) => [item.area_id, item.name]));
    const area = h("select", {}, h("option", { value: "" }, "Choose an area"),
      options.areas.map((item) => h("option", { value: item.area_id, disabled: taken.has(item.area_id) },
        item.name + (taken.has(item.area_id) ? " (already has a room)" : ""))));
    area.value = areaNames.has(room?.area_id) ? room.area_id : "";
    const thermostat = select(
      options.thermostats.map((t) => {
        const place = areaNames.get(t.area_id);
        return { ...t, label: t.name + (place && !t.name.includes(place) ? ` (${place})` : "") };
      }),
      room?.thermostat, "Choose a thermostat");
    // Each one suggests the other, but never replaces what the person chose.
    let suggested = "";
    area.addEventListener("change", () => {
      if (thermostat.value && thermostat.value !== suggested) return;
      suggested = options.thermostats.find((t) => t.has_temperature && t.area_id === area.value)?.entity_id || "";
      thermostat.value = suggested;
    });
    thermostat.addEventListener("change", () => {
      suggested = "";
      const areaId = options.thermostats.find((t) => t.entity_id === thermostat.value)?.area_id;
      if (!area.value && areaNames.has(areaId) && !taken.has(areaId)) area.value = areaId;
    });
    const sensor = select(options.temperature_sensors, room?.temperature_sensor, "Use the thermostat's own temperature");
    const min = h("input", { type: "number", min: 0, max: 100, step: 1, value: room?.min_level ?? 0 });
    const max = h("input", { type: "number", min: 0, max: 100, step: 1, value: room?.max_level ?? 100 });

    const selected = new Set(room?.channels || []);
    const list = [...options.channels];
    for (const entityId of selected)
      if (!list.some((channel) => channel.entity_id === entityId))
        list.push({ entity_id: entityId, name: entityId, device: "Not found", enabled: true, writable: true });
    const picks = list.map((channel) => {
      const reason = owner.has(channel.entity_id) ? `Used in ${owner.get(channel.entity_id)}`
        : !channel.enabled ? "Entity is disabled in Home Assistant"
          : !channel.writable ? "Read-only, needs FALMOT firmware 1.6 or later" : "";
      const blocked = owner.has(channel.entity_id) || !channel.enabled;
      const state = this._hass.states[channel.entity_id]?.state;
      const level = state !== undefined && !Number.isNaN(Number(state)) ? `${Math.round(Number(state))} %` : "";
      return h("label", { className: `pick${blocked ? " off" : ""}` },
        h("input", {
          type: "checkbox", checked: selected.has(channel.entity_id),
          disabled: blocked && !selected.has(channel.entity_id),
          onchange: (event) => event.target.checked ? selected.add(channel.entity_id) : selected.delete(channel.entity_id),
        }),
        h("span", {}, channel.channel ? `${channel.device} · Channel ${channel.channel}` : channel.device,
          h("small", {}, reason ? `${channel.name} · ${reason}` : channel.name)),
        level);
    });

    const error = h("p", { className: "error", role: "alert", hidden: true });
    const fail = (text) => { setText(error, text); error.hidden = false; };
    const close = () => this._dialog.close();
    const save = h("button", { className: "btn", onclick: async () => {
      if (!area.value) return fail("Choose an area.");
      if (!thermostat.value) return fail("Choose a thermostat. It provides the set temperature, a temperature sensor alone is not enough.");
      if (!min.value || !max.value || !min.checkValidity() || !max.checkValidity())
        return fail("Lowest and highest level must be whole numbers from 0 to 100.");
      save.disabled = true;
      const data = {
        area_id: area.value, thermostat: thermostat.value, temperature_sensor: sensor.value || null,
        channels: [...selected], min_level: Number(min.value), max_level: Number(max.value),
      };
      if (room) data.id = room.id;
      try {
        await this._ws("room/save", { room: data });
        close();
      } catch (err) {
        fail(err.message);
        save.disabled = false;
      }
    } }, "Save");
    const remove = room ? h("button", { className: "btn danger", onclick: () => this._confirmDelete(room) }, "Delete room") : null;

    this._show([
      h("h2", {}, room ? `Edit ${room.name}` : "Add room"),
      h("div", { className: "field" }, h("label", {}, "Area", area), options.areas.length ? null
        : h("p", { className: "hint" }, "Home Assistant has no areas yet. Create them under Settings > Areas.")),
      h("div", { className: "field" }, h("label", {}, "Thermostat", thermostat),
        h("p", { className: "hint" }, "Provides the set temperature and the actual temperature.")),
      h("fieldset", {}, h("legend", {}, "FALMOT channels"), picks.length
        ? h("div", { className: "picks" }, picks)
        : h("p", { className: "hint" }, "No FALMOT channel was found. Check that Homematic(IP) Local for OpenCCU is set up.")),
      h("div", { className: "field" }, h("label", {}, "Actual temperature from", sensor),
        h("p", { className: "hint" }, "Optional. Only change this to measure with a different sensor.")),
      h("div", { className: "field" },
        h("div", { className: "two" }, h("label", {}, "Lowest level (%)", min), h("label", {}, "Highest level (%)", max)),
        h("p", { className: "hint" }, "Limits in auto mode while the thermostat is heating.")),
      error,
      h("div", { className: "row" }, remove, h("button", { className: "btn plain push", onclick: close }, "Cancel"), save),
    ]);
  }

  _confirmDelete(room) {
    const error = h("p", { className: "error", role: "alert", hidden: true });
    this._show([
      h("h2", {}, `Delete ${room.name}?`),
      h("p", {}, "Its valves stay at their current level and are no longer controlled."), error,
      h("div", { className: "row" },
        h("button", { className: "btn plain push", onclick: () => this._dialog.close() }, "Cancel"),
        h("button", { className: "btn danger", onclick: async () => {
          try {
            await this._ws("room/delete", { room_id: room.id });
            this._dialog.close();
          } catch (err) {
            setText(error, err.message);
            error.hidden = false;
          }
        } }, "Delete room")),
    ]);
  }

  /* ------------------------------------------------------------- settings */

  _renderSettings() {
    this._shown = "settings";
    this._live = [];
    const message = h("p", { className: "status", role: "status" });
    const inputs = {};
    const fields = SETTINGS.map(([key, label, min, max, step, hint]) => {
      inputs[key] = h("input", { type: "number", min, max, step, value: this._data.settings[key] });
      return h("div", { className: "field" }, h("label", {}, label, inputs[key]), h("p", { className: "hint" }, hint));
    });
    const save = h("button", { className: "btn", onclick: async () => {
      const wrong = SETTINGS.find(([key]) => !inputs[key].value || !inputs[key].checkValidity());
      if (wrong) return setText(message, `${wrong[1]}: enter a value from ${wrong[2]} to ${wrong[3]}, in steps of ${wrong[4]}.`);
      save.disabled = true;
      try {
        await this._ws("settings/save", {
          settings: Object.fromEntries(Object.entries(inputs).map(([key, input]) => [key, Number(input.value)])),
        });
        setText(message, "Saved");
      } catch (err) {
        setText(message, `Not saved: ${err.message}`);
      }
      save.disabled = false;
    } }, "Save");
    this._page.replaceChildren(h("div", { className: "card settings" }, fields, h("div", { className: "row" }, save, message)));
  }
}

if (!customElements.get("central-heating-management-panel"))
  customElements.define("central-heating-management-panel", CentralHeatingManagementPanel);
