/**
 * Interview Videos v2 — Pure Deterministic Stage Math, Timeline & DOM Helpers
 * ES Module. Zero external dependencies. Zero Date.now(). Zero Math.random().
 */

const SVG_NS = "http://www.w3.org/2000/svg";

/**
 * Clamp value v into [lo, hi].
 */
export function clamp(v, lo = 0, hi = 1) {
  if (Number.isNaN(v)) return lo;
  return v < lo ? lo : v > hi ? hi : v;
}

/**
 * Linear interpolation from a to b by t.
 */
export function lerp(a, b, t) {
  return a + (b - a) * t;
}

/**
 * Inverse linear interpolation returning normalized parameter in [0, 1].
 */
export function invLerp(a, b, v) {
  if (a === b) return v >= b ? 1 : 0;
  return clamp((v - a) / (b - a), 0, 1);
}

/**
 * Hermite smoothstep interpolation over [a, b].
 */
export function smoothstep(a, b, x) {
  const t = invLerp(a, b, x);
  return t * t * (3 - 2 * t);
}

/**
 * Cubic ease-out.
 */
export function easeOutCubic(t) {
  const u = clamp(t, 0, 1);
  return 1 - Math.pow(1 - u, 3);
}

/**
 * Cubic ease-in.
 */
export function easeInCubic(t) {
  const u = clamp(t, 0, 1);
  return u * u * u;
}

/**
 * Cubic ease-in-out.
 */
export function easeInOutCubic(t) {
  const u = clamp(t, 0, 1);
  return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
}

/**
 * Back ease-out with configurable overshoot s (default 1.45).
 */
export function easeOutBack(t, s = 1.45) {
  const u = clamp(t, 0, 1);
  const c3 = s + 1;
  return 1 + c3 * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2);
}

/**
 * Damped harmonic spring settling cleanly from 0 (t=0) to 1 (t=1).
 */
export function spring(t, damping = 6.5, freq = 11.0) {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  const raw = 1 - Math.exp(-damping * t) * Math.cos(freq * t);
  const tail = Math.exp(-damping) * Math.cos(freq);
  // Smoothly remove tiny residual offset at t=1 while keeping exact 0 at t=0
  return raw + tail * t * t;
}

/**
 * Normalized progress of t inside [start, start + dur].
 */
export function progressIn(t, start, dur) {
  if (dur <= 0) return t >= start ? 1 : 0;
  return clamp((t - start) / dur, 0, 1);
}

/**
 * Resolve active cue metadata for manifest at time t (seconds).
 * Returns { index, cue, localT, progress, inPause, pauseProgress }.
 */
export function cueAt(manifest, t) {
  const cues = manifest && Array.isArray(manifest.cues) ? manifest.cues : [];
  if (cues.length === 0) {
    return {
      index: -1,
      cue: null,
      localT: 0,
      progress: 0,
      inPause: false,
      pauseProgress: 0,
    };
  }

  let index = cues.length - 1;
  if (t < cues[0].start) {
    index = 0;
  } else {
    for (let i = 0; i < cues.length; i += 1) {
      const c = cues[i];
      if (t >= c.start && t < c.end) {
        index = i;
        break;
      }
      if (t < c.start) {
        index = Math.max(0, i - 1);
        break;
      }
    }
  }

  const cue = cues[index];
  const cueStart = Number(cue.start) || 0;
  const cueEnd = Number(cue.end) || cueStart;
  const cueDur = Math.max(1e-6, cueEnd - cueStart);
  const localT = Math.max(0, t - cueStart);
  const progress = clamp(localT / cueDur, 0, 1);

  const speechEnd =
    typeof cue.speech_end === "number" ? cue.speech_end : cueEnd;
  const pauseDur =
    typeof cue.pause_duration === "number"
      ? cue.pause_duration
      : Math.max(0, cueEnd - speechEnd);
  const inPause = pauseDur > 0.01 && t >= speechEnd;
  const pauseProgress = inPause
    ? clamp((t - speechEnd) / Math.max(1e-6, pauseDur), 0, 1)
    : 0;

  return { index, cue, localT, progress, inPause, pauseProgress };
}

/**
 * Normalized [0, 1] progress for a named word-aligned sub-beat inside a cue.
 */
export function subBeatProgress(
  cue,
  key,
  localT,
  dur = 0.45,
  fallbackOffset = 0.0
) {
  let beatOffset = fallbackOffset;
  if (
    cue &&
    cue.sub_beats &&
    typeof cue.sub_beats[key] === "number" &&
    Number.isFinite(cue.sub_beats[key])
  ) {
    beatOffset = cue.sub_beats[key];
  }
  return progressIn(localT, beatOffset, dur);
}

