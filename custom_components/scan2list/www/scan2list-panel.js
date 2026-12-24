/* Scan2List sidebar panel: scan, recent scans, pantry, unknown products.
 * Own code, MIT. Uses the scan2list-card element for the camera. */
const TXT = {
  de: {
    title: "Scan2List", tabCodes: "Codes", byStorage: "Nach Lagerort", byCategory: "Nach Kategorie", opened: "Angebrochen", markOpened: "Als angebrochen markieren", unmarkOpened: "Nicht mehr angebrochen", thaw: "Auftauen", more: "Mehr Aktionen", noStock: "Ohne Bestand", hIn: "Zugang", hOut: "Abgang", hList: "Liste", hUndone: "storniert", hCancel: "Buchung stornieren", settings: "Einstellungen", scan: "Scannen", shopping: "Einkaufen", inventory: "Produkte", scannerSettings: "Scanner-Modus", refresh: "Aktualisieren", decrease: "Bestand verringern", increase: "Bestand erhöhen", recent: "Zuletzt gescannt", pantry: "Vorrat", unknown: "Unbekannte Produkte",
    empty: "Noch nichts.", nameIt: "Name vergeben", save: "Speichern", track: "Bestand führen",
    low: "knapp", aiNote: "KI-Schätzung, 10 % Puffer abgezogen", storages: { fridge: "Kühlschrank", pantry: "Vorrat", freezer: "Gefrierer" }, storage: "Lagerort", frozen: "Eingefroren", inFreezer: "❄ Gefrierer", soon: "bald ablaufen (Schätzung)", mhd: "MHD eintragen", mhdFor: "MHD für den letzten Einkauf", mhdHint: "Tag und Monat genügen, z. B. 1805", mhdUse: "Schätzung nutzen", mhdInvalid: "Datum nicht erkannt", until: "bis {d}", pieces: "Stück", soonOnly: "Bald ablaufen", firstOnly: "Zuerst verbrauchen", daysLeft: "ca. {n} Tage übrig", overdue: "Schätzung überschritten", shelf: "Haltbarkeit in Tagen (leer = Schätzung: {n})", typical: "meist nach {n} Tagen verbraucht", min: "Min", times: "× gescannt", noPantry: "Vorratsverwaltung ist in den Scanner-Optionen ausgeschaltet.",
    locked: "Gesperrt", qtyN: "Menge {n}x (nächster Scan)", qty6: "Menge 6x (nächster Scan)", qty12: "Menge 12x (nächster Scan)", undo: "Rückgängig (letzte Buchung)", info: "Info (nächstes Produkt, ohne Buchung)", codes: "Steuerungsbarcodes", print: "Drucken", download: "Herunterladen", closeCodes: "Schließen", codeHint: "Erst den Modus oder die Menge scannen, dann das Produkt. Sperren beendet die Buchung sofort. Rückgängig macht die letzte Buchung zurück, Info zeigt das nächste Produkt ohne Buchung.", safety: "Sicherheitsmodus", everyday: "Alltagsmodus", timeout: "Rückwechsel nach", remaining: "Noch", scanners: "Scanner", mode: "Modus", consume: "Verbrauchen", restock: "Einlagern", edit: "Mindestbestand",
    products: "Produkte", search: "Suchen…", all: "Alle", lowOnly: "Knapp", editTitle: "Produkt bearbeiten",
    rule: "Lernregel (optional, Wort/Phrase aus Produktname, keine reine Marke)",
    name: "Name", brand: "Marke", category: "Kategorie", location: "Ort (z. B. Keller)", stock: "Bestand",
    barcodes: "Weitere Barcodes", addBarcode: "Barcode hinzufügen", cancel: "Abbrechen", remove: "Entfernen",
    del: "Produkt löschen", confirmDel: "Produkt wirklich löschen?", noCat: "Ohne Kategorie", tracked: "im Vorrat",
    cats: { dairy: "Milch & Käse", meat_fish: "Fleisch & Fisch", fruit_veg: "Obst & Gemüse", bakery: "Backwaren",
      drinks: "Getränke", snacks_sweets: "Snacks & Süßes", frozen: "Tiefkühl", pantry: "Vorrat & Konserven",
      household: "Haushalt", drugstore: "Drogerie", pet: "Tier", other: "Sonstiges" },
  },
  en: {
    title: "Scan2List", tabCodes: "Codes", byStorage: "By location", byCategory: "By category", opened: "Opened", markOpened: "Mark as opened", unmarkOpened: "No longer opened", thaw: "Thaw", more: "More actions", noStock: "Out of stock", hIn: "In", hOut: "Out", hList: "List", hUndone: "cancelled", hCancel: "Cancel booking", settings: "Settings", scan: "Scan", shopping: "Shopping", inventory: "Products", scannerSettings: "Scanner mode", refresh: "Refresh", decrease: "Decrease stock", increase: "Increase stock", recent: "Recently scanned", pantry: "Pantry", unknown: "Unknown products",
    empty: "Nothing yet.", nameIt: "Give a name", save: "Save", track: "Track stock",
    low: "low", aiNote: "AI estimate, 10 % buffer deducted", storages: { fridge: "Fridge", pantry: "Pantry", freezer: "Freezer" }, storage: "Storage", frozen: "Frozen", inFreezer: "❄ Freezer", soon: "expires soon (estimate)", mhd: "Set best-before", mhdFor: "Best-before for the latest purchase", mhdHint: "Day and month are enough, e.g. 1805", mhdUse: "Use the estimate", mhdInvalid: "Date not recognised", until: "until {d}", pieces: "pcs", soonOnly: "Expiring", firstOnly: "Use first", daysLeft: "about {n} days left", overdue: "Estimate exceeded", shelf: "Shelf life in days (empty = estimate: {n})", typical: "usually used up after {n} days", min: "Min", times: "× scanned", noPantry: "Pantry is turned off in the scanner options.",
    locked: "Locked", qtyN: "Quantity {n}x (next scan)", qty6: "Quantity 6x (next scan)", qty12: "Quantity 12x (next scan)", undo: "Undo (last booking)", info: "Info (next product, no booking)", codes: "Control barcodes", print: "Print", download: "Download", closeCodes: "Close", codeHint: "Scan the mode first, then the products. Lock stops booking immediately.", safety: "Safety mode", everyday: "Everyday mode", timeout: "Reset after", remaining: "Remaining", scanners: "Scanners", mode: "Mode", consume: "Use up", restock: "Restock", edit: "Minimum stock",
    products: "Products", search: "Search…", all: "All", lowOnly: "Low", editTitle: "Edit product",
    rule: "Learning rule (optional, word/phrase from product name, not just a brand)",
    name: "Name", brand: "Brand", category: "Category", location: "Location (e.g. cellar)", stock: "Stock",
    barcodes: "Extra barcodes", addBarcode: "Add barcode", cancel: "Cancel", remove: "Remove",
    del: "Delete product", confirmDel: "Really delete this product?", noCat: "No category", tracked: "in pantry",
    cats: { dairy: "Dairy & cheese", meat_fish: "Meat & fish", fruit_veg: "Fruit & vegetables", bakery: "Bakery",
      drinks: "Drinks", snacks_sweets: "Snacks & sweets", frozen: "Frozen", pantry: "Pantry & cans",
      household: "Household", drugstore: "Drugstore", pet: "Pets", other: "Other" },
  },
};

