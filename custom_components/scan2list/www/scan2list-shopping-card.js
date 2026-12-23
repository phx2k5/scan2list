/* Scan2List shopping view, MIT. Native HA to-do items remain the source of truth. */
(() => {
  const ORDER = ["fruit_veg", "bakery", "pantry", "snacks_sweets", "drinks", "dairy",
    "meat_fish", "household", "drugstore", "pet", "other", "frozen"];
  const TEXT = {
    de: { title: "Einkaufsliste", empty: "Alles erledigt!", unavailable: "Keine verfügbare Einkaufsliste.",
      refresh: "Aktualisieren", order: "Ladengang sortieren", localOrder: "Nur auf diesem Browser gespeichert", open: "offen", uncategorized: "Ohne Kategorie",
      complete: "Erledigen", list: "Liste", loading: "Lädt…", up: "Nach oben", down: "Nach unten",
      cats: ["Obst & Gemüse", "Backwaren", "Vorrat & Konserven", "Snacks & Süßes", "Getränke",
        "Milch & Käse", "Fleisch & Fisch", "Haushalt", "Drogerie", "Tierbedarf", "Sonstiges", "Tiefkühl"] },
    en: { title: "Shopping list", empty: "All done!", unavailable: "No available shopping list.",
      refresh: "Refresh", order: "Arrange shopping route", localOrder: "Stored in this browser only", open: "open", uncategorized: "Uncategorized",
      complete: "Complete", list: "List", loading: "Loading…", up: "Move up", down: "Move down",
      cats: ["Fruit & vegetables", "Bakery", "Pantry & cans", "Snacks & sweets", "Drinks",
        "Dairy & cheese", "Meat & fish", "Household", "Drugstore", "Pet supplies", "Other", "Frozen"] },
  };
  const normalize = value => String(value ?? "").normalize("NFC").trim().toLowerCase();
  function categoryOrder(order) {
    return [...new Set([...(Array.isArray(order) ? order : []), ...ORDER])].filter(c => ORDER.includes(c));
  }
  function groupItems(items, products, order) {
    const index = new Map();
    for (const product of products) {
      const category = ORDER.includes(product.category) ? product.category : "";
      for (const name of product.shopping_names || []) {
        const key = normalize(name);
        if (!key) continue;
        if (!index.has(key)) index.set(key, new Set());
        index.get(key).add(category);
      }
    }
    const groups = new Map([...categoryOrder(order), ""].map(c => [c, []]));
    for (const item of items) {
      if (item.status !== "needs_action") continue;
      const matches = index.get(normalize(item.summary));
      const category = matches?.size === 1 ? [...matches][0] : "";
      groups.get(category).push(item);
    }
    return [...groups].filter(([, entries]) => entries.length);
  }
  if (typeof module !== "undefined" && module.exports) module.exports = { categoryOrder, groupItems };
  if (typeof HTMLElement === "undefined") return;
  class ShoppingCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._config = {};
      this._generation = 0;
      this._items = [];
      this._products = [];
      this._lists = [];
    }
    setConfig(config) {
      if (config.entity && !/^todo\.[a-z0-9_]+$/.test(config.entity)) throw new Error("Expected a todo.* entity");
      this._config = { ...config };
      this._entity = undefined;
      if (this._hass && this.isConnected) this._refresh();
    }
    getCardSize() { return 4; }
    static getStubConfig() { return {}; }
    get _t() { return TEXT[(this._hass?.language || "en").split("-")[0]] || TEXT.en; }
    set hass(hass) {
      const first = !this._hass;
      this._hass = hass;
      const state = hass.states[this._entity];
      if (this.isConnected && (first || state !== this._state || !this._loaded)) {
        this._state = state;
        if (!this._loading) this._refresh();
        else this._pending = true;
      }
    }
    connectedCallback() { if (this._hass) this._refresh(); }
    disconnectedCallback() { this._generation++; this._loading = false; this._pending = false; }
    _getOrder() {
      if (this._config.category_order) return categoryOrder(this._config.category_order);
      try { return categoryOrder(JSON.parse(localStorage.getItem("scan2list-order:" + this._entity))); }
      catch (_) { return categoryOrder(); }
    }
    async _refresh() {
      if (!this.isConnected || !this._hass) return;
      const token = ++this._generation;
      this._loading = true;
      this._error = "";
      this._render();
      try {
        const data = await this._hass.callWS({ type: "scan2list/products" });
        if (token !== this._generation) return;
        this._products = data.products;
        this._lists = [...new Set(data.scanners.map(s => s.todo_entity))]
          .filter(entity => this._hass.states[entity]);
        if (this._config.entity) this._lists = [this._config.entity];
        if (!this._lists.includes(this._entity)) this._entity = this._lists[0];
        this._state = this._hass.states[this._entity];
        this._items = [];
        if (this._entity) {
          const response = await this._hass.callWS({ type: "call_service", domain: "todo",
            service: "get_items", service_data: { entity_id: this._entity, status: ["needs_action"] },
            return_response: true });
          if (token !== this._generation) return;
          const items = response.response?.[this._entity]?.items;
          if (!Array.isArray(items)) throw new Error("Invalid to-do response");
          this._items = items;
        }
      } catch (error) {
        if (token === this._generation) this._error = String(error.message || error);
      } finally {
        if (token === this._generation) {
          this._loading = false;
          this._loaded = true;
          this._render();
          if (this._pending) { this._pending = false; this._refresh(); }
        }
      }
    }
    async _complete(item, button) {
      const entity = this._entity;
      button.disabled = true;
      try {
        await this._hass.callWS({ type: "call_service", domain: "todo", service: "update_item",
          service_data: { entity_id: entity, item: item.uid, status: "completed" } });
        await this._refresh();
      } catch (error) {
        this._error = String(error.message || error);
        this._render();
      }
    }
    _render() {
      const t = this._t, root = this.shadowRoot;
      root.innerHTML = `<style>
        :host { display:block; min-width:0; }
        ha-card { padding:16px; box-sizing:border-box; border-radius:20px; overflow:hidden; }
        header { display:flex; align-items:center; gap:10px; }
        .mark { flex:none; width:38px; height:38px; display:grid; place-items:center; border-radius:12px; background:color-mix(in srgb,var(--primary-color) 13%,transparent); color:var(--primary-color); }
        ha-icon { --mdc-icon-size:22px; }
        .heading { flex:1; min-width:0; }
        h2{font-size:18px;font-weight:650;margin:0;letter-spacing:-.3px;overflow-wrap:anywhere}
        #count{font-size:12px;color:var(--secondary-text-color);margin-top:3px}
        .group { margin-top:17px; }
        h3{display:flex;align-items:center;gap:8px;margin:0 0 5px;color:var(--secondary-text-color);font-size:13px;font-weight:650}
        h3 ha-icon{--mdc-icon-size:18px;color:var(--primary-color)}
        h3 .amount{margin-left:auto;font-variant-numeric:tabular-nums}
        button,select{font:inherit;color:var(--primary-text-color);background:var(--secondary-background-color,var(--card-background-color));border:0;border-radius:11px;padding:8px;min-height:44px;cursor:pointer;box-sizing:border-box}
        #refresh{display:grid;place-items:center;min-width:44px}
        select{margin-top:12px;width:100%;border:1px solid var(--divider-color);font-size:15px;color-scheme:light dark}
        button:focus-visible,select:focus-visible,summary:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
        .item{display:flex;align-items:center;width:100%;text-align:left;background:transparent;border:0;border-bottom:1px solid var(--divider-color);border-radius:0;gap:12px;min-height:48px;padding:10px 0;overflow-wrap:anywhere}
        .item:last-child{border-bottom:0}
        .item-label{flex:1;min-width:0;font-size:15px;line-height:1.35}
        .check{width:21px;height:21px;box-sizing:border-box;border:2px solid var(--primary-color);border-radius:7px;flex:none}
        .item:disabled{opacity:.5}
        .error{color:var(--error-color);overflow-wrap:anywhere;font-size:13px;margin-top:8px}
        .error:empty{display:none}
        .empty{color:var(--secondary-text-color);text-align:center;padding:24px 8px 12px;font-size:14px}
        .empty ha-icon{display:block;margin:0 auto 8px;--mdc-icon-size:32px;color:var(--primary-color)}
        details{margin-top:14px;padding-top:10px;border-top:1px solid var(--divider-color)}
        summary{cursor:pointer;display:flex;align-items:center;gap:9px;min-height:42px;font-size:14px;font-weight:600;list-style:none}summary::-webkit-details-marker{display:none}
        summary ha-icon:last-child{margin-left:auto;--mdc-icon-size:18px}details[open] summary ha-icon:last-child{transform:rotate(180deg)}
        .order-hint{color:var(--secondary-text-color);font-size:12px;margin:0 0 10px}
        .route{display:flex;align-items:center;gap:6px;padding:4px 0}.route span{flex:1;font-size:14px}.route button{min-width:44px}.route button:disabled{opacity:.3}
      </style><ha-card><header><span class="mark"><ha-icon icon="mdi:cart-outline"></ha-icon></span><div class="heading"><h2></h2><div id="count"></div></div><button id="refresh" type="button"><ha-icon icon="mdi:refresh"></ha-icon></button></header>
      <div id="selector"></div><div class="error" role="alert"></div><div id="items" aria-live="polite"></div><div id="order"></div></ha-card>`;
      root.querySelector("h2").textContent = this._config.title || t.title;
      const refresh = root.querySelector("#refresh");
      refresh.title = refresh.ariaLabel = t.refresh;
      refresh.onclick = () => this._refresh();
      const body = root.querySelector("#items");
      root.querySelector(".error").textContent = this._error || "";
      if (this._lists.length > 1) {
        const select = document.createElement("select");
        select.setAttribute("aria-label", t.list);
        for (const entity of this._lists) {
          const option = document.createElement("option");
          option.value = entity;
          option.textContent = this._hass.states[entity]?.attributes.friendly_name || entity;
          select.append(option);
        }
        select.value = this._entity;
        select.onchange = () => { this._entity = select.value; this._refresh(); };
        root.querySelector("#selector").append(select);
      }
      const empty = (message, icon) => { const el = document.createElement("div"); el.className = "empty"; const glyph = document.createElement("ha-icon"); glyph.setAttribute("icon",icon); const label = document.createElement("div"); label.textContent = message; el.append(glyph,label); body.append(el); };
      if (this._loading || !this._loaded) { empty(t.loading,"mdi:clock-outline"); return; }
      if (this._error) return;
      if (!this._entity) { empty(t.unavailable,"mdi:cart-off"); return; }
      const order = this._getOrder();
      const label = c => c ? t.cats[ORDER.indexOf(c)] : t.uncategorized;
      const groups = groupItems(this._items, this._products, order);
      root.querySelector("#count").textContent = groups.reduce((sum,[,items]) => sum + items.length,0) + " " + t.open;
      if (!groups.length) empty(t.empty,"mdi:check-circle-outline");
      for (const [category, items] of groups) {
        const heading = document.createElement("h3");
        const group = document.createElement("section"); group.className = "group";
        const icon = document.createElement("ha-icon"); icon.setAttribute("icon",({fruit_veg:"mdi:carrot",bakery:"mdi:bread-slice-outline",pantry:"mdi:food-variant",snacks_sweets:"mdi:cookie-outline",drinks:"mdi:bottle-soda-outline",dairy:"mdi:cheese",meat_fish:"mdi:fish",household:"mdi:spray-bottle",drugstore:"mdi:toothbrush",pet:"mdi:paw",frozen:"mdi:snowflake"})[category] || "mdi:tag-outline");
        const name = document.createElement("span"); name.textContent = label(category);
        const count = document.createElement("span"); count.className = "amount"; count.textContent = items.length; heading.append(icon,name,count);
        group.append(heading); body.append(group);
        for (const item of items) {
          const button = document.createElement("button");
          button.className = "item";
          const check = document.createElement("span"); check.className = "check"; check.setAttribute("aria-hidden","true");
          const name = document.createElement("span"); name.className = "item-label"; name.textContent = item.summary; button.append(check,name);
          button.setAttribute("aria-label", t.complete + ": " + item.summary);
          button.disabled = !item.uid;
          button.onclick = () => this._complete(item, button);
          group.append(button);
        }
      }
      if (this._config.category_order) return;
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      const sortIcon = document.createElement("ha-icon"); sortIcon.setAttribute("icon","mdi:sort");
      const summaryText = document.createElement("span"); summaryText.textContent = t.order;
      const arrow = document.createElement("ha-icon"); arrow.setAttribute("icon","mdi:chevron-down");
      summary.append(sortIcon,summaryText,arrow);
      const hint = document.createElement("p"); hint.className = "order-hint"; hint.textContent = t.localOrder;
      details.append(summary,hint);
      for (const [i, category] of order.entries()) {
        const row = document.createElement("div");
        row.className = "route";
        const text = document.createElement("span");
        text.textContent = label(category);
        row.append(text);
        for (const [delta, title] of [[-1,t.up],[1,t.down]]) {
          const button = document.createElement("button");
          button.textContent = delta < 0 ? "↑" : "↓";
          button.setAttribute("aria-label", title + ": " + label(category));
          button.disabled = i + delta < 0 || i + delta >= order.length;
          button.onclick = () => {
            [order[i], order[i + delta]] = [order[i + delta], order[i]];
            try { localStorage.setItem("scan2list-order:" + this._entity, JSON.stringify(order)); }
            catch (err) { this._error = String(err.message || err); }
            this._render();
            const next = this.shadowRoot.querySelector("details");
            if (next) next.open = true;
          };
          row.append(button);
        }
        details.append(row);
      }
      root.querySelector("#order").append(details);
    }
  }
  if (!customElements.get("scan2list-shopping-card-v2")) {
    customElements.define("scan2list-shopping-card-v2", ShoppingCard);
  }
  if (!customElements.get("scan2list-shopping-card")) {
    customElements.define("scan2list-shopping-card", class extends ShoppingCard {});
    window.customCards = window.customCards || [];
    window.customCards.push({ type: "scan2list-shopping-card", name: "Scan2List Shopping List" });
  }
})();
