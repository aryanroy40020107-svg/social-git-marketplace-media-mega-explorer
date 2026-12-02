#!/usr/bin/env python3
import difflib
import html
import json
import os
import pathlib
import re
import sys
from collections import defaultdict

VERSION_META = [
    # --- 1. GIT VERSION CONTROL INTERNALS (5 Milestones: v1.0.0 -> v1.7.0 -> v2.0.0 -> v2.33.0 ORT -> Latest) ---
    {"tag": "git-v1.0.0", "era": "Git 1 (2005 Birth): Content-Addressable SHA-1 Blob/Tree/Commit Store", "notes": "Linus Torvalds's original C object database (object.c, sha1_file.c) and index cache.", "repo_label": "git/git", "start_files": ["object.c", "sha1_file.c", "read-cache.c", "commit.c"]},
    {"tag": "git-v1.7.0", "era": "Git 2 (2010): Delta-Compressed Packfiles & Recursive 3-Way Merge", "notes": "Added delta-compressed packfile indexing (pack-write.c) and recursive merge trees.", "repo_label": "git/git", "start_files": ["pack-write.c", "merge-recursive.c", "object.c"]},
    {"tag": "git-v2.0.0", "era": "Git 3 (2014): Bitmap Reachability Indexes & Transport Smart HTTP", "notes": "Introduced EWAH reachability bitmaps for fast clones and smart HTTP/SSH transport.", "repo_label": "git/git", "start_files": ["pack-bitmap.c", "transport.c", "commit.c"]},
    {"tag": "git-v2.33.0", "era": "Git 4 (2021 Breakthrough): merge-ort O(N) In-Memory Merge Engine", "notes": "Replaced slow merge-recursive with Elijah Newren's 500x faster merge-ort algorithm.", "repo_label": "git/git", "start_files": ["merge-ort.c", "commit-graph.c", "pack-bitmap.c"]},
    {"tag": "git-latest", "era": "Git 5 (Modern): SHA-256 Object Format, Multi-Pack-Index & Reftable", "notes": "Modern Git C engine with SHA-256 hashing, MIDX packfiles, and binary reftable storage.", "repo_label": "git/git", "start_files": ["merge-ort.c", "commit-graph.c", "object.c", "packfile.c"]},

    # --- 2. SOCIAL & DECENTRALIZED MESH PROTOCOLS (bitchat, Bluesky ATProto, Mastodon, X/Twitter Algorithm) ---
    {"tag": "bitchat-latest", "era": "Social Mesh (Jack Dorsey's bitchat): BLE Peer-to-Peer Encrypted Mesh", "notes": "Decentralized Bluetooth Low Energy (BLE) mesh routing, Noise Protocol E2EE, and offline store-and-forward.", "repo_label": "permissionlesstech/bitchat", "start_files": ["bitchat/Services/BluetoothMeshService.swift", "bitchat/Noise/NoiseEncryptionService.swift"]},
    {"tag": "atproto-latest", "era": "Decentralized Social (Bluesky ATProto): PDS, Merkle Search Trees & Firehose", "notes": "Self-authenticating Personal Data Servers (PDS), signed repo Merkle Search Trees (MST), and relay firehose.", "repo_label": "bluesky-social/atproto", "start_files": ["packages/repo/src/mst/mst.ts", "packages/pds/src/index.ts"]},
    {"tag": "mastodon-latest", "era": "Federated Social (Mastodon): ActivityPub Inbox/Outbox & Fanout Workers", "notes": "Federated ActivityPub JSON-LD signature verification, actor discovery, and Redis home-timeline fanout.", "repo_label": "mastodon/mastodon", "start_files": ["app/services/activitypub/process_collection_service.rb", "app/workers/distribution_worker.rb"]},
    {"tag": "twitter-algo-2023", "era": "X/Twitter Recommendation Algorithm: Home Mixer, SimClusters & Heavy Ranker", "notes": "Full open-source For-You pipeline: SimClusters community embeddings, Tweepcred PageRank, and Heavy Ranker.", "repo_label": "twitter/the-algorithm", "start_files": ["home-mixer/server/src/main/scala/com/twitter/home_mixer/HomeMixerServer.scala", "src/scala/com/twitter/simclusters_v2/README.md"]},

    # --- 3. OPEN-SOURCE MARKETPLACE & COMMERCE ENGINES (Medusa + Saleor) ---
    {"tag": "medusa-v1", "era": "Marketplace 1 (Medusa v1): Modular Cart, Inventory & Payment Saga Engine", "notes": "Open-source headless commerce core with multi-region pricing, cart totals, and payment provider plugins.", "repo_label": "medusajs/medusa", "start_files": ["packages/medusa/src/services/cart.ts", "packages/medusa/src/services/order.ts"]},
    {"tag": "medusa-latest", "era": "Marketplace 2 (Medusa v2): Distributed Workflow Engine & Multi-Vendor Modules", "notes": "Re-architected around compensating-transaction Workflows, Inventory/StockLocation, and Marketplace modules.", "repo_label": "medusajs/medusa", "start_files": ["packages/core/core-flows/src/order/workflows/create-orders.ts", "packages/modules/inventory/src/services/inventory-module.ts"]},
    {"tag": "saleor-latest", "era": "Marketplace 3 (Saleor): High-Scale GraphQL Multi-Channel Checkout & Fulfillment", "notes": "Python/GraphQL enterprise commerce & marketplace engine with multi-warehouse allocation and webhooks.", "repo_label": "saleor/saleor", "start_files": ["saleor/checkout/complete_checkout.py", "saleor/order/actions.py", "saleor/warehouse/availability.py"]},

    # --- 4. FFMPEG MEDIA ENGINE (4 Milestones: n2.8 -> n4.0 HWAccel -> n6.0 AV1 -> Latest) ---
    {"tag": "ffmpeg-n2.8", "era": "FFmpeg 1 (2015 Classic): AVCodecContext, AVPacket & Software SwScale", "notes": "Classic C multimedia demux/decode/encode pipeline and SIMD-accelerated pixel format scaling.", "repo_label": "FFmpeg/FFmpeg", "start_files": ["libavcodec/avcodec.h", "libavformat/utils.c", "libswscale/swscale.c"]},
    {"tag": "ffmpeg-n4.0", "era": "FFmpeg 2 (2018 Breakthrough): AVHWFramesContext GPU VAAPI/NVDEC/CUDA", "notes": "Introduced zero-copy hardware-accelerated GPU surface frames (AVHWDeviceContext / AVHWFramesContext).", "repo_label": "FFmpeg/FFmpeg", "start_files": ["libavutil/hwcontext.c", "libavcodec/decode.c", "libavformat/mux.c"]},
    {"tag": "ffmpeg-n6.0", "era": "FFmpeg 3 (2023 Breakthrough): Multi-Threaded Filtergraphs & AV1 Hardware", "notes": "Parallelized avfilter graph execution and added VAAPI/NVENC/QSV hardware AV1 encoding.", "repo_label": "FFmpeg/FFmpeg", "start_files": ["libavfilter/avfiltergraph.c", "libavcodec/av1dec.c", "libavutil/hwcontext.c"]},
    {"tag": "ffmpeg-latest", "era": "FFmpeg 4 (Modern): Multi-Threaded Transcode Scheduler & VVC/H.266", "notes": "Modern lock-free multi-threaded ffmpeg CLI transcode pipeline, VVC/H.266 decoder, and SIMD assembly.", "repo_label": "FFmpeg/FFmpeg", "start_files": ["fftools/ffmpeg_sched.c", "libavcodec/decode.c", "libavfilter/avfiltergraph.c", "libavutil/hwcontext.c"]},

    # --- 5. JITSI COLIBRI / COLIBRI2 WEBRTC SFU & YT-DLP ---
    {"tag": "colibri-jvb-latest", "era": "WebRTC SFU (Jitsi Videobridge Colibri2): Selective Forwarding & Simulcast", "notes": "Kotlin/Java WebRTC Selective Forwarding Unit (SFU) implementing Colibri2 signaling, RTP routing, and BWE.", "repo_label": "jitsi/jitsi-videobridge", "start_files": ["jvb/src/main/kotlin/org/jitsi/videobridge/Videobridge.kt", "jvb/src/main/kotlin/org/jitsi/videobridge/colibri2/Colibri2Util.kt"]},
    {"tag": "ytdlp-2021", "era": "Video Extractor 1 (yt-dlp Fork Breakthrough): SponsorBlock & Format Sorting", "notes": "Forked from youtube-dl with dynamic JS player signature deciphering, SponsorBlock, and multi-threaded DASH.", "repo_label": "yt-dlp/yt-dlp", "start_files": ["yt_dlp/YoutubeDL.py", "yt_dlp/extractor/common.py", "yt_dlp/downloader/fragment.py"]},
    {"tag": "ytdlp-latest", "era": "Video Extractor 2 (Modern yt-dlp): JS Interpreter, HLS/DASH & Impersonation", "notes": "Modern media extraction engine with built-in JS AST interpreter, TLS fingerprint impersonation, and muxers.", "repo_label": "yt-dlp/yt-dlp", "start_files": ["yt_dlp/YoutubeDL.py", "yt_dlp/extractor/common.py", "yt_dlp/jsinterp.py", "yt_dlp/downloader/hls.py"]},
]

