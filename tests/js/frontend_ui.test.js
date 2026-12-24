/* Browser-based smoke test using mocked HA state/services; run with Playwright installed. */
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const version = require("../../custom_components/scan2list/manifest.json").version;
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch({
    ...(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {}),
    args: ["--no-sandbox"],
  });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    const html = `<style>
      :root { --primary-color:#16b9d1;--text-primary-color:#082a32;--primary-text-color:#f4f6f7;--secondary-text-color:#a8b4be;--card-background-color:#20252a;--secondary-background-color:#15191d;--divider-color:#343b42;--error-color:#ff8989;--app-header-background-color:#181d21;--app-header-text-color:#f4f6f7;font:14px Arial,sans-serif;color:var(--primary-text-color);background:#121619 }
      body{margin:0} ha-card{display:block;background:var(--card-background-color);border:1px solid var(--divider-color)} ha-icon{display:inline-grid;place-items:center;width:22px;height:22px}ha-icon::before{content:"◇"}ha-menu-button{width:32px}
    </style><scan2list-panel-v2></scan2list-panel-v2>`;

    const www = path.resolve(__dirname, "../../custom_components/scan2list/www");
    const origin = "http://scan2list.test";
    const prefix = "/scan2list/frontend/" + version + "/";
    await page.route(origin + "/**", async route => {
      const url = new URL(route.request().url());
      if (url.pathname === "/") return route.fulfill({contentType:"text/html",body:html});
      const file = url.pathname.startsWith(prefix) ? url.pathname.slice(prefix.length) : "";
      if (["panel-entry.js","control-barcodes.js","expiry-input.js","scan2list-card.js","scan2list-shopping-card.js","scan2list-panel.js"].includes(file)) {
        return route.fulfill({contentType:"text/javascript",body:fs.readFileSync(path.join(www,file),"utf8")});
      }
      return route.fulfill({status:404,body:"not found"});
    });
    await page.goto(origin);
    // Simulate older components already registered by a cached frontend.
    await page.evaluate(() => {
      for (const tag of ["scan2list-panel","scan2list-card","scan2list-shopping-card"]) {
        customElements.define(tag, class extends HTMLElement { connectedCallback(){this.textContent="OLD";} });
      }
    });
    await page.addScriptTag({url:origin + prefix + "panel-entry.js",type:"module"});
    await page.waitForFunction(()=>customElements.get("scan2list-panel-v2"));
    await page.evaluate((version) => {
      const products = [
        { barcode:"3057640610523",name:"Volvic Sport",brand:"Volvic",category:"drinks",stock:0,min_stock:1,count:1,last_seen:"2026-12-20",shopping_names:["Volvic Sport"] },
        { barcode:"1234567890123",name:"Hafermilch",brand:"Oatly",category:"dairy",stock:3,min_stock:1,count:2,last_seen:"2026-12-19",shopping_names:["Hafermilch"] },
        { barcode:"1111111111111",name:"Vollkornbrot",category:"bakery",stock:1,min_stock:1,shopping_names:["Vollkornbrot"] },
        { barcode:"9876543210123",name:null,count:1 },
      ];
      let todos = products.filter(p=>p.name).map(p=>({uid:p.barcode,summary:p.name,status:"needs_action"}));
      window.calls = [];
      const hass = {
        language:"de",states:{"todo.shopping_list":{attributes:{friendly_name:"Einkauf"}}},
        connection:{subscribeEvents:async()=>()=>{}},
        callService:async(...data)=>{window.calls.push(data)},
        callWS:async data=>{
          window.calls.push(data);
          if(data.type==="scan2list/products") return {products,history:[{id:"h1",ts:"2026-12-24T10:00:00+00:00",barcode:"3057640610523",name:"Volvic Sport",kind:"out",qty:2,undone:false},{id:"h2",ts:"2026-12-24T09:00:00+00:00",barcode:"1234567890123",name:"Hafermilch",kind:"in",qty:6,undone:true}],control_codes:{"S2L-CONSUME":"consume","S2L-RESTOCK":"restock","S2L-LOCK":"locked"},scanner:[],scanners:[{title:"Küche",pantry:true,mode:"consume",mode_entity:"select.kitchen",todo_entity:"todo.shopping_list"}],categories:["drinks","dairy","bakery"],default_min_stock:1};
          if(data.type==="scan2list/settings") return {fields:[{key:"todo_entity",kind:"entity",group:"list",domain:"todo",required:true},{key:"announce_entity",kind:"entity",group:"feedback",domain:"notify"},{key:"duplicate_window",kind:"int",group:"list",min:0,max:600},{key:"pantry_enabled",kind:"bool",group:"pantry"}],scanners:[{entry_id:"e1",title:"Küche",values:{todo_entity:"todo.shopping_list",announce_entity:null,duplicate_window:5,pantry_enabled:true}}]};
          if(data.type==="scan2list/set_settings") return {values:data.values};
          if(data.service==="get_items") return {response:{"todo.shopping_list":{items:todos}}};
          if(data.service==="update_item") todos=todos.filter(i=>i.uid!==data.service_data.item);
          if(data.service==="set_stock"){const p=products.find(p=>p.barcode===data.service_data.barcode);p.stock=data.service_data.stock;}
          if(data.service==="scan") return {response:{item:"Volvic Sport",result:"added"}};
          return {};
        }
      };
      const panel = document.querySelector("scan2list-panel-v2");
      panel.panel={config:{scan2list_version:version}};
      panel.hass=hass;
    }, version);
    const window_calls_has=calls=>calls.some(c=>c.type==="scan2list/set_settings"&&c.entry_id==="e1"&&c.values.duplicate_window===9&&c.values.pantry_enabled===true&&c.values.todo_entity==="todo.shopping_list");
    const tab = name=>page.locator(`[data-tab="${name}"]`);
    const noOverflow=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"horizontal overflow");
    await page.locator("#recent .row").first().waitFor();
    assert.equal(await page.locator("#recent .row").count(),2);
    assert((await page.locator("#recent .row").first().textContent()).includes("Abgang −2× Volvic Sport"));
    assert.equal(await page.getByRole("button",{name:"Buchung stornieren: Volvic Sport"}).count(),1);
    assert.equal(await page.getByRole("button",{name:"Buchung stornieren: Hafermilch"}).count(),0);
    assert.equal(await page.locator("#frontend-version").textContent(),"v"+version);
    assert.equal(await page.locator("scan2list-card-v2").count(),1);
    assert.equal(await page.locator("scan2list-shopping-card-v2").count(),1);
    assert.equal(await page.getByText("OLD",{exact:true}).count(),0);
    await noOverflow();
    await tab("codes").click();
    assert(await page.locator("#codesbox canvas").isVisible());
    assert(await page.locator("#codesbox canvas").evaluate(c=>c.width>500 && c.height===750));
    await tab("scan").click();
    assert(await page.locator("[data-view=shopping]").isHidden());
    assert(await page.locator("#msg").isHidden());
    await page.locator("#manual").fill("3057640610523");
    await page.locator("#send").click();
    await page.waitForFunction(()=>document.querySelector("#msg")?.textContent==="Hinzugefügt: Volvic Sport");
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/scan.png",fullPage:true});
    await tab("shopping").click();
    await page.locator("scan2list-shopping-card-v2").getByRole("button",{name:"Erledigen: Volvic Sport"}).waitFor();
    await noOverflow();
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/shopping.png",fullPage:true});
    await page.locator("scan2list-shopping-card-v2").getByRole("button",{name:"Erledigen: Volvic Sport"}).click();
    await page.locator("scan2list-shopping-card-v2").getByRole("button",{name:"Erledigen: Volvic Sport"}).waitFor({state:"detached"});
    await tab("products").click();
    await page.locator("#pantry .row").first().waitFor();
    await noOverflow();
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/products.png",fullPage:true});
    await tab("settings").click();
    await page.locator("#settingsbox select[data-key=todo_entity]").waitFor();
    await page.locator("#settingsbox input[data-key=duplicate_window]").fill("9");
    await page.locator("#settingsbox").getByRole("button",{name:"Speichern"}).click();
    await page.waitForFunction(()=>document.querySelector("#settingsbox [role=status]")?.textContent.startsWith("Gespeichert"));
    assert(window_calls_has(await page.evaluate(()=>window.calls)));
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/settings.png",fullPage:true});
    await noOverflow();
    await tab("products").click();
    await page.locator("#search").fill("Volvic");
    assert.equal(await page.locator("#pantry .row").count(),1);
    await page.getByRole("button",{name:"Bestand erhöhen"}).click();
    await page.waitForFunction(()=>document.querySelector("#pantry .stock")?.textContent==="1");
    await page.getByRole("button",{name:"Produkt bearbeiten"}).click();
    assert(await page.locator("dialog").isVisible());
    await page.getByRole("button",{name:"Abbrechen"}).click();
    await page.addStyleTag({content:":root{--primary-color:#047a8c;--text-primary-color:#fff;--primary-text-color:#17232a;--secondary-text-color:#53636d;--card-background-color:#fff;--secondary-background-color:#f0f3f5;--divider-color:#dbe2e6;--error-color:#b42318;--app-header-background-color:#fff;--app-header-text-color:#17232a;background:#edf2f5}"});
    if(process.env.SCREENSHOT_DIR)await page.screenshot({path:process.env.SCREENSHOT_DIR+"/products-light.png",fullPage:true});
    await page.setViewportSize({width:320,height:720});
    await noOverflow();
    await page.setViewportSize({width:1200,height:900});
    await noOverflow();
    assert.deepEqual(errors,[]);
    console.log("Frontend browser smoke: scan, shopping completion, stock, search, dialog, 320/390/1200px passed");
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exit(1)});
