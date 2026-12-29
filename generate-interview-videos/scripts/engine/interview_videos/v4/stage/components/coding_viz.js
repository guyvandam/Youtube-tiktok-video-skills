/**
 * Interview Videos v4 — Coding / LeetCode Visualization Primitives
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random().
 * OLED #000000 aesthetic matching @algomindapp.
 * Every top-level block includes data-box="<id>" for automated safe-zone & overlap auditing.
 */

import {
  clamp,
  easeOutBack,
  easeOutCubic,
  lerp,
  richTextHTML,
} from "../core.js";

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function pillTone(tone) {
  switch (tone) {
    case "good":
    case "teal":
      return { fg: "#34D399", border: "rgba(52, 211, 153, 0.55)", bg: "rgba(52, 211, 153, 0.12)" };
    case "warn":
    case "red":
      return { fg: "#F87171", border: "rgba(248, 113, 113, 0.55)", bg: "rgba(248, 113, 113, 0.12)" };
    case "gold":
      return { fg: "#F5C451", border: "rgba(245, 196, 81, 0.58)", bg: "rgba(245, 196, 81, 0.12)" };
    case "alt":
    case "blue":
    default:
      return { fg: "#38BDF8", border: "rgba(56, 189, 248, 0.55)", bg: "rgba(56, 189, 248, 0.12)" };
  }
}

function renderHeroCalloutBox(callout, t) {
  if (!callout) return "";
  const pal = pillTone(callout.tone || "gold");
  const glow = 0.72 + 0.28 * Math.sin(t * 5);

  return `
    <div style="
      width:312px;
      height:100%;
      border-radius:20px;
      background:linear-gradient(180deg, rgba(14, 22, 34, 0.94) 0%, rgba(8, 13, 22, 0.96) 100%);
      border:1.5px solid ${pal.border};
      box-shadow:0 12px 34px rgba(0, 0, 0, 0.55);
      padding:24px 20px;
      display:flex;
      flex-direction:column;
      align-items:center;
      justify-content:center;
      text-align:center;
      gap:14px;
    ">
      ${
        callout.kicker
          ? `<div style="
              font-family:var(--font-sans);
              font-size:20px;
              font-weight:700;
              letter-spacing:0.14em;
              text-transform:uppercase;
              color:${pal.fg};
            ">${richTextHTML(callout.kicker)}</div>`
          : ""
      }
      ${
        callout.glowingQ
          ? `<div style="
              width:118px;
              height:118px;
              border-radius:50%;
              background:radial-gradient(circle, rgba(245,196,81,0.28) 0%, rgba(245,196,81,0.04) 72%);
              border:2.5px solid rgba(245,196,81,${glow.toFixed(2)});
              box-shadow:0 0 38px rgba(245,196,81,${(glow * 0.45).toFixed(2)});
              display:flex;
              align-items:center;
              justify-content:center;
              font-family:var(--font-sans);
              font-size:74px;
              font-weight:700;
              color:#F5C451;
            ">?</div>`
          : ""
      }
      ${
        callout.bigText
          ? `<div class="tabular-nums" style="
              font-family:var(--font-sans);
              font-size:${callout.bigSize || 54}px;
              font-weight:700;
              line-height:1.06;
              color:#FFFFFF;
              text-shadow:0 0 26px ${pal.bg};
            ">${richTextHTML(callout.bigText)}</div>`
          : ""
      }
      ${
        callout.subText
          ? `<div style="
              font-family:var(--font-sans);
              font-size:24px;
              font-weight:700;
              line-height:1.25;
              color:rgba(248, 250, 252, 0.82);
            ">${richTextHTML(callout.subText)}</div>`
          : ""
      }
      ${
        callout.monoText
          ? `<div class="tabular-nums" style="
              padding:8px 14px;
              border-radius:10px;
              background:rgba(56, 189, 248, 0.14);
              border:1px solid rgba(56, 189, 248, 0.45);
              font-family:var(--font-mono);
              font-size:22px;
              font-weight:700;
              color:#7DD3FC;
              letter-spacing:0.06em;
            ">${esc(callout.monoText)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Centered bold white sans-serif title + 1-line muted premise + optional TIME/SPACE pills.
 * Fixed vertical slot y = 198..383 (NEVER jumps vertically mid-video!).
 * showPills defaults to false so complexity is NEVER spoiled before the solution reveal.
 */
export function renderAlgoHeader({
  id = "algo-header",
  title = "",
  premise = "",
  timeText = "",
  spaceText = "",
  timeTone = "alt",
  spaceTone = "good",
  showPills = false,
  pillsEnterP = 1,
  y = 198,
  x = 64,
  width = 952,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const pillsOp = easeOutCubic(clamp(pillsEnterP, 0, 1));
  const pillsDy = lerp(8, 0, pillsOp);
  const tPal = pillTone(timeTone);
  const sPal = pillTone(spaceTone);

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:185px;
        opacity:${op.toFixed(3)};
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:flex-start;
        text-align:center;
        gap:12px;
      "
    >
      <div style="
        font-family:var(--font-sans);
        font-size:54px;
        font-weight:700;
        line-height:1.08;
        letter-spacing:-0.02em;
        color:#FFFFFF;
      ">${richTextHTML(title)}</div>

      <div style="
        font-family:var(--font-sans);
        font-size:26px;
        font-weight:400;
        line-height:1.2;
        color:#94A3B8;
        min-height:32px;
      ">${richTextHTML(premise)}</div>

      ${
        showPills
          ? `<div style="
              display:inline-flex;
              align-items:center;
              justify-content:center;
              gap:16px;
              margin-top:2px;
              opacity:${pillsOp.toFixed(3)};
              transform:translateY(${pillsDy.toFixed(1)}px);
            ">
              ${
                timeText
                  ? `<div style="
                      display:inline-flex;
                      align-items:center;
                      gap:10px;
                      padding:8px 20px;
                      border-radius:999px;
                      background:${tPal.bg};
                      border:1.5px solid ${tPal.border};
                      font-family:var(--font-mono);
                      font-size:22px;
                      font-weight:700;
                      color:${tPal.fg};
                    "><span style="color:#94A3B8;font-size:17px;letter-spacing:0.1em;">TIME</span><span>${esc(timeText)}</span></div>`
                  : ""
              }
              ${
                spaceText
                  ? `<div style="
                      display:inline-flex;
                      align-items:center;
                      gap:10px;
                      padding:8px 20px;
                      border-radius:999px;
                      background:${sPal.bg};
                      border:1.5px solid ${sPal.border};
                      font-family:var(--font-mono);
                      font-size:22px;
                      font-weight:700;
                      color:${sPal.fg};
                    "><span style="color:#94A3B8;font-size:17px;letter-spacing:0.1em;">SPACE</span><span>${esc(spaceText)}</span></div>`
                  : ""
              }
            </div>`
          : ""
      }
    </div>
  `;
}

/**
 * Centered AlgoMind-style hero counter with optional "X to beat" serif benchmark anchor,
 * giant 96px serif numeral, muted serif unit label, and sleek centered SVG radial
 * countdown ring during thinking pauses (3 -> 2 -> 1 + "Pause & think").
 */
