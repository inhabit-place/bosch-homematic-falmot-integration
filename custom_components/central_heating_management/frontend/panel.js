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

class CentralHeatingManagementPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._tab = "rooms";
    this._cards = new Map();
    this._data = null;
    this._options = null;
    this._build();
  }

  set hass(hass) {
    const connection = this._hass?.connection;
    this._hass = hass;
    if (connection !== hass.connection) this._subscribe();
    const admin = !!hass.user?.is_admin;
    if (admin !== this._admin) {
      this._admin = admin;
      this._nav.hidden = !admin;
      this._render();
    }
  }

  set narrow(narrow) {
    this._menu.hidden = !narrow;
  }

  connectedCallback() {
    if (this._hass) this._subscribe();
  }

  disconnectedCallback() {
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
    this._nav = h("nav", { role: "tablist", hidden: true },
      [["rooms", "Rooms"], ["setup", "Setup"], ["settings", "Settings"]].map(([id, label]) =>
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
    const tab = this._admin ? this._tab : "rooms";
    if (tab === "rooms") this._renderRooms();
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
        lines.push(`Does not keep the level it is given: ${names(by("not_holding"))}. ` +
          "Check in OpenCCU that hydraulic balancing is off and that no wall thermostat is linked to the channel.");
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

  /* ---------------------------------------------------------------- setup */

  _renderSetup() {
    const key = "setup" + JSON.stringify(this._data.rooms.map((room) => [room.config, room.channels.map((c) => c.name)]));
    if (this._shown === key) return;
    this._shown = key;
    if (!this._data.rooms.length) {
      this._page.replaceChildren(this._emptyState());
      return;
    }
    const name = (entityId) => this._hass.states[entityId]?.attributes.friendly_name || entityId;
    this._page.replaceChildren(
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