/**
 * Escape raw HTML entities safely.
 */
function escapeHTML(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

const RICH_TOKEN_RE = /\{(gold|good|warn|alt|muted):([^}]*)\}/g;

/**
 * Parse inline rich-text tokens {gold:...}, {good:...}, {warn:...},
 * {alt:...}, {muted:...} into safe escaped <span> HTML.
 */
export function richTextHTML(text) {
  if (text == null) return "";
  const safe = escapeHTML(text);
  return safe.replace(
    RICH_TOKEN_RE,
    (_, kind, body) => `<span class="c-${kind}">${body}</span>`
  );
}

/**
 * Deterministic number formatting with thousands separators & fixed decimals.
 */
export function formatNumber(val, decimals = 0) {
  const num = Number(val);
  if (!Number.isFinite(num)) return "0";
  const d = Math.max(0, Math.floor(decimals));
  const neg = num < 0;
  const abs = Math.abs(num);
  const fixed = abs.toFixed(d);
  const parts = fixed.split(".");
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const formatted = parts.length > 1 ? `${parts[0]}.${parts[1]}` : parts[0];
  return neg && Number(fixed) !== 0 ? `-${formatted}` : formatted;
}

/**
 * Format signed dollar value: +$5, -$9, $0, +$100, -$12.50.
 */
export function formatSignedMoney(val) {
  const num = Number(val);
  if (!Number.isFinite(num) || Math.abs(num) < 1e-9) return "$0";
  const sign = num > 0 ? "+" : "-";
  const abs = Math.abs(num);
  const isInt = Math.abs(abs - Math.round(abs)) < 1e-6;
  const body = formatNumber(abs, isInt ? 0 : 2);
  return `${sign}$${body}`;
}

/**
 * Alias for formatSignedMoney for spec/component compatibility.
 */
export const formatMoney = formatSignedMoney;

/**
 * Create an SVG element with attributes applied cleanly.
 */
export function createSvgEl(tag, attrs = {}) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null) continue;
    if (k === "textContent") {
      el.textContent = String(v);
    } else {
      el.setAttribute(k, String(v));
    }
  }
  return el;
}

/**
 * Populate and toggle the #safe-zone-overlay mobile Reels/TikTok & 4:5 crop guides.
 * Safe zone: y = 170..1490, x = 64..930; 4:5 crop: y = 285..1635.
 */
export function toggleSafeZones(visible) {
  const overlay = document.getElementById("safe-zone-overlay");
  if (!overlay) return false;

  if (!overlay.dataset.initialized) {
    overlay.innerHTML = [
      // Top danger band (y = 0..170)
      `<div class="sz-mask" style="left:0;top:0;width:1080px;height:170px;"></div>`,
      // Bottom caption/audio danger band (y = 1490..1920)
      `<div class="sz-mask" style="left:0;top:1490px;width:1080px;height:430px;"></div>`,
      // Left margin danger strip (x = 0..64)
      `<div class="sz-mask" style="left:0;top:170px;width:64px;height:1320px;"></div>`,
      // Right UI action rail danger strip (x = 930..1080)
      `<div class="sz-mask" style="left:930px;top:170px;width:150px;height:1320px;"></div>`,
      // Centered diagram max band (x = 64..1016, y = 170..1490)
      `<div class="sz-box-wide"></div>`,
      // Strict dense-text / pill safe zone (x = 64..930, y = 170..1490)
      `<div class="sz-box-safe"></div>`,
      // 4:5 cover grid crop (y = 285..1635)
      `<div class="sz-box-crop45"></div>`,
      `<div class="sz-label sz-label--safe">SAFE ZONE x:64..930 y:170..1490</div>`,
      `<div class="sz-label sz-label--crop45-top">4:5 CROP TOP y=285</div>`,
      `<div class="sz-label sz-label--crop45-bot">4:5 CROP BOT y=1635</div>`,
      `<div class="sz-label sz-label--right">UI RAIL x&gt;930</div>`,
      `<div class="sz-label sz-label--bottom">CAPTION BAR y&gt;1490</div>`,
    ].join("");
    overlay.dataset.initialized = "1";
  }

  const next =
    typeof visible === "boolean"
      ? visible
      : !overlay.classList.contains("is-visible");
  overlay.classList.toggle("is-visible", next);
  return next;
}

/**
 * Alias for toggleSafeZones.
 */
export const ensureSafeZoneOverlay = toggleSafeZones;
