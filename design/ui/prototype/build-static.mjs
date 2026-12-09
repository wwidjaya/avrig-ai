import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SRC_DIR = __dirname;
const OUT_DIR = path.resolve(__dirname, "..", "static");

const STATIC_ASSETS = [
  "avrig-mark.svg",
  "auth.css",
  "chrome.css",
  "chrome.js",
  "theme-init.js",
  "vo-deskrpg-preview.jpg",
];

const HTML_PAGES = [
  "index.html",
  "iam.html",
  "login.html",
  "workspace.html",
  "workflow.html",
];

function rewriteHtmlForStatic(filename, html) {
  let out = html
    // Root-relative static assets -> relative
    .replace(/href="\/avrig-mark\.svg"/g, 'href="./avrig-mark.svg"')
    .replace(/href="\/chrome\.css"/g, 'href="./chrome.css"')
    .replace(/href="\/auth\.css"/g, 'href="./auth.css"')
    .replace(/src="\/theme-init\.js"/g, 'src="./theme-init.js"')
    .replace(/src="\/chrome\.js"/g, 'src="./chrome.js"')
    // Root-relative page links & form actions -> relative .html
    .replace(/href="\/"/g, 'href="./index.html"')
    .replace(/href="\/iam"/g, 'href="./iam.html"')
    .replace(/href="\/login"/g, 'href="./login.html"')
    .replace(/href="\/workspace"/g, 'href="./workspace.html"')
    .replace(/href="\/workflow"/g, 'href="./workflow.html"')
    .replace(/action="\/workspace"/g, 'action="./workspace.html"')
    // JS redirects & embedded iframe routes -> relative .html
    .replace(/window\.location\.href\s*=\s*"\/workspace"/g, 'window.location.href = "./workspace.html"')
    .replace(/window\.location\.href\s*=\s*"\/iam"/g, 'window.location.href = "./iam.html"')
    .replace(/window\.location\.href\s*=\s*"\/login"/g, 'window.location.href = "./login.html"')
    .replace(/window\.location\.href\s*=\s*"\/"/g, 'window.location.href = "./index.html"')
    .replace(/wfFrame\.src\s*=\s*"\/workflow\?embed=1"/g, 'wfFrame.src = "./workflow.html?embed=1"');

  if (filename === "workspace.html") {
    // Replace the localhost:3000 DeskRPG iframe with the static preview image
    out = out.replace(
      /<iframe[\s\S]*?id="vo-deskrpg-frame"[\s\S]*?<\/iframe>/,
      '<img id="vo-deskrpg-frame" src="./vo-deskrpg-preview.jpg" alt="DeskRPG 3D Virtual Office" style="width:100%;height:100%;min-height:640px;object-fit:cover;display:block;border:0;">'
    );
    // Update live-mode summary text for static preview & hide server-only DeskRPG buttons
    out = out.replace(
      "<strong>DeskRPG · Live Virtual Office</strong> · http://localhost:3000/",
      "<strong>DeskRPG · Virtual Office</strong> · avrig.ai Engineering HQ"
    );
    out = out.replace(
      '? "<strong>DeskRPG · Live Virtual Office</strong> · http://localhost:3000/"',
      '? "<strong>DeskRPG · Virtual Office</strong> · avrig.ai Engineering HQ"'
    );
    out = out.replace(
      'if (reloadBtn) reloadBtn.hidden = !isLive;',
      'if (reloadBtn) reloadBtn.hidden = true;\n          var meetBtn = document.getElementById("vo-deskrpg-meet-btn");\n          var castBtn = document.getElementById("vo-restore-cast-btn");\n          var extBtn = document.getElementById("vo-open-external");\n          if (meetBtn) meetBtn.hidden = true;\n          if (castBtn) castBtn.hidden = true;\n          if (extBtn) extBtn.style.display = "none";'
    );
  }

  return out;
}

fs.rmSync(OUT_DIR, { recursive: true, force: true });
fs.mkdirSync(OUT_DIR, { recursive: true });

for (const file of STATIC_ASSETS) {
  fs.copyFileSync(path.join(SRC_DIR, file), path.join(OUT_DIR, file));
}

for (const file of HTML_PAGES) {
  const raw = fs.readFileSync(path.join(SRC_DIR, file), "utf8");
  const transformed = rewriteHtmlForStatic(file, raw);
  fs.writeFileSync(path.join(OUT_DIR, file), transformed, "utf8");
}

const readme = `# avrig.ai UI Design (Static Package)

Self-contained static build of the avrig.ai UI design prototype. All asset paths and page routes are relative so this folder can be opened directly from disk or deployed to any static host (Nginx, S3, Cloudflare Pages, Netlify, GitHub Pages) with no backend or Node.js server required.

## Entry Points

- \`index.html\`: Landing page
- \`iam.html\`: IAM sign-in flow
- \`login.html\`: Direct sign-in screen
- \`workspace.html\`: Workspace console (Overview, Chat, Virtual Office Floor Map, Repository, Knowledge, Document, Settings)
- \`workflow.html\`: Workflow stage and activity board (also embedded inside Settings > Workflow)

## Notes

- Virtual Office defaults to the offline interactive **Floor Map** diorama so it works without a local DeskRPG server.
- To regenerate this static package from \`design/ui/prototype/\`, run:

\`\`\`bash
node design/ui/prototype/build-static.mjs
\`\`\`
`;

fs.writeFileSync(path.join(OUT_DIR, "README.md"), readme, "utf8");

console.log("Static package built at:", OUT_DIR);
for (const entry of fs.readdirSync(OUT_DIR)) {
  const st = fs.statSync(path.join(OUT_DIR, entry));
  console.log(`  ${entry.padEnd(20)} ${(st.size / 1024).toFixed(1)} KB`);
}