MACHINE_HOTSPOTS = [
    ("git-latest", "merge-ort.c", "O(N) in-memory 3-way tree merge & rename detection engine"),
    ("git-latest", "packfile.c", "Delta-compressed Git packfile binary search & sliding-window mmap reader"),
    ("ffmpeg-latest", "fftools/ffmpeg_sched.c", "Lock-free multi-threaded demux -> decode -> filter -> encode pipeline"),
    ("ffmpeg-latest", "libavutil/hwcontext.c", "Zero-copy GPU hardware frame allocator (CUDA, VAAPI, VideoToolbox, Vulkan)"),
    ("bitchat-latest", "bitchat/Services/BluetoothMeshService.swift", "BLE peer-to-peer mesh packet flood & TTL deduplication router"),
    ("colibri-jvb-latest", "jvb/src/main/kotlin/org/jitsi/videobridge/Videobridge.kt", "Colibri2 WebRTC Selective Forwarding Unit (SFU) conference & endpoint router"),
    ("ytdlp-latest", "yt_dlp/jsinterp.py", "Sandboxed JavaScript AST interpreter for deciphering throttled stream signatures"),
]

VERSIONS = [v["tag"] for v in VERSION_META]
VALID_EXTS = (".c", ".cc", ".cpp", ".h", ".py", ".scala", ".java", ".kt", ".swift", ".ts", ".rb")
SKIP_DIRS = {".git", "test", "tests", "t", "doc", "docs", "Documentation", "third_party", "node_modules"}