const SET_TXT = {
  de: {
    save: "Speichern", saved: "Gespeichert, der Scanner lädt neu.", more: "Töne und Benachrichtigungsziele findest du unter Einstellungen → Geräte & Dienste → Scan2List → Konfigurieren.",
    restart: "Bitte Home Assistant einmal vollständig neu starten (Einstellungen → System → Neustart). Die Integration wurde aktualisiert, das Backend kennt diesen Befehl noch nicht.", loadFailed: "Einstellungen konnten nicht geladen werden",
    none: "Keine Scanner eingerichtet.", off: "– aus –", adminOnly: "Einstellungen ändern darf nur ein Administrator.",
    groups: { list: "Einkaufsliste", feedback: "Rückmeldung", ai: "KI (optional)", pantry: "Vorrat" },
    fields: {
      todo_entity: ["Einkaufsliste", "Auf welche Liste die Produkte kommen."],
      device_filter: ["Gerätefilter", "Teil des Scanner-Namens (Keyboard Remote). Leer = jedes Gerät."],
      duplicate_window: ["Doppelscan-Schutz (Sekunden)", "Derselbe Code wird in dieser Zeit nur einmal gebucht."],
      skip_if_on_list: ["Nicht doppelt auf die Liste", "Steht ein Produkt schon offen auf der Liste, wird es nicht noch mal hinzugefügt."],
      include_brand: ["Marke in den Eintrag", "Zum Beispiel „Weihenstephan Milch“ statt „Milch“."],
      unknown_mode: ["Unbekannte Produkte", "Was mit Barcodes passiert, die keine Datenbank kennt."],
      announce_entity: ["Ansage per Echo", "Notify-Entität eines Echos (…_speak). Leer = keine Ansage."],
      media_player: ["Lautsprecher für Töne", "Spielt Bestätigungstöne. Leer = keine Töne."],
      persistent_notification: ["Meldung in Home Assistant", "Hinweis bei unbekannten Produkten."],
      ai_task_entity: ["KI-Aufgabe (z. B. Gemini)", "Optional: schätzt Kategorie und Haltbarkeit. Leer = aus."],
      pantry_enabled: ["Vorrat führen", "Scans zählen Bestand hoch oder runter."],
      complete_on_restock: ["Beim Einlagern abhaken", "Hakt das Produkt auf der Liste ab, wenn du es einlagerst."],
      default_min_stock: ["Standard-Mindestbestand", "Darunter kommt ein Produkt auf die Liste."],
      scanner_storage: ["Lagerort dieses Scanners", "Z. B. Gefrierer für einen Scanner am Gefrierschrank."],
      require_mode: ["Sicherheitsmodus", "Gesperrt nach Neustart und Inaktivität."],
      mode_timeout: ["Rückwechsel nach (Minuten)", "Nach dieser Zeit ohne Scan geht der Scanner in den Alltagsmodus."],
    },
    options: { add_placeholder: "Als „Unbekannt 1234“ eintragen", ignore: "Ignorieren", fridge: "Kühlschrank", pantry: "Vorrat", freezer: "Gefrierer" },
  },
  en: {
    save: "Save", saved: "Saved, the scanner reloads.", more: "Sounds and notification targets are under Settings → Devices & services → Scan2List → Configure.",
    restart: "Please fully restart Home Assistant once (Settings → System → Restart). The integration was updated and the backend does not know this command yet.", loadFailed: "Could not load settings",
    none: "No scanners set up.", off: "– off –", adminOnly: "Only an administrator can change settings.",
    groups: { list: "Shopping list", feedback: "Feedback", ai: "AI (optional)", pantry: "Pantry" },
    fields: {
      todo_entity: ["Shopping list", "Which list products are added to."],
      device_filter: ["Device filter", "Part of the scanner name (Keyboard Remote). Empty = any device."],
      duplicate_window: ["Duplicate guard (seconds)", "The same code is booked only once in this time."],
      skip_if_on_list: ["No duplicates on the list", "A product already open on the list is not added again."],
      include_brand: ["Brand in the entry", "E.g. 'Weihenstephan Milk' instead of 'Milk'."],
      unknown_mode: ["Unknown products", "What happens to barcodes no database knows."],
      announce_entity: ["Speak on an Echo", "Notify entity of an Echo (..._speak). Empty = silent."],
      media_player: ["Speaker for sounds", "Plays confirmation sounds. Empty = no sounds."],
      persistent_notification: ["Message in Home Assistant", "Notice for unknown products."],
      ai_task_entity: ["AI task (e.g. Gemini)", "Optional: estimates category and shelf life. Empty = off."],
      pantry_enabled: ["Keep stock", "Scans raise or lower the stock."],
      complete_on_restock: ["Tick off when restocking", "Ticks the product off the list when you restock it."],
      default_min_stock: ["Default minimum stock", "Below this a product goes on the list."],
      scanner_storage: ["Storage of this scanner", "E.g. freezer for a scanner at the freezer."],
      require_mode: ["Safety mode", "Locked after restart and inactivity."],
      mode_timeout: ["Switch back after (minutes)", "After this time without a scan the scanner returns to everyday mode."],
    },
    options: { add_placeholder: "Add as 'Unknown 1234'", ignore: "Ignore", fridge: "Fridge", pantry: "Pantry", freezer: "Freezer" },
  },
};

