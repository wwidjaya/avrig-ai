import { createServer, request as httpRequest } from "node:http";
import { connect as netConnect } from "node:net";
import { readFile } from "node:fs/promises";
import { readFileSync } from "node:fs";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { execFile, spawn } from "node:child_process";
import { homedir, tmpdir } from "node:os";

const DESKRPG_SESSION_FILE = join(homedir(), ".deskrpg-skill", "session.json");
function isJwtValid(token) {
  try {
    const parts = String(token || "").split(".");
    if (parts.length !== 3) return false;
    const payload = JSON.parse(Buffer.from(parts[1], "base64url").toString("utf8"));
    if (payload && typeof payload.exp === "number" && payload.exp * 1000 <= Date.now() + 60000) {
      return false;
    }
    return true;
  } catch {
    return false;
  }
}
function hasValidBrowserDeskCookie(req) {
  try {
    const raw = String((req && req.headers && req.headers.cookie) || "");
    const m = raw.match(/(?:^|;\s*)token=([^;]+)/);
    return !!(m && isJwtValid(m[1]));
  } catch {
    return false;
  }
}
function readDeskRpgSessionCookie() {
  try {
    const data = JSON.parse(readFileSync(DESKRPG_SESSION_FILE, "utf8"));
    if (data && typeof data.token === "string" && data.token.length > 20 && isJwtValid(data.token)) {
      return `token=${data.token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800`;
    }
  } catch {}
  return null;
}

const root = fileURLToPath(new URL(".", import.meta.url));
const port = Number(process.env.PORT || 5174);
const PYTHON_EXE = "D:\\miniconda3\\envs\\kb\\python.exe";
const DESKRPG_CLI = "d:\\Cloud\\OneDrive\\AI\\Agentic\\shared\\skills\\manage-deskrpg\\scripts\\deskrpg.py";
const PRESENCE_CLI = "d:\\Cloud\\OneDrive\\AI\\Agentic\\shared\\skills\\manage-deskrpg\\scripts\\presence.py";
const DESKRPG_BASE = process.env.DESKRPG_BASE_URL || "http://localhost:3000";
const DEFAULT_CHANNEL_ID = "95154e0c-bf7e-4ae6-b2f1-bef2494e2adf";
const CAST_PASSWORD = process.env.DESKRPG_CAST_PASSWORD || "AvrigDemo!2026";
const MEET_STATE_DIR = join(tmpdir(), "avrig-deskrpg-dir", "avrig_hq");

const DESIGNATED_DESK_SEATS = [
  { id: "aria_chen", name: "Aria Chen", x: 496, y: 304 },
  { id: "bima_pratama", name: "Bima Pratama", x: 720, y: 304 },
  { id: "cakra_santoso", name: "Cakra Santoso", x: 784, y: 304 },
  { id: "dara_wijaya", name: "Dara Wijaya", x: 720, y: 400 },
  { id: "nadia_kusuma", name: "Nadia Kusuma", x: 784, y: 400 },
  { id: "reno_mahendra", name: "Reno Mahendra", x: 496, y: 400 },
];

const MEETING_ROOM_SEATS = [
  { id: "aria_chen", name: "Aria Chen", x: 592, y: 80 },
  { id: "bima_pratama", name: "Bima Pratama", x: 592, y: 176 },
  { id: "cakra_santoso", name: "Cakra Santoso", x: 624, y: 80 },
  { id: "dara_wijaya", name: "Dara Wijaya", x: 624, y: 176 },
  { id: "nadia_kusuma", name: "Nadia Kusuma", x: 688, y: 80 },
  { id: "reno_mahendra", name: "Reno Mahendra", x: 688, y: 176 },
];

let castProc = null;

function stopCast() {
  if (castProc && !castProc.killed) {
    try { castProc.kill(); } catch {}
  }
  castProc = null;
}

function seatCast(mode, channelId) {
  stopCast();
  const seats = mode === "meeting" ? MEETING_ROOM_SEATS : DESIGNATED_DESK_SEATS;
  const args = [
    PRESENCE_CLI,
    "--base", DESKRPG_BASE,
    "--channel-id", channelId || DEFAULT_CHANNEL_ID,
    "--password", CAST_PASSWORD,
    "--hold", "0",
  ];
  for (const s of seats) {
    args.push("--account", `${s.id}/${s.x}/${s.y}`);
    args.push("--seat", `${s.id}/${s.x}:${s.y}`);
  }
  const proc = spawn(PYTHON_EXE, args, { stdio: ["ignore", "pipe", "pipe"] });
  castProc = proc;
  proc.stdout.on("data", (chunk) => process.stdout.write(`[deskrpg-${mode}] ${chunk}`));
  proc.stderr.on("data", (chunk) => process.stderr.write(`[deskrpg-${mode}] ${chunk}`));
  proc.on("exit", () => { if (castProc === proc) castProc = null; });
  return seats.map((s) => ({ id: s.id, name: s.name, seat: `${s.x}:${s.y}` }));
}