IGNORE_WORDS = {
    "if", "else", "elif", "for", "while", "do", "switch", "case", "default", "break",
    "continue", "return", "goto", "sizeof", "typedef", "struct", "union", "enum",
    "class", "interface", "object", "trait", "val", "var", "fun", "func", "let", "const",
    "static", "extern", "volatile", "inline", "void", "char", "short", "int", "long",
    "float", "double", "bool", "signed", "unsigned", "NULL", "null", "nil", "true", "false",
    "uint8_t", "uint16_t", "uint32_t", "uint64_t", "int32_t", "int64_t", "size_t",
    "def", "import", "from", "as", "pass", "None", "True", "False", "self", "this", "super"
}

CORE_PRIMITIVES = {
    "merge_trees", "read_object_file", "AVCodecContext", "AVPacket", "AVFrame",
    "AVFilterGraph", "AVHWFramesContext", "Videobridge", "YoutubeDL", "InfoExtractor",
    "JSInterpreter", "HomeMixerServer", "BluetoothMeshService"
}

MACRO_DEF_RE = re.compile(r"^\s*#\s*define\s+([a-zA-Z_]\w*)(.*)")
C_FUNC_RE = re.compile(r"^[a-zA-Z_][\w\s\*]*?\b([a-zA-Z_]\w*)\s*\([^;]*?\)\s*\{?\s*$")
PY_DEF_RE = re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+([a-zA-Z_]\w*)")
JVM_SWIFT_TS_RE = re.compile(r"^\s*(?:public|private|internal|open|export|override|suspend|async|\s)*(?:class|object|trait|interface|struct|fun|func|function)\s+([a-zA-Z_]\w*)")
INCLUDE_RE = re.compile(r'^(\s*#\s*include\s*)(&quot;|&lt;)([^&]+)(&quot;|&gt;)')
ARCH_IFDEF_RE = re.compile(r"^\s*#\s*(?:if|ifdef|elif)\b.*(?:__AVX2__|__AVX512F__|__ARM_NEON|CONFIG_CUDA|CONFIG_VAAPI|USE_SHA256)")
def scan_dir(base_dir: pathlib.Path):
    files = {}
    if not base_dir.exists():
        return files
    for root, dirs, filenames in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in filenames:
            if fname.endswith(VALID_EXTS) and not fname.startswith("test_"):
                full_path = pathlib.Path(root) / fname
                rel_path = full_path.relative_to(base_dir).as_posix()
                files[rel_path] = full_path.read_text(encoding="utf-8", errors="replace")
    return files