export function renderAlgoHeroCounter({
  id = "algo-hero-counter",
  value = "?",
  unit = "tasters",
  beatAnchor = "",
  subStrip = "",
  accent = "#FFFFFF",
  inPause = false,
  pauseProgress = 0,
  pauseSeconds = 3,
  y = 945,
  x = 64,
  width = 952,
  height = 310,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const dy = lerp(14, 0, easeOutCubic(p));

  const displayVal =
    typeof value === "number"
      ? Math.round(value).toLocaleString("en-US")
      : richTextHTML(String(value ?? ""));

  let pauseHtml = "";
  if (inPause) {
    const pp = clamp(pauseProgress, 0, 1);
    const secs = Math.max(1, Number(pauseSeconds) || 3);
    const remaining = Math.max(1, Math.ceil((1 - pp) * secs));
    const r = 20;
    const circ = 2 * Math.PI * r;
    const dashOffset = circ * pp;
    const pulse = 0.72 + 0.28 * Math.sin(t * 5.2);

    pauseHtml = `
      <div style="
        margin-top:14px;
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        gap:8px;
      ">
        <div style="
          position:relative;
          width:48px;
          height:48px;
          display:flex;
          align-items:center;
          justify-content:center;
        ">
          <svg width="48" height="48" viewBox="0 0 48 48" style="transform:rotate(-90deg);display:block;">
            <circle
              cx="24" cy="24" r="${r}"
              fill="rgba(245, 196, 81, 0.10)"
              stroke="rgba(148, 163, 184, 0.26)"
              stroke-width="4"
            />
            <circle
              cx="24" cy="24" r="${r}"
              fill="none"
              stroke="#F5C451"
              stroke-width="4"
              stroke-linecap="round"
              stroke-dasharray="${circ.toFixed(2)}"
              stroke-dashoffset="${dashOffset.toFixed(2)}"
              style="filter:drop-shadow(0 0 7px rgba(245, 196, 81, ${(pulse * 0.65).toFixed(2)}));"
            />
          </svg>
          <span class="tabular-nums" style="
            position:absolute;
            font-family:var(--font-serif);
            font-size:22px;
            font-weight:700;
            color:#FDE68A;
          ">${remaining}</span>
        </div>
        <div style="
          font-family:var(--font-serif);
          font-size:22px;
          font-weight:400;
          letter-spacing:0.04em;
          color:rgba(245, 196, 81, 0.92);
        ">Pause &amp; think</div>
      </div>
    `;
  } else if (subStrip) {
    pauseHtml = `
      <div style="
        margin-top:14px;
        padding:10px 24px;
        border-radius:999px;
        background:rgba(15, 23, 42, 0.82);
        border:1px solid rgba(148, 163, 184, 0.28);
        font-family:var(--font-sans);
        font-size:23px;
        font-weight:600;
        color:#E2E8F0;
        letter-spacing:0.02em;
      ">${richTextHTML(subStrip)}</div>
    `;
  }

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${height}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        text-align:center;
        gap:4px;
      "
    >
      ${
        beatAnchor
          ? `<div class="tabular-nums" style="
              font-family:var(--font-serif);
              font-size:28px;
              font-weight:400;
              color:rgba(148, 163, 184, 0.76);
              letter-spacing:0.01em;
              margin-bottom:4px;
            ">${richTextHTML(beatAnchor)}</div>`
          : ""
      }
      <div class="tabular-nums" style="
        font-family:var(--font-serif);
        font-size:96px;
        font-weight:700;
        line-height:1.0;
        color:${accent};
        letter-spacing:-0.02em;
      ">${displayVal}</div>
      ${
        unit
          ? `<div style="
              font-family:var(--font-serif);
              font-size:28px;
              font-weight:400;
              line-height:1.2;
              color:rgba(148, 163, 184, 0.86);
              margin-top:4px;
            ">${richTextHTML(unit)}</div>`
          : ""
      }
      ${pauseHtml}
    </div>
  `;
}

function renderTasterAvatar(isSick, fg) {
  if (isSick) {
    return `
      <svg width="20" height="20" viewBox="0 0 22 22" style="display:block;flex-shrink:0;">
        <circle cx="11" cy="11" r="9.5" fill="rgba(248, 113, 113, 0.28)" stroke="#F87171" stroke-width="1.6" />
        <path d="M6.4 7.4 L9.4 10.4 M9.4 7.4 L6.4 10.4" stroke="#FECACA" stroke-width="1.8" stroke-linecap="round" />
        <path d="M12.6 7.4 L15.6 10.4 M15.6 7.4 L12.6 10.4" stroke="#FECACA" stroke-width="1.8" stroke-linecap="round" />
        <path d="M7.5 15.4 Q11 13.0 14.5 15.4" fill="none" stroke="#FCA5A5" stroke-width="1.5" stroke-linecap="round" />
      </svg>
    `;
  }
  return `
    <svg width="20" height="20" viewBox="0 0 22 22" style="display:block;flex-shrink:0;">
      <circle cx="11" cy="11" r="9.5" fill="rgba(15, 23, 42, 0.45)" stroke="${fg}" stroke-width="1.5" />
      <circle cx="8" cy="9.2" r="1.4" fill="${fg}" />
      <circle cx="14" cy="9.2" r="1.4" fill="${fg}" />
      <path d="M8.2 13.8 Q11 15.8 13.8 13.8" fill="none" stroke="${fg}" stroke-width="1.4" stroke-linecap="round" />
    </svg>
  `;
}

/**
 * Dense crisp teal icon/dot matrix (e.g. 32x32 = 1,000 bottles, or smaller grids)
 * + optional horizontal numbered taster avatar row across top (with bit weights, X-eye sick avatars, halo cursor)
 * + 5 interactive continuous-motion animation modes:
 *   1. sweepProgress (0..1): row-by-row white/amber sweep + frontier scanline
 *   2. showBitWeights + sipBottle + sipBeamP (0..1): gold bottle highlight + animated gold SVG sip-beams to tasters
 *   3. bitMaskTaster (1..10) + optional bitMaskP (0..1): gold halo + alternating bit-stripe grid illumination
 *   4. halvingStep (0..10) + targetBottle: amber ruled-out flash + shrinking white bounding box + live SUSPECTS
 *   5. targetLockP (0..1) + dimTastersFrom: pulsing concentric crimson target rings + outro taster dim
 * + optional bold right-side hero callout (when omitted, centers 660px matrix cleanly!)
 * + optional compact mode & teal successBorder on solve.
 */
export function renderMatrixGridSim({
  id = "matrix-grid",
  rows = 32,
  cols = 32,
  totalCount = null,
  cellStates = {},
  highlightCell = -1,
  tasterCount = 0,
  activeTasters = [],
  sickTasters = [],
  rightCallout = null,
  compact = false,
  successBorder = false,
  sweepProgress = null,
  showBitWeights = false,
  sipBottle = null,
  sipBeamP = null,
  bitMaskTaster = null,
  bitMaskP = null,
  halvingStep = null,
  targetBottle = null,
  targetLockP = null,
  dimTastersFrom = null,
  ambientMode = "",
  x = 64,
  y = 400,
  width = 952,
  height = 505,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const hasCallout = Boolean(rightCallout);
  const gridAreaW = hasCallout ? width - 332 : Math.min(width, 660);
  const hasRichTasterRow = Boolean(showBitWeights || halvingStep != null || (sickTasters && sickTasters.length > 0));
  const tasterRowH = tasterCount > 0 ? (hasRichTasterRow ? (compact ? 78 : 88) : (compact ? 64 : 74)) : 0;
  const svgH = height - tasterRowH;

  const limit = totalCount != null ? totalCount : rows * cols;
  const cellCount = Math.min(rows * cols, limit);
  const pad = compact ? 14 : 18;
  const availW = Math.max(80, gridAreaW - pad * 2);
  const availH = Math.max(80, svgH - pad * 2);

  // Use square cells centered inside the frame when rightCallout is absent for crisp geometric balance
  const useSquare = !hasCallout && rows === cols;
  const cellW = useSquare ? Math.min(availW / Math.max(1, cols), availH / Math.max(1, rows)) : availW / Math.max(1, cols);
  const cellH = useSquare ? cellW : availH / Math.max(1, rows);
  const offsetX = pad + (availW - cellW * cols) / 2;
  const offsetY = pad + (availH - cellH * rows) / 2;
  const r = Math.max(2.2, Math.min(cellW, cellH) * 0.35);

  // Determine active animation modes
  const sweepActive = typeof sweepProgress === "number" && sweepProgress > 0;
  const sweptCount = sweepActive ? Math.floor(clamp(sweepProgress, 0, 1) * (cellCount - 1)) : -1;
  const frontierRow = sweepActive ? Math.floor(sweptCount / cols) : -1;

  const maskTasterIdx =
    typeof bitMaskTaster === "number" && bitMaskTaster >= 1 && bitMaskTaster <= 10
      ? Math.round(bitMaskTaster) - 1
      : -1;
  const maskP = maskTasterIdx >= 0 ? clamp(typeof bitMaskP === "number" ? bitMaskP : 1, 0, 1) : 0;
  const maskActive = maskTasterIdx >= 0 && maskP > 0.02;
  const maskBitPos = maskTasterIdx >= 0 ? 9 - maskTasterIdx : -1;

  const sipFade = maskTasterIdx >= 0 && typeof bitMaskP === "number" ? clamp(1 - bitMaskP * 1.6, 0, 1) : 1;
  const sipActive =
    typeof sipBottle === "number" &&
    sipBottle >= 0 &&
    sipBottle < cellCount &&
    sipFade > 0.02 &&
    (sipBeamP == null || sipBeamP > 0.01);
  const sipTasterSet = new Set();
  if (sipActive) {
    for (let k = 0; k < 10; k += 1) {
      if (((sipBottle >> (9 - k)) & 1) === 1) sipTasterSet.add(k);
    }
  }

  const halvingActive = typeof halvingStep === "number" && typeof targetBottle === "number" && targetBottle >= 0;
  const hs = halvingActive ? clamp(halvingStep, 0, 10) : 0;
  const doneBits = Math.floor(hs);
  const stepFrac = hs - doneBits;

  const lockActive = typeof targetLockP === "number" && targetLockP > 0.01 && highlightCell >= 0 && highlightCell < cellCount;
  const lockP = lockActive ? clamp(targetLockP, 0, 1) : 0;

  // Halving bounding-box accumulators
  let prevMinR = rows, prevMaxR = -1, prevMinC = cols, prevMaxC = -1, prevCount = 0;
  let nextMinR = rows, nextMaxR = -1, nextMinC = cols, nextMaxC = -1, nextCount = 0;

  const states = cellStates || {};
  const rects = [];
  const pulse = 1 + 0.22 * Math.sin(t * 7);

  for (let i = 0; i < cellCount; i += 1) {
    const row = Math.floor(i / cols);
    const col = i % cols;
    const cx = offsetX + col * cellW + cellW / 2;
    const cy = offsetY + row * cellH + cellH / 2;
    const st = states[i] || states[String(i)] || "default";
    const isHi = i === highlightCell;

    let fill = "#2DD4BF";
    let fillOp = 0.80;
    let rad = r;
    let isWaveWaterCell = false;

    if (halvingActive) {
      let survivesPrev = true;
      for (let b = 0; b < doneBits; b += 1) {
        const bp = 9 - b;
        if (((i >> bp) & 1) !== ((targetBottle >> bp) & 1)) {
          survivesPrev = false;
          break;
        }
      }
      if (!survivesPrev) {
        fill = "#1E293B";
        fillOp = 0.14;
      } else {
        if (row < prevMinR) prevMinR = row;
        if (row > prevMaxR) prevMaxR = row;
        if (col < prevMinC) prevMinC = col;
        if (col > prevMaxC) prevMaxC = col;
        prevCount += 1;

        const matchesCur =
          doneBits >= 10 || ((i >> (9 - doneBits)) & 1) === ((targetBottle >> (9 - doneBits)) & 1);
        if (matchesCur) {
          if (row < nextMinR) nextMinR = row;
          if (row > nextMaxR) nextMaxR = row;
          if (col < nextMinC) nextMinC = col;
          if (col > nextMaxC) nextMaxC = col;
          nextCount += 1;

          if (doneBits >= 10 && i === targetBottle) {
            fill = "#F87171";
            fillOp = 1.0;
            rad = r * 1.7 * pulse;
          } else {
            fill = "#2DD4BF";
            fillOp = 0.94;
            rad = r * 1.06;
          }
        } else {
          // Newly ruled-out half on active bit: flash amber (#F59E0B) then fade down to 0.14
          if (stepFrac < 0.55) {
            const flash = clamp(stepFrac / 0.22, 0, 1);
            fill = flash > 0.12 ? "#F59E0B" : "#2DD4BF";
            fillOp = lerp(0.84, 0.96, flash);
            rad = r * lerp(1.0, 1.14, flash);
          } else {
            const fade = clamp((stepFrac - 0.55) / 0.40, 0, 1);
            fill = fade > 0.65 ? "#1E293B" : "#F59E0B";
            fillOp = lerp(0.92, 0.14, fade);
            rad = r * lerp(1.12, 0.92, fade);
          }
        }
      }
    } else if (lockActive) {
      if (isHi) {
        fill = "#EF4444";
        fillOp = 1.0;
        rad = r * 1.75 * pulse;
      } else {
        fill = "#1E293B";
        fillOp = lerp(0.76, 0.20, lockP);
      }
    } else if (maskActive) {
      const bitOn = ((i >> maskBitPos) & 1) === 1;
      if (bitOn) {
        fill = "#F5C451";
        fillOp = lerp(0.80, 0.98, maskP);
        rad = r * lerp(1.0, 1.18, maskP);
      } else {
        fill = "#1E293B";
        fillOp = lerp(0.80, 0.24, maskP);
      }
    } else if (sweepActive) {
      if (i <= sweptCount) {
        if (row === frontierRow) {
          fill = "#FDE68A";
          fillOp = 1.0;
          rad = r * 1.32;
        } else {
          fill = "#F8FAFC";
          fillOp = 0.92;
          rad = r * 1.08;
        }
      } else {
        fill = "#2DD4BF";
        fillOp = 0.42;
      }
    } else if (isHi || st === "poison" || st === "warn") {
      fill = "#F87171";
      fillOp = 1;
      rad = r * 1.65 * pulse;
    } else if (sipActive && i === sipBottle) {
      fill = "#F5C451";
      fillOp = 1.0;
      rad = r * 1.55 * (1 + 0.12 * Math.sin(t * 7));
    } else if (st === "active" || st === "gold") {
      fill = "#F5C451";
      fillOp = 0.96;
      rad = r * 1.15;
    } else if (st === "good" || st === "safe") {
      fill = "#34D399";
      fillOp = 0.9;
    } else if (st === "dim") {
      fill = "#1E293B";
      fillOp = 0.48;
    } else if (ambientMode === "wave") {
      const wv = 0.5 + 0.5 * Math.sin(t * 2.8 - (row + col) * 0.16);
      fillOp = lerp(0.56, 0.96, wv);
      rad = r * lerp(0.94, 1.12, wv);
      isWaveWaterCell = true;
    } else if (ambientMode === "ripple") {
      const dist = Math.hypot(row - (rows - 1) / 2, col - (cols - 1) / 2);
      const ring = 0.5 + 0.5 * Math.sin(t * 3.8 - dist * 0.42);
      if (ring > 0.84) {
        fill = "#F87171";
        fillOp = lerp(0.65, 0.96, (ring - 0.84) / 0.16);
        rad = r * 1.18;
      } else {
        fillOp = lerp(0.54, 0.86, ring);
      }
    } else if (ambientMode === "breathe") {
      const br = 0.5 + 0.5 * Math.sin(t * 2.3 - row * 0.12);
      fillOp = lerp(0.58, 0.88, br);
    }

    if (cols <= 14 && rows <= 14) {
      const bw = Math.max(6, cellW * 0.78);
      const bh = Math.max(6, cellH * 0.78);
      const rx0 = cx - bw / 2;
      const ry0 = cy - bh / 2;
      if (isWaveWaterCell) {
        const wv = 0.5 + 0.5 * Math.sin(t * 3.1 - (row * 0.65 + col * 0.55));
        const depthFill = wv > 0.52 ? "#0EA5E9" : "#0284C7";
        const depthOp = lerp(0.52, 0.84, wv);
        const phase = t * 4.4 - (row * 0.8 + col * 0.6);
        const wPad = Math.max(3, bw * 0.12);
        const wx0 = rx0 + wPad;
        const wx1 = rx0 + bw - wPad;
        const wSpan = Math.max(4, wx1 - wx0);
        const makeWave = (yCenter, amp, phOff) => {
          const pts = [];
          const segs = 6;
          for (let s = 0; s <= segs; s += 1) {
            const u = s / segs;
            const px = wx0 + u * wSpan;
            const py = yCenter + Math.sin(u * Math.PI * 2 + phase + phOff) * amp;
            pts.push(`${s === 0 ? "M" : "L"}${px.toFixed(1)},${py.toFixed(1)}`);
          }
          return pts.join(" ");
        };
        const amp = Math.min(3.4, bh * 0.085);
        const wave1 = makeWave(ry0 + bh * 0.36, amp, 0);
        const wave2 = makeWave(ry0 + bh * 0.66, amp * 0.85, 1.8);
        rects.push(`
          <g data-wave-cell="${i}">
            <rect x="${rx0.toFixed(1)}" y="${ry0.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="6"
              fill="${depthFill}" fill-opacity="${depthOp.toFixed(2)}"
              stroke="rgba(125, 211, 252, 0.52)" stroke-width="1.2"
              style="filter:drop-shadow(0 0 6px rgba(14, 165, 233, 0.35));" />
            <path d="${wave1}" fill="none" stroke="#E0F2FE" stroke-width="1.9" stroke-linecap="round" opacity="0.86" />
            <path d="${wave2}" fill="none" stroke="#7DD3FC" stroke-width="1.4" stroke-linecap="round" opacity="0.58" />
          </g>
        `);
      } else if (ambientMode === "wave" && (st === "gold" || st === "active")) {
        rects.push(`
          <g>
            <rect x="${rx0.toFixed(1)}" y="${ry0.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="6"
              fill="${fill}" fill-opacity="${fillOp.toFixed(2)}"
              stroke="rgba(254, 240, 138, 0.55)" stroke-width="1.2" />
            <line x1="${(rx0 + 4).toFixed(1)}" y1="${(ry0 + 2.2).toFixed(1)}" x2="${(rx0 + bw - 4).toFixed(1)}" y2="${(ry0 + 2.2).toFixed(1)}"
              stroke="rgba(255, 255, 255, 0.42)" stroke-width="1.6" stroke-linecap="round" />
          </g>
        `);
      } else {
        rects.push(
          `<rect x="${rx0.toFixed(1)}" y="${ry0.toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" rx="5" fill="${fill}" fill-opacity="${fillOp.toFixed(2)}" />`
        );
      }
    } else {
      rects.push(
        `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad.toFixed(2)}" fill="${fill}" fill-opacity="${fillOp.toFixed(2)}" />`
      );
    }
  }

  // Deterministic taster row geometry so overlay SVG beams align pixel-perfectly
  const shown = tasterCount > 0 ? Math.min(12, Math.max(1, Math.round(tasterCount))) : 0;
  const rowPadX = 14;
  const rowGap = 6;
  const availRowW = Math.max(60, gridAreaW - rowPadX * 2);
  const itemW = shown > 0 ? Math.min(54, Math.floor((availRowW - rowGap * (shown - 1)) / shown)) : 0;
  const totalRowW = shown > 0 ? itemW * shown + rowGap * (shown - 1) : 0;
  const rowStartX = (gridAreaW - totalRowW) / 2;
  const tasterCenterX = (k) => rowStartX + k * (itemW + rowGap) + itemW / 2;

  const activeSet = new Set(activeTasters || []);
  const sickSet = new Set(sickTasters || []);
  const showBinaryBits = sickSet.size > 0 || halvingActive;
  let tasterRowHtml = "";
  if (shown > 0) {
    const items = [];
    const itemH = hasRichTasterRow ? (compact ? 64 : 72) : (compact ? 50 : 56);
    for (let k = 0; k < shown; k += 1) {
      const isSick = sickSet.has(k);
      const isSipTarget = sipActive && sipTasterSet.has(k);
      const isMaskTarget = maskActive && k === maskTasterIdx;
      const isHalvingCursor = halvingActive && doneBits < 10 && k === doneBits;
      const isAct = activeSet.has(k) || isSipTarget || isMaskTarget;
      const isDimmedOutro = typeof dimTastersFrom === "number" && k + 1 >= dimTastersFrom;

      const bg = isSick
        ? "rgba(248, 113, 113, 0.24)"
        : isAct
          ? "rgba(245, 196, 81, 0.22)"
          : showBinaryBits
            ? "rgba(30, 41, 59, 0.65)"
            : "rgba(45, 212, 191, 0.14)";
      const border = isHalvingCursor
        ? "#FFFFFF"
        : isSipTarget || isMaskTarget
          ? "#F5C451"
          : isSick
            ? "#F87171"
            : isAct
              ? "#F5C451"
              : showBinaryBits
                ? "rgba(148, 163, 184, 0.35)"
                : "rgba(45, 212, 191, 0.48)";
      const boxShadow = isHalvingCursor
        ? "0 0 18px rgba(255, 255, 255, 0.72), inset 0 0 8px rgba(255, 255, 255, 0.22)"
        : isSipTarget || isMaskTarget
          ? "0 0 16px rgba(245, 196, 81, 0.65)"
          : "none";
      const fg = isSick
        ? "#FCA5A5"
        : isAct
          ? "#FDE68A"
          : showBinaryBits
            ? "#94A3B8"
            : "#5EEAD4";
      const bitWeight = k < 10 ? String(1 << (9 - k)) : "";
      const mainLabel = showBinaryBits ? (isSick ? "1" : "0") : String(k + 1);
      const badgeColor = isSick ? "#F87171" : "#2DD4BF";

      items.push(`
        <div style="
          width:${itemW}px;
          flex:0 0 ${itemW}px;
          height:${itemH}px;
          border-radius:11px;
          background:${bg};
          border:${isHalvingCursor || isSipTarget || isMaskTarget ? "2px" : "1.5px"} solid ${border};
          box-shadow:${boxShadow};
          opacity:${isDimmedOutro ? "0.24" : "1"};
          display:flex;
          flex-direction:column;
          align-items:center;
          justify-content:center;
          gap:2px;
        ">
          ${renderTasterAvatar(isSick, fg)}
          ${
            showBinaryBits
              ? `<span class="tabular-nums" style="
                  padding:0 6px;
                  border-radius:5px;
                  background:${isSick ? "rgba(248, 113, 113, 0.22)" : "rgba(45, 212, 191, 0.14)"};
                  font-family:var(--font-mono);
                  font-size:15px;
                  font-weight:700;
                  line-height:1.25;
                  color:${badgeColor};
                ">${mainLabel}</span>`
              : `<span class="tabular-nums" style="font-family:var(--font-mono);font-size:14px;font-weight:700;line-height:1.1;color:${fg};">${mainLabel}</span>`
          }
          ${
            showBitWeights && bitWeight
              ? `<span class="tabular-nums" style="font-family:var(--font-mono);font-size:11px;font-weight:700;line-height:1.05;color:${isAct ? "#FDE68A" : "#94A3B8"};">${bitWeight}</span>`
              : ""
          }
        </div>
      `);
    }
    tasterRowHtml = `
      <div style="
        height:${tasterRowH}px;
        display:flex;
        align-items:center;
        justify-content:center;
        gap:${rowGap}px;
        padding:0 ${rowPadX}px;
        border-bottom:1px solid rgba(148, 163, 184, 0.12);
        position:relative;
        z-index:2;
      ">${items.join("")}</div>
    `;
  }

  // Build full-card overlay SVG elements (scanline, gold sip-beams, halving white box, target lock rings)
  const overlaySvgParts = [];

  // 1. Sweep frontier scanline
  if (sweepActive && sweepProgress < 0.995 && frontierRow >= 0 && frontierRow < rows) {
    const sy = tasterRowH + offsetY + frontierRow * cellH;
    overlaySvgParts.push(`
      <rect
        x="${(offsetX - 4).toFixed(1)}"
        y="${(sy - 2).toFixed(1)}"
        width="${(cols * cellW + 8).toFixed(1)}"
        height="${(cellH + 4).toFixed(1)}"
        rx="4"
        fill="rgba(253, 230, 138, 0.22)"
        stroke="rgba(254, 240, 138, 0.65)"
        stroke-width="1.2"
      />
    `);
  }

  // 2. Gold bottle highlight + animated gold SVG sip-beams up to active tasters
  if (sipActive) {
    const sRow = Math.floor(sipBottle / cols);
    const sCol = sipBottle % cols;
    const bx = offsetX + sCol * cellW + cellW / 2;
    const by = tasterRowH + offsetY + sRow * cellH + cellH / 2;
    const boxSize = Math.max(cellW, cellH) + 8;
    const bp = easeOutCubic(clamp(sipBeamP ?? 1, 0, 1));
    const ty = Math.max(12, tasterRowH - 6);

    for (const tIdx of sipTasterSet) {
      if (tIdx >= shown) continue;
      const tx = tasterCenterX(tIdx);
      const curX = lerp(bx, tx, bp);
      const curY = lerp(by, ty, bp);
      overlaySvgParts.push(`
        <g opacity="${sipFade.toFixed(3)}">
          <line x1="${bx.toFixed(1)}" y1="${by.toFixed(1)}" x2="${curX.toFixed(1)}" y2="${curY.toFixed(1)}"
            stroke="rgba(245, 196, 81, 0.34)" stroke-width="6.5" stroke-linecap="round" />
          <line x1="${bx.toFixed(1)}" y1="${by.toFixed(1)}" x2="${curX.toFixed(1)}" y2="${curY.toFixed(1)}"
            stroke="#F5C451" stroke-width="2.3" stroke-linecap="round" />
          <circle cx="${curX.toFixed(1)}" cy="${curY.toFixed(1)}" r="4.2" fill="#FEF08A" />
        </g>
      `);
    }

    const tagX = clamp(bx + 14, 14, gridAreaW - 86);
    const tagY = clamp(by - 12, tasterRowH + 8, height - 30);
    overlaySvgParts.push(`
      <g opacity="${sipFade.toFixed(3)}">
        <rect
          x="${(bx - boxSize / 2).toFixed(1)}"
          y="${(by - boxSize / 2).toFixed(1)}"
          width="${boxSize.toFixed(1)}"
          height="${boxSize.toFixed(1)}"
          rx="5"
          fill="rgba(245, 196, 81, 0.24)"
          stroke="#F5C451"
          stroke-width="2.4"
        />
        <rect x="${tagX.toFixed(1)}" y="${tagY.toFixed(1)}" width="68" height="24" rx="7"
          fill="rgba(7, 11, 18, 0.92)" stroke="#F5C451" stroke-width="1.4" />
        <text x="${(tagX + 34).toFixed(1)}" y="${(tagY + 16.5).toFixed(1)}" text-anchor="middle"
          fill="#FDE68A" font-family="var(--font-mono)" font-size="14" font-weight="700">#${sipBottle}</text>
      </g>
    `);
  }

  // 3. Binary halving shrinking white bounding box
  const liveSuspectCount = stepFrac >= 0.45 ? nextCount : prevCount;
  if (halvingActive && prevMaxR >= 0 && nextMaxR >= 0) {
    const boxLerp = doneBits >= 10 ? 1 : easeOutCubic(clamp((stepFrac - 0.30) / 0.50, 0, 1));
    const px1 = offsetX + prevMinC * cellW - 3;
    const py1 = tasterRowH + offsetY + prevMinR * cellH - 3;
    const px2 = offsetX + (prevMaxC + 1) * cellW + 3;
    const py2 = tasterRowH + offsetY + (prevMaxR + 1) * cellH + 3;

    const nx1 = offsetX + nextMinC * cellW - 3;
    const ny1 = tasterRowH + offsetY + nextMinR * cellH - 3;
    const nx2 = offsetX + (nextMaxC + 1) * cellW + 3;
    const ny2 = tasterRowH + offsetY + (nextMaxR + 1) * cellH + 3;

    const bx1 = lerp(px1, nx1, boxLerp);
    const by1 = lerp(py1, ny1, boxLerp);
    const bx2 = lerp(px2, nx2, boxLerp);
    const by2 = lerp(py2, ny2, boxLerp);

    overlaySvgParts.push(`
      <rect
        x="${bx1.toFixed(1)}"
        y="${by1.toFixed(1)}"
        width="${Math.max(8, bx2 - bx1).toFixed(1)}"
        height="${Math.max(8, by2 - by1).toFixed(1)}"
        rx="7"
        fill="none"
        stroke="#FFFFFF"
        stroke-width="2.6"
        style="filter:drop-shadow(0 0 8px rgba(255, 255, 255, 0.50));"
      />
    `);
  }

  // 4. Pulsing concentric crimson target lock-on rings around highlightCell (#683)
  if (lockActive) {
    const hRow = Math.floor(highlightCell / cols);
    const hCol = highlightCell % cols;
    const hx = offsetX + hCol * cellW + cellW / 2;
    const hy = tasterRowH + offsetY + hRow * cellH + cellH / 2;
    const lp = easeOutCubic(lockP);
    const wave1 = 1 + 0.14 * Math.sin(t * 5.2);
    const wave2 = 1 + 0.16 * Math.sin(t * 5.2 - 1.1);
    const r1 = lerp(4, 15, lp) * wave1;
    const r2 = lerp(6, 28, lp) * wave2;
    const r3 = lerp(8, 42, lp) * (1 + 0.10 * Math.sin(t * 5.2 - 2.2));
    const badgeX = clamp(hx + 22, 16, gridAreaW - 88);
    const badgeY = clamp(hy - 34, tasterRowH + 8, height - 34);

    overlaySvgParts.push(`
      <g opacity="${lp.toFixed(3)}">
        <circle cx="${hx.toFixed(1)}" cy="${hy.toFixed(1)}" r="${r3.toFixed(1)}"
          fill="rgba(239, 68, 68, 0.08)" stroke="rgba(248, 113, 113, 0.42)" stroke-width="1.6" />
        <circle cx="${hx.toFixed(1)}" cy="${hy.toFixed(1)}" r="${r2.toFixed(1)}"
          fill="rgba(239, 68, 68, 0.12)" stroke="rgba(248, 113, 113, 0.72)" stroke-width="2.0" />
        <circle cx="${hx.toFixed(1)}" cy="${hy.toFixed(1)}" r="${r1.toFixed(1)}"
          fill="rgba(239, 68, 68, 0.22)" stroke="#EF4444" stroke-width="2.6"
          style="filter:drop-shadow(0 0 10px rgba(239, 68, 68, 0.80));" />
        <rect x="${badgeX.toFixed(1)}" y="${badgeY.toFixed(1)}" width="72" height="26" rx="8"
          fill="rgba(15, 10, 14, 0.94)" stroke="#F87171" stroke-width="1.6" />
        <text x="${(badgeX + 36).toFixed(1)}" y="${(badgeY + 17.5).toFixed(1)}" text-anchor="middle"
          fill="#FCA5A5" font-family="var(--font-mono)" font-size="15" font-weight="700">#${highlightCell}</text>
      </g>
    `);
  }

  // Dynamically update rightCallout with live SUSPECTS + bit prefix during halving
  let effectiveCallout = rightCallout;
  if (hasCallout && halvingActive && rightCallout.liveSuspects) {
    const revealedBits = Math.min(10, Math.floor(hs + 0.55));
    let bitStr = "";
    for (let b = 0; b < 10; b += 1) {
      if (b < revealedBits) {
        bitStr += String((targetBottle >> (9 - b)) & 1);
      } else {
        bitStr += "_";
      }
    }
    effectiveCallout = {
      ...rightCallout,
      bigText: liveSuspectCount === 1 ? "{warn:1}" : liveSuspectCount.toLocaleString("en-US"),
      monoText: `${bitStr}₂`,
    };
  }

  const frameBorder = successBorder
    ? "2.5px solid #2DD4BF"
    : "1px solid rgba(148, 163, 184, 0.22)";
  const frameShadow = successBorder
    ? "0 0 36px rgba(45, 212, 191, 0.30), inset 0 0 24px rgba(45, 212, 191, 0.08)"
    : "0 14px 36px rgba(0, 0, 0, 0.55)";

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${height}px;
        opacity:${op.toFixed(3)};
        display:flex;
        align-items:stretch;
        justify-content:${hasCallout ? "flex-start" : "center"};
        gap:20px;
      "
    >
      <div style="
        position:relative;
        width:${gridAreaW}px;
        height:100%;
        border-radius:22px;
        background:#070B12;
        border:${frameBorder};
        box-shadow:${frameShadow};
        display:flex;
        flex-direction:column;
        overflow:hidden;
      ">
        ${tasterRowHtml}
        <svg width="${gridAreaW}" height="${svgH}" viewBox="0 0 ${gridAreaW} ${svgH}" style="display:block;">
          ${rects.join("")}
        </svg>
        ${
          overlaySvgParts.length > 0
            ? `<svg width="${gridAreaW}" height="${height}" viewBox="0 0 ${gridAreaW} ${height}" style="position:absolute;inset:0;pointer-events:none;z-index:3;">
                ${overlaySvgParts.join("")}
              </svg>`
            : ""
        }
      </div>
      ${hasCallout ? renderHeroCalloutBox(effectiveCallout, t) : ""}
    </div>
  `;
}

/**
 * Realistic OLED-black elevation tower & animated rainwater basin visualizer
 * with dual-sine wave meniscus, rising water interpolation, +1/+2 pop badges,
 * storm raindrops, and leftMax/rightMax dashed sightlines.
 */
export function renderArrayBarsSim({
  id = "array-bars",
  heights = [],
  trappedByCol = [],
  prevTrappedByCol = null,
  stepP = 1,
  showRain = false,
  leftIdx = -1,
  rightIdx = -1,
  leftMax = null,
  rightMax = null,
  rightCallout = null,
  x = 64,
  y = 425,
  width = 952,
  height = 470,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const ep = easeOutCubic(p);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const hasCallout = Boolean(rightCallout);
  const chartW = hasCallout ? width - 332 : width;
  const list = Array.isArray(heights) ? heights : [];
  const water = Array.isArray(trappedByCol) ? trappedByCol : [];
  const prevWater = Array.isArray(prevTrappedByCol) ? prevTrappedByCol : null;
  const rawStepP = clamp(typeof stepP === "number" && Number.isFinite(stepP) ? stepP : 1, 0, 1);
  const sp = easeOutCubic(rawStepP);
  const uid = String(id).replace(/[^a-zA-Z0-9_-]/g, "_");

  const effWater = list.map((_, i) => {
    const targetW = Math.max(0, Number(water[i]) || 0);
    const startW = prevWater ? Math.max(0, Number(prevWater[i]) || 0) : targetW;
    return lerp(startW, targetW, sp);
  });

  const maxH = Math.max(
    1,
    ...list.map((h, i) => {
      const hv = Math.max(0, Number(h) || 0);
      const tw = Math.max(0, Number(water[i]) || 0);
      const pw = prevWater ? Math.max(0, Number(prevWater[i]) || 0) : 0;
      return hv + Math.max(tw, pw, effWater[i] || 0);
    })
  );

  const padL = 28;
  const padR = 28;
  const padT = 48;
  const padB = 58;
  const plotW = Math.max(80, chartW - padL - padR);
  const plotH = Math.max(80, height - padT - padB);
  const slotW = plotW / Math.max(1, list.length);
  const barW = Math.max(12, slotW * 0.86);
  const gapHalf = (slotW - barW) / 2;
  const baseY = padT + plotH;

  // 1. Subtle architectural reference gridlines
  const gridLines = [];
  const gridSteps = Math.min(4, Math.max(2, Math.round(maxH)));
  for (let g = 1; g <= gridSteps; g += 1) {
    const gy = baseY - (g / gridSteps) * plotH;
    gridLines.push(
      `<line x1="${padL}" y1="${gy.toFixed(1)}" x2="${chartW - padR}" y2="${gy.toFixed(1)}" stroke="rgba(148, 163, 184, 0.09)" stroke-width="1" />`
    );
  }

  // 2. Deterministic falling storm raindrops + ground/valley splash ripples when showRain is true
  const rainParts = [];
  if (showRain) {
    const dropCount = 24;
    for (let k = 0; k < dropCount; k += 1) {
      const speed = 1.15 + (k % 5) * 0.19;
      const phase = (((k * 0.371 + t * speed) % 1) + 1) % 1;
      const rx = padL + (((k * 73 + 19) % 100) / 100) * plotW;
      const streakLen = 18 + (k % 4) * 7;
      const ry = padT - 24 + phase * (plotH + 14);
      const dropOp =
        phase < 0.12
          ? (phase / 0.12) * 0.72
          : phase > 0.86
            ? ((1 - phase) / 0.14) * 0.72
            : 0.72;
      rainParts.push(
        `<line data-raindrop="${k}" x1="${rx.toFixed(1)}" y1="${ry.toFixed(1)}" x2="${(rx - 4.2).toFixed(1)}" y2="${(ry + streakLen).toFixed(1)}" stroke="url(#rainGrad-${uid})" stroke-width="${(k % 3 === 0 ? 2.1 : 1.5).toFixed(1)}" stroke-linecap="round" opacity="${dropOp.toFixed(3)}" />`
      );
    }

    // Subtle animated splash ripples in valleys / low ground
    for (let i = 0; i < list.length; i += 1) {
      const h = Math.max(0, Number(list[i]) || 0);
      const leftH = i > 0 ? Math.max(0, Number(list[i - 1]) || 0) : h;
      const rightH = i < list.length - 1 ? Math.max(0, Number(list[i + 1]) || 0) : h;
      const isValley = h === 0 || (h < leftH && h < rightH) || h < Math.min(leftH, rightH);
      if (!isValley) continue;
      const cx = padL + (i + 0.5) * slotW;
      const surfH = h + (effWater[i] || 0);
      const ry = baseY - (surfH / maxH) * plotH * ep - 1.5;
      const rPhase = (((t * 1.65 + i * 0.29) % 1) + 1) % 1;
      const radX = lerp(3, Math.min(18, slotW * 0.32), rPhase);
      const radY = lerp(1.0, 4.2, rPhase);
      const ripOp = (1 - rPhase) * 0.62;
      rainParts.push(
        `<ellipse cx="${cx.toFixed(1)}" cy="${ry.toFixed(1)}" rx="${radX.toFixed(1)}" ry="${radY.toFixed(1)}" fill="none" stroke="#7DD3FC" stroke-width="1.4" opacity="${ripOp.toFixed(3)}" />`
      );
    }
  }

  // 3. Flush wall-to-wall living animated liquid basins (drawn BEFORE towers so edges tuck cleanly behind walls)
  const waterParts = [];
  const waveDy = (px, ampScale) =>
    (Math.sin(px * 0.065 + t * 5.2) * 3.2 + Math.sin(px * 0.14 - t * 3.6) * 1.4) * ampScale;

  for (let i = 0; i < list.length; i += 1) {
    const h = Math.max(0, Number(list[i]) || 0);
    const ew = effWater[i] || 0;
    const bh = (h / maxH) * plotH * ep;
    const wh = (ew / maxH) * plotH * ep;
    if (wh <= 1.0) continue;

    const totalSurf = h + ew;
    const leftTotal =
      i > 0 ? Math.max(0, Number(list[i - 1]) || 0) + (effWater[i - 1] || 0) : 0;
    const rightTotal =
      i < list.length - 1
        ? Math.max(0, Number(list[i + 1]) || 0) + (effWater[i + 1] || 0)
        : 0;
    const flushLeft = i > 0 && leftTotal >= totalSurf - 0.08;
    const flushRight = i < list.length - 1 && rightTotal >= totalSurf - 0.08;

    const x0 = Math.max(padL, padL + i * slotW - (flushLeft ? gapHalf + 0.6 : 0));
    const x1 = Math.min(
      padL + plotW,
      padL + (i + 1) * slotW + (flushRight ? gapHalf + 0.6 : 0)
    );
    const surfY = baseY - bh - wh;
    const bottomY = Math.min(baseY, baseY - bh + 2.5);
    const ampScale = clamp(wh / 16, 0.22, 1);

    const segs = 10;
    const topPts = [];
    const causticPts = [];
    const causticOff = Math.min(wh * 0.44, 24);
    for (let s = 0; s <= segs; s += 1) {
      const px = lerp(x0, x1, s / segs);
      const py = Math.min(bottomY - 1, surfY + waveDy(px, ampScale));
      topPts.push([px, py]);
      if (wh > 14) {
        const cy = Math.min(
          bottomY - 2,
          surfY + causticOff + Math.sin(px * 0.09 - t * 4.1 + 1.1) * 2.1 * ampScale
        );
        causticPts.push([px, cy]);
      }
    }

    const polyD = [
      `M${x0.toFixed(1)},${bottomY.toFixed(1)}`,
      ...topPts.map(([px, py]) => `L${px.toFixed(1)},${py.toFixed(1)}`),
      `L${x1.toFixed(1)},${bottomY.toFixed(1)}`,
      "Z",
    ].join(" ");

    const crestD = topPts
      .map(([px, py], idx) => `${idx === 0 ? "M" : "L"}${px.toFixed(1)},${py.toFixed(1)}`)
      .join(" ");

    const causticSvg =
      causticPts.length > 0
        ? `<path d="${causticPts
            .map(([px, py], idx) => `${idx === 0 ? "M" : "L"}${px.toFixed(1)},${py.toFixed(1)}`)
            .join(" ")}" fill="none" stroke="rgba(186, 230, 253, 0.34)" stroke-width="1.35" stroke-linecap="round" />`
        : "";

    // Rising deterministic micro-bubbles inside deeper water columns
    const bubblesSvg = [];
    if (wh > 18) {
      const bCount = wh > 54 ? 3 : 2;
      for (let b = 0; b < bCount; b += 1) {
        const bPhase = (((t * (0.42 + b * 0.16) + i * 0.31 + b * 0.47) % 1) + 1) % 1;
        const bx =
          padL +
          i * slotW +
          slotW * (0.26 + ((b * 0.27 + (i % 3) * 0.08) % 0.52)) +
          Math.sin(t * 4.5 + b * 2.1 + i) * 2.4;
        const by = lerp(bottomY - 5, surfY + 7, bPhase);
        const br = 1.6 + (b % 2) * 0.9;
        const bOp = (bPhase < 0.15 ? bPhase / 0.15 : bPhase > 0.8 ? (1 - bPhase) / 0.2 : 1) * 0.68;
        bubblesSvg.push(
          `<circle cx="${bx.toFixed(1)}" cy="${by.toFixed(1)}" r="${br.toFixed(1)}" fill="#E0F2FE" opacity="${bOp.toFixed(3)}" />`
        );
      }
    }

    waterParts.push(`
      <g>
        <path data-water-pool="${i}" data-water-height="${ew.toFixed(3)}" d="${polyD}" fill="url(#waterGrad-${uid})" />
        ${causticSvg}
        ${bubblesSvg.join("")}
        <path d="${crestD}" fill="none" stroke="#E0F2FE" stroke-width="2.6" stroke-linecap="round" opacity="0.94"
          style="filter:drop-shadow(0 0 5px rgba(125, 211, 252, 0.65));" />
      </g>
    `);
  }

  // 4. Solid architectural elevation towers + glowing L/R pointer badges
  const towerParts = [];
  const badgeParts = [];
  for (let i = 0; i < list.length; i += 1) {
    const h = Math.max(0, Number(list[i]) || 0);
    const bh = (h / maxH) * plotH * ep;
    const bx = padL + i * slotW + gapHalf;
    const cx = padL + (i + 0.5) * slotW;
    const isL = i === leftIdx;
    const isR = i === rightIdx;

    const fillUrl = isL
      ? `url(#towerLeftGrad-${uid})`
      : isR
        ? `url(#towerRightGrad-${uid})`
        : `url(#towerGrad-${uid})`;
    const strokeCol = isL
      ? "#7DD3FC"
      : isR
        ? "#FDE68A"
        : "rgba(148, 163, 184, 0.34)";
    const towerY = baseY - bh;
    const drawH = Math.max(3, bh);

    towerParts.push(`
      <g>
        <rect
          x="${bx.toFixed(1)}" y="${(baseY - drawH).toFixed(1)}"
          width="${barW.toFixed(1)}" height="${drawH.toFixed(1)}"
          rx="5"
          fill="${fillUrl}"
          stroke="${strokeCol}"
          stroke-width="${isL || isR ? 2.2 : 1.1}"
          ${isL ? 'style="filter:drop-shadow(0 0 10px rgba(56, 189, 248, 0.45));"' : isR ? 'style="filter:drop-shadow(0 0 10px rgba(245, 196, 81, 0.45));"' : ""}
        />
        ${
          bh >= 8
            ? `<line x1="${(bx + 3).toFixed(1)}" y1="${(towerY + 2).toFixed(1)}" x2="${(bx + barW - 3).toFixed(1)}" y2="${(towerY + 2).toFixed(1)}"
                stroke="rgba(226, 232, 240, 0.32)" stroke-width="2" stroke-linecap="round" />
               <rect x="${(bx + 2.5).toFixed(1)}" y="${(towerY + 2.5).toFixed(1)}" width="${Math.max(2, barW - 5).toFixed(1)}" height="${Math.max(2, bh - 5).toFixed(1)}"
                rx="3.5" fill="none" stroke="rgba(255, 255, 255, 0.08)" stroke-width="1" />`
            : ""
        }
      </g>
    `);

    // Pointer pill badges or crisp mono indices
    if (isL || isR) {
      const label = isL && isR ? "L·R" : isL ? "L" : "R";
      const pillW = isL && isR ? 44 : 32;
      const pillFill = isL ? "rgba(14, 165, 233, 0.24)" : "rgba(245, 196, 81, 0.22)";
      const pillStroke = isL ? "#38BDF8" : "#F5C451";
      const textCol = isL ? "#E0F2FE" : "#FEF08A";
      const glowRgba = isL ? "rgba(56, 189, 248, 0.65)" : "rgba(245, 196, 81, 0.65)";
      badgeParts.push(`
        <g data-pointer-badge="${label}" style="filter:drop-shadow(0 0 8px ${glowRgba});">
          <rect x="${(cx - pillW / 2).toFixed(1)}" y="${(baseY + 10).toFixed(1)}" width="${pillW}" height="26" rx="9"
            fill="${pillFill}" stroke="${pillStroke}" stroke-width="1.8" />
          <text x="${cx.toFixed(1)}" y="${(baseY + 28.5).toFixed(1)}" text-anchor="middle"
            fill="${textCol}" font-family="var(--font-mono)" font-size="16" font-weight="800">${label}</text>
        </g>
      `);
    } else {
      badgeParts.push(
        `<text x="${cx.toFixed(1)}" y="${(baseY + 28).toFixed(1)}" text-anchor="middle" fill="#64748B" font-family="var(--font-mono)" font-size="17" font-weight="700">${i}</text>`
      );
    }
  }

  // 5. Horizontal leftMax / rightMax dashed water-level sightlines
  const sightlines = [];
  if (typeof leftMax === "number" && leftMax > 0 && leftIdx >= 0 && leftIdx < list.length) {
    const ly = baseY - (leftMax / maxH) * plotH * ep;
    const lxEnd = Math.max(padL + 22, padL + (leftIdx + 0.5) * slotW);
    sightlines.push(`
      <g data-sightline="left">
        <line x1="${padL}" y1="${ly.toFixed(1)}" x2="${lxEnd.toFixed(1)}" y2="${ly.toFixed(1)}"
          stroke="#38BDF8" stroke-width="2" stroke-dasharray="7 5" opacity="0.86" />
        <circle cx="${lxEnd.toFixed(1)}" cy="${ly.toFixed(1)}" r="4.2" fill="#E0F2FE" stroke="#38BDF8" stroke-width="1.8" />
      </g>
    `);
  }
  if (typeof rightMax === "number" && rightMax > 0 && rightIdx >= 0 && rightIdx < list.length) {
    const ry = baseY - (rightMax / maxH) * plotH * ep;
    const rxStart = Math.min(chartW - padR - 22, padL + (rightIdx + 0.5) * slotW);
    sightlines.push(`
      <g data-sightline="right">
        <line x1="${rxStart.toFixed(1)}" y1="${ry.toFixed(1)}" x2="${chartW - padR}" y2="${ry.toFixed(1)}"
          stroke="#F5C451" stroke-width="2" stroke-dasharray="7 5" opacity="0.86" />
        <circle cx="${rxStart.toFixed(1)}" cy="${ry.toFixed(1)}" r="4.2" fill="#FEF08A" stroke="#F5C451" stroke-width="1.8" />
      </g>
    `);
  }

  // 6. Floating +1 / +2 cyan pop badges whenever water rises in a column
  const popParts = [];
  if (prevWater && rawStepP > 0.05) {
    for (let i = 0; i < list.length; i += 1) {
      const targetW = Math.max(0, Number(water[i]) || 0);
      const startW = Math.max(0, Number(prevWater[i]) || 0);
      if (targetW <= startW) continue;
      const deltaW = targetW - startW;
      const deltaLabel = Number.isInteger(deltaW) ? `+${deltaW}` : `+${deltaW.toFixed(1)}`;
      const h = Math.max(0, Number(list[i]) || 0);
      const bh = (h / maxH) * plotH * ep;
      const wh = ((effWater[i] || 0) / maxH) * plotH * ep;
      const surfY = baseY - bh - wh;
      const cx = padL + (i + 0.5) * slotW;
      const dy = lerp(12, -16, sp);
      const popOp =
        rawStepP < 0.72
          ? clamp((rawStepP - 0.05) / 0.18, 0, 1)
          : clamp((1 - rawStepP) / 0.28, 0, 1);
      if (popOp <= 0.01) continue;
      const py = Math.max(padT + 14, surfY - 10 + dy);
      popParts.push(`
        <g data-water-pop="${i}" opacity="${popOp.toFixed(3)}" style="filter:drop-shadow(0 0 8px rgba(56, 189, 248, 0.78));">
          <rect x="${(cx - 21).toFixed(1)}" y="${(py - 16).toFixed(1)}" width="42" height="24" rx="10"
            fill="rgba(7, 18, 30, 0.92)" stroke="#38BDF8" stroke-width="1.6" />
          <text x="${cx.toFixed(1)}" y="${(py + 1.5).toFixed(1)}" text-anchor="middle"
            fill="#E0F2FE" font-family="var(--font-mono)" font-size="16" font-weight="800">${deltaLabel}</text>
        </g>
      `);
    }
  }

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${height}px;
        opacity:${op.toFixed(3)};
        display:flex;
        align-items:stretch;
        gap:20px;
      "
    >
      <div style="
        width:${chartW}px;
        height:100%;
        border-radius:20px;
        background:linear-gradient(180deg, #080E18 0%, #050911 100%);
        border:1px solid rgba(148, 163, 184, 0.22);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.55);
        position:relative;
        overflow:hidden;
      ">
        ${
          leftMax != null || rightMax != null
            ? `<div class="tabular-nums" style="
                position:absolute;
                top:12px;
                left:22px;
                right:22px;
                display:flex;
                justify-content:space-between;
                font-family:var(--font-mono);
                font-size:20px;
                font-weight:700;
                z-index:2;
              ">
                <span style="color:#38BDF8;">${leftMax != null ? `left_max = ${leftMax}` : ""}</span>
                <span style="color:#F5C451;">${rightMax != null ? `right_max = ${rightMax}` : ""}</span>
              </div>`
            : ""
        }
        <svg width="${chartW}" height="${height}" viewBox="0 0 ${chartW} ${height}" style="display:block;">
          <defs>
            <linearGradient id="towerGrad-${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#334155" />
              <stop offset="100%" stop-color="#1E293B" />
            </linearGradient>
            <linearGradient id="towerLeftGrad-${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#38BDF8" />
              <stop offset="100%" stop-color="#0369A1" />
            </linearGradient>
            <linearGradient id="towerRightGrad-${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#F5C451" />
              <stop offset="100%" stop-color="#B45309" />
            </linearGradient>
            <linearGradient id="waterGrad-${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#7DD3FC" stop-opacity="0.88" />
              <stop offset="28%" stop-color="#38BDF8" stop-opacity="0.84" />
              <stop offset="66%" stop-color="#0EA5E9" stop-opacity="0.88" />
              <stop offset="100%" stop-color="#0284C7" stop-opacity="0.92" />
            </linearGradient>
            <linearGradient id="rainGrad-${uid}" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.0" />
              <stop offset="65%" stop-color="#38BDF8" stop-opacity="0.72" />
              <stop offset="100%" stop-color="#E0F2FE" stop-opacity="0.95" />
            </linearGradient>
          </defs>
          ${gridLines.join("")}
          ${rainParts.join("")}
          ${waterParts.join("")}
          ${towerParts.join("")}
          <line x1="${padL}" y1="${baseY}" x2="${chartW - padR}" y2="${baseY}" stroke="rgba(148,163,184,0.38)" stroke-width="2" />
          ${sightlines.join("")}
          ${badgeParts.join("")}
          ${popParts.join("")}
        </svg>
      </div>
      ${hasCallout ? renderHeroCalloutBox(rightCallout, t) : ""}
    </div>
  `;
}

/**
 * Single centered editorial serif (or sans) synced phrase line
 * with {warn:...}, {gold:...}, {good:...}, {alt:...} keyword highlight.
 * Placed at y ≈ 1340 when code is hidden, shifting cleanly to y ≈ 940 when code card slides in.
 */
export function renderSyncedPhraseCaption({
  id = "synced-caption",
  text = "",
  badge = "",
  font = "serif",
  fontSize = 34,
  y = 940,
  x = 64,
  width = 952,
  height = 68,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.8, 0, 1));
  const dy = lerp(8, 0, easeOutCubic(p));
  const fontFamily = font === "sans" ? "var(--font-sans)" : "var(--font-serif)";

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${height}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        align-items:center;
        justify-content:center;
        gap:14px;
        text-align:center;
        overflow:hidden;
      "
    >
      ${
        badge
          ? `<span style="
              padding:6px 16px;
              border-radius:999px;
              background:rgba(45, 212, 191, 0.16);
              border:1.5px solid rgba(45, 212, 191, 0.62);
              color:#2DD4BF;
              font-family:var(--font-sans);
              font-size:21px;
              font-weight:700;
              white-space:nowrap;
            ">${richTextHTML(badge)}</span>`
          : ""
      }
      <div style="
        font-family:${fontFamily};
        font-size:${fontSize}px;
        font-weight:${font === "sans" ? 700 : 400};
        line-height:1.2;
        color:#FFFFFF;
        max-width:${badge ? width - 160 : width}px;
      ">${richTextHTML(text)}</div>
    </div>
  `;
}

const PY_KEYWORDS = new Set([
  "def", "return", "for", "in", "if", "else", "elif", "while", "and", "or",
  "not", "range", "len", "int", "bin", "sum", "max", "min", "True", "False", "None",
]);

function highlightPythonLine(rawLine, revealMap) {
  let line = String(rawLine ?? "");
  const tokens = [];
  let idx = 0;

  // Replace revealMap entries first with sentinel markers so syntax highlighter won't split them
  const mapEntries = Object.entries(revealMap || {});
  for (const [placeholder, revealedVal] of mapEntries) {
    if (!placeholder) continue;
    const isRevealed = revealedVal !== null && revealedVal !== undefined && revealedVal !== false && revealedVal !== "?";
    while (line.includes(placeholder)) {
      const marker = `\u0001TOK${idx}\u0002`;
      idx += 1;
      if (isRevealed) {
        tokens.push([
          marker,
          `<span style="padding:1px 8px;border-radius:6px;background:rgba(245,196,81,0.24);border:1px solid #F5C451;color:#FDE68A;font-weight:700;">${esc(revealedVal)}</span>`,
        ]);
      } else {
        tokens.push([
          marker,
          `<span style="padding:1px 9px;border-radius:6px;background:rgba(248,113,113,0.22);border:1px solid #F87171;color:#FCA5A5;font-weight:700;">?</span>`,
        ]);
      }
      line = line.replace(placeholder, marker);
    }
  }

  // Split inline comment
  const hashPos = line.indexOf("#");
  const codePart = hashPos >= 0 ? line.slice(0, hashPos) : line;
  const commentPart = hashPos >= 0 ? line.slice(hashPos) : "";

  let html = esc(codePart).replace(
    /\b([A-Za-z_][A-Za-z0-9_]*|\d+)\b/g,
    (m) => {
      if (PY_KEYWORDS.has(m)) {
        return `<span style="color:#38BDF8;font-weight:700;">${m}</span>`;
      }
      if (/^\d+$/.test(m)) {
        return `<span style="color:#F5C451;">${m}</span>`;
      }
      return m;
    }
  );

  if (commentPart) {
    html += `<span style="color:#64748B;font-style:italic;">${esc(commentPart)}</span>`;
  }

  for (const [marker, replacement] of tokens) {
    html = html.split(esc(marker)).join(replacement);
  }
  return html;
}

/**
 * Sleek #0B121B code card (y = 1018..1453) with line numbers, syntax highlighting,
 * left cyan/blue active-block accent bar, live variable strip, and mystery "?" unmasking.
 */
export function renderMysteryCodePanel({
  id = "mystery-code",
  lines = [],
  activeLines = [],
  revealMap = {},
  vars = {},
  title = "solution.py",
  y = 1018,
  x = 64,
  width = 952,
  height = 435,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(18, 0, easeOutCubic(p));
  const activeSet = new Set(activeLines || []);
  const codeLines = Array.isArray(lines) ? lines : [];

  const varEntries = Object.entries(vars || {});
  const varsHtml = varEntries
    .map(
      ([k, v]) => `<span class="tabular-nums" style="
        padding:3px 10px;
        border-radius:8px;
        background:rgba(56, 189, 248, 0.14);
        border:1px solid rgba(56, 189, 248, 0.35);
        font-family:var(--font-mono);
        font-size:17px;
        color:#7DD3FC;
      ">${esc(k)}=<strong style="color:#FFFFFF;">${esc(v)}</strong></span>`
    )
    .join("");

  const fontSize = codeLines.length > 10 ? 20 : codeLines.length > 8 ? 22 : 24;
  const lineH = codeLines.length > 10 ? 31 : codeLines.length > 8 ? 34 : 38;

  const linesHtml = codeLines
    .map((ln, idx) => {
      const lineNo = idx + 1;
      const isAct = activeSet.has(lineNo) || activeSet.has(idx);
      return `
        <div style="
          display:flex;
          align-items:center;
          gap:16px;
          padding:0 16px 0 12px;
          height:${lineH}px;
          background:${isAct ? "rgba(56, 189, 248, 0.13)" : "transparent"};
          border-left:${isAct ? "4px solid #38BDF8" : "4px solid transparent"};
          font-family:var(--font-mono);
          font-size:${fontSize}px;
          line-height:1;
          white-space:pre;
        ">
          <span class="tabular-nums" style="
            width:28px;
            text-align:right;
            color:${isAct ? "#38BDF8" : "#475569"};
            font-size:${Math.max(15, fontSize - 4)}px;
            user-select:none;
          ">${lineNo}</span>
          <span style="color:#E2E8F0;">${highlightPythonLine(ln, revealMap)}</span>
        </div>
      `;
    })
    .join("");

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${height}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        border-radius:20px;
        background:#0B121B;
        border:1.5px solid rgba(148, 163, 184, 0.24);
        box-shadow:0 18px 44px rgba(0, 0, 0, 0.65);
        display:flex;
        flex-direction:column;
        overflow:hidden;
      "
    >
      <!-- Header bar -->
      <div style="
        height:46px;
        padding:0 18px;
        background:rgba(15, 23, 42, 0.9);
        border-bottom:1px solid rgba(148, 163, 184, 0.16);
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:12px;
      ">
        <div style="display:flex;align-items:center;gap:10px;">
          <span style="width:11px;height:11px;border-radius:50%;background:#EF4444;display:inline-block;"></span>
          <span style="width:11px;height:11px;border-radius:50%;background:#F59E0B;display:inline-block;"></span>
          <span style="width:11px;height:11px;border-radius:50%;background:#10B981;display:inline-block;"></span>
          <span style="margin-left:8px;font-family:var(--font-mono);font-size:18px;color:#94A3B8;">${esc(title)}</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;">
          ${varsHtml}
        </div>
      </div>

      <!-- Code body -->
      <div style="
        flex:1;
        padding:10px 0;
        display:flex;
        flex-direction:column;
        justify-content:center;
      ">
        ${linesHtml}
      </div>
    </div>
  `;
}
