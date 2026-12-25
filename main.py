"""Lantern Isles - a single-file open-world game for make.fun.

Writes the complete game (index.html, no external dependencies, runs
offline) into MAKEFUN_OUTPUT_DIR, or /output when that is unset/empty.
"""

import os
import tempfile

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>Lantern Isles — an open-world lantern hunt</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #16263f;
    font-family: Georgia, "Times New Roman", serif; color: #fff7e0;
    -webkit-user-select: none; user-select: none; touch-action: none; }
  #game { position: fixed; inset: 0; display: block; }
  #hud { position: fixed; top: 0; left: 0; right: 0; padding: 10px 236px 10px 14px;
    flex-wrap: wrap;
    display: flex; gap: 18px; align-items: center; pointer-events: none;
    text-shadow: 0 2px 6px rgba(0,0,0,.65); font-size: 19px; z-index: 5; }
  #hud .pill { background: rgba(18,28,48,.55); border: 1px solid rgba(255,214,140,.45);
    border-radius: 999px; padding: 4px 14px; }
  #hearts { color: #ff8fa3; letter-spacing: 2px; }
  #stamwrap { width: 130px; height: 12px; border: 1px solid rgba(255,214,140,.6);
    border-radius: 999px; background: rgba(0,0,0,.4); overflow: hidden; }
  #stam { height: 100%; width: 100%; background: linear-gradient(90deg,#ffd166,#ffb347);
    transition: width .08s linear; }
  #objective { position: fixed; top: 54px; left: 14px; z-index: 5; pointer-events: none;
    font-size: 16px; font-style: italic; text-shadow: 0 2px 6px rgba(0,0,0,.7);
    background: rgba(18,28,48,.45); border-radius: 10px; padding: 5px 12px; max-width: 70vw; }
  #minimap { position: fixed; top: 10px; right: 12px; z-index: 5; pointer-events: none;
    border: 2px solid rgba(255,214,140,.65); border-radius: 12px;
    box-shadow: 0 4px 18px rgba(0,0,0,.5); background: #1d3a5f; }
  #hint { position: fixed; bottom: 8px; left: 50%; transform: translateX(-50%); z-index: 5;
    font-size: 14px; pointer-events: none; white-space: nowrap;
    text-shadow: 0 2px 6px rgba(0,0,0,.8); background: rgba(18,28,48,.45);
    border-radius: 999px; padding: 4px 16px; }
  .overlay { position: fixed; inset: 0; z-index: 10; display: flex;
    align-items: center; justify-content: center;
    background: radial-gradient(ellipse at center, rgba(24,36,66,.55), rgba(8,14,30,.88)); }
  .card { max-width: 620px; width: calc(100vw - 40px); max-height: calc(100vh - 40px);
    overflow-y: auto; text-align: center; padding: 34px 40px; border-radius: 22px;
    background: linear-gradient(165deg, rgba(38,54,92,.96), rgba(20,30,56,.97));
    border: 2px solid rgba(255,209,102,.7); box-shadow: 0 18px 60px rgba(0,0,0,.65); }
  .card h1 { font-size: 46px; letter-spacing: 1px; color: #ffd166;
    text-shadow: 0 0 26px rgba(255,170,60,.55); margin-bottom: 8px; }
  .card h2 { font-size: 34px; color: #ffd166; margin-bottom: 10px; }
  .card p { font-size: 17px; line-height: 1.55; margin: 10px 0; color: #f3ead2; }
  .controls { display: inline-block; text-align: left; margin: 12px auto 4px;
    font-size: 16px; line-height: 1.9; }
  .key { display: inline-block; min-width: 30px; text-align: center; padding: 1px 8px;
    margin-right: 4px; border-radius: 7px; background: #fff7e0; color: #24365e;
    font-family: monospace; font-weight: bold; box-shadow: 0 3px 0 #c9b98a; }
  button.big { margin-top: 18px; font-family: inherit; font-size: 21px; font-weight: bold;
    padding: 13px 42px; border: none; border-radius: 999px; cursor: pointer;
    background: linear-gradient(180deg,#ffd166,#ff9e45); color: #4a2c00;
    box-shadow: 0 6px 0 #b96a1e, 0 12px 28px rgba(0,0,0,.5); }
  button.big:hover { filter: brightness(1.07); }
  button.big:active { transform: translateY(4px); box-shadow: 0 2px 0 #b96a1e; }
  #dialogue { position: fixed; left: 50%; transform: translateX(-50%); bottom: 52px;
    z-index: 8; width: min(620px, calc(100vw - 32px)); display: none;
    background: rgba(20,30,56,.94); border: 2px solid rgba(255,209,102,.75);
    border-radius: 16px; padding: 14px 20px; box-shadow: 0 12px 40px rgba(0,0,0,.6); }
  #dialogue .who { color: #ffd166; font-weight: bold; font-size: 17px; margin-bottom: 4px; }
  #dialogue .line { font-size: 17px; line-height: 1.5; }
  #dialogue .more { font-size: 13px; color: #cdbf9d; margin-top: 6px; font-style: italic; }
  #toast { position: fixed; top: 96px; left: 50%; transform: translateX(-50%); z-index: 9;
    font-size: 22px; font-weight: bold; color: #ffd166; pointer-events: none;
    text-shadow: 0 2px 10px rgba(0,0,0,.8); opacity: 0; transition: opacity .3s; }
  #joy { position: fixed; left: 22px; bottom: 56px; width: 118px; height: 118px; z-index: 7;
    border-radius: 50%; border: 2px solid rgba(255,247,224,.5);
    background: rgba(20,30,56,.35); display: none; }
  #stick { position: absolute; left: 34px; top: 34px; width: 50px; height: 50px;
    border-radius: 50%; background: rgba(255,209,102,.85); }
  .tbtn { position: fixed; right: 22px; z-index: 7; width: 74px; height: 74px;
    border-radius: 50%; border: 2px solid rgba(255,247,224,.55);
    background: rgba(20,30,56,.5); color: #fff7e0; font-family: inherit;
    font-size: 15px; font-weight: bold; display: none; }
  #btnSprint { bottom: 146px; } #btnTalk { bottom: 56px; }
  @media (pointer: coarse) { #joy, .tbtn { display: block; } #hint { display: none; } }
  .hidden { display: none !important; }
</style>
</head>
<body>
<canvas id="game"></canvas>

<div id="hud">
  <span class="pill">&#127982; Lanterns <b id="lanternCount">0 / 12</b></span>
  <span class="pill" id="hearts">&#9829;&#9829;&#9829;</span>
  <span class="pill">&#9201; <span id="timer">0:00</span></span>
  <span class="pill">Stamina <span id="stamwrap" style="display:inline-block;vertical-align:middle"><span id="stam" style="display:block"></span></span></span>
  <span class="pill" id="mutePill">&#128266; M</span>
</div>
<div id="objective">Find the 12 lost lanterns before the wisps snuff your light.</div>
<canvas id="minimap" width="208" height="152"></canvas>
<div id="toast"></div>
<div id="hint"><b>WASD / Arrows</b> move &nbsp;·&nbsp; <b>Shift</b> sprint &nbsp;·&nbsp; <b>E</b> talk &nbsp;·&nbsp; <b>M</b> mute &nbsp;·&nbsp; <b>R</b> restart</div>

<div id="dialogue"><div class="who"></div><div class="line"></div>
  <div class="more">Press E for more · walk away to close</div></div>

<div id="joy"><div id="stick"></div></div>
<button class="tbtn" id="btnSprint">SPRINT</button>
<button class="tbtn" id="btnTalk">TALK</button>

<div class="overlay" id="startScreen">
  <div class="card">
    <h1>&#127982; Lantern Isles</h1>
    <p>A storm scattered the twelve festival lanterns across the island at dusk.
       You are the lantern-keeper's apprentice. Explore the village, meadow, pine
       forest, highlands and cove, ask the islanders for hints, dodge the shadow
       wisps — and bring back all <b>12 lanterns</b> to relight the festival.</p>
    <div class="controls">
      <div><span class="key">W</span><span class="key">A</span><span class="key">S</span><span class="key">D</span> or arrow keys — move</div>
      <div><span class="key">Shift</span> sprint (watch your stamina)</div>
      <div><span class="key">E</span> talk to islanders</div>
      <div><span class="key">M</span> mute &nbsp; <span class="key">R</span> restart</div>
      <div>Touch: left joystick + SPRINT / TALK buttons</div>
    </div>
    <br><button class="big" id="startBtn">Light the way &#9654;</button>
    <p style="font-size:14px;color:#cdbf9d">Wisps cost a heart — you have three. Islanders can mend one.</p>
  </div>
</div>

<div class="overlay hidden" id="winScreen">
  <div class="card">
    <h2>&#127881; The festival glows again!</h2>
    <p id="winStats"></p>
    <p id="winRating" style="font-size:26px;color:#ffd166;font-weight:bold"></p>
    <button class="big" id="winRestart">Play again (R)</button>
  </div>
</div>

<div class="overlay hidden" id="loseScreen">
  <div class="card">
    <h2>&#127761; Your light went out…</h2>
    <p id="loseStats"></p>
    <p>The wisps are quicker than they look — sprint past them, and let the
       islanders mend your hearts.</p>
    <button class="big" id="loseRestart">Try again (R)</button>
  </div>
</div>

<script>
"use strict";
// ---------- deterministic seeded RNG ----------
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
var rand = mulberry32(20261225);
function rr(a, b) { return a + rand() * (b - a); }
function dist2(ax, ay, bx, by) { var dx = ax - bx, dy = ay - by; return dx * dx + dy * dy; }
function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
function fmtTime(s) {
  s = Math.floor(s);
  return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2);
}

// ---------- world layout ----------
var WORLD_W = 2600, WORLD_H = 1900;
var ISLE = { x: 1300, y: 950, rx: 1180, ry: 820 };
function landNorm(x, y) {
  var dx = (x - ISLE.x) / ISLE.rx, dy = (y - ISLE.y) / ISLE.ry;
  return dx * dx + dy * dy;
}
function isLand(x, y) { return landNorm(x, y) < 0.97; }

var HOUSES = [
  { x: 520, y: 1240, w: 118, h: 88, roof: "#b5523c" },
  { x: 780, y: 1440, w: 104, h: 80, roof: "#8c5aa8" },
  { x: 420, y: 1500, w: 96, h: 76, roof: "#3c7a8c" },
  { x: 920, y: 1260, w: 108, h: 84, roof: "#c98a2d" },
  { x: 1980, y: 1180, w: 100, h: 78, roof: "#b5523c" }
];
var LANTERN_SPOTS = [
  [560, 1100, "the village green"], [820, 900, "the flower meadow"],
  [360, 950, "the west beach"], [980, 430, "the pine forest"],
  [1450, 300, "the north shore"], [1900, 520, "the rocky highlands"],
  [2220, 980, "the east cove"], [2020, 1450, "the fisher's beach"],
  [1320, 930, "the central shrine"], [1150, 1500, "the south meadow"],
  [620, 1520, "the southwest shore"], [2050, 760, "the highland path"]
];
var NPC_DEFS = [
  { name: "Elder Mira", x: 680, y: 1330, robe: "#8c5aa8", hat: "#ffd166", lines: [
    "Oh, apprentice! The storm threw our twelve lanterns all over the isle.",
    "One glows on the village green, another in the flower meadow to the north-east.",
    "Follow the golden dots on your map, dear. And mind the shadow wisps — sprint past them with Shift!",
    "There, I have mended your light a little. Come back if the wisps catch you." ] },
  { name: "Bram the Woodcutter", x: 1060, y: 540, robe: "#4a7a3c", hat: "#7a4a2d", lines: [
    "Lanterns? Aye — one is deep in my pine forest, another up on the north shore.",
    "The highlands east of here hide one too, among the rocks. Watch the wisps between the trees.",
    "If a wisp bumps you, you will lose a heart and get knocked back. Keep moving!",
    "Take a breath, kid. Your light looks steadier already." ] },
  { name: "Sella the Fisher", x: 2060, y: 1330, robe: "#3c7a8c", hat: "#e8e0c8", lines: [
    "I saw lanterns wash up by the east cove and right here on my beach.",
    "There is one at the old shrine in the middle of the isle, and one down in the south meadow.",
    "The map in the corner shows every unlit lantern as a golden dot. Handy, eh?",
    "Sit a moment. Sea air mends a heart better than any potion." ] }
];
var WISP_DEFS = [
  { cx: 900, cy: 1050, r: 185, sp: 0.55 }, { cx: 1500, cy: 650, r: 225, sp: 0.48 },
  { cx: 1850, cy: 1050, r: 200, sp: 0.6 }, { cx: 1200, cy: 1250, r: 190, sp: 0.52 },
  { cx: 650, cy: 700, r: 170, sp: 0.58 }, { cx: 2050, cy: 1200, r: 150, sp: 0.66 }
];
var PATHS = [
  [[650, 1350], [1000, 1150], [1320, 950]], [[1320, 950], [1150, 650], [1020, 480]],
  [[1320, 950], [1700, 900], [2150, 970]], [[650, 1350], [820, 1050], [820, 900]],
  [[1320, 950], [1250, 1250], [1150, 1480]], [[2150, 970], [2080, 1200], [2040, 1420]],
  [[1500, 650], [1800, 560], [2020, 740]], [[650, 1350], [620, 1500]]
];

// scatter obstacles/decor, keeping clear of gameplay points
var CLEAR = [[650, 1350, 130]];
LANTERN_SPOTS.forEach(function (l) { CLEAR.push([l[0], l[1], 95]); });
NPC_DEFS.forEach(function (n) { CLEAR.push([n.x, n.y, 85]); });
HOUSES.forEach(function (h) { CLEAR.push([h.x, h.y, 130]); });
function clearOf(x, y, pad) {
  for (var i = 0; i < CLEAR.length; i++) {
    var c = CLEAR[i];
    if (dist2(x, y, c[0], c[1]) < (c[2] + pad) * (c[2] + pad)) return false;
  }
  return true;
}
function scatter(count, maxNorm, pad, extra) {
  var out = [], guard = 0;
  while (out.length < count && guard++ < count * 60) {
    var x = rr(140, WORLD_W - 140), y = rr(120, WORLD_H - 120);
    if (landNorm(x, y) > maxNorm) continue;
    if (!clearOf(x, y, pad)) continue;
    if (extra && !extra(x, y)) continue;
    out.push({ x: x, y: y, s: rr(0.75, 1.3), v: rand() });
  }
  return out;
}
var trees = scatter(150, 0.78, 6, function (x, y) {
  // denser in the northern forest, sparser on beaches
  return y < 800 ? rand() < 0.95 : rand() < 0.45;
});
var rocks = scatter(64, 0.85, 4, function (x, y) {
  return x > 1600 && y < 900 ? rand() < 0.95 : rand() < 0.4;
});
var flowers = scatter(260, 0.8, -40);
var tufts = scatter(320, 0.82, -40);
var shells = scatter(70, 0.96, -40, function (x, y) { return landNorm(x, y) > 0.68; });

// validate every lantern: on land, clear of obstacles (by construction + check)
LANTERN_SPOTS.forEach(function (l) {
  if (!isLand(l[0], l[1])) throw new Error("lantern in water");
});

// ---------- audio ----------
var audioCtx = null, muted = false;
function ensureAudio() {
  if (!audioCtx) {
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); }
    catch (e) { audioCtx = null; }
  }
  if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();
}
function tone(freq, dur, type, vol, delay, slideTo) {
  if (!audioCtx || muted) return;
  var t0 = audioCtx.currentTime + (delay || 0);
  var osc = audioCtx.createOscillator(), g = audioCtx.createGain();
  osc.type = type || "sine"; osc.frequency.setValueAtTime(freq, t0);
  if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, t0 + dur);
  g.gain.setValueAtTime(vol || 0.12, t0);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  osc.connect(g); g.connect(audioCtx.destination);
  osc.start(t0); osc.stop(t0 + dur + 0.02);
}
function sfxCollect(n) {
  var base = 523 * Math.pow(1.059, Math.min(n, 11));
  tone(base, 0.18, "sine", 0.16); tone(base * 1.5, 0.24, "sine", 0.14, 0.07);
  tone(base * 2, 0.3, "triangle", 0.1, 0.14);
}
function sfxHurt() { tone(220, 0.28, "sawtooth", 0.12, 0, 90); tone(110, 0.3, "square", 0.07); }
function sfxTalk() { tone(660, 0.09, "triangle", 0.1); tone(880, 0.1, "triangle", 0.09, 0.08); }
function sfxStep() { tone(rr(140, 180), 0.05, "triangle", 0.025); }
function sfxWin() {
  [523, 659, 784, 1047, 784, 1047, 1319].forEach(function (f, i) {
    tone(f, 0.34, "triangle", 0.15, i * 0.13);
  });
}
function sfxLose() {
  [392, 330, 262, 196].forEach(function (f, i) { tone(f, 0.4, "sine", 0.14, i * 0.2); });
}

