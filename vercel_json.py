{
  "version": 2,
  "rewrites": [
    { "source": "/api/(.*)", "destination": "/api/$1" },
    { "source": "/", "destination": "/public/index.html" }
  ]
}
```[span_3](start_span)[span_3](end_span)[span_4](start_span)[span_4](end_span)

### 2. Drop-In `public/index.html` (Wired to `/api/hisai_gateway`)
Replace the entire contents of `public/index.html` with this zero-dependency dashboard. It uses the exact IDs (`mockModeToggle`, `endpointIndicator`, `sendBtn`, `cycleBtn`) and sends your `HISAI_GUARDIAN_SECRET` in both the header and JSON body to `/api/hisai_gateway` (with an underscore)[span_5](start_span)[span_5](end_span)[span_6](start_span)[span_6](end_span):

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>HISAI // Guardian Console</title>
  <style>
    :root {
      --bg: #050a14;
      --panel: #0a1220;
      --border: #1e2c45;
      --text: #e2e8f0;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --ok: #22c55e;
      --warn: #f59e0b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      background: var(--bg);
      color: var(--text);
      padding: 16px;
    }
    .wrap { max-width: 820px; margin: 0 auto; display: grid; gap: 14px; }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
    }
    .row { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }
    .title { font-size: 16px; font-weight: 700; letter-spacing: 0.04em; color: var(--accent); }
    .badge {
      font-size: 12px;
      padding: 4px 8px;
      border-radius: 999px;
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .badge.live { color: var(--ok); border-color: var(--ok); }
    .badge.mock { color: var(--warn); border-color: var(--warn); }
    label { font-size: 12px; color: var(--muted); display: inline-flex; align-items: center; gap: 6px; }
    input[type="password"], textarea, select {
      width: 100%;
      background: #060c18;
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 10px;
      font-family: inherit;
      font-size: 14px;
    }
    textarea { min-height: 84px; resize: vertical; }
    button {
      background: var(--accent);
      color: #03101d;
      border: 0;
      border-radius: 6px;
      padding: 10px 14px;
      font-family: inherit;
      font-weight: 700;
      cursor: pointer;
    }
    button.secondary {
      background: transparent;
      color: var(--text);
      border: 1px solid var(--border);
    }
    button:disabled { opacity: 0.55; cursor: not-allowed; }
    .grid-stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 8px; }
    .stat { background: #060c18; border: 1px solid var(--border); border-radius: 6px; padding: 8px 10px; }
    .stat .k { font-size: 11px; color: var(--muted); text-transform: uppercase; }
    .stat .v { font-size: 14px; font-weight: 700; margin-top: 2px; }
    pre {
      margin: 0;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 13px;
      line-height: 1.45;
      color: var(--text);
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <div class="row">
        <div>
          <div class="title">HISAI // GUARDIAN CONSOLE</div>
          <div style="font-size:12px;color:var(--muted);margin-top:2px;">"Invent it and it will come."</div>
        </div>
        <div class="row" style="gap:12px;">
          <label>
            <input type="checkbox" id="mockModeToggle" />
            SANDBOX MOCK MODE
          </label>
          <span id="endpointIndicator" class="badge live">LIVE: /api/hisai_gateway</span>
        </div>
      </div>
    </div>

    <div class="card" style="display:grid;gap:10px;">
      <div class="row">
        <div style="flex:1;min-width:220px;">
          <label for="secretInput" style="margin-bottom:4px;display:block;">Guardian Secret</label>
          <input type="password" id="secretInput" placeholder="Enter HISAI_GUARDIAN_SECRET" />
        </div>
        <div style="min-width:170px;">
          <label for="nodeSelect" style="margin-bottom:4px;display:block;">Active Node</label>
          <select id="nodeSelect">
            <option value="AL">AL // HISAI</option>
            <option value="EVE">Eve</option>
            <option value="ALAI">ALAI (Tiered Memory)</option>
          </select>
        </div>
      </div>

      <div>
        <label for="promptInput" style="margin-bottom:4px;display:block;">Directive / Prompt</label>
        <textarea id="promptInput" placeholder="Status check."></textarea>
      </div>

      <div class="row" style="justify-content:flex-start;">
        <button id="sendBtn" type="button">Send &amp; Brief</button>
        <button id="cycleBtn" type="button" class="secondary">Run Cycle</button>
        <span id="statusText" style="font-size:12px;color:var(--muted);">Ready.</span>
      </div>
    </div>

    <div class="card">
      <div class="grid-stats">
        <div class="stat"><div class="k">Tick</div><div class="v" id="statTick">0</div></div>
        <div class="stat"><div class="k">Core Mode</div><div class="v" id="statMode">—</div></div>
        <div class="stat"><div class="k">Stance</div><div class="v" id="statStance">—</div></div>
        <div class="stat"><div class="k">Nerve</div><div class="v" id="statNerve">—</div></div>
        <div class="stat"><div class="k">Humility</div><div class="v" id="statHumility">—</div></div>
        <div class="stat"><div class="k">Conflict</div><div class="v" id="statConflict">—</div></div>
      </div>
    </div>

    <div class="card">
      <div style="font-size:12px;color:var(--muted);margin-bottom:6px;">RESPONSE</div>
      <pre id="outputBox">Waiting for command...</pre>
    </div>
  </div>

  <script>
    const ENDPOINT = "/api/hisai_gateway";
    const mockToggle = document.getElementById("mockModeToggle");
    const endpointIndicator = document.getElementById("endpointIndicator");
    const secretInput = document.getElementById("secretInput");
    const nodeSelect = document.getElementById("nodeSelect");
    const promptInput = document.getElementById("promptInput");
    const sendBtn = document.getElementById("sendBtn");
    const cycleBtn = document.getElementById("cycleBtn");
    const statusText = document.getElementById("statusText");
    const outputBox = document.getElementById("outputBox");

    let currentTick = 0;

    function updateEndpointLabel() {
      if (mockToggle.checked) {
        endpointIndicator.textContent = "SIMULATED: " + ENDPOINT;
        endpointIndicator.className = "badge mock";
      } else {
        endpointIndicator.textContent = "LIVE: " + ENDPOINT;
        endpointIndicator.className = "badge live";
      }
    }

    function applyTelemetry(data) {
      currentTick = Number(data.tick ?? currentTick + 1);
      document.getElementById("statTick").textContent = String(currentTick);
      document.getElementById("statMode").textContent = data.core_mode || "—";
      document.getElementById("statStance").textContent = data.stance || "—";
      document.getElementById("statNerve").textContent = data.nerve || "—";
      document.getElementById("statHumility").textContent = data.humility ?? "—";
      document.getElementById("statConflict").textContent = data.conflict ?? "—";
      outputBox.textContent = data.reply || JSON.stringify(data, null, 2);
    }

    async function callGateway(action) {
      const prompt = promptInput.value.trim() || "Status check.";
      const secret = secretInput.value.trim();
      const node = nodeSelect.value;

      sendBtn.disabled = true;
      cycleBtn.disabled = true;
      statusText.textContent = action === "cycle" ? "Running cycle..." : "Sending...";

      try {
        if (mockToggle.checked) {
          applyTelemetry({
            ok: true,
            tick: currentTick + 1,
            core_mode: "sandbox_mock",
            stance: "grounded_inventive",
            nerve: "poised_neutral_equilibrium",
            humility: "0.70",
            conflict: "0.28",
            reply: `"Invent it and it will come."\n[${node} // MOCK] Action "${action}" simulated for: ${prompt}`
          });
          statusText.textContent = "Mock complete.";
          return;
        }

        const res = await fetch(ENDPOINT, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Guardian-Secret": secret
          },
          body: JSON.stringify({
            guardian_secret: secret,
            node,
            action,
            prompt,
            tick: currentTick
          })
        });

        const data = await res.json();
        if (!res.ok || data.ok === false) {
          outputBox.textContent = JSON.stringify(data, null, 2);
          statusText.textContent = `Error ${res.status}: ${data.error || "Request failed"}`;
          return;
        }

        applyTelemetry(data);
        statusText.textContent = "OK.";
      } catch (err) {
        outputBox.textContent = String(err);
        statusText.textContent = "Network error.";
      } finally {
        sendBtn.disabled = false;
        cycleBtn.disabled = false;
      }
    }

    mockToggle.addEventListener("change", updateEndpointLabel);
    sendBtn.addEventListener("click", () => callGateway("brief"));
    cycleBtn.addEventListener("click", () => callGateway("cycle"));
    updateEndpointLabel();
  </script>
</body>
</html>