UNIVERSAL_DEF_RE = re.compile(
    r"^\s*(?:"
    r"#\s*define\s+([a-zA-Z_]\w{2,})"
    r"|(?:public|private|protected|internal|open|export|default|abstract|final|override|static|suspend|async|virtual|inline|extern|\s)*"
    r"(?:def|class|struct|enum|union|trait|interface|object|protocol|extension|fun|func|function|type)\s+([a-zA-Z_]\w{2,})"
    r"|(?:[a-zA-Z_][\w:<>\s\*&]*?\s+\*?\s*)([a-zA-Z_]\w{2,})\s*\([^;{}]*\)\s*(?:const\s*)?(?:override\s*)?\{?\s*$"
    r")"
)

ANY_IMPORT_RE = re.compile(
    r"""^\s*(?:#\s*include\s*[<"]([^>"]+)[>"]|(?:from|import)\s+([a-zA-Z0-9_./@-]+))"""
)


def index_version(files: dict):
    defs = defaultdict(list)
    tooltips = {}
    for path, text in files.items():
        for idx, line in enumerate(text.splitlines(), 1):
            m = UNIVERSAL_DEF_RE.match(line)
            if m:
                sym = next((g for g in m.groups() if g), None)
                if sym and sym not in IGNORE_WORDS and len(sym) >= 3:
                    defs[sym].append([path, idx])
                    tooltips.setdefault(sym, line.strip()[:120])

    known = set(defs.keys())
    def_locs = {tuple(loc) for locs in defs.values() for loc in locs}
    refs = defaultdict(list)

    for path, text in files.items():
        for idx, line in enumerate(text.splitlines(), 1):
            code_part = line.split("//")[0].split("#")[0]
            for m in re.finditer(r"\b([a-zA-Z_]\w{2,})\b", code_part):
                w = m.group(1)
                if w in known and len(refs[w]) < 400 and (path, idx) not in def_locs:
                    refs[w].append([path, idx])

    xref = {sym: {"defs": defs[sym][:50], "refs": refs[sym]} for sym in known}
    return xref, tooltips



def resolve_include(inc_path: str, cur_path: str, all_paths: set):
    if inc_path in all_paths:
        return inc_path
    cur_dir = pathlib.PurePosixPath(cur_path).parent
    for cand in (str(cur_dir / inc_path), f"libavcodec/{inc_path}", f"libavformat/{inc_path}", f"libavutil/{inc_path}"):
        norm = os.path.normpath(cand).replace("\\", "/")
        if norm in all_paths:
            return norm
    return None