// ---------- game state ----------
var canvas = document.getElementById("game"), ctx = canvas.getContext("2d");
var mini = document.getElementById("minimap"), mctx = mini.getContext("2d");
var VW = 0, VH = 0;
function resize() {
  VW = window.innerWidth; VH = window.innerHeight;
  canvas.width = VW; canvas.height = VH;
}
window.addEventListener("resize", resize); resize();

var state = "start"; // start | playing | won | lost
var player, lanterns, npcs, wisps, particles, fireflies, cam, keys, joyVec;
var elapsed, collected, shake, flashRed, dialogue, toastTimer, stepTimer, timeNow;
keys = {}; joyVec = { x: 0, y: 0, sprint: false };
timeNow = 0;

function resetGame() {
  player = { x: 650, y: 1350, vx: 0, vy: 0, r: 16, hearts: 3,
             stamina: 100, exhausted: false, invuln: 0, face: 1, walkPhase: 0 };
  lanterns = LANTERN_SPOTS.map(function (l) {
    return { x: l[0], y: l[1], zone: l[2], got: false, bob: rand() * 6.28 };
  });
  npcs = NPC_DEFS.map(function (n) {
    return { name: n.name, x: n.x, y: n.y, robe: n.robe, hat: n.hat,
             lines: n.lines, lineIdx: 0, talked: false };
  });
  wisps = WISP_DEFS.map(function (w, i) {
    return { cx: w.cx, cy: w.cy, r: w.r, sp: w.sp, ang: i * 1.7,
             x: w.cx + w.r, y: w.cy, trail: 0 };
  });
  particles = [];
  fireflies = [];
  for (var i = 0; i < 70; i++) {
    var fx = rr(200, WORLD_W - 200), fy = rr(160, WORLD_H - 160);
    if (isLand(fx, fy)) fireflies.push({ x: fx, y: fy, p: rand() * 6.28, s: rr(0.4, 1) });
  }
  cam = { x: player.x, y: player.y };
  elapsed = 0; collected = 0; shake = 0; flashRed = 0;
  dialogue = null; toastTimer = 0; stepTimer = 0;
  updateHUD();
}
function el(id) { return document.getElementById(id); }
function showToast(msg) {
  var t = el("toast"); t.textContent = msg; t.style.opacity = 1; toastTimer = 2.2;
}
function compass(dx, dy) {
  var names = ["east", "south-east", "south", "south-west",
               "west", "north-west", "north", "north-east"];
  var a = Math.atan2(dy, dx);
  return names[Math.round(((a + Math.PI * 2) % (Math.PI * 2)) / (Math.PI / 4)) % 8];
}
function updateHUD() {
  el("lanternCount").textContent = collected + " / 12";
  var h = "";
  for (var i = 0; i < 3; i++) h += i < player.hearts ? "♥" : "♡";
  el("hearts").textContent = h;
  el("timer").textContent = fmtTime(elapsed);
  el("stam").style.width = clamp(player.stamina, 0, 100) + "%";
  el("mutePill").textContent = muted ? "🔇 M" : "🔊 M";
  var obj;
  if (collected >= 12) obj = "All twelve lanterns relit — the festival begins!";
  else {
    var best = null, bd = 1e18;
    lanterns.forEach(function (l) {
      if (!l.got) { var d = dist2(player.x, player.y, l.x, l.y); if (d < bd) { bd = d; best = l; } }
    });
    obj = "Collect the 12 lost lanterns (" + collected + "/12). Nearest glow: " +
          compass(best.x - player.x, best.y - player.y) + ", toward " + best.zone + ".";
  }
  el("objective").textContent = obj;
}