process.on("exit", stopCast);

function readJsonBody(req) {
  return new Promise((resolve) => {
    let raw = "";
    req.on("data", (c) => { raw += c; });
    req.on("end", () => {
      try { resolve(raw ? JSON.parse(raw) : {}); } catch { resolve({}); }
    });
  });
}

function runDeskRpg(args) {
  return new Promise((resolve) => {
    execFile(
      PYTHON_EXE,
      [DESKRPG_CLI, "--base", DESKRPG_BASE, ...args],
      { env: { ...process.env, DESKRPG_SKILL_STATE: MEET_STATE_DIR }, timeout: 30000 },
      (err, stdout, stderr) => {
        let parsed = null;
        try { parsed = JSON.parse(stdout); } catch {}
        resolve({
          ok: !err,
          code: err ? (err.code || 1) : 0,
          result: parsed,
          stdout: (stdout || "").trim(),
          stderr: (stderr || "").trim(),
        });
      }
    );
  });
}

const types = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".json": "application/json; charset=utf-8",
};

const DESKRPG_HIDE_CHAT_SCRIPT = `<style>
  :root,
  .theme-game,
  .conversation-workspace {
    --workspace-nav-width: 0px !important;
    --conversation-pane-width: 0px !important;
  }
  .conversation-workspace {
    grid-template-columns: minmax(0, 1fr) !important;
  }
  .conversation-workspace > main {
    grid-column: 1 / -1 !important;
  }
  .office-three-canvas {
    left: 0 !important;
    right: 0 !important;
    width: 100% !important;
  }
  .workspace-navigator,
  .workspace-navigator-toggle,
  .workspace-conversation,
  .workspace-conversation-collapse,
  .workspace-conversation-toggle,
  .workspace-drawer-toggle,
  .workspace-drawer-backdrop {
    display: none !important;
    visibility: hidden !important;
    pointer-events: none !important;
  }
</style><script>(function(){
  var q = new URLSearchParams(location.search);
  if (q.get("hideChat") !== "1") return;
  var lastClick = 0;
  function collapseChat() {
    var now = Date.now();
    if (now - lastClick < 400) return;
    var btn = document.querySelector('button.workspace-conversation-collapse[aria-label="Collapse conversation panel"]');
    if (!btn) return;
    var oc = document.querySelector(".office-three-canvas");
    var needsCollapse = !oc || oc.getBoundingClientRect().width < window.innerWidth - 100;
    if (needsCollapse) {
      lastClick = now;
      btn.click();
      try { window.dispatchEvent(new Event("resize")); } catch (e) {}
    }
  }
  var mo = new MutationObserver(collapseChat);
  if (document.documentElement) mo.observe(document.documentElement, { childList: true, subtree: true });
  setInterval(collapseChat, 500);
  collapseChat();
})();</script>`;