def compute_added_lines(prev_text: str | None, cur_text: str) -> set:
    if not prev_text:
        return set()
    added = set()
    matcher = difflib.SequenceMatcher(None, prev_text.splitlines(), cur_text.splitlines(), autojunk=False)
    for tag, _, _, j1, j2 in matcher.get_opcodes():
        if tag in ("insert", "replace"):
            added.update(range(j1 + 1, j2 + 1))
    return added


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{tag} — {path}</title>
<style>
  body {{ margin: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #0d1117; color: #c9d1d9; display: flex; flex-direction: column; height: 100vh; }}
  header {{ background: #161b22; padding: 10px 16px; border-bottom: 1px solid #30363d; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  select, button, input {{ background: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; padding: 4px 10px; cursor: pointer; }}
  .pills {{ display: flex; flex-wrap: wrap; gap: 6px; padding: 6px 16px; background: #161b22; border-bottom: 1px solid #30363d; }}
  .pill {{ background: #1f6feb22; color: #58a6ff; padding: 2px 8px; border-radius: 12px; font-size: 12px; text-decoration: none; }}
  .workspace {{ display: flex; flex: 1; overflow: hidden; }}
  .code-pane {{ flex: 1; overflow: auto; padding: 12px 0; }}
  .line {{ display: flex; padding: 0 16px; line-height: 1.45; font-size: 13px; white-space: pre; }}
  .line:target {{ background: #bb800933; }}
  .line.added {{ border-left: 3px solid #3fb950; background: #2ea04315; }}
  .line.arch-hw {{ border-left: 3px solid #d29922; background: #d2992218; }}
  .lno {{ width: 52px; color: #6e7681; text-decoration: none; user-select: none; flex-shrink: 0; }}
  .sym {{ color: #79c0ff; cursor: pointer; }}
  .sym:hover {{ text-decoration: underline; }}
  .ipc {{ color: #ff7b72; font-weight: bold; cursor: pointer; }}
  .inc {{ color: #a5d6ff; text-decoration: underline; }}
  #xref-modal {{ display: none; position: fixed; bottom: 16px; right: 24px; width: 460px; max-height: 55vh; overflow: auto; background: #161b22; border: 1px solid #58a6ff; border-radius: 8px; padding: 12px; z-index: 50; box-shadow: 0 8px 24px #000000aa; }}
  #notes-drawer {{ width: 360px; background: #161b22; border-left: 1px solid #30363d; padding: 12px; display: none; flex-direction: column; gap: 8px; overflow-y: auto; }}
  textarea {{ flex: 1; min-height: 140px; background: #0d1117; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; padding: 8px; font-family: sans-serif; }}
  .drop-zone {{ border: 1px dashed #58a6ff; border-radius: 6px; padding: 10px; text-align: center; font-size: 12px; color: #8b949e; }}
</style>
</head>
<body>
<header>
  <a href="{root_rel}index.html" style="color:#58a6ff;text-decoration:none;font-weight:bold;">Git, Social Mesh, Marketplace &amp; Media Mega-Explorer</a>
  <select onchange="switchVersion(this.value)">{version_options}</select>
  <span>{path}</span>
  <button onclick="toggleNotes()">Notes &amp; Multi-PDF Vault</button>
</header>
<div class="pills">{pills_html}</div>
<div class="workspace">
  <div class="code-pane">{code_html}</div>
  <aside id="notes-drawer">
    <strong>Dual-Key Encrypted Notes &amp; Multi-PDF Vault</strong>
    <small style="color:#8b949e;">Default / Master Recovery Key: <code>GATE_CS_MASTER_2026</code></small>
    <input type="password" id="note-pass" value="GATE_CS_MASTER_2026" placeholder="Password (or Master Recovery Key)">
    <select id="note-scope">
      <option value="file:{path}">File: {path}</option>
      <option value="mod:{module_dir}">Module: {module_dir}/</option>
    </select>
    <textarea id="note-text" placeholder="Write Git merge-ort, bitchat BLE mesh, ATProto MST, X Algorithm, Medusa/Saleor, FFmpeg, Colibri2, or yt-dlp notes here..."></textarea>
    <div class="drop-zone">
      Add / Append PDFs or Diagrams:
      <input type="file" id="note-file" accept=".pdf,image/*" multiple style="margin-top:6px;width:100%;">
    </div>
    <div style="display:flex;gap:6px;">
      <button onclick="saveVault(false)" style="border-color:#3fb950;color:#3fb950;">Save / Append PDFs</button>
      <button onclick="loadVault()">Load / Decrypt</button>
    </div>
    <div id="attachments-list"></div>
  </aside>
</div>
<div id="xref-modal"></div>
<script src="{root_rel}{tag}/xref_index.js"></script>
<script>
const ROOT_REL = "{root_rel}";
const CUR_TAG = "{tag}";
const CUR_PATH = "{path}";
const MASTER_KEY = "GATE_CS_MASTER_2026";
let currentVaultState = {{ text: "", attachments: [] }};

function switchVersion(newTag) {{
  window.location.href = ROOT_REL + newTag + "/" + CUR_PATH + ".html";
}}

function showXref(sym) {{
  const data = window.XREF_INDEX && window.XREF_INDEX[sym];
  if (!data) return;
  const box = document.getElementById("xref-modal");
  let html = `<div style="display:flex;justify-content:space-between;"><strong>${{sym}}</strong><button onclick="this.parentElement.parentElement.style.display='none'">✕</button></div>`;
  html += `<div style="color:#3fb950;margin-top:6px;">Definitions (${{data.defs.length}})</div>`;
  data.defs.forEach(([f, l]) => {{
    html += `<div><a style="color:#58a6ff" href="${{ROOT_REL}}${{CUR_TAG}}/${{f}}.html#L${{l}}">${{f}}:${{l}}</a></div>`;
  }});
  html += `<div style="color:#d29922;margin-top:6px;">References (${{data.refs.length}})</div>`;
  data.refs.forEach(([f, l]) => {{
    html += `<div><a style="color:#c9d1d9" href="${{ROOT_REL}}${{CUR_TAG}}/${{f}}.html#L${{l}}">${{f}}:${{l}}</a></div>`;
  }});
  box.innerHTML = html;
  box.style.display = "block";
}}

function toggleNotes() {{
  const d = document.getElementById("notes-drawer");
  d.style.display = d.style.display === "none" ? "flex" : "none";
}}
function openDB() {{
  return new Promise((res, rej) => {{
    const req = indexedDB.open("SocialGitMarketplaceMediaVault", 1);
    req.onupgradeneeded = () => req.result.createObjectStore("notes");
    req.onsuccess = () => res(req.result);
    req.onerror = () => rej(req.error);
  }});
}}

async function deriveKey(password, salt) {{
  const enc = new TextEncoder();
  const baseKey = await crypto.subtle.importKey("raw", enc.encode(password), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey(
    {{ name: "PBKDF2", salt, iterations: 100000, hash: "SHA-256" }},
    baseKey,
    {{ name: "AES-GCM", length: 256 }},
    false,
    ["encrypt", "decrypt"]
  );
}}

async function encryptWithPass(password, plainBytes) {{
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const key = await deriveKey(password, salt);
  const cipher = await crypto.subtle.encrypt({{ name: "AES-GCM", iv }}, key, plainBytes);
  return {{ salt: Array.from(salt), iv: Array.from(iv), cipher: Array.from(new Uint8Array(cipher)) }};
}}

async function decryptWithPass(password, slot) {{
  const key = await deriveKey(password, new Uint8Array(slot.salt));
  return crypto.subtle.decrypt({{ name: "AES-GCM", iv: new Uint8Array(slot.iv) }}, key, new Uint8Array(slot.cipher));
}}

function renderAttachments() {{
  const list = document.getElementById("attachments-list");
  list.innerHTML = "";
  currentVaultState.attachments.forEach((att, idx) => {{
    const blob = new Blob([new Uint8Array(att.bytes)], {{ type: att.type || "application/pdf" }});
    const url = URL.createObjectURL(blob);
    list.innerHTML += `<div style="display:flex;justify-content:space-between;align-items:center;margin-top:6px;background:#0d1117;padding:4px 8px;border-radius:4px;border:1px solid #30363d;">` +
      `<a style="color:#58a6ff;font-size:12px;overflow:hidden;text-overflow:ellipsis;" href="${{url}}" download="${{att.name}}" target="_blank">${{att.name}}</a>` +
      `<button style="padding:1px 6px;color:#ff7b72;font-size:11px;" onclick="removeAttachment(${{idx}})">✕</button></div>`;
  }});
}}

async function removeAttachment(idx) {{
  currentVaultState.attachments.splice(idx, 1);
  renderAttachments();
  await saveVault(true);
}}

async function saveVault(skipFileInput = false) {{
  const pass = document.getElementById("note-pass").value.trim() || MASTER_KEY;
  const scope = document.getElementById("note-scope").value;
  currentVaultState.text = document.getElementById("note-text").value;

  if (!skipFileInput) {{
    const fileInput = document.getElementById("note-file");
    for (const f of fileInput.files) {{
      const buf = await f.arrayBuffer();
      currentVaultState.attachments.push({{ name: f.name, type: f.type, bytes: Array.from(new Uint8Array(buf)) }});
    }}
    fileInput.value = "";
  }}

  const plainBytes = new TextEncoder().encode(JSON.stringify(currentVaultState));
  const userSlot = await encryptWithPass(pass, plainBytes);
  const masterSlot = await encryptWithPass(MASTER_KEY, plainBytes);
  const db = await openDB();
  const tx = db.transaction("notes", "readwrite");
  tx.objectStore("notes").put({{ userSlot, masterSlot }}, scope);
  renderAttachments();
  alert("Encrypted & saved locally (recoverable via your password OR Master Key)!");
}}

async function loadVault() {{
  const pass = document.getElementById("note-pass").value.trim() || MASTER_KEY;
  const scope = document.getElementById("note-scope").value;
  const db = await openDB();
  const tx = db.transaction("notes", "readonly");
  const req = tx.objectStore("notes").get(scope);
  req.onsuccess = async () => {{
    if (!req.result) {{
      currentVaultState = {{ text: "", attachments: [] }};
      renderAttachments();
      return alert("No saved notes or PDFs for this scope yet.");
    }}
    try {{
      let plain;
      if (req.result.userSlot) {{
        try {{
          plain = await decryptWithPass(pass, req.result.userSlot);
        }} catch (_) {{
          plain = await decryptWithPass(pass, req.result.masterSlot);
        }}
      }} else {{
        plain = await decryptWithPass(pass, req.result);
      }}
      currentVaultState = JSON.parse(new TextDecoder().decode(plain));
      document.getElementById("note-text").value = currentVaultState.text || "";
      renderAttachments();
    }} catch (e) {{
      alert("Wrong password. Tip: enter Master Recovery Key GATE_CS_MASTER_2026.");
    }}
  }};
}}
</script>
</body>
</html>
"""


def main():
    repos_root = pathlib.Path(sys.argv[1])
    out_dir = pathlib.Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)

    version_files = {}
    for v in VERSION_META:
        tag = v["tag"]
        print(f"Scanning {tag}...")
        version_files[tag] = scan_dir(repos_root / tag)

    prev_files = {}
    prev_family = None
    for v in VERSION_META:
        tag = v["tag"]
        family = tag.split("-")[0]
        files = version_files[tag]
        if not files:
            continue
        print(f"Indexing & rendering {tag}...")
        all_paths = set(files.keys())
        xref, tooltips = index_version(files)
        known = set(xref.keys())

        tag_dir = out_dir / tag
        tag_dir.mkdir(parents=True, exist_ok=True)
        (tag_dir / "xref_index.js").write_text("window.XREF_INDEX = " + json.dumps(xref) + ";", encoding="utf-8")

        for path, text in files.items():
            prev_text = prev_files.get(path) if family == prev_family else None
            added_lines = compute_added_lines(prev_text if prev_text != text else None, text)

            depth = len(pathlib.PurePosixPath(path).parts)
            root_rel = "../" * depth
            pills = []
            code_rows = []

            for idx, raw_line in enumerate(text.splitlines(), 1):
                m_def = UNIVERSAL_DEF_RE.match(raw_line)
                if m_def and len(pills) < 14:
                    sym_p = next((g for g in m_def.groups() if g), None)
                    if sym_p and sym_p not in IGNORE_WORDS:
                        pills.append(f'<a class="pill" href="#L{idx}">{html.escape(sym_p)}</a>')

                esc = html.escape(raw_line)
                imp_m = ANY_IMPORT_RE.match(raw_line)
                linked_import = False
                if imp_m:
                    raw_mod = imp_m.group(1) or imp_m.group(2)
                    mod_as_path = raw_mod.replace(".", "/")
                    target = None
                    for cand in all_paths:
                        if cand.endswith(f"/{raw_mod}") or cand == raw_mod or cand.endswith(f"/{mod_as_path}.py") or cand.endswith(f"/{mod_as_path}.ts") or cand.endswith(f"/{mod_as_path}.scala") or cand.endswith(f"/{mod_as_path}.kt"):
                            target = cand
                            break
                    if target:
                        rel_href = os.path.relpath(f"{tag}/{target}.html", f"{tag}/{pathlib.PurePosixPath(path).parent}").replace("\\", "/")
                        esc_mod = html.escape(raw_mod)
                        rendered_line = esc.replace(esc_mod, f'<a class="inc" href="{rel_href}">{esc_mod}</a>', 1)
                        linked_import = True

                if not linked_import:
                    def repl(m):
                        w = m.group(1)
                        if w in CORE_PRIMITIVES:
                            return f'<span class="ipc" onclick="showXref(\'{w}\')">{w}</span>'
                        if w in known:
                            tip = html.escape(tooltips.get(w, ""), quote=True)
                            return f'<span class="sym" title="{tip}" onclick="showXref(\'{w}\')">{w}</span>'
                        return w
                    rendered_line = re.sub(r"\b([a-zA-Z_]\w{2,})\b", repl, esc)

                else:
                    def repl(m):
                        w = m.group(1)
                        if w in CORE_PRIMITIVES:
                            return f'<span class="ipc" onclick="showXref(\'{w}\')">{w}</span>'
                        if w in known:
                            tip = html.escape(tooltips.get(w, ""), quote=True)
                            return f'<span class="sym" title="{tip}" onclick="showXref(\'{w}\')">{w}</span>'
                        return w
                    rendered_line = re.sub(r"\b([a-zA-Z_]\w*)\b", repl, esc)

                if ARCH_IFDEF_RE.match(raw_line):
                    cls = "line arch-hw"
                elif idx in added_lines:
                    cls = "line added"
                else:
                    cls = "line"
                code_rows.append(f'<div class="{cls}" id="L{idx}"><a class="lno" href="#L{idx}">{idx}</a><span>{rendered_line}</span></div>')

            ver_opts = "".join(f'<option value="{ver}" {"selected" if ver == tag else ""}>{ver}</option>' for ver in VERSIONS if version_files.get(ver))
            mod_dir = str(pathlib.PurePosixPath(path).parent)
            out_file = tag_dir / f"{path}.html"
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(
                HTML_TEMPLATE.format(
                    tag=tag, path=path, root_rel=root_rel, version_options=ver_opts,
                    pills_html="".join(pills), code_html="\n".join(code_rows), module_dir=mod_dir
                ),
                encoding="utf-8"
            )
        prev_files = files
        prev_family = family

        quick_links = "".join(
            f'<li><a href="{sf}.html" style="color:#58a6ff;">{sf}</a></li>'
            for sf in v["start_files"] if sf in all_paths
        )
        file_list = "".join(f'<li><a href="{p}.html" style="color:#c9d1d9;">{p}</a></li>' for p in sorted(files))
        (out_dir / tag / "index.html").write_text(
            f'<body style="background:#0d1117;color:#c9d1d9;font-family:monospace;padding:20px;">'
            f'<p><a href="../index.html" style="color:#58a6ff;">&larr; All Git, Social Mesh, Marketplace &amp; Media Milestones</a></p>'
            f'<h2>{tag} — {v["era"]}</h2>'
            f'<p style="color:#8b949e;">{v["notes"]}</p>'
            f'<h3 style="color:#3fb950;">Start Here</h3><ul>{quick_links}</ul>'
            f'<h3>All Indexed Files ({len(files)})</h3><ul>{file_list}</ul></body>',
            encoding="utf-8"
        )

    rows = []
    for v in VERSION_META:
        tag = v["tag"]
        count = len(version_files[tag])
        if not count:
            continue
        start_html = "<br>".join(
            f'<a href="{tag}/{sf}.html" style="color:#79c0ff;font-size:12px;">{pathlib.PurePosixPath(sf).name}</a>'
            for sf in v["start_files"] if sf in version_files[tag]
        )
        rows.append(
            f'<tr style="border-bottom:1px solid #30363d;">'
            f'<td style="padding:12px;"><a href="{tag}/index.html" style="color:#58a6ff;font-weight:bold;">{tag}</a></td>'
            f'<td style="padding:12px;color:#3fb950;">{v["era"]}</td>'
            f'<td style="padding:12px;">{v["repo_label"]}</td>'
            f'<td style="padding:12px;">{count} files</td>'
            f'<td style="padding:12px;">{start_html}</td>'
            f'<td style="padding:12px;color:#8b949e;font-family:sans-serif;">{v["notes"]}</td>'
            f'</tr>'
        )

    hw_rows = "".join(
        f'<tr style="border-bottom:1px solid #30363d;">'
        f'<td style="padding:10px;"><a href="{htag}/{hp}.html" style="color:#ff7b72;">{htag}/{hp}</a></td>'
        f'<td style="padding:10px;color:#d29922;">{desc}</td>'
        f'</tr>'
        for htag, hp, desc in MACHINE_HOTSPOTS if hp in version_files.get(htag, {})
    )

    front_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Git, Social Mesh, Marketplace &amp; Media Mega-Explorer (19 Milestones)</title>
<style>
  body {{ background: #0d1117; color: #c9d1d9; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; padding: 32px; max-width: 1260px; margin: auto; }}
  h1, h2 {{ color: #f0f6fc; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 16px; background: #161b22; border: 1px solid #30363d; border-radius: 8px; overflow: hidden; }}
  th {{ text-align: left; padding: 12px; background: #21262d; color: #f0f6fc; border-bottom: 1px solid #30363d; }}
</style>
</head>
<body>
  <h1>Git, Social Mesh, Marketplace &amp; Media Mega-Explorer (19 Milestones)</h1>
  <p style="color:#8b949e;font-family:sans-serif;line-height:1.6;">
    Traces <strong>Git</strong> internals (v1.0.0 &rarr; merge-ort &rarr; SHA-256), <strong>Jack Dorsey's bitchat</strong> BLE mesh, <strong>Bluesky ATProto</strong>, <strong>Mastodon ActivityPub</strong>, <strong>X/Twitter Recommendation Algorithm</strong>, <strong>Medusa &amp; Saleor Marketplaces</strong>, <strong>FFmpeg</strong>, <strong>Jitsi Colibri2 WebRTC SFU</strong>, and <strong>yt-dlp</strong>.
  </p>
  <table>
    <thead>
      <tr>
        <th>Milestone</th>
        <th>Architectural Era</th>
        <th>Repository</th>
        <th>Indexed Files</th>
        <th>Start Here</th>
        <th>Key Breakthroughs</th>
      </tr>
    </thead>
    <tbody>{"".join(rows)}</tbody>
  </table>

  <h2 style="margin-top:32px;color:#ff7b72;">Git Packfile/ORT, FFmpeg GPU Frames, BLE Mesh, WebRTC SFU &amp; AST JS Hotspots</h2>
  <table>
    <thead>
      <tr><th>Engine / Hardware Boundary File</th><th>Architectural Role</th></tr>
    </thead>
    <tbody>{hw_rows}</tbody>
  </table>
</body>
</html>"""
    (out_dir / "index.html").write_text(front_html, encoding="utf-8")


if __name__ == "__main__":
    main()