// ---------- particles ----------
function burst(x, y, n, color, speed, life, size, grav) {
  for (var i = 0; i < n; i++) {
    var a = rand() * 6.283, sp = rr(speed * 0.3, speed);
    particles.push({ x: x, y: y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 30,
      life: rr(life * 0.5, life), maxLife: life, color: color,
      size: rr(size * 0.5, size), grav: grav || 0 });
  }
}

// ---------- collision ----------
function collide(p) {
  // water edge
  if (!isLand(p.x, p.y)) {
    // push back toward island centre until on land
    var dx = ISLE.x - p.x, dy = ISLE.y - p.y, d = Math.hypot(dx, dy) || 1;
    while (!isLand(p.x, p.y)) { p.x += dx / d * 4; p.y += dy / d * 4; }
  }
  var i, o, dd, min;
  for (i = 0; i < trees.length; i++) {
    o = trees[i]; min = p.r + 13 * o.s;
    dd = dist2(p.x, p.y, o.x, o.y);
    if (dd < min * min && dd > 0.01) {
      var d1 = Math.sqrt(dd);
      p.x = o.x + (p.x - o.x) / d1 * min; p.y = o.y + (p.y - o.y) / d1 * min;
    }
  }
  for (i = 0; i < rocks.length; i++) {
    o = rocks[i]; min = p.r + 17 * o.s;
    dd = dist2(p.x, p.y, o.x, o.y);
    if (dd < min * min && dd > 0.01) {
      var d2 = Math.sqrt(dd);
      p.x = o.x + (p.x - o.x) / d2 * min; p.y = o.y + (p.y - o.y) / d2 * min;
    }
  }
  for (i = 0; i < HOUSES.length; i++) {
    var hs = HOUSES[i];
    var nx = clamp(p.x, hs.x - hs.w / 2, hs.x + hs.w / 2);
    var ny = clamp(p.y, hs.y - hs.h / 2, hs.y + hs.h / 2);
    dd = dist2(p.x, p.y, nx, ny);
    if (dd < p.r * p.r) {
      if (dd > 0.01) {
        var d3 = Math.sqrt(dd);
        p.x = nx + (p.x - nx) / d3 * p.r; p.y = ny + (p.y - ny) / d3 * p.r;
      } else { p.y = hs.y + hs.h / 2 + p.r; }
    }
  }
}

// ---------- interaction ----------
function nearestNPC() {
  var best = null, bd = 78 * 78;
  npcs.forEach(function (n) {
    var d = dist2(player.x, player.y, n.x, n.y);
    if (d < bd) { bd = d; best = n; }
  });
  return best;
}
function talk() {
  var n = dialogue ? dialogue.npc : nearestNPC();
  if (!n) return;
  ensureAudio(); sfxTalk();
  if (!dialogue) { dialogue = { npc: n }; n.lineIdx = 0; }
  else n.lineIdx++;
  if (n.lineIdx >= n.lines.length) {
    closeDialogue();
    if (!n.talked) {
      n.talked = true;
      if (player.hearts < 3) {
        player.hearts++;
        showToast(n.name + " mended a heart ♥");
        burst(player.x, player.y - 20, 16, "#ff8fa3", 90, 0.8, 4, -60);
      }
    }
    updateHUD();
    return;
  }
  var box = el("dialogue");
  box.style.display = "block";
  box.querySelector(".who").textContent = n.name;
  box.querySelector(".line").textContent = n.lines[n.lineIdx];
}
function closeDialogue() {
  dialogue = null;
  el("dialogue").style.display = "none";
}

