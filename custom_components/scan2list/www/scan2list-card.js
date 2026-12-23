/* Scan2List scan card: scan a barcode with the phone camera (or type it) and
 * send it to scan2list.scan. Own code, MIT. */
(() => {
const FORMATS = ["ean_13", "ean_8", "upc_a", "upc_e", "code_128", "code_39", "itf"];
const T = {
  de: {
    start: "Barcode scannen", stop: "Kamera stoppen", send: "Hinzufügen", placeholder: "Barcode eingeben", scanTitle: "Scanner", manual: "Manuelle Eingabe", override: "Scanmodus",
    appTitle: "Scan2List", appDesc: "Barcode vor die Kamera halten. Mehrere Produkte nacheinander möglich.",
    needHttps: "Kamera gesperrt: Home Assistant ist hier über http geöffnet. Browser erlauben die Kamera nur über https. Bitte über die https-Adresse öffnen (z. B. Nabu Casa).",
    denied: "Kamerazugriff verweigert. In Android: Einstellungen → Apps → Home Assistant → Berechtigungen → Kamera erlauben.",
    noDevice: "Keine Kamera gefunden.", busy: "Die Kamera wird gerade von einer anderen App benutzt.",
    generic: "Kamera konnte nicht gestartet werden", camera: "Kamera", hint: "Barcode quer und ruhig vor die Kamera halten.",
    added: "Hinzugefügt", duplicate: "Doppelscan", already_on_list: "Schon auf der Liste",
    unknown_ignored: "Unbekannt, ignoriert", error: "Fehler", in_stock: "Noch im Vorrat", restocked: "Eingelagert",
    mode_changed: "Modus gewechselt", mode_locked: "Scanner gesperrt – erst Modus wählen", locked: "Gesperrt", unknown: "Unbekanntes Produkt", mode: "Modus", consume: "Verbrauchen", restock: "Einlagern", auto: "Standard",
  },
  en: {
    start: "Scan barcode", stop: "Stop camera", send: "Add", placeholder: "Enter barcode", scanTitle: "Scanner", manual: "Manual entry", override: "Scan mode",
    appTitle: "Scan2List", appDesc: "Hold the barcode in front of the camera. You can scan several products in a row.",
    needHttps: "Camera blocked: Home Assistant is open over http here. Browsers only allow the camera over https. Please open the https address (e.g. Nabu Casa).",
    denied: "Camera access denied. On Android: Settings → Apps → Home Assistant → Permissions → allow Camera.",
    noDevice: "No camera found.", busy: "The camera is in use by another app.",
    generic: "Could not start the camera", camera: "Camera", hint: "Hold the barcode steady, horizontally, in front of the camera.",
    added: "Added", duplicate: "Duplicate scan", already_on_list: "Already on list",
    unknown_ignored: "Unknown, ignored", error: "Error", in_stock: "Still in stock", restocked: "Restocked",
    mode_changed: "Mode changed", mode_locked: "Scanner locked – select a mode first", locked: "Locked", unknown: "Unknown product", mode: "Mode", consume: "Use up", restock: "Restock", auto: "Default",
  },
};

class Scan2ListCard extends HTMLElement {
  setConfig(config) {
    this._config = { title: "Scan2List", ...config };
    this._stream = null;
    this._busy = false;
    this._last = { code: "", at: 0 };
    this._render();
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    // The language is only known now: draw the texts again once
    if (first && this._config && !this._stream) this._render();
  }

  getCardSize() {
    return 3;
  }

  static getStubConfig() {
    return { type: "custom:scan2list-card" };
  }

  get _t() {
    const lang = ((this._hass && this._hass.language) || "en").split("-")[0];
    return T[lang] || T.en;
  }

  _render() {
    const t = this._t;
    this.innerHTML = `<style>
      :is(scan2list-card,scan2list-card-v2) { display:block; min-width:0; }
      :is(scan2list-card,scan2list-card-v2) .s2l-scan { box-sizing:border-box; padding:16px; border-radius:20px; overflow:hidden; }
      :is(scan2list-card,scan2list-card-v2) .scan-header { display:flex; align-items:center; gap:10px; margin-bottom:14px; }
      :is(scan2list-card,scan2list-card-v2) .scan-header h2 { font-size:17px; font-weight:650; line-height:1.3; margin:0; flex:1; min-width:0; overflow-wrap:anywhere; }
      :is(scan2list-card,scan2list-card-v2) .scan-mark { display:grid; place-items:center; width:36px; height:36px; flex:none; border-radius:11px; color:var(--primary-color); background:color-mix(in srgb,var(--primary-color) 13%,transparent); }
      :is(scan2list-card,scan2list-card-v2) ha-icon { --mdc-icon-size:22px; }
      :is(scan2list-card,scan2list-card-v2) button,:is(scan2list-card,scan2list-card-v2) input,:is(scan2list-card,scan2list-card-v2) select { box-sizing:border-box; font:inherit; min-width:0; color:var(--primary-text-color); }
      :is(scan2list-card,scan2list-card-v2) button { cursor:pointer; display:flex; align-items:center; justify-content:center; gap:8px; border:0; border-radius:12px; min-height:46px; padding:0 12px; font-weight:600; }
      :is(scan2list-card,scan2list-card-v2) #toggle { width:100%; min-height:52px; background:var(--primary-color); color:var(--text-primary-color,#fff); }
      :is(scan2list-card,scan2list-card-v2) .entry { display:flex; gap:8px; align-items:center; margin-top:12px; }
      :is(scan2list-card,scan2list-card-v2) input,:is(scan2list-card,scan2list-card-v2) select { outline:none; padding:11px 12px; min-height:44px; border:1px solid var(--divider-color); border-radius:12px; color:var(--primary-text-color); background:var(--secondary-background-color,var(--card-background-color)); color-scheme:light dark; font-size:16px; }
      :is(scan2list-card,scan2list-card-v2) input { flex:1; width:0; }
      :is(scan2list-card,scan2list-card-v2) #mode { max-width:55%; font-size:13px; min-height:40px; }
      :is(scan2list-card,scan2list-card-v2) #send { background:color-mix(in srgb,var(--primary-color) 14%,transparent); color:var(--primary-color); flex:none; }
      :is(scan2list-card,scan2list-card-v2) #msg { margin-top:12px; padding:10px 12px; border-radius:12px; background:var(--secondary-background-color,var(--card-background-color)); font-size:14px; overflow-wrap:anywhere; }
      :is(scan2list-card,scan2list-card-v2) #msg:empty { display:none; }
      :is(scan2list-card,scan2list-card-v2) #video { width:100%; max-height:260px; object-fit:cover; border-radius:14px; background:#000; margin-bottom:12px; }
      :is(scan2list-card,scan2list-card-v2) #camera { width:100%; margin-top:8px; }
      :is(scan2list-card,scan2list-card-v2) button:focus-visible,:is(scan2list-card,scan2list-card-v2) input:focus-visible,:is(scan2list-card,scan2list-card-v2) select:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }
      @media(max-width:350px){:is(scan2list-card,scan2list-card-v2) #send span { display:none; }}
    </style>
    <ha-card class="s2l-scan">
      <div class="scan-header"><div class="scan-mark"><ha-icon icon="mdi:barcode-scan"></ha-icon></div><h2></h2>
        <select id="mode" aria-label="${t.override}">
          <option value="">${t.auto}</option><option value="consume">${t.consume}</option><option value="restock">${t.restock}</option>
        </select>
      </div>
      <video id="video" playsinline muted style="display:none"></video>
      <button id="toggle" type="button"><ha-icon icon="mdi:camera-outline"></ha-icon><span>${t.start}</span></button>
      <select id="camera" aria-label="${t.camera}" style="display:none"></select>
      <div class="entry"><input id="manual" inputmode="numeric" aria-label="${t.manual}" placeholder="${t.placeholder}">
        <button id="send" type="button" aria-label="${t.send}"><ha-icon icon="mdi:arrow-right"></ha-icon><span>${t.send}</span></button></div>
      <div id="msg" role="status" aria-live="polite"></div>
    </ha-card>`;
    this.querySelector("h2").textContent = this._config.title || t.scanTitle;
    this.querySelector("#toggle").addEventListener("click", () => this._toggle());
    this.querySelector("#camera").addEventListener("change", (ev) => {
      this._deviceId = ev.target.value || null;
      if (this._stream) {
        this._stop();
        this._toggle();
      }
    });
    this.querySelector("#send").addEventListener("click", () => this._sendManual());
    this.querySelector("#manual").addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") this._sendManual();
    });
  }

  _setCameraLabel(active) {
    const button = this.querySelector("#toggle");
    if (!button) return;
    button.querySelector("span").textContent = active ? this._t.stop : this._t.start;
    button.querySelector("ha-icon").setAttribute("icon", active ? "mdi:stop-circle-outline" : "mdi:camera-outline");
  }

  _say(text, ok = true) {
    const el = this.querySelector("#msg");
    el.textContent = text;
    el.style.color = ok ? "var(--primary-text-color)" : "var(--error-color)";
  }

  _sendManual() {
    const input = this.querySelector("#manual");
    const code = input.value.trim();
    if (code && !this._busy && this._hass) {
      this._submit(code);
      input.value = "";
    }
  }

  async _submit(code) {
    if (this._busy || !this._hass) return;
    this._busy = true;
    const t = this._t;
    const data = { barcode: code };
    if (this._config.config_entry_id) data.config_entry_id = this._config.config_entry_id;
    const mode = this.querySelector("#mode").value || this._config.mode;
    if (mode) data.mode = mode;
    try {
      const res = await this._hass.callWS({
        type: "call_service",
        domain: "scan2list",
        service: "scan",
        service_data: data,
        return_response: true,
      });
      const r = (res && res.response) || {};
      const name = r.item || r.product_name || t.unknown;
      const label = t[r.result] || r.result || "";
      const stock = r.stock !== null && r.stock !== undefined ? ` (${r.stock})` : "";
      const failed = ["error", "mode_locked"].includes(r.result);
      const message = r.result === "mode_changed" ? `${label}: ${t[r.mode] || r.mode}` : r.result === "mode_locked" ? label : `${label}: ${name}${stock}`;
      this._say(message, !failed);
      if (navigator.vibrate) navigator.vibrate(failed ? [200, 100, 200] : 80);
    } catch (err) {
      this._say(String((err && err.message) || err), false);
    } finally {
      this._busy = false;
    }
  }

  _loadDecoder() {
    if (window.Scan2ListEan) return Promise.resolve();
    if (!this._decoderPromise) {
      this._decoderPromise = new Promise((resolve, reject) => {
        const el = document.createElement("script");
        el.src = "/scan2list/scan2list-ean-decoder.js";
        el.onload = resolve;
        el.onerror = reject;
        document.head.append(el);
      });
    }
    return this._decoderPromise;
  }

  _cameraError(err) {
    const t = this._t;
    const name = (err && err.name) || "";
    if (name === "NotAllowedError" || name === "SecurityError") return t.denied;
    if (name === "NotFoundError" || name === "OverconstrainedError") return t.noDevice;
    if (name === "NotReadableError" || name === "AbortError") return t.busy;
    return `${t.generic}: ${name} ${(err && err.message) || ""}`.trim();
  }

  // The Home Assistant app has its own scanner (works over http, too)
  _nativeScanner() {
    const ext = this._hass && this._hass.auth && this._hass.auth.external;
    return ext && ext.config && ext.config.hasBarCodeScanner ? ext : null;
  }

  _startNative(ext) {
    const t = this._t;
    this._native = { ext, previous: ext._commandHandler };
    ext.addCommandHandler((msg) => {
      if (msg.command === "bar_code/scan_result" || msg.command === "bar_code/aborted") {
        ext.fireMessage({ id: msg.id, type: "result", success: true, result: null });
        if (msg.command === "bar_code/aborted") this._stopNative(false);
        else this._onNativeCode(msg.payload && msg.payload.rawValue);
        return true;
      }
      return this._native && this._native.previous ? this._native.previous(msg) : false;
    });
    ext.fireMessage({ type: "bar_code/scan", payload: { title: t.appTitle, description: t.appDesc } });
    this._setCameraLabel(true);
  }

  _stopNative(close = true) {
    if (!this._native) return;
    const { ext, previous } = this._native;
    this._native = null;
    if (previous) ext.addCommandHandler(previous);
    if (close) ext.fireMessage({ type: "bar_code/close" });
    const toggle = this.querySelector("#toggle");
    if (toggle) this._setCameraLabel(false);
  }

  async _onNativeCode(code) {
    const now = Date.now();
    if (!code || (code === this._last.code && now - this._last.at < 4000)) return;
    this._last = { code, at: now };
    await this._submit(code);
    const text = this.querySelector("#msg").textContent;
    if (this._native && text) {
      this._native.ext.fireMessage({ type: "bar_code/notify", payload: { message: text } });
    }
  }

  async _toggle() {
    if (this._native) return this._stopNative();
    const native = this._nativeScanner();
    if (native) return this._startNative(native);
    if (this._stream) return this._stop();
    const t = this._t;
    if (this._cameraPending) return;
    if (!window.isSecureContext || !navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      return this._say(`${t.needHttps} (${window.location.protocol})`, false);
    }
    const request = {};
    this._cameraPending = request;
    try {
      if ("BarcodeDetector" in window) {
        this._detector = new BarcodeDetector({ formats: FORMATS });
      } else {
        await this._loadDecoder();
        this._detector = null;
      }
      const video = this._deviceId
        ? { deviceId: { exact: this._deviceId } }
        : { facingMode: { ideal: "environment" }, width: { ideal: 1280 } };
      const stream = await navigator.mediaDevices.getUserMedia({ video, audio: false });
      if (this._cameraPending !== request || !this.isConnected) { stream.getTracks().forEach(track => track.stop()); return; }
      this._stream = stream;
    } catch (err) {
      if (this._cameraPending === request) this._say(this._cameraError(err), false);
      return;
    } finally {
      if (this._cameraPending === request) this._cameraPending = null;
    }
    await this._fillCameraList();
    if (!this._stream) return;
    const video = this.querySelector("#video");
    video.srcObject = this._stream;
    video.style.display = "block";
    await video.play();
    this._setCameraLabel(true);
    this._say(t.hint);
    this._loop();
  }

  async _fillCameraList() {
    try {
      const devices = (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === "videoinput");
      const select = this.querySelector("#camera");
      const current = this._stream.getVideoTracks()[0].getSettings().deviceId;
      select.replaceChildren();
      devices.forEach((d, i) => {
        const o = document.createElement("option");
        o.value = d.deviceId;
        o.textContent = d.label || `${this._t.camera} ${i + 1}`;
        o.selected = d.deviceId === current;
        select.append(o);
      });
      select.style.display = devices.length > 1 ? "" : "none";
    } catch (err) {
      /* the list is optional */
    }
  }

  _stop() {
    this._cameraPending = null;
    if (this._stream) this._stream.getTracks().forEach((track) => track.stop());
    this._stream = null;
    const video = this.querySelector("#video");
    if (video) {
      video.srcObject = null;
      video.style.display = "none";
    }
    const camera = this.querySelector("#camera"); if (camera) camera.style.display = "none";
    const toggle = this.querySelector("#toggle");
    if (toggle) this._setCameraLabel(false);
  }

  async _read(video) {
    if (this._detector) {
      const codes = await this._detector.detect(video);
      return codes.length ? codes[0].rawValue : null;
    }
    if (!video.videoWidth) return null;
    const width = Math.min(video.videoWidth, 1280);
    const height = Math.round((video.videoHeight * width) / video.videoWidth);
    if (!this._canvas) {
      this._canvas = document.createElement("canvas");
      this._ctx = this._canvas.getContext("2d", { willReadFrequently: true });
    }
    this._canvas.width = width;
    this._canvas.height = height;
    this._ctx.drawImage(video, 0, 0, width, height);
    return window.Scan2ListEan.decodeImage(this._ctx.getImageData(0, 0, width, height));
  }

  async _loop() {
    const video = this.querySelector("#video");
    let pending = { code: "", hits: 0, at: 0 };
    while (this._stream) {
      try {
        const code = await this._read(video);
        const now = Date.now();
        if (code) {
          // Own decoder: the same code must be read twice in a row
          const needed = this._detector ? 1 : 2;
          pending = code === pending.code && now - pending.at < 2000
            ? { code, hits: pending.hits + 1, at: now }
            : { code, hits: 1, at: now };
          if (pending.hits >= needed && (code !== this._last.code || now - this._last.at > 4000)) {
            this._last = { code, at: now };
            pending = { code: "", hits: 0, at: 0 };
            await this._submit(code);
          }
        }
      } catch (err) {
        /* frame not ready yet */
      }
      await new Promise((resolve) => setTimeout(resolve, this._detector ? 250 : 120));
    }
  }

  disconnectedCallback() {
    this._stopNative();
    this._stop();
  }
}

if (!customElements.get("scan2list-card-v2")) {
  customElements.define("scan2list-card-v2", Scan2ListCard);
}
if (!customElements.get("scan2list-card")) {
  customElements.define("scan2list-card", class extends Scan2ListCard {});
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "scan2list-card",
    name: "Scan2List",
    description: "Scan barcodes with the phone camera",
  });
}
})();