class Scan2ListPanel extends HTMLElement {
  constructor() {
    super();
    this._data = { products: [], default_min_stock: 1, scanners: [], categories: [] };
    this._query = "";
    this._filter = "all";
    this._group = "category";
    this._built = false;
    this._view = "scan";
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._build();
      this._subscribe();
      this._load();
    }
    if (this._card) this._card.hass = hass;
    if (this._shopping) this._shopping.hass = hass;
  }

  set narrow(value) {
    this._narrow = value;
    const menu = this.querySelector("ha-menu-button");
    if (menu) menu.narrow = value;
  }

  set panel(value) {
    this._panel = value;
    this._renderVersion();
  }

  _renderVersion() {
    const badge = this.querySelector("#frontend-version");
    const version = this._panel?.config?.scan2list_version || this._data.frontend_version;
    if (badge) badge.textContent = version ? `v${version}` : "";
  }

  get _t() {
    const lang = ((this._hass && this._hass.language) || "en").split("-")[0];
    return TXT[lang] || TXT.en;
  }

  connectedCallback() {
    if (this._hass && !this._unsub) this._subscribe();
    if (!this._ticker) this._ticker = setInterval(() => this._tickModes(), 1000);
  }

  disconnectedCallback() {
    clearInterval(this._ticker); this._ticker = null;
    if (this._unsub) {
      this._unsub.then((fn) => fn()).catch(() => {});
      this._unsub = null;
    }
  }

  async _subscribe() {
    try {
      this._unsub = Promise.all(["scan2list_scanned", "scan2list_mode_changed"].map(event => this._hass.connection.subscribeEvents(() => this._load(), event))).then(fns => () => fns.forEach(fn => fn()));
    } catch (err) {
      /* live refresh is optional */
    }
  }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "scan2list/products" });
      this._renderLists();
      this._renderVersion();
      if (this._shopping) this._shopping._refresh();
    } catch (err) {
      this._error(err);
    }
  }

  _error(err) {
    const el = this.querySelector("#error");
    if (el) el.textContent = String((err && err.message) || err);
  }

  _build() {
    const t = this._t;
    this.innerHTML = `
      <style>
        :is(scan2list-panel,scan2list-panel-v2) { display:block; min-width:0; }
        .s2l { --s2l-tint:color-mix(in srgb,var(--primary-color) 12%,transparent); padding:14px 14px 32px; max-width:850px; margin:0 auto; box-sizing:border-box; }
        .s2l [hidden] { display:none !important; }
        .s2l-head { display:flex; align-items:center; gap:8px; padding:8px 14px; min-height:48px; box-sizing:border-box; background:var(--app-header-background-color,var(--card-background-color)); color:var(--app-header-text-color,var(--primary-text-color)); }
        .s2l-head #frontend-version { font-size:11px; opacity:.72; white-space:nowrap; }
        .s2l-head strong { font-size:20px; font-weight:650; letter-spacing:-.4px; }
        .s2l-head ha-menu-button { --mdc-icon-button-size:40px; }
        .s2l-head button { margin-left:auto; background:transparent; color:inherit; border:0; width:44px; height:44px; border-radius:12px; cursor:pointer; }
        .s2l-nav { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:4px; padding:5px; background:var(--card-background-color); border:1px solid var(--divider-color); border-radius:16px; margin-bottom:16px; }
        .s2l-nav button { display:flex; align-items:center; justify-content:center; flex-direction:column; gap:5px; font:inherit; font-size:11.5px; font-weight:600; background:transparent; border:0; border-radius:11px; min-height:56px; padding:6px 2px; color:var(--secondary-text-color); cursor:pointer; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
        .s2l-nav button[aria-pressed=true] { color:var(--primary-color); background:var(--s2l-tint); }
        .s2l-nav ha-icon { --mdc-icon-size:23px; }
        @media (max-width: 700px) {
          .s2l { padding-bottom:96px; }
          .s2l-nav { position:fixed; left:8px; right:8px; bottom:8px; z-index:5; margin:0; box-shadow:0 4px 18px rgba(0,0,0,.22); }
          .s2l-nav button { min-height:52px; font-size:10.5px; }
        }
        .s2l section { min-width:0; }
        .s2l .surface { border:1px solid var(--divider-color); background:var(--card-background-color); padding:16px; border-radius:20px; margin-top:14px; }
        .s2l h2 { margin:0 0 12px; font-size:18px; font-weight:650; letter-spacing:-.2px; }
        .s2l .row { display:flex; flex-wrap:wrap; align-items:center; gap:10px; padding:12px 0; min-width:0; border-bottom:1px solid var(--divider-color); }
        .s2l .row:last-child { border-bottom:0; padding-bottom:0; }
        .s2l .row .grow { flex:1; min-width:0; }
        .s2l .name { font-weight:600; font-size:15px; line-height:1.4; overflow-wrap:anywhere; }
        .s2l .sub { margin-top:3px; color:var(--secondary-text-color); font-size:12px; line-height:1.45; overflow-wrap:anywhere; }
        .s2l .low-badge { display:inline-block; margin-top:6px; padding:3px 8px; font-size:11px; font-weight:650; border-radius:6px; background:color-mix(in srgb,var(--error-color) 12%,transparent); color:var(--error-color); }
        .s2l .row button,.s2l dialog button,.s2l .chip { font:inherit; cursor:pointer; min-width:42px; min-height:42px; border-radius:11px; border:0; background:var(--secondary-background-color,var(--card-background-color)); color:var(--primary-text-color); padding:0 10px; }
        .s2l .row button { flex:none; }
        .s2l .row button:disabled { opacity:.45; }
        .s2l .row input,.s2l .row select,.s2l #search,.s2l dialog input,.s2l dialog select { box-sizing:border-box; padding:11px 12px; font:inherit; font-size:16px; min-width:0; min-height:44px; border:1px solid var(--divider-color); border-radius:12px; color:var(--primary-text-color); background:var(--secondary-background-color,var(--card-background-color)); color-scheme:light dark; }
        .s2l .row input { flex:1; width:0; }
        .s2l .row select { max-width:55%; font-size:14px;}
        .s2l .stock { min-width:24px; text-align:center; font-weight:650; font-variant-numeric:tabular-nums; }
        .s2l .stock-actions { display:flex; gap:4px; align-items:center; flex:none; }
        .s2l .stock-actions button { padding:0; width:36px; min-width:36px; min-height:44px; }
        .s2l .stock-actions .edit { color:var(--primary-color); }
        .s2l .stock-actions ha-icon { --mdc-icon-size:20px; }
        .s2l #error { color:var(--error-color); overflow-wrap:anywhere; }
        .s2l #error:empty { display:none; }
        .s2l .chip { min-height:38px; min-width:0; font-size:12px; padding:0 12px; border-radius:10px; white-space:nowrap; }
        .s2l .chip.on { background:var(--s2l-tint); color:var(--primary-color); font-weight:650; }
        .s2l #chips { display:flex; gap:6px; flex-wrap:wrap; margin:10px 0; }
        .s2l h3 { display:flex; align-items:center; gap:8px; margin:17px 0 0; font-size:13px; font-weight:650; color:var(--secondary-text-color); }
        .s2l h3 ha-icon { --mdc-icon-size:17px; color:var(--primary-color); }
        .s2l h3 .group-count { margin-left:auto; font-variant-numeric:tabular-nums; }
        .s2l dialog { box-sizing:border-box; border:1px solid var(--divider-color); border-radius:22px; padding:18px; width:min(440px,calc(100vw - 24px)); max-height:88dvh; overflow:auto; background:var(--card-background-color); color:var(--primary-text-color); }
        .s2l dialog::backdrop { background:rgba(0,0,0,.54); }
        .s2l dialog label { display:block; margin:12px 0 5px; font-size:12px; color:var(--secondary-text-color); }
        .s2l dialog input,.s2l dialog select { width:100%; }
        .s2l dialog #f-save { background:var(--primary-color); color:var(--text-primary-color,#fff); font-weight:600; }
        .s2l button:focus-visible,.s2l input:focus-visible,.s2l select:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }
        .s2l .searchwrap { display:flex; position:relative; align-items:center; }
        .s2l .searchwrap ha-icon { position:absolute; left:12px; color:var(--secondary-text-color); --mdc-icon-size:19px; pointer-events:none; }
        .s2l #search { width:100%; padding-left:40px; }
        @media(max-width:380px){.s2l {padding:10px 10px 28px}.s2l .surface{padding:12px}.s2l .stock-actions{gap:2px}.s2l .stock-actions button{width:32px;min-width:32px}.s2l .stock{min-width:20px}}
      </style>
      <div class="s2l-head"><ha-menu-button></ha-menu-button><strong>${t.title}</strong><span id="frontend-version"></span>
        <button id="panel-refresh" type="button" aria-label="${t.refresh}" title="${t.refresh}"><ha-icon icon="mdi:refresh"></ha-icon></button></div>
      <main class="s2l">
        <nav class="s2l-nav" aria-label="${t.title}">
          <button type="button" data-tab="scan" aria-pressed="true"><ha-icon icon="mdi:barcode-scan"></ha-icon>${t.scan}</button>
          <button type="button" data-tab="shopping" aria-pressed="false"><ha-icon icon="mdi:cart-outline"></ha-icon>${t.shopping}</button>
          <button type="button" data-tab="products" aria-pressed="false"><ha-icon icon="mdi:package-variant-closed"></ha-icon>${t.inventory}</button>
          <button type="button" data-tab="codes" aria-pressed="false"><ha-icon icon="mdi:barcode"></ha-icon>${t.tabCodes}</button>
          <button type="button" data-tab="settings" aria-pressed="false"><ha-icon icon="mdi:cog-outline"></ha-icon>${t.settings}</button>
        </nav>
        <div id="error" role="alert"></div>
        <section data-view="scan">
          <div id="cardslot"></div>
          <div id="scanner-settings" class="surface" hidden><h2>${t.scannerSettings}</h2><div id="scanners"></div></div>
          <div class="surface"><h2>${t.recent}</h2><div id="recent"></div></div>
        </section>
        <section data-view="shopping" hidden><div id="shoppingslot"></div></section>
        <section data-view="codes" hidden><div class="surface" style="margin-top:0"><h2>${t.codes}</h2><div id="codesbox"></div></div></section>
        <section data-view="settings" hidden><div id="settingsbox"></div></section>
        <section data-view="products" hidden>
          <div class="surface" style="margin-top:0"><h2>${t.products} <span id="product-count" class="sub"></span></h2>
          <div class="searchwrap"><ha-icon icon="mdi:magnify"></ha-icon><input id="search" type="search" aria-label="${t.search}" placeholder="${t.search}"></div>
          <div id="chips"></div><div id="pantry"></div></div>
          <div class="surface" id="unknown-section"><h2>${t.unknown} <span id="unknown-count" class="sub"></span></h2><div id="unknown"></div></div>
        </section>
      </main>`;
    this._renderVersion();
    this.querySelectorAll("[data-tab]").forEach(button => button.addEventListener("click", () => this._showView(button.dataset.tab)));
    this.querySelector("#panel-refresh").addEventListener("click", () => this._load());
    this.querySelector("#search").addEventListener("input", (ev) => {
      this._query = ev.target.value.trim().toLowerCase();
      this._renderLists();
    });
    const menu = this.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    customElements.whenDefined("scan2list-card-v2").then(() => {
      this._card = document.createElement("scan2list-card-v2");
      this._card.setConfig({ title: this._t.scan });
      this._card.hass = this._hass;
      this.querySelector("#cardslot").appendChild(this._card);
    });
    customElements.whenDefined("scan2list-shopping-card-v2").then(() => {
      this._shopping = document.createElement("scan2list-shopping-card-v2");
      this._shopping.setConfig({});
      this._shopping.hass = this._hass;
      this.querySelector("#shoppingslot").appendChild(this._shopping);
    });
    this._built = true;
  }


  async _loadSettings() {
    const box = this.querySelector("#settingsbox");
    try {
      this._settings = await this._hass.callWS({ type: "scan2list/settings" });
      this._renderSettings();
    } catch (err) {
      const lang = ((this._hass && this._hass.language) || "en").split("-")[0];
      const T = SET_TXT[lang] || SET_TXT.en;
      const code = err && err.code;
      box.textContent = code === "unknown_command" ? T.restart : code === "unauthorized" ? T.adminOnly : T.loadFailed + " (" + ((err && err.message) || err) + ")";
    }
  }

  _renderSettings() {
    const lang = ((this._hass && this._hass.language) || "en").split("-")[0];
    const T = SET_TXT[lang] || SET_TXT.en;
    const box = this.querySelector("#settingsbox");
    box.replaceChildren();
    const { fields, scanners } = this._settings;
    if (!scanners.length) { box.textContent = T.none; return; }
    const states = this._hass.states || {};
    for (const sc of scanners) {
      const card = document.createElement("div"); card.className = "surface";
      const h = document.createElement("h2"); h.textContent = sc.title; card.append(h);
      const inputs = {};
      let group = null;
      for (const f of fields) {
        if (f.group !== group) {
          group = f.group;
          const g = document.createElement("div"); g.className = "sub"; g.style.cssText = "margin:14px 0 4px;font-weight:650";
          g.textContent = T.groups[group] || group; card.append(g);
        }
        const [label, help] = T.fields[f.key] || [f.key, ""];
        const row = document.createElement("label"); row.style.cssText = "display:block;margin:8px 0";
        const lab = document.createElement("div"); lab.textContent = label; row.append(lab);
        let input;
        const value = sc.values[f.key];
        if (f.kind === "bool") {
          input = document.createElement("input"); input.type = "checkbox"; input.checked = !!value;
          lab.prepend(input); input.style.marginRight = "8px";
        } else if (f.kind === "int") {
          input = document.createElement("input"); input.type = "number"; input.min = f.min; input.max = f.max; input.value = value ?? "";
        } else if (f.kind === "text") {
          input = document.createElement("input"); input.type = "text"; input.value = value ?? "";
        } else {
          input = document.createElement("select");
          let opts;
          if (f.kind === "select") opts = f.options.map((o) => [o, T.options[o] || o]);
          else opts = Object.keys(states).filter((id) => id.startsWith(f.domain + ".")).sort().map((id) => [id, (states[id].attributes.friendly_name || id) + " (" + id + ")"]);
          if (!f.required) opts.unshift(["", T.off]);
          if (value && !opts.some(([id]) => id === value)) opts.push([value, value]);
          for (const [id, text] of opts) { const o = document.createElement("option"); o.value = id; o.textContent = text; o.selected = id === (value || ""); input.append(o); }
        }
        input.dataset.key = f.key; input.dataset.kind = f.kind;
        if (f.kind !== "bool") { input.style.cssText = "width:100%;box-sizing:border-box;padding:8px;margin-top:4px"; row.append(input); }
        if (help) { const hp = document.createElement("div"); hp.className = "sub"; hp.textContent = help; row.append(hp); }
        inputs[f.key] = input; card.append(row);
      }
      const msg = document.createElement("div"); msg.className = "sub"; msg.style.margin = "8px 0"; msg.setAttribute("role", "status");
      const save = document.createElement("button"); save.className = "chip on"; save.textContent = T.save;
      save.addEventListener("click", async () => {
        const values = {};
        for (const [key, input] of Object.entries(inputs)) {
          const kind = input.dataset.kind;
          if (kind === "bool") values[key] = input.checked;
          else if (kind === "int") { if (input.value === "") continue; values[key] = Number(input.value); }
          else values[key] = input.value;
        }
        msg.textContent = "";
        try {
          await this._hass.callWS({ type: "scan2list/set_settings", entry_id: sc.entry_id, values });
          msg.textContent = T.saved;
          setTimeout(() => this._load(), 1500);
        } catch (err) { msg.style.color = "var(--error-color)"; msg.textContent = (err && err.message) || String(err); }
      });
      card.append(msg, save); box.append(card);
    }
    const more = document.createElement("div"); more.className = "sub"; more.style.margin = "12px 4px"; more.textContent = T.more; box.append(more);
  }

  _showView(view) {
    if (view === this._view) return;
    if (this._view === "scan" && this._card) { this._card._stopNative(); this._card._stop(); }
    this._view = view;
    this.querySelectorAll("[data-tab]").forEach(button => button.setAttribute("aria-pressed", String(button.dataset.tab === view)));
    this.querySelectorAll("[data-view]").forEach(section => { section.hidden = section.dataset.view !== view; });
    if (view === "shopping" && this._shopping) this._shopping._refresh();
    if (view === "settings") this._loadSettings();
    if (view === "codes") this._showCodes();
  }

  _call(service, data) {
    return this._hass
      .callWS({ type: "call_service", domain: "scan2list", service, service_data: data })
      .then(() => this._load())
      .catch((err) => this._error(err));
  }

  _row(item, extra) {
    const div = document.createElement("div");
    div.className = "row";
    const grow = document.createElement("div");
    grow.className = "grow";
    const name = document.createElement("div");
    name.className = "name";
    name.textContent = item.name || item.barcode;
    const sub = document.createElement("div");
    sub.className = "sub";
    sub.textContent = [item.brand, item.barcode, item.count ? `${item.count} ${this._t.times}` : ""]
      .filter(Boolean)
      .join(" · ");
    grow.append(name, sub);
    div.append(grow);
    if (extra) extra(div, item);
    return div;
  }

  _catName(c) {
    return (c && this._t.cats[c]) || (c ? c : this._t.noCat);
  }

  _minOf(p, defMin) {
    return p.min_stock === null || p.min_stock === undefined ? defMin : p.min_stock;
  }

  _renderProducts(products, defMin, pantryOn) {
    const t = this._t;
    const named = products.filter((p) => p.name);
    const isTracked = (p) => p.stock !== null && p.stock !== undefined;
    const isLow = (p) => pantryOn && isTracked(p) && p.stock < this._minOf(p, defMin);
    const cats = [...new Set(named.map((p) => p.category).filter(Boolean))];
    const chips = this.querySelector("#chips");
    chips.replaceChildren();
    const chip = (key, label) => {
      const b = document.createElement("button");
      b.className = "chip" + (this._filter === key ? " on" : "");
      b.textContent = label;
      b.setAttribute("aria-pressed", String(this._filter === key));
      b.addEventListener("click", () => {
        this._filter = key;
        this._renderLists();
      });
      chips.append(b);
    };
    chip("all", t.all);
    if (pantryOn) chip("low", `${t.lowOnly} (${named.filter(isLow).length})`);
    if (pantryOn && named.some((p) => p.days_left !== null && p.days_left !== undefined)) chip("first", t.firstOnly);
    if (pantryOn && named.some((p) => p.expiring)) chip("soon", `${t.soonOnly} (${named.filter((p) => p.expiring).length})`);
    cats.sort((a, b) => this._catName(a).localeCompare(this._catName(b)));
    cats.forEach((c) => chip("cat:" + c, this._catName(c)));
    if (pantryOn) {
      const g = document.createElement("button");
      g.className = "chip"; g.style.marginInlineStart = "auto";
      g.textContent = this._group === "storage" ? t.byCategory : t.byStorage;
      g.addEventListener("click", () => { this._group = this._group === "storage" ? "category" : "storage"; this._renderLists(); });
      chips.append(g);
    }

    const q = this._query;
    const list = named
      .filter((p) => {
        if (this._filter === "low" && !isLow(p)) return false;
        if (this._filter === "soon" && !p.expiring) return false;
        if (this._filter === "first" && (p.days_left === null || p.days_left === undefined) && !p.opened) return false;
        if (this._filter.startsWith("cat:") && p.category !== this._filter.slice(4)) return false;
        if (!q) return true;
        const hay = [p.name, p.brand, p.location, this._catName(p.category), ...(p.barcodes || [p.barcode])]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return hay.includes(q);
      })
      .sort((a, b) =>
        this._filter === "first" || this._filter === "soon"
          ? (a.days_left ?? 9999) - (a.opened ? 1000 : 0) - ((b.days_left ?? 9999) - (b.opened ? 1000 : 0)) || a.name.localeCompare(b.name)
          : a.name.localeCompare(b.name));

    const box = this.querySelector("#pantry");
    box.replaceChildren();
    if (!list.length) {
      const p = document.createElement("div");
      p.className = "sub";
      p.textContent = t.empty;
      box.append(p);
      return;
    }
    if (this._filter === "first" || this._filter === "soon") {
      list.forEach((p) => box.append(this._productRow(p, defMin, pantryOn, isLow(p))));
      return;
    }
    const groups = new Map();
    list.forEach((p) => {
      const key = this._group === "storage" && pantryOn
        ? (p.stock > 0 ? p.storage_effective || "pantry" : "none")
        : p.category || "";
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(p);
    });
    const byStorage = this._group === "storage" && pantryOn;
    const order = ["fridge", "pantry", "freezer", "none"];
    [...groups.keys()]
      .sort((a, b) => byStorage ? order.indexOf(a) - order.indexOf(b)
        : (a === "" ? 1 : b === "" ? -1 : this._catName(a).localeCompare(this._catName(b))))
      .forEach((key) => {
        const h = document.createElement("h3");
        const icon = document.createElement("ha-icon");
        icon.setAttribute("icon", ({dairy:"mdi:cheese",meat_fish:"mdi:fish",fruit_veg:"mdi:carrot",bakery:"mdi:bread-slice-outline",drinks:"mdi:bottle-soda-outline",snacks_sweets:"mdi:cookie-outline",frozen:"mdi:snowflake",pantry:"mdi:food-variant",household:"mdi:spray-bottle",drugstore:"mdi:toothbrush",pet:"mdi:paw"})[key] || "mdi:tag-outline");
        const label = document.createElement("span");
        label.textContent = byStorage ? (key === "none" ? t.noStock : t.storages[key]) : this._catName(key);
        if (byStorage) icon.setAttribute("icon", ({fridge:"mdi:fridge-outline",pantry:"mdi:cupboard-outline",freezer:"mdi:snowflake",none:"mdi:package-variant"})[key]);
        const count = document.createElement("span"); count.className = "group-count"; count.textContent = groups.get(key).length;
        h.append(icon,label,count);
        box.append(h);
        groups.get(key).forEach((p) => box.append(this._productRow(p, defMin, pantryOn, isLow(p))));
      });
  }

  _productRow(p, defMin, pantryOn, low) {
    const t = this._t;
    return this._row(p, (div, item) => {
      const sub = div.querySelector(".sub");
      if (item.location) sub.textContent += ` · ${item.location}`;
      if (low) {
        const badge = document.createElement("span"); badge.className = "low-badge"; badge.textContent = t.low;
        div.querySelector(".grow").append(badge);
      }
      if (pantryOn && item.opened && item.stock > 0) {
        const o = document.createElement("span"); o.className = "sub"; o.style.display = "block"; o.textContent = `📂 ${t.opened}`;
        div.querySelector(".grow").append(o);
      }
      if (pantryOn && item.days_left !== null && item.days_left !== undefined) {
        const first = (item.batches || [])[0];
        const urgent = first ? first.expiring : item.expiring;
        const b2 = document.createElement("span"); b2.className = urgent ? "low-badge" : "sub";
        let text;
        if (first && first.explicit) text = t.until.replace("{d}", (window.Scan2ListExpiry ? window.Scan2ListExpiry.format(first.expires) : first.expires).slice(0, 6));
        else text = (first ? first.days_left : item.days_left) < 0 ? t.overdue : t.daysLeft.replace("{n}", first ? first.days_left : item.days_left);
        if (first && (item.batches.length > 1 || first.qty < item.stock)) text = `${first.qty} ${t.pieces}: ${text}`;
        b2.textContent = text;
        if (!urgent) b2.style.display = "block";
        div.querySelector(".grow").append(b2);
      }
      if (pantryOn && item.stock > 0 && item.storage_effective === "freezer") {
        const tag = document.createElement("span"); tag.className = "sub"; tag.style.display = "block"; tag.textContent = t.inFreezer;
        div.querySelector(".grow").append(tag);
      }
      const actions = document.createElement("div"); actions.className = "stock-actions";
      const btn = (label, fn, title) => {
        const b = document.createElement("button");
        const icon = document.createElement("ha-icon"); icon.setAttribute("icon", label); b.append(icon);
        if (title) { b.title = title; b.setAttribute("aria-label", title); }
        b.addEventListener("click", fn);
        return b;
      };
      if (pantryOn && item.stock !== null && item.stock !== undefined) {
        const num = document.createElement("div");
        num.className = "stock";
        num.textContent = item.stock;
        actions.append(
          btn("mdi:minus", () => this._call("set_stock", { barcode: item.barcode, stock: Math.max(0, item.stock - 1) }), t.decrease),
          num,
          btn("mdi:plus", () => this._call("set_stock", { barcode: item.barcode, stock: item.stock + 1 }), t.increase),
        );
      }
      if (pantryOn && item.stock > 0) {
        const extra = document.createElement("div"); extra.className = "stock-actions"; extra.hidden = true;
        extra.style.cssText = "flex-basis:100%;justify-content:flex-end";
        extra.append(btn(item.opened ? "mdi:package-variant-closed" : "mdi:package-variant", () => this._call("set_opened", { barcode: item.barcode, opened: !item.opened }), item.opened ? t.unmarkOpened : t.markOpened));
        if (item.storage_effective === "freezer") extra.append(btn("mdi:water-outline", () => this._call("thaw", { barcode: item.barcode }), t.thaw));
        else extra.append(btn("mdi:snowflake", () => this._call("set_storage", { barcode: item.barcode, storage: "freezer" }), t.frozen));
        extra.append(btn("mdi:calendar-edit", () => this._askExpiry(item), t.mhd));
        const moreBtn = btn("mdi:dots-horizontal", () => { extra.hidden = !extra.hidden; moreBtn.setAttribute("aria-expanded", String(!extra.hidden)); }, t.more);
        moreBtn.setAttribute("aria-expanded", "false");
        actions.append(moreBtn);
        div.append(extra);
      }
      const edit = btn("mdi:pencil-outline", () => this._edit(item, defMin, pantryOn), t.editTitle); edit.className = "edit"; actions.append(edit); div.append(actions);
    });
  }

  _historyRow(h) {
    const t = this._t;
    const div = document.createElement("div"); div.className = "row";
    const grow = document.createElement("div"); grow.className = "grow";
    const name = document.createElement("div"); name.className = "name";
    const label = h.kind === "in" ? t.hIn : h.kind === "out" ? t.hOut : t.hList;
    const sign = h.kind === "in" ? "+" : h.kind === "out" ? "−" : "";
    name.textContent = `${label} ${sign}${h.qty}× ${h.name || h.barcode}`;
    if (h.undone) name.style.textDecoration = "line-through";
    const sub = document.createElement("div"); sub.className = "sub";
    const when = new Date(h.ts);
    sub.textContent = [when.toLocaleString([], { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }), h.undone ? t.hUndone : ""].filter(Boolean).join(" · ");
    grow.append(name, sub); div.append(grow);
    if (!h.undone) {
      const b = document.createElement("button");
      const icon = document.createElement("ha-icon"); icon.setAttribute("icon", "mdi:close"); b.append(icon);
      const text = `${t.hCancel}: ${h.name || h.barcode}`;
      b.title = text; b.setAttribute("aria-label", text);
      b.addEventListener("click", () => this._call("undo_scan", { id: h.id }));
      div.append(b);
    }
    return div;
  }

  _askExpiry(item) {
    const t = this._t;
    const api = window.Scan2ListExpiry;
    const dlg = document.createElement("dialog");
    dlg.setAttribute("aria-label", t.mhd);
    dlg.innerHTML = `<h3 style="margin-top:0;color:inherit;font-size:18px"></h3><div class="sub" id="m-for"></div>
      <label for="m-in" class="sub" style="display:block;margin:10px 0 2px"></label>
      <input id="m-in" type="text" inputmode="numeric" autocomplete="off" style="width:100%;box-sizing:border-box;padding:10px;font-size:18px">
      <div id="m-prev" class="sub" style="min-height:1.5em;margin:6px 0"></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">
        <button id="m-save"></button><button id="m-clear"></button><button id="m-cancel"></button></div>`;
    dlg.querySelector("h3").textContent = `${t.mhd}: ${item.name || item.barcode}`;
    dlg.querySelector("#m-for").textContent = t.mhdFor;
    dlg.querySelector("label").textContent = t.mhdHint;
    dlg.querySelector("#m-save").textContent = t.save;
    dlg.querySelector("#m-clear").textContent = t.mhdUse;
    dlg.querySelector("#m-cancel").textContent = t.cancel;
    const input = dlg.querySelector("#m-in");
    const prev = dlg.querySelector("#m-prev");
    const iso = () => (api ? api.parse(input.value) : null);
    input.addEventListener("input", () => {
      const v = iso();
      prev.style.color = "";
      prev.textContent = v ? api.format(v) : input.value.trim() ? t.mhdInvalid : "";
      if (!v && input.value.trim()) prev.style.color = "var(--error-color)";
    });
    const send = (value) => {
      dlg.close();
      this._call("set_expiry", value ? { barcode: item.barcode, expires: value } : { barcode: item.barcode });
    };
    const save = () => { const v = iso(); if (v) send(v); };
    dlg.querySelector("#m-save").addEventListener("click", save);
    input.addEventListener("keydown", (ev) => { if (ev.key === "Enter") save(); });
    dlg.querySelector("#m-clear").addEventListener("click", () => send(null));
    dlg.querySelector("#m-cancel").addEventListener("click", () => dlg.close());
    dlg.addEventListener("close", () => dlg.remove());
    this.querySelector(".s2l").append(dlg);
    dlg.showModal();
    input.focus();
  }

  _edit(item, defMin, pantryOn) {
    const t = this._t;
    const cats = this._data.categories || [];
    const dlg = document.createElement("dialog");
    const field = (id, label, value, type = "text") =>
      `<label for="${id}">${label}</label><input id="${id}" type="${type}" value="${String(value ?? "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;")}">`;
    const opts = [`<option value="">${t.noCat}</option>`]
      .concat(cats.map((c) => `<option value="${c}"${c === item.category ? " selected" : ""}>${this._catName(c)}</option>`))
      .join("");
    const tracked = item.stock !== null && item.stock !== undefined;
    dlg.innerHTML = `
      <h3 style="margin-top:0;color:inherit;font-size:18px">${t.editTitle}</h3>
      <div class="sub" id="f-barcode"></div>
      ${field("f-name", t.name, item.name)}
      ${field("f-brand", t.brand, item.brand)}
      <label for="f-cat">${t.category}</label><select id="f-cat">${opts}</select>
      ${field("f-rule", t.rule, item.category_rule)}
      ${field("f-loc", t.location, item.location)}
      ${pantryOn ? field("f-stock", `${t.stock} (${t.tracked})`, tracked ? item.stock : "", "number") +
        field("f-min", `${t.edit} (${defMin})`, item.min_stock ?? "", "number") : ""}
      ${pantryOn ? `<label for="f-storage">${t.storage}</label><select id="f-storage">${["fridge", "pantry", "freezer"].map((k) => `<option value="${k}"${k === item.storage_effective ? " selected" : ""}>${t.storages[k]}</option>`).join("")}</select>` : ""}
      ${pantryOn ? field("f-shelf", t.shelf.replace("{n}", item.shelf_source === "manual" ? item.shelf_days_estimate : item.shelf_days_effective), item.shelf_days ?? "", "number") +
        (item.shelf_source === "ai" ? `<div class="sub">${t.aiNote}</div>` : "") +
        (item.typical_hold_days ? `<div class="sub">${t.typical.replace("{n}", item.typical_hold_days)}</div>` : "") : ""}
      <label>${t.barcodes}</label><div id="f-codes"></div>
      <div style="display:flex;gap:8px;margin-top:4px"><input id="f-new" placeholder="${t.addBarcode}" inputmode="numeric">
        <button id="f-add" style="padding:0 12px;font-size:14px">+</button></div>
      <div style="display:flex;gap:8px;margin-top:16px;justify-content:space-between">
        <button id="f-del" style="padding:0 12px;font-size:14px;color:var(--error-color)">${t.del}</button>
        <span><button id="f-cancel" style="padding:0 12px;font-size:14px">${t.cancel}</button>
        <button id="f-save" style="padding:0 12px;font-size:14px">${t.save}</button></span>
      </div>`;
    dlg.querySelector("#f-barcode").textContent = item.barcode;
    const codes = dlg.querySelector("#f-codes");
    (item.barcodes || []).filter((c) => c !== item.barcode).forEach((c) => {
      const r = document.createElement("div");
      r.className = "row";
      r.innerHTML = `<span class="grow"></span>`;
      r.firstChild.textContent = c;
      const rm = document.createElement("button");
      rm.textContent = "×";
      rm.title = t.remove;
      rm.addEventListener("click", () => {
        dlg.close();
        this._call("remove_barcode", { barcode: c });
      });
      r.append(rm);
      codes.append(r);
    });
    const v = (id) => dlg.querySelector(id).value.trim();
    dlg.querySelector("#f-add").addEventListener("click", () => {
      const code = v("#f-new");
      if (!code) return;
      dlg.close();
      this._call("add_barcode", { barcode: code, product: item.barcode });
    });
    dlg.querySelector("#f-cancel").addEventListener("click", () => dlg.close());
    dlg.querySelector("#f-del").addEventListener("click", () => {
      if (!window.confirm(t.confirmDel)) return;
      dlg.close();
      this._call("delete_product", { barcode: item.barcode });
    });
    dlg.querySelector("#f-save").addEventListener("click", async () => {
      const name = v("#f-name");
      if (!name) return;
      dlg.close();
      try {
        await this._hass.callWS({
          type: "call_service", domain: "scan2list", service: "set_product",
          service_data: { barcode: item.barcode, name, brand: v("#f-brand"), location: v("#f-loc"),
            ...(pantryOn ? { shelf_days: v("#f-shelf") === "" ? 0 : Number(v("#f-shelf")) } : {}),
            ...(v("#f-cat") !== (cats.includes(item.category) ? item.category : "") || v("#f-rule") ? { category: v("#f-cat") } : {}),
            ...(v("#f-rule") !== (item.category_rule || "") || v("#f-rule") ? { category_rule: v("#f-rule") } : {}) },
        });
        if (pantryOn && v("#f-storage") !== item.storage_effective) {
          await this._hass.callWS({ type: "call_service", domain: "scan2list", service: "set_storage", service_data: { barcode: item.barcode, storage: v("#f-storage") } });
        }
        if (pantryOn) {
          const data = { barcode: item.barcode };
          if (v("#f-stock") !== "") data.stock = Number(v("#f-stock"));
          if (v("#f-min") !== "") data.min_stock = Number(v("#f-min"));
          if (data.stock !== undefined || data.min_stock !== undefined) {
            await this._hass.callWS({ type: "call_service", domain: "scan2list", service: "set_stock", service_data: data });
          }
        }
      } catch (err) {
        this._error(err);
      }
      this._load();
    });
    dlg.addEventListener("close", () => dlg.remove());
    this.querySelector(".s2l").append(dlg);
    dlg.showModal();
  }

  _renderLists() {
    if (!this._built) return;
    const t = this._t;
    const { products, default_min_stock: defMin, scanners } = this._data;
    const pantryOn = scanners.some((s) => s.pantry);
    const empty = (el) => {
      const p = document.createElement("div");
      p.className = "sub";
      p.textContent = t.empty;
      el.append(p);
    };

    const recent = this.querySelector("#recent");
    recent.replaceChildren();
    const byTime = products
      .filter((p) => p.last_seen)
      .sort((a, b) => (a.last_seen < b.last_seen ? 1 : -1))
      .slice(0, 10);
    const history = this._data.history || [];
    history.slice(0, 15).forEach((h) => recent.append(this._historyRow(h)));
    if (!history.length) empty(recent);

    this._renderProducts(products, defMin, pantryOn);

    const unknown = this.querySelector("#unknown");
    unknown.replaceChildren();
    const unknownItems = products.filter((p) => !p.name);
    unknownItems.forEach((p) =>
      unknown.append(
        this._row(p, (div, item) => {
          const input = document.createElement("input");
          input.placeholder = t.nameIt;
          const save = document.createElement("button");
          save.textContent = t.save;
          save.style.padding = "0 12px";
          save.style.fontSize = "14px";
          const go = () => {
            const name = input.value.trim();
            if (name) this._call("set_product", { barcode: item.barcode, name });
          };
          save.addEventListener("click", go);
          input.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter") go();
          });
          div.append(input, save);
        }),
      ),
    );
    if (!unknownItems.length) empty(unknown);

    this.querySelector("#product-count").textContent = products.filter(p => p.name).length;
    this.querySelector("#unknown-count").textContent = unknownItems.length;
    this.querySelector("#scanner-settings").hidden = !pantryOn;
    const sc = this.querySelector("#scanners");
    sc.replaceChildren();
    scanners
      .filter((s) => s.pantry)
      .forEach((s) => {
        const row = document.createElement("div");
        row.className = "row";
        const label = document.createElement("div");
        label.className = "grow name";
        label.textContent = s.title;
        const info = document.createElement("div");
        info.className = "sub";
        info.textContent = `${s.require_mode ? t.safety : t.everyday} · ${t.timeout} ${s.mode_timeout || 10} min`;
        const countdown = document.createElement("div");
        countdown.className = "sub";
        if (s.mode_expires_at) countdown.dataset.expiry = s.mode_expires_at;
        label.append(info, countdown);
        const sel = document.createElement("select"); sel.setAttribute("aria-label", `${s.title}: ${t.mode}`);
        ["locked", "consume", "restock"].forEach((m) => {
          const o = document.createElement("option");
          o.value = m;
          o.textContent = t[m];
          o.selected = s.mode === m;
          sel.append(o);
        });
        sel.addEventListener("change", () => {
          if (s.mode_entity) {
            this._hass
              .callService("select", "select_option", { entity_id: s.mode_entity, option: sel.value })
              .then(() => this._load()).catch(err => this._error(err));
          }
        });
        row.append(label, sel);
        sc.append(row);
      });
    this._tickModes();
  }

  _tickModes() {
    for (const node of this.querySelectorAll("[data-expiry]")) {
      const seconds = Math.max(0, Math.ceil((Date.parse(node.dataset.expiry) - Date.now()) / 1000));
      node.textContent = `${this._t.remaining}: ${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
    }
  }

  _showCodes() {
    const t = this._t;
    const codes = this._data.control_codes;
    const box = this.querySelector("#codesbox");
    if (!codes || !window.Scan2ListControlCodes || !box || box.dataset.ready === JSON.stringify(Object.keys(codes))) return;
    box.dataset.ready = JSON.stringify(Object.keys(codes));
    box.replaceChildren();
    const description = document.createElement("p"); description.className = "sub"; description.textContent = t.codeHint;
    const canvas = document.createElement("canvas");
    canvas.style.cssText = "width:100%;height:auto;object-fit:contain;background:white;border-radius:12px";
    window.Scan2ListControlCodes.draw(canvas, Object.entries(codes).map(([code, mode]) => [code, t[mode] || (/^qty\d+$/.test(mode) ? t.qtyN.replace("{n}", mode.slice(3)) : mode)]));
    const actions = document.createElement("div");
    actions.style.cssText = "display:flex;flex-wrap:wrap;gap:8px;margin:12px 0";
    const button = (label, action) => {
      const b = document.createElement("button"); b.textContent = label;
      b.addEventListener("click", action); actions.append(b);
    };
    const download = () => {
      const link = document.createElement("a");
      link.download = "scan2list-control-barcodes.png";
      link.href = canvas.toDataURL("image/png"); link.click();
    };
    button(t.print, () => {
      const popup = window.open("", "_blank");
      if (!popup) { download(); return; }
      popup.opener = null;
      const doc = popup.document;
      doc.title = t.codes;
      const image = doc.createElement("img");
      image.style.cssText = "width:190mm;max-width:100%;height:auto;display:block;margin:auto";
      image.onload = () => { popup.focus(); popup.print(); };
      image.src = canvas.toDataURL("image/png");
      doc.body.append(image);
    });
    button(t.download, download);
    box.append(description, actions, canvas);
  }
}

if (!customElements.get("scan2list-panel-v2")) customElements.define("scan2list-panel-v2", Scan2ListPanel);
if (!customElements.get("scan2list-panel")) customElements.define("scan2list-panel", class extends Scan2ListPanel {});