// ---------- update ----------
function update(dt) {
  timeNow += dt;
  if (toastTimer > 0) { toastTimer -= dt; if (toastTimer <= 0) el("toast").style.opacity = 0; }
  // ambient particles always drift
  for (var i = particles.length - 1; i >= 0; i--) {
    var pt = particles[i];
    pt.life -= dt;
    if (pt.life <= 0) { particles.splice(i, 1); continue; }
    pt.vy += pt.grav * dt; pt.x += pt.vx * dt; pt.y += pt.vy * dt;
    pt.vx *= 0.96; pt.vy *= 0.96;
  }
  if (state !== "playing") return;
  elapsed += dt;
  if (player.invuln > 0) player.invuln -= dt;
  if (shake > 0) shake = Math.max(0, shake - dt * 26);
  if (flashRed > 0) flashRed = Math.max(0, flashRed - dt * 2.2);

  // input direction
  var ix = 0, iy = 0;
  if (keys["a"] || keys["arrowleft"]) ix -= 1;
  if (keys["d"] || keys["arrowright"]) ix += 1;
  if (keys["w"] || keys["arrowup"]) iy -= 1;
  if (keys["s"] || keys["arrowdown"]) iy += 1;
  ix += joyVec.x; iy += joyVec.y;
  var il = Math.hypot(ix, iy);
  if (il > 1) { ix /= il; iy /= il; il = 1; }

  var wantSprint = (keys["shift"] || joyVec.sprint) && il > 0.1;
  var sprinting = wantSprint && !player.exhausted && player.stamina > 0;
  if (sprinting) {
    player.stamina -= 30 * dt;
    if (player.stamina <= 0) { player.stamina = 0; player.exhausted = true; }
  } else {
    player.stamina += (il > 0.1 ? 13 : 22) * dt;
    if (player.stamina >= 100) player.stamina = 100;
    if (player.exhausted && player.stamina > 35) player.exhausted = false;
  }
  var speed = sprinting ? 335 : 205;
  var accel = 1500;
  var prevVl = Math.hypot(player.vx, player.vy);
  player.vx += ix * accel * dt;
  player.vy += iy * accel * dt;
  // friction
  var fr = Math.pow(0.0001, dt); // strong damping
  if (il < 0.1) { player.vx *= fr; player.vy *= fr; }
  var vl = Math.hypot(player.vx, player.vy);
  // cap at run speed, but let knockback (prevVl above speed) decay gradually
  var cap = Math.max(speed, prevVl - 900 * dt);
  if (vl > cap && il >= 0.1) { player.vx *= cap / vl; player.vy *= cap / vl; vl = cap; }
  player.x += player.vx * dt;
  player.y += player.vy * dt;
  collide(player);
  if (ix !== 0) player.face = ix > 0 ? 1 : -1;
  var moving = vl > 25;
  if (moving) {
    player.walkPhase += dt * (sprinting ? 13 : 9);
    stepTimer -= dt;
    if (stepTimer <= 0) {
      stepTimer = sprinting ? 0.22 : 0.32;
      burst(player.x, player.y + 14, 2, "rgba(220,200,160,0.8)", 26, 0.45, 3.4, -25);
      sfxStep();
    }
  }
  // dialogue closes when walking away
  if (dialogue && dist2(player.x, player.y, dialogue.npc.x, dialogue.npc.y) > 120 * 120) {
    closeDialogue();
  }
  // lanterns
  lanterns.forEach(function (l) {
    if (!l.got && dist2(player.x, player.y, l.x, l.y) < 40 * 40) {
      l.got = true; collected++;
      burst(l.x, l.y, 34, "#ffd166", 190, 0.9, 4.6, -40);
      burst(l.x, l.y, 16, "#fff3c4", 110, 1.1, 3.2, -70);
      sfxCollect(collected);
      showToast("Lantern relit! " + collected + " / 12");
      updateHUD();
      if (collected >= 12) winGame();
    }
  });
  // wisps patrol + touch
  wisps.forEach(function (w) {
    w.ang += w.sp * dt;
    w.x = w.cx + Math.cos(w.ang) * w.r;
    w.y = w.cy + Math.sin(w.ang * 1.0) * w.r * 0.72;
    w.trail -= dt;
    if (w.trail <= 0) {
      w.trail = 0.09;
      particles.push({ x: w.x + rr(-6, 6), y: w.y + rr(-6, 6), vx: rr(-12, 12),
        vy: rr(-26, -8), life: 0.6, maxLife: 0.6, color: "rgba(120,90,200,0.75)",
        size: rr(3, 6), grav: -30 });
    }
    if (player.invuln <= 0 && dist2(player.x, player.y, w.x, w.y) < 38 * 38) {
      player.hearts--;
      player.invuln = 1.4; shake = 9; flashRed = 0.55;
      var dx = player.x - w.x, dy = player.y - w.y, d = Math.hypot(dx, dy) || 1;
      player.vx = dx / d * 460; player.vy = dy / d * 460;
      burst(player.x, player.y, 20, "#b79ced", 170, 0.7, 4.4, 60);
      sfxHurt();
      closeDialogue();
      updateHUD();
      if (player.hearts <= 0) loseGame();
      else showToast("A wisp snuffed a heart! " + player.hearts + " left");
    }
  });
  // camera follow
  var k = 1 - Math.pow(0.001, dt);
  cam.x += (player.x - cam.x) * k;
  cam.y += (player.y - cam.y) * k;
  updateHUDLight();
}
var hudTick = 0;
function updateHUDLight() {
  hudTick++;
  el("stam").style.width = clamp(player.stamina, 0, 100) + "%";
  if (hudTick % 12 === 0) {
    el("timer").textContent = fmtTime(elapsed);
    updateHUD();
  }
}
function winGame() {
  state = "won"; sfxWin();
  burst(player.x, player.y - 30, 130, "#ffd166", 330, 1.6, 5, 130);
  burst(player.x, player.y - 30, 70, "#ff8fa3", 260, 1.5, 4.4, 130);
  burst(player.x, player.y - 30, 70, "#8ce8c3", 260, 1.5, 4.4, 130);
  var rating, score = elapsed + (3 - player.hearts) * 45;
  if (score < 150) rating = "S — Lantern Legend!";
  else if (score < 230) rating = "A — Festival Hero";
  else if (score < 340) rating = "B — Bright Apprentice";
  else rating = "C — The lights are back, that is what matters";
  el("winStats").textContent = "All 12 lanterns relit in " + fmtTime(elapsed) +
    " with " + player.hearts + " heart" + (player.hearts === 1 ? "" : "s") + " to spare.";
  el("winRating").textContent = "Rating: " + rating;
  setTimeout(function () { el("winScreen").classList.remove("hidden"); }, 650);
}
function loseGame() {
  state = "lost"; sfxLose();
  el("loseStats").textContent = "You relit " + collected + " of 12 lanterns in " +
    fmtTime(elapsed) + " before the wisps caught you.";
  setTimeout(function () { el("loseScreen").classList.remove("hidden"); }, 650);
}
function startGame() {
  ensureAudio();
  resetGame();
  state = "playing";
  el("startScreen").classList.add("hidden");
  el("winScreen").classList.add("hidden");
  el("loseScreen").classList.add("hidden");
  closeDialogue();
  showToast("Find the 12 lost lanterns!");
  tone(523, 0.16, "triangle", 0.13); tone(784, 0.22, "triangle", 0.13, 0.1);
}