function proxyToDeskRpg(req, res, url) {
  const deskUrl = new URL(DESKRPG_BASE);
  const injectHideChat = url.pathname === "/game" && url.searchParams.get("hideChat") === "1";
  const fwdHeaders = { ...req.headers, host: deskUrl.host };
  if (fwdHeaders.origin) fwdHeaders.origin = deskUrl.origin;
  if (fwdHeaders.referer) {
    try {
      const refUrl = new URL(fwdHeaders.referer);
      fwdHeaders.referer = deskUrl.origin + refUrl.pathname + refUrl.search;
    } catch {}
  }
  if (injectHideChat) delete fwdHeaders["accept-encoding"];
  const proxyReq = httpRequest(
    {
      hostname: deskUrl.hostname,
      port: Number(deskUrl.port || 3000),
      path: req.url,
      method: req.method,
      headers: fwdHeaders,
    },
    (proxyRes) => {
      const resHeaders = { ...proxyRes.headers };
      const ct = String(resHeaders["content-type"] || "");
      if (injectHideChat && ct.includes("text/html")) {
        const chunks = [];
        proxyRes.on("data", (c) => chunks.push(c));
        proxyRes.on("end", () => {
          let html = Buffer.concat(chunks).toString("utf8");
          if (html.includes("</body>")) {
            html = html.replace("</body>", DESKRPG_HIDE_CHAT_SCRIPT + "</body>");
          } else {
            html += DESKRPG_HIDE_CHAT_SCRIPT;
          }
          delete resHeaders["content-length"];
          delete resHeaders["content-encoding"];
          res.writeHead(proxyRes.statusCode || 200, resHeaders);
          res.end(html);
        });
        return;
      }
      res.writeHead(proxyRes.statusCode || 200, resHeaders);
      proxyRes.pipe(res);
    }
  );
  proxyReq.on("error", () => {
    if (!res.headersSent) {
      res.writeHead(502, { "content-type": "text/plain; charset=utf-8" });
    }
    res.end("DeskRPG upstream unavailable");
  });
  req.pipe(proxyReq);
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  if (req.method === "POST" && url.pathname === "/api/deskrpg/sync-session") {
    const alreadyValid = hasValidBrowserDeskCookie(req);
    const deskCookie = alreadyValid ? null : readDeskRpgSessionCookie();
    const headers = {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    };
    if (deskCookie) headers["set-cookie"] = deskCookie;
    res.writeHead((alreadyValid || deskCookie) ? 200 : 401, headers);
    res.end(JSON.stringify({ ok: !!(alreadyValid || deskCookie), reason: (alreadyValid || deskCookie) ? "ok" : "session_expired" }));
    return;
  }

  if (req.method === "POST" && url.pathname === "/api/deskrpg/cast/restore") {
    const payload = await readJsonBody(req);
    const channelId = String(payload.channelId || DEFAULT_CHANNEL_ID);
    const mode = payload.mode === "meeting" ? "meeting" : "desk";
    const seated = seatCast(mode, channelId);
    res.writeHead(200, {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    });
    res.end(JSON.stringify({ ok: true, mode, seats: seated }));
    return;
  }

  if (req.method === "POST" && (url.pathname === "/api/deskrpg/meeting/start" || url.pathname === "/api/deskrpg/meeting/leave")) {
    const payload = await readJsonBody(req);
    const channelId = String(payload.channelId || DEFAULT_CHANNEL_ID);
    const isStart = url.pathname.endsWith("/start");
    const args = isStart
      ? ["meet", "--channel-id", channelId, "--message", String(payload.topic || "Engineering standup meeting started from avrig.ai Virtual Office.")]
      : ["leave-meeting", "--channel-id", channelId];
    const out = await runDeskRpg(args);
    const seated = seatCast(isStart ? "meeting" : "desk", channelId);
    res.writeHead(out.ok ? 200 : 500, {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
    });
    res.end(JSON.stringify({ ...out, mode: isStart ? "meeting" : "desk", seats: seated }));
    return;
  }

  let rel = decodeURIComponent(url.pathname === "/" ? "/index.html" : url.pathname);
  // Routes carry no extension: /workspace serves workspace.html, the way the
  // real app route does. A request for a file still gets that exact file.
  if (!extname(rel)) rel += ".html";
  const file = join(root, normalize(rel).replace(/^(\.\.[\\/])+/, ""));
  try {
    const body = await readFile(file);
    const headers = {
      "content-type": types[extname(file)] || "application/octet-stream",
      "cache-control": "no-store",
    };
    if (extname(file) === ".html" && !hasValidBrowserDeskCookie(req)) {
      const deskCookie = readDeskRpgSessionCookie();
      if (deskCookie) headers["set-cookie"] = deskCookie;
    }
    res.writeHead(200, headers);
    res.end(body);
  } catch {
    proxyToDeskRpg(req, res, url);
  }
});

server.on("upgrade", (req, socket, head) => {
  const deskUrl = new URL(DESKRPG_BASE);
  const upstream = netConnect(
    Number(deskUrl.port || 3000),
    deskUrl.hostname,
    () => {
      let raw = `${req.method} ${req.url} HTTP/${req.httpVersion}\r\n`;
      for (let i = 0; i < req.rawHeaders.length; i += 2) {
        const k = req.rawHeaders[i];
        const kl = k.toLowerCase();
        let v = req.rawHeaders[i + 1];
        if (kl === "host") v = deskUrl.host;
        else if (kl === "origin") v = deskUrl.origin;
        raw += `${k}: ${v}\r\n`;
      }
      raw += "\r\n";
      upstream.write(raw);
      if (head && head.length) upstream.write(head);
      upstream.pipe(socket);
      socket.pipe(upstream);
    }
  );
  upstream.on("error", () => socket.destroy());
  socket.on("error", () => upstream.destroy());
});

server.listen(port, "127.0.0.1", () => {
  console.log(`avrig landing prototype on http://127.0.0.1:${port}/`);
  seatCast("desk", DEFAULT_CHANNEL_ID);
});