// ---------- drawing ----------
function ellipsePath(c, x, y, rx, ry) {
  c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, 6.2832);
}
function drawWorld() {
  var camX = clamp(cam.x, VW / 2 - 160, WORLD_W - VW / 2 + 160);
  var camY = clamp(cam.y, VH / 2 - 120, WORLD_H - VH / 2 + 120);
  if (WORLD_W < VW) camX = WORLD_W / 2;
  if (WORLD_H < VH) camY = WORLD_H / 2;
  var shX = shake ? rr(-shake, shake) : 0, shY = shake ? rr(-shake, shake) : 0;
  var ox = VW / 2 - camX + shX, oy = VH / 2 - camY + shY;
  function X(wx) { return wx + ox; }
  function Y(wy) { return wy + oy; }
  function visible(x, y, m) {
    var sx = X(x), sy = Y(y);
    return sx > -m && sx < VW + m && sy > -m && sy < VH + m;
  }

  // water with dusk gradient + sparkle bands
  var wg = ctx.createLinearGradient(0, 0, 0, VH);
  wg.addColorStop(0, "#274b7a"); wg.addColorStop(0.55, "#1d3a5f"); wg.addColorStop(1, "#14294a");
  ctx.fillStyle = wg; ctx.fillRect(0, 0, VW, VH);
  ctx.strokeStyle = "rgba(170,210,255,0.16)"; ctx.lineWidth = 2;
  for (var i = 0; i < 26; i++) {
    var wy = ((i * 173 + timeNow * 14) % (WORLD_H + 200)) - 100;
    var wx = (i * 389) % WORLD_W;
    if (!visible(wx, wy, 90)) continue;
    if (landNorm(wx, wy) < 1.12) continue;
    ctx.beginPath();
    ctx.arc(X(wx), Y(wy), 26 + (i % 4) * 9, 0.15 * Math.PI, 0.85 * Math.PI);
    ctx.stroke();
  }
  // island: sand then grass then zone tints
  ellipsePath(ctx, X(ISLE.x), Y(ISLE.y), ISLE.rx, ISLE.ry);
  ctx.fillStyle = "#e8d29a"; ctx.fill();
  ellipsePath(ctx, X(ISLE.x), Y(ISLE.y), ISLE.rx * 0.93, ISLE.ry * 0.92);
  var gg = ctx.createRadialGradient(X(1150), Y(800), 200, X(ISLE.x), Y(ISLE.y), 1250);
  gg.addColorStop(0, "#6fae56"); gg.addColorStop(0.6, "#578f47"); gg.addColorStop(1, "#44753a");
  ctx.fillStyle = gg; ctx.fill();
  var zones = [
    [1000, 470, 560, 300, "rgba(34,84,44,0.35)"],   // pine forest
    [820, 950, 430, 320, "rgba(150,200,90,0.30)"],  // meadow
    [1950, 600, 520, 340, "rgba(150,140,120,0.32)"], // highlands
    [650, 1380, 480, 300, "rgba(190,170,90,0.25)"], // village
    [2100, 1150, 430, 380, "rgba(240,220,160,0.30)"] // cove
  ];
  zones.forEach(function (z) {
    ellipsePath(ctx, X(z[0]), Y(z[1]), z[2], z[3]);
    ctx.fillStyle = z[4]; ctx.fill();
  });
  // paths
  ctx.strokeStyle = "rgba(222,196,140,0.85)"; ctx.lineCap = "round"; ctx.lineJoin = "round";
  PATHS.forEach(function (path) {
    ctx.lineWidth = 34; ctx.beginPath();
    path.forEach(function (p, idx) {
      if (idx === 0) ctx.moveTo(X(p[0]), Y(p[1])); else ctx.lineTo(X(p[0]), Y(p[1]));
    });
    ctx.stroke();
  });
  ctx.strokeStyle = "rgba(200,172,112,0.7)"; ctx.lineWidth = 22;
  PATHS.forEach(function (path) {
    ctx.beginPath();
    path.forEach(function (p, idx) {
      if (idx === 0) ctx.moveTo(X(p[0]), Y(p[1])); else ctx.lineTo(X(p[0]), Y(p[1]));
    });
    ctx.stroke();
  });
  // shrine stones at centre
  for (i = 0; i < 7; i++) {
    var sa = i / 7 * 6.283, sx2 = 1320 + Math.cos(sa) * 74, sy2 = 950 + Math.sin(sa) * 58;
    ctx.fillStyle = "#9aa3ad";
    ctx.beginPath(); ctx.ellipse(X(sx2), Y(sy2), 15, 21, sa, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.25)";
    ctx.beginPath(); ctx.ellipse(X(sx2) - 4, Y(sy2) - 6, 6, 9, sa, 0, 6.2832); ctx.fill();
  }
  // decor
  tufts.forEach(function (t) {
    if (!visible(t.x, t.y, 30)) return;
    ctx.strokeStyle = "rgba(46,102,42,0.8)"; ctx.lineWidth = 2;
    for (var b = -1; b <= 1; b++) {
      ctx.beginPath();
      ctx.moveTo(X(t.x) + b * 4, Y(t.y));
      ctx.quadraticCurveTo(X(t.x) + b * 6, Y(t.y) - 9 * t.s, X(t.x) + b * 9, Y(t.y) - 14 * t.s);
      ctx.stroke();
    }
  });
  var flowerCols = ["#ff8fa3", "#ffd166", "#c39bd3", "#ffffff", "#ff9e6e"];
  flowers.forEach(function (f) {
    if (!visible(f.x, f.y, 24)) return;
    ctx.fillStyle = flowerCols[Math.floor(f.v * flowerCols.length) % flowerCols.length];
    for (var p = 0; p < 5; p++) {
      var pa = p / 5 * 6.283 + f.v * 3;
      ctx.beginPath();
      ctx.arc(X(f.x) + Math.cos(pa) * 4.4, Y(f.y) + Math.sin(pa) * 4.4, 3.4, 0, 6.2832);
      ctx.fill();
    }
    ctx.fillStyle = "#fff3c4";
    ctx.beginPath(); ctx.arc(X(f.x), Y(f.y), 2.6, 0, 6.2832); ctx.fill();
  });
  shells.forEach(function (s) {
    if (!visible(s.x, s.y, 24)) return;
    ctx.fillStyle = s.v > 0.5 ? "#f6e3d3" : "#eec9c9";
    ctx.beginPath(); ctx.arc(X(s.x), Y(s.y), 5 * s.s, Math.PI, 0); ctx.fill();
    ctx.strokeStyle = "rgba(160,120,100,0.6)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(X(s.x), Y(s.y), 3 * s.s, Math.PI, 0); ctx.stroke();
  });
  // houses
  HOUSES.forEach(function (h) {
    if (!visible(h.x, h.y, 180)) return;
    var hx = X(h.x), hy = Y(h.y);
    ctx.fillStyle = "rgba(0,0,0,0.22)";
    ctx.beginPath(); ctx.ellipse(hx, hy + h.h / 2 + 8, h.w * 0.58, 15, 0, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#f0e2c4";
    ctx.fillRect(hx - h.w / 2, hy - h.h / 2, h.w, h.h);
    ctx.fillStyle = "rgba(0,0,0,0.08)";
    ctx.fillRect(hx - h.w / 2, hy + h.h / 2 - 14, h.w, 14);
    ctx.fillStyle = h.roof;
    ctx.beginPath();
    ctx.moveTo(hx - h.w / 2 - 14, hy - h.h / 2 + 6);
    ctx.lineTo(hx, hy - h.h / 2 - 46);
    ctx.lineTo(hx + h.w / 2 + 14, hy - h.h / 2 + 6);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.18)";
    ctx.beginPath();
    ctx.moveTo(hx - h.w / 2 - 14, hy - h.h / 2 + 6);
    ctx.lineTo(hx, hy - h.h / 2 - 46);
    ctx.lineTo(hx, hy - h.h / 2 + 6);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#7a4a2d";
    ctx.fillRect(hx - 13, hy + h.h / 2 - 44, 26, 44);
    ctx.fillStyle = "#ffd166";
    ctx.beginPath(); ctx.arc(hx + 8, hy + h.h / 2 - 22, 3, 0, 6.2832); ctx.fill();
    [-h.w / 4 - 8, h.w / 4 + 8].forEach(function (off) {
      var glow = ctx.createRadialGradient(hx + off, hy - 6, 2, hx + off, hy - 6, 34);
      glow.addColorStop(0, "rgba(255,200,90,0.55)"); glow.addColorStop(1, "rgba(255,200,90,0)");
      ctx.fillStyle = glow;
      ctx.beginPath(); ctx.arc(hx + off, hy - 6, 34, 0, 6.2832); ctx.fill();
      ctx.fillStyle = "#ffe9a8";
      ctx.fillRect(hx + off - 11, hy - 17, 22, 22);
      ctx.strokeStyle = "#7a4a2d"; ctx.lineWidth = 3;
      ctx.strokeRect(hx + off - 11, hy - 17, 22, 22);
      ctx.beginPath();
      ctx.moveTo(hx + off, hy - 17); ctx.lineTo(hx + off, hy + 5);
      ctx.moveTo(hx + off - 11, hy - 6); ctx.lineTo(hx + off + 11, hy - 6);
      ctx.stroke();
    });
  });
  // rocks + trees sorted-ish by y with actors handled after
  rocks.forEach(function (r) {
    if (!visible(r.x, r.y, 70)) return;
    ctx.fillStyle = "rgba(0,0,0,0.2)";
    ctx.beginPath(); ctx.ellipse(X(r.x), Y(r.y) + 12 * r.s, 24 * r.s, 8 * r.s, 0, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#8d97a3";
    ctx.beginPath();
    ctx.moveTo(X(r.x) - 24 * r.s, Y(r.y) + 12 * r.s);
    ctx.lineTo(X(r.x) - 14 * r.s, Y(r.y) - 14 * r.s);
    ctx.lineTo(X(r.x) + 4 * r.s, Y(r.y) - 24 * r.s);
    ctx.lineTo(X(r.x) + 22 * r.s, Y(r.y) - 6 * r.s);
    ctx.lineTo(X(r.x) + 24 * r.s, Y(r.y) + 12 * r.s);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.28)";
    ctx.beginPath();
    ctx.moveTo(X(r.x) - 14 * r.s, Y(r.y) - 14 * r.s);
    ctx.lineTo(X(r.x) + 4 * r.s, Y(r.y) - 24 * r.s);
    ctx.lineTo(X(r.x) + 8 * r.s, Y(r.y) - 4 * r.s);
    ctx.lineTo(X(r.x) - 6 * r.s, Y(r.y) - 2 * r.s);
    ctx.closePath(); ctx.fill();
  });
  trees.forEach(function (t) {
    if (!visible(t.x, t.y, 90)) return;
    var tx = X(t.x), ty = Y(t.y), s = t.s;
    ctx.fillStyle = "rgba(0,0,0,0.22)";
    ctx.beginPath(); ctx.ellipse(tx, ty + 16 * s, 30 * s, 10 * s, 0, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#6e4525";
    ctx.fillRect(tx - 5 * s, ty - 6 * s, 10 * s, 24 * s);
    var greens = ["#2e6b34", "#37803e", "#45a04c"];
    for (var layer = 0; layer < 3; layer++) {
      ctx.fillStyle = greens[layer];
      var ly = ty - (18 + layer * 17) * s, lr = (34 - layer * 8) * s;
      ctx.beginPath(); ctx.arc(tx, ly, lr, 0, 6.2832); ctx.fill();
      ctx.beginPath(); ctx.arc(tx - lr * 0.55, ly + lr * 0.35, lr * 0.62, 0, 6.2832); ctx.fill();
      ctx.beginPath(); ctx.arc(tx + lr * 0.55, ly + lr * 0.35, lr * 0.62, 0, 6.2832); ctx.fill();
    }
    if (t.v > 0.72) {
      ctx.fillStyle = "#e85d5d";
      for (var a2 = 0; a2 < 5; a2++) {
        var aa = t.v * 20 + a2 * 1.35;
        ctx.beginPath();
        ctx.arc(tx + Math.cos(aa) * 22 * s, ty - 34 * s + Math.sin(aa) * 20 * s, 3.4, 0, 6.2832);
        ctx.fill();
      }
    }
  });
  // lanterns
  lanterns.forEach(function (l) {
    if (l.got || !visible(l.x, l.y, 130)) return;
    var bobY = Math.sin(timeNow * 2.2 + l.bob) * 5;
    var lx = X(l.x), ly = Y(l.y) + bobY;
    var pulse = 62 + Math.sin(timeNow * 3 + l.bob) * 10;
    var glow = ctx.createRadialGradient(lx, ly, 4, lx, ly, pulse);
    glow.addColorStop(0, "rgba(255,205,90,0.75)");
    glow.addColorStop(0.4, "rgba(255,170,60,0.28)");
    glow.addColorStop(1, "rgba(255,170,60,0)");
    ctx.fillStyle = glow;
    ctx.beginPath(); ctx.arc(lx, ly, pulse, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.beginPath(); ctx.ellipse(lx, Y(l.y) + 20, 16, 6, 0, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "#7a4a2d"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(lx, ly - 24); ctx.lineTo(lx, ly - 14); ctx.stroke();
    ctx.fillStyle = "#c0392b";
    ctx.beginPath(); ctx.ellipse(lx, ly - 16, 13, 5, 0, 0, 6.2832); ctx.fill();
    var body = ctx.createRadialGradient(lx - 4, ly - 4, 2, lx, ly, 17);
    body.addColorStop(0, "#fff6d8"); body.addColorStop(0.6, "#ffd166"); body.addColorStop(1, "#ff9e45");
    ctx.fillStyle = body;
    ctx.beginPath(); ctx.ellipse(lx, ly, 14, 17, 0, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "rgba(160,80,20,0.65)"; ctx.lineWidth = 1.6;
    [-8, 0, 8].forEach(function (off) {
      ctx.beginPath(); ctx.ellipse(lx + off * 0.55, ly, Math.max(2, 14 - Math.abs(off)), 17, 0, 0, 6.2832); ctx.stroke();
    });
    ctx.fillStyle = "#c0392b";
    ctx.beginPath(); ctx.ellipse(lx, ly + 17, 10, 4, 0, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "#ffd166"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(lx, ly + 20); ctx.lineTo(lx, ly + 30); ctx.stroke();
  });
  // NPCs
  var near = state === "playing" ? nearestNPC() : null;
  npcs.forEach(function (n) {
    if (!visible(n.x, n.y, 90)) return;
    var nx = X(n.x), ny = Y(n.y) + Math.sin(timeNow * 2 + n.x) * 1.6;
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.beginPath(); ctx.ellipse(nx, Y(n.y) + 18, 17, 6, 0, 0, 6.2832); ctx.fill();
    ctx.fillStyle = n.robe;
    ctx.beginPath();
    ctx.moveTo(nx - 15, ny + 18); ctx.quadraticCurveTo(nx - 12, ny - 12, nx, ny - 14);
    ctx.quadraticCurveTo(nx + 12, ny - 12, nx + 15, ny + 18);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#f2c79b";
    ctx.beginPath(); ctx.arc(nx, ny - 22, 10.5, 0, 6.2832); ctx.fill();
    ctx.fillStyle = n.hat;
    ctx.beginPath(); ctx.ellipse(nx, ny - 29, 15, 5, 0, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.arc(nx, ny - 30, 8.5, Math.PI, 0); ctx.fill();
    ctx.fillStyle = "#333";
    ctx.beginPath(); ctx.arc(nx - 3.6, ny - 22, 1.7, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.arc(nx + 3.6, ny - 22, 1.7, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "#a86a4a"; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.arc(nx, ny - 18.5, 4.2, 0.2, Math.PI - 0.2); ctx.stroke();
    ctx.font = "bold 13px Georgia, serif"; ctx.textAlign = "center";
    ctx.fillStyle = "rgba(0,0,0,0.55)";
    ctx.fillText(n.name, nx + 1, ny - 46 + 1);
    ctx.fillStyle = "#fff7e0";
    ctx.fillText(n.name, nx, ny - 46);
    if (!n.talked || near === n) {
      var bounce = Math.abs(Math.sin(timeNow * 3.4)) * 5;
      ctx.fillStyle = "#ffd166";
      ctx.beginPath(); ctx.arc(nx + 20, ny - 40 - bounce, 10, 0, 6.2832); ctx.fill();
      ctx.fillStyle = "#4a2c00"; ctx.font = "bold 14px Georgia, serif";
      ctx.fillText("!", nx + 20, ny - 35 - bounce);
    }
    if (near === n && !dialogue) {
      ctx.font = "bold 14px Georgia, serif";
      ctx.fillStyle = "rgba(20,30,56,0.85)";
      var label = "E — talk";
      var tw = ctx.measureText(label).width + 22;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(nx - tw / 2, ny + 26, tw, 24, 12);
      else ctx.rect(nx - tw / 2, ny + 26, tw, 24);
      ctx.fill();
      ctx.fillStyle = "#ffd166";
      ctx.fillText(label, nx, ny + 43);
    }
  });
  // wisps
  wisps.forEach(function (w) {
    if (!visible(w.x, w.y, 90)) return;
    var wx2 = X(w.x), wy2 = Y(w.y) + Math.sin(timeNow * 3.6 + w.ang * 2) * 4;
    var aura = ctx.createRadialGradient(wx2, wy2, 4, wx2, wy2, 52);
    aura.addColorStop(0, "rgba(90,60,160,0.55)"); aura.addColorStop(1, "rgba(90,60,160,0)");
    ctx.fillStyle = aura;
    ctx.beginPath(); ctx.arc(wx2, wy2, 52, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "rgba(0,0,0,0.3)";
    ctx.beginPath(); ctx.ellipse(wx2, Y(w.y) + 22, 17, 6, 0, 0, 6.2832); ctx.fill();
    var bodyG = ctx.createRadialGradient(wx2 - 5, wy2 - 8, 3, wx2, wy2, 26);
    bodyG.addColorStop(0, "#5b4a8a"); bodyG.addColorStop(1, "#241a44");
    ctx.fillStyle = bodyG;
    ctx.beginPath();
    ctx.arc(wx2, wy2 - 4, 20, Math.PI * 0.95, Math.PI * 2.05);
    for (var tI = 0; tI <= 4; tI++) {
      var txp = wx2 + 20 - tI * 10;
      var typ = wy2 + 14 + Math.sin(timeNow * 9 + tI * 1.7 + w.ang) * 5;
      ctx.lineTo(txp, typ);
    }
    ctx.closePath(); ctx.fill();
    var blink = (timeNow + w.ang) % 3.4 > 3.28;
    ctx.fillStyle = "#c9f2ff";
    if (blink) {
      ctx.fillRect(wx2 - 11, wy2 - 7, 7, 2); ctx.fillRect(wx2 + 4, wy2 - 7, 7, 2);
    } else {
      ctx.beginPath(); ctx.ellipse(wx2 - 7.5, wy2 - 7, 3.6, 5, 0, 0, 6.2832); ctx.fill();
      ctx.beginPath(); ctx.ellipse(wx2 + 7.5, wy2 - 7, 3.6, 5, 0, 0, 6.2832); ctx.fill();
    }
    ctx.strokeStyle = "#c9f2ff"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(wx2, wy2 + 6, 5, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke();
  });
  // player
  (function drawPlayer() {
    var blinkOff = player.invuln > 0 && Math.floor(timeNow * 14) % 2 === 0;
    if (blinkOff && state === "playing") return;
    var px = X(player.x), py = Y(player.y);
    var speedNow = Math.hypot(player.vx, player.vy);
    var bob = speedNow > 25 ? Math.abs(Math.sin(player.walkPhase)) * 4.5 : Math.sin(timeNow * 2) * 1.2;
    var glow = ctx.createRadialGradient(px, py - 8, 6, px, py - 8, 96);
    glow.addColorStop(0, "rgba(255,210,110,0.34)"); glow.addColorStop(1, "rgba(255,210,110,0)");
    ctx.fillStyle = glow;
    ctx.beginPath(); ctx.arc(px, py - 8, 96, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "rgba(0,0,0,0.28)";
    ctx.beginPath(); ctx.ellipse(px, py + 18, 17, 6.5, 0, 0, 6.2832); ctx.fill();
    // feet
    ctx.fillStyle = "#5a3a22";
    var stepOff = speedNow > 25 ? Math.sin(player.walkPhase) * 8 : 0;
    ctx.beginPath(); ctx.ellipse(px - 7 + stepOff * 0.5, py + 17, 6, 4, 0, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.ellipse(px + 7 - stepOff * 0.5, py + 17, 6, 4, 0, 0, 6.2832); ctx.fill();
    // cloak
    var cloak = ctx.createLinearGradient(px, py - 20, px, py + 18);
    cloak.addColorStop(0, "#2a9d8f"); cloak.addColorStop(1, "#1d6f66");
    ctx.fillStyle = cloak;
    ctx.beginPath();
    ctx.moveTo(px - 15, py + 17 - bob * 0.4);
    ctx.quadraticCurveTo(px - 14, py - 14 - bob, px, py - 16 - bob);
    ctx.quadraticCurveTo(px + 14, py - 14 - bob, px + 15, py + 17 - bob * 0.4);
    ctx.closePath(); ctx.fill();
    // scarf trailing opposite facing
    ctx.strokeStyle = "#e76f51"; ctx.lineWidth = 6; ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(px - player.face * 6, py - 14 - bob);
    ctx.quadraticCurveTo(px - player.face * 22, py - 10 - bob + Math.sin(timeNow * 6) * 3,
                         px - player.face * 30, py - 2 - bob + Math.sin(timeNow * 6 + 1) * 4);
    ctx.stroke();
    // head + hat
    ctx.fillStyle = "#f2c79b";
    ctx.beginPath(); ctx.arc(px, py - 25 - bob, 11, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#e9c46a";
    ctx.beginPath(); ctx.ellipse(px, py - 32 - bob, 16.5, 5.5, 0, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#d9a83f";
    ctx.beginPath(); ctx.arc(px, py - 33 - bob, 9.5, Math.PI, 0); ctx.fill();
    ctx.fillStyle = "#e76f51";
    ctx.fillRect(px - 9.5, py - 36 - bob, 19, 4);
    ctx.fillStyle = "#333";
    ctx.beginPath(); ctx.arc(px + player.face * 4 - 3.4, py - 25 - bob, 1.8, 0, 6.2832); ctx.fill();
    ctx.beginPath(); ctx.arc(px + player.face * 4 + 3.4, py - 25 - bob, 1.8, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "#a86a4a"; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.arc(px + player.face * 4, py - 21.5 - bob, 4, 0.2, Math.PI - 0.2); ctx.stroke();
    // hand lantern
    var hx2 = px + player.face * 19, hy2 = py - 2 - bob + Math.sin(timeNow * 3) * 2;
    ctx.strokeStyle = "#7a4a2d"; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(px + player.face * 11, py - 8 - bob); ctx.lineTo(hx2, hy2 - 9); ctx.stroke();
    var lg = ctx.createRadialGradient(hx2, hy2, 2, hx2, hy2, 30);
    lg.addColorStop(0, "rgba(255,220,130,0.85)"); lg.addColorStop(1, "rgba(255,220,130,0)");
    ctx.fillStyle = lg;
    ctx.beginPath(); ctx.arc(hx2, hy2, 30, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "#ffe9a8";
    ctx.beginPath(); ctx.ellipse(hx2, hy2, 7.5, 9.5, 0, 0, 6.2832); ctx.fill();
    ctx.strokeStyle = "rgba(160,80,20,0.8)"; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.ellipse(hx2, hy2, 7.5, 9.5, 0, 0, 6.2832); ctx.stroke();
  })();
  // fireflies
  fireflies.forEach(function (f) {
    var fx = f.x + Math.sin(timeNow * f.s + f.p) * 26;
    var fy = f.y + Math.cos(timeNow * f.s * 0.8 + f.p) * 18;
    if (!visible(fx, fy, 20)) return;
    var a = 0.35 + 0.65 * Math.abs(Math.sin(timeNow * 1.6 + f.p));
    ctx.fillStyle = "rgba(255,240,170," + a.toFixed(3) + ")";
    ctx.beginPath(); ctx.arc(X(fx), Y(fy), 2.6, 0, 6.2832); ctx.fill();
    ctx.fillStyle = "rgba(255,220,120," + (a * 0.25).toFixed(3) + ")";
    ctx.beginPath(); ctx.arc(X(fx), Y(fy), 8, 0, 6.2832); ctx.fill();
  });
  // particles
  particles.forEach(function (pt) {
    if (!visible(pt.x, pt.y, 30)) return;
    ctx.globalAlpha = clamp(pt.life / pt.maxLife, 0, 1);
    ctx.fillStyle = pt.color;
    ctx.beginPath(); ctx.arc(X(pt.x), Y(pt.y), pt.size, 0, 6.2832); ctx.fill();
  });
  ctx.globalAlpha = 1;
  // dusk vignette + hurt flash
  var vg = ctx.createRadialGradient(VW / 2, VH / 2, Math.min(VW, VH) * 0.42,
                                     VW / 2, VH / 2, Math.max(VW, VH) * 0.78);
  vg.addColorStop(0, "rgba(20,24,60,0)");
  vg.addColorStop(1, "rgba(16,18,52,0.42)");
  ctx.fillStyle = vg; ctx.fillRect(0, 0, VW, VH);
  var sky = ctx.createLinearGradient(0, 0, 0, VH);
  sky.addColorStop(0, "rgba(255,150,80,0.10)");
  sky.addColorStop(0.5, "rgba(255,150,80,0)");
  sky.addColorStop(1, "rgba(40,40,110,0.12)");
  ctx.fillStyle = sky; ctx.fillRect(0, 0, VW, VH);
  if (flashRed > 0) {
    ctx.fillStyle = "rgba(220,50,60," + (flashRed * 0.5).toFixed(3) + ")";
    ctx.fillRect(0, 0, VW, VH);
  }
  drawMinimap();
}
function drawMinimap() {
  var mw = mini.width, mh = mini.height;
  var sx = mw / WORLD_W, sy = mh / WORLD_H;
  mctx.fillStyle = "#1d3a5f"; mctx.fillRect(0, 0, mw, mh);
  mctx.fillStyle = "#e8d29a";
  mctx.beginPath(); mctx.ellipse(ISLE.x * sx, ISLE.y * sy, ISLE.rx * sx, ISLE.ry * sy, 0, 0, 6.2832); mctx.fill();
  mctx.fillStyle = "#578f47";
  mctx.beginPath(); mctx.ellipse(ISLE.x * sx, ISLE.y * sy, ISLE.rx * 0.93 * sx, ISLE.ry * 0.92 * sy, 0, 0, 6.2832); mctx.fill();
  HOUSES.forEach(function (h) {
    mctx.fillStyle = "#f0e2c4";
    mctx.fillRect(h.x * sx - 2.5, h.y * sy - 2.5, 5, 5);
  });
  npcs.forEach(function (n) {
    mctx.fillStyle = "#7ad0ff";
    mctx.beginPath(); mctx.arc(n.x * sx, n.y * sy, 3.4, 0, 6.2832); mctx.fill();
  });
  lanterns.forEach(function (l) {
    if (l.got) return;
    var r = 3.6 + Math.sin(timeNow * 4 + l.bob) * 1.2;
    mctx.fillStyle = "rgba(255,190,70,0.4)";
    mctx.beginPath(); mctx.arc(l.x * sx, l.y * sy, r + 3.4, 0, 6.2832); mctx.fill();
    mctx.fillStyle = "#ffd166";
    mctx.beginPath(); mctx.arc(l.x * sx, l.y * sy, r, 0, 6.2832); mctx.fill();
  });
  wisps.forEach(function (w) {
    mctx.fillStyle = "#b79ced";
    mctx.beginPath(); mctx.arc(w.x * sx, w.y * sy, 2.8, 0, 6.2832); mctx.fill();
  });
  mctx.fillStyle = "#ffffff";
  mctx.strokeStyle = "#1d6f66"; mctx.lineWidth = 2;
  mctx.beginPath(); mctx.arc(player.x * sx, player.y * sy, 4.6, 0, 6.2832); mctx.fill(); mctx.stroke();
  mctx.font = "bold 10px Georgia, serif"; mctx.textAlign = "left";
  mctx.fillStyle = "rgba(255,247,224,0.9)";
  mctx.fillText("LANTERN ISLES", 7, mh - 7);
}

// ---------- input ----------
window.addEventListener("keydown", function (e) {
  var k = e.key.toLowerCase();
  if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].indexOf(k) >= 0) e.preventDefault();
  ensureAudio();
  if (k === "shift") keys["shift"] = true;
  keys[k] = true;
  if (e.repeat) return;
  if (k === "m") { muted = !muted; updateHUD(); showToast(muted ? "Sound off" : "Sound on"); }
  if (k === "r" && state !== "start") startGame();
  else if (k === "r" && state === "start") startGame();
  if (k === "enter" && state !== "playing") startGame();
  if ((k === "e" || k === " ") && state === "playing") talk();
});
window.addEventListener("keyup", function (e) {
  var k = e.key.toLowerCase();
  if (k === "shift") keys["shift"] = false;
  keys[k] = false;
});
el("startBtn").addEventListener("click", startGame);
el("winRestart").addEventListener("click", startGame);
el("loseRestart").addEventListener("click", startGame);
canvas.addEventListener("pointerdown", ensureAudio);

// touch joystick + buttons
(function touch() {
  var joy = el("joy"), stick = el("stick"), activeId = null;
  function setStick(dx, dy) {
    stick.style.left = (34 + dx * 32) + "px";
    stick.style.top = (34 + dy * 32) + "px";
  }
  joy.addEventListener("pointerdown", function (e) {
    activeId = e.pointerId; joy.setPointerCapture(e.pointerId); ensureAudio(); move(e);
  });
  joy.addEventListener("pointermove", function (e) { if (e.pointerId === activeId) move(e); });
  function end(e) {
    if (e.pointerId !== activeId) return;
    activeId = null; joyVec.x = 0; joyVec.y = 0; setStick(0, 0);
  }
  joy.addEventListener("pointerup", end);
  joy.addEventListener("pointercancel", end);
  function move(e) {
    var r = joy.getBoundingClientRect();
    var dx = (e.clientX - (r.left + r.width / 2)) / (r.width / 2);
    var dy = (e.clientY - (r.top + r.height / 2)) / (r.height / 2);
    var l = Math.hypot(dx, dy);
    if (l > 1) { dx /= l; dy /= l; }
    joyVec.x = dx; joyVec.y = dy; setStick(dx, dy);
  }
  var bs = el("btnSprint"), bt = el("btnTalk");
  bs.addEventListener("pointerdown", function (e) { e.preventDefault(); ensureAudio(); joyVec.sprint = true; });
  bs.addEventListener("pointerup", function () { joyVec.sprint = false; });
  bs.addEventListener("pointercancel", function () { joyVec.sprint = false; });
  bt.addEventListener("pointerdown", function (e) {
    e.preventDefault(); ensureAudio();
    if (state === "playing") talk();
  });
})();

// ---------- main loop ----------
resetGame();
var lastTs = 0;
function frame(ts) {
  var dt = Math.min(0.05, lastTs ? (ts - lastTs) / 1000 : 0.016);
  lastTs = ts;
  update(dt);
  drawWorld();
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
</body>
</html>
'''


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "index.html")
    # Atomic write: temp file in the same directory, fsync, chmod 0644,
    # then os.replace so readers never see a partial index.html and the
    # result is world-readable regardless of umask.
    fd, tmp_path = tempfile.mkstemp(
        dir=output_dir, prefix=".index-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(HTML)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


if __name__ == "__main__":
    main()
