/**
 * Interview Videos v2 — Host-Free @algomindapp Coding Stage Components
 * Pure jet-black archetype (NO host, full vertical real estate y = 170..1490).
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random(). Zero CDNs.
 */

import {
  clamp,
  easeOutCubic,
  lerp,
  richTextHTML,
  spring,
} from "../core.js";

const SAFE_X_MIN = 64;
const SAFE_X_MAX = 930;
const SAFE_WIDTH = SAFE_X_MAX - SAFE_X_MIN; // 866px

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

/**
 * Bold crisp sans title + muted 1-line constraint subtitle for Coding episodes.
 */
export function renderAlgoHeader({
  title = "Trapping Rain Water",
  subtitle = "LeetCode #42 · Hard · 12 Elevation Bars",
  y = 185,
  enterP = 1,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const sp = spring(p, 7.0, 11.2);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const ty = (1 - sp) * 20;
  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);

  return `
    <div
      class="cs-algo-header"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;transform:translate3d(0,${ty.toFixed(2)}px,0);opacity:${op.toFixed(3)};"
    >
      <h1 class="font-sans" style="margin:0;font-size:64px;font-weight:700;line-height:1.08;letter-spacing:-0.025em;color:#F8FAFC;">${richTextHTML(title)}</h1>
      ${
        subtitle
          ? `<div class="font-sans" style="margin-top:10px;font-size:32px;font-weight:400;line-height:1.25;color:#94A3B8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${richTextHTML(subtitle)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Compact side-by-side TIME / SPACE complexity pills directly under the title.
 * Supports smooth glow burst (`morphGlow` 0..1) when upgrading `O(n²)` -> `O(n)`.
 */
export function renderComplexityPills({
  timeText = "TIME O(n)",
  spaceText = "SPACE O(1)",
  timeTone = "alt",
  spaceTone = "alt",
  y = 296,
  enterP = 1,
  morphGlow = 0,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const sp = spring(p, 7.0, 11.5);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const ty = (1 - sp) * 14;
  const g = clamp(morphGlow, 0, 1);
  const burst = Math.sin(g * Math.PI);
  const morphScale = 1 + 0.065 * burst;

  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);

  const pillClass = (tone) => {
    if (tone === "good") return "pill--good";
    if (tone === "warn") return "pill--warn";
    if (tone === "gold" || tone === "primary") return "pill--primary";
    if (tone === "muted") return "pill--muted";
    return "pill--alt";
  };

  const extraShadow =
    burst > 0.01
      ? `box-shadow:0 0 ${(26 + burst * 34).toFixed(1)}px rgba(52,211,153,${(0.35 + burst * 0.45).toFixed(3)});`
      : "";

  return `
    <div
      class="cs-complexity-pills"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;display:flex;align-items:center;gap:14px;transform:translate3d(0,${ty.toFixed(2)}px,0);opacity:${op.toFixed(3)};"
    >
      <span
        class="pill ${pillClass(timeTone)} font-mono tabular-nums"
        style="font-size:34px;padding:12px 24px;transform:scale(${morphScale.toFixed(4)});${extraShadow}"
      >${esc(timeText)}</span>
      <span
        class="pill ${pillClass(spaceTone)} font-mono tabular-nums"
        style="font-size:34px;padding:12px 24px;transform:scale(${(1 + 0.04 * burst).toFixed(4)});${extraShadow}"
      >${esc(spaceText)}</span>
    </div>
  `;
}

/**
 * Crisp SVG Trapping Rain Water elevation simulation for
 * `[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]`.
 * Features rounded slate-steel bars, glowing translucent cyan water pockets
 * with animated surface wave shimmer, deterministic diagonal rain streaks,
 * moving L (cyan) & R (coral) pointer tags, horizontal dashed l_max / r_max
 * ceiling lines, brute-force scan spotlight, and live tabular water counter.
 */
export function renderElevationWaterSim({
  heights = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],
  trappedByCol = [],
  leftIdx = -1,
  rightIdx = -1,
  leftMax = 0,
  rightMax = 0,
  totalWater = 0,
  scanIdx = -1,
  rainP = 0,
  waterMaskP = 1,
  y = 368,
  width = 920,
  height = 430,
  t = 0,
} = {}) {
  const arr =
    Array.isArray(heights) && heights.length > 0
      ? heights
      : [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1];
  const n = arr.length;
  const maxH = Math.max(3, ...arr.map((v) => Number(v) || 0));

  const left = Math.max(SAFE_X_MIN, Math.round((1080 - width) / 2));
  const padL = 56;
  const padR = 34;
  const padT = 84;
  const padB = 86;
  const plotW = Math.max(120, width - padL - padR);
  const plotH = Math.max(120, height - padT - padB);
  const baseY = padT + plotH;

  const colW = plotW / n;
  const barGap = Math.max(6, Math.min(11, colW * 0.14));
  const barW = colW - barGap;
  const unitH = plotH / (maxH + 0.35);

  const colCenterX = (idx) => padL + (idx + 0.5) * colW;
  const colLeftX = (idx) => padL + idx * colW + barGap * 0.5;
  const levelY = (hVal) => baseY - hVal * unitH;

  const uid = `ew_${Math.round(y)}_${Math.round(width)}`;
  const maskReveal = clamp(waterMaskP, 0, 1);
  const isMasked = maskReveal < 0.5;

  // Horizontal unit gridlines
  let gridSvg = "";
  for (let h = 0; h <= maxH; h += 1) {
    const gy = levelY(h);
    const isFloor = h === 0;
    gridSvg += `
      <line
        x1="${padL - 8}"
        y1="${gy.toFixed(1)}"
        x2="${padL + plotW + 6}"
        y2="${gy.toFixed(1)}"
        stroke="${isFloor ? "rgba(148,163,184,0.48)" : "rgba(148,163,184,0.12)"}"
        stroke-width="${isFloor ? "2" : "1.1"}"
        ${isFloor ? "" : 'stroke-dasharray="4 7"'}
      />
      <text
        x="${padL - 18}"
        y="${(gy + 7).toFixed(1)}"
        text-anchor="end"
        fill="${isFloor ? "#CBD5E1" : "#64748B"}"
        font-family="var(--font-mono)"
        font-size="26"
        font-weight="700"
        style="font-variant-numeric:tabular-nums;"
      >${h}</text>
    `;
  }

  // Deterministic diagonal raindrop streaks during hook (rainP > 0)
  let rainSvg = "";
  const rp = clamp(rainP, 0, 1);
  if (rp > 0.01) {
    const dropCount = 28;
    let streaks = "";
    for (let i = 0; i < dropCount; i += 1) {
      // Pure deterministic phase from index & time t
      const seedX = ((i * 73 + 19) % 100) / 100;
      const speed = 1.35 + ((i * 29) % 10) * 0.07;
      const phase = (((i * 0.37) + t * speed) % 1 + 1) % 1;
      const rx = padL + seedX * plotW;
      const ry = padT - 18 + phase * (plotH + 14);
      const len = 18 + (i % 3) * 7;
      const dropOp = Math.sin(phase * Math.PI) * 0.62 * rp;
      streaks += `<line x1="${rx.toFixed(1)}" y1="${ry.toFixed(1)}" x2="${(rx - len * 0.32).toFixed(1)}" y2="${(ry + len).toFixed(1)}" stroke="#38BDF8" stroke-width="2.1" stroke-linecap="round" opacity="${dropOp.toFixed(3)}" />`;
    }
    rainSvg = `<g clip-path="url(#${uid}_plotclip)">${streaks}</g>`;
  }

  // Brute-force scan spotlight (scanIdx >= 0)
  let scanSvg = "";
  if (typeof scanIdx === "number" && scanIdx >= 0 && scanIdx < n) {
    const sx = colLeftX(scanIdx) - 3;
    const sw = barW + 6;
    const cx = colCenterX(scanIdx);
    const pulse = 0.5 + 0.5 * Math.sin(t * 6.0);
    scanSvg = `
      <g>
        <rect
          x="${sx.toFixed(1)}"
          y="${padT}"
          width="${sw.toFixed(1)}"
          height="${plotH}"
          rx="8"
          fill="rgba(248, 113, 113, ${(0.12 + 0.08 * pulse).toFixed(3)})"
          stroke="rgba(248, 113, 113, 0.72)"
          stroke-width="1.8"
          stroke-dasharray="6 5"
        />
        <!-- Left & right redundant scan arrows -->
        <line x1="${(cx - 14).toFixed(1)}" y1="${(padT + 22).toFixed(1)}" x2="${(padL + 10).toFixed(1)}" y2="${(padT + 22).toFixed(1)}" stroke="#F87171" stroke-width="2.4" stroke-linecap="round" opacity="0.82" />
        <polygon points="${(padL + 6).toFixed(1)},${(padT + 22).toFixed(1)} ${(padL + 17).toFixed(1)},${(padT + 16).toFixed(1)} ${(padL + 17).toFixed(1)},${(padT + 28).toFixed(1)}" fill="#F87171" opacity="0.82" />
        <line x1="${(cx + 14).toFixed(1)}" y1="${(padT + 22).toFixed(1)}" x2="${(padL + plotW - 10).toFixed(1)}" y2="${(padT + 22).toFixed(1)}" stroke="#F87171" stroke-width="2.4" stroke-linecap="round" opacity="0.82" />
        <polygon points="${(padL + plotW - 6).toFixed(1)},${(padT + 22).toFixed(1)} ${(padL + plotW - 17).toFixed(1)},${(padT + 16).toFixed(1)} ${(padL + plotW - 17).toFixed(1)},${(padT + 28).toFixed(1)}" fill="#F87171" opacity="0.82" />
        <text x="${cx.toFixed(1)}" y="${(padT + 14).toFixed(1)}" text-anchor="middle" fill="#FCA5A5" font-family="var(--font-mono)" font-size="18" font-weight="700">SCAN i=${Math.round(scanIdx)}</text>
      </g>
    `;
  }

  // Water pockets + Elevation bars + Index ticks
  let waterSvg = "";
  let barsSvg = "";
  let indicesSvg = "";

  for (let i = 0; i < n; i += 1) {
    const hVal = Math.max(0, Number(arr[i]) || 0);
    const wVal = Math.max(0, Number(trappedByCol[i]) || 0);
    const bx = colLeftX(i);
    const cx = colCenterX(i);
    const barTopY = levelY(hVal);
    const barH = hVal * unitH;

    // Translucent cyan water pocket atop bar i with animated wave surface
    if (wVal > 0.005) {
      const waterTopY = levelY(hVal + wVal);
      const waterBotY = barTopY + 2;
      const waterOp = lerp(0.32, 0.94, maskReveal);
      const segs = 6;
      let wavePath = `M ${bx.toFixed(1)} ${waterBotY.toFixed(1)}`;
      for (let s = 0; s <= segs; s += 1) {
        const frac = s / segs;
        const wx = bx + frac * barW;
        const shimmer = Math.sin(t * 4.0 + wx * 0.055 + i * 0.7) * 2.6;
        wavePath += ` L ${wx.toFixed(1)} ${(waterTopY + shimmer).toFixed(2)}`;
      }
      wavePath += ` L ${(bx + barW).toFixed(1)} ${waterBotY.toFixed(1)} Z`;

      // Specular top crest line
      let crestPath = "";
      for (let s = 0; s <= segs; s += 1) {
        const frac = s / segs;
        const wx = bx + frac * barW;
        const shimmer = Math.sin(t * 4.0 + wx * 0.055 + i * 0.7) * 2.6;
        crestPath += `${s === 0 ? "M" : "L"} ${wx.toFixed(1)} ${(waterTopY + shimmer).toFixed(2)} `;
      }

      // Subtle unit markers inside water pocket
      let unitMarks = "";
      const wholeUnits = Math.floor(wVal + 0.01);
      for (let u = 1; u < wholeUnits; u += 1) {
        const uy = levelY(hVal + u);
        unitMarks += `<line x1="${(bx + 4).toFixed(1)}" y1="${uy.toFixed(1)}" x2="${(bx + barW - 4).toFixed(1)}" y2="${uy.toFixed(1)}" stroke="rgba(224,242,254,0.32)" stroke-width="1" stroke-dasharray="3 4" />`;
      }

      waterSvg += `
        <g opacity="${waterOp.toFixed(3)}">
          <path d="${wavePath}" fill="url(#${uid}_water)" />
          <path d="${crestPath}" fill="none" stroke="#BAE6FD" stroke-width="2.4" stroke-linecap="round" />
          ${unitMarks}
        </g>
      `;
    }

    // Rounded slate-steel elevation bar
    const isLeftActive = leftIdx >= 0 && Math.abs(leftIdx - i) < 0.45;
    const isRightActive = rightIdx >= 0 && Math.abs(rightIdx - i) < 0.45;
    const strokeCol = isLeftActive
      ? "#38BDF8"
      : isRightActive
        ? "#F87171"
        : "#475569";

    if (barH > 1) {
      barsSvg += `
        <g>
          <rect
            x="${bx.toFixed(1)}"
            y="${barTopY.toFixed(1)}"
            width="${barW.toFixed(1)}"
            height="${barH.toFixed(1)}"
            rx="8"
            fill="url(#${uid}_bar)"
            stroke="${strokeCol}"
            stroke-width="${isLeftActive || isRightActive ? "2.4" : "1.4"}"
          />
          <line
            x1="${(bx + 6).toFixed(1)}"
            y1="${(barTopY + 3).toFixed(1)}"
            x2="${(bx + barW - 6).toFixed(1)}"
            y2="${(barTopY + 3).toFixed(1)}"
            stroke="rgba(226,232,240,0.34)"
            stroke-width="2"
            stroke-linecap="round"
          />
        </g>
      `;
    } else {
      // Subtle floor plate for 0-height column
      barsSvg += `<rect x="${bx.toFixed(1)}" y="${(baseY - 4).toFixed(1)}" width="${barW.toFixed(1)}" height="4" rx="2" fill="${isLeftActive ? "#38BDF8" : isRightActive ? "#F87171" : "#334155"}" />`;
    }

    // Column index number below floor
    indicesSvg += `
      <text
        x="${cx.toFixed(1)}"
        y="${(baseY + 22).toFixed(1)}"
        text-anchor="middle"
        fill="${isLeftActive ? "#38BDF8" : isRightActive ? "#F87171" : "#64748B"}"
        font-family="var(--font-mono)"
        font-size="22"
        font-weight="${isLeftActive || isRightActive ? "700" : "400"}"
        style="font-variant-numeric:tabular-nums;"
      >${i}</text>
    `;
  }

  // Horizontal dashed l_max (cyan) and r_max (coral) ceiling lines
  let ceilingSvg = "";
  if (leftMax > 0) {
    const ly = levelY(leftMax);
    const lEndX =
      leftIdx >= 0
        ? clamp(colCenterX(leftIdx) + barW * 0.55, padL + 80, padL + plotW)
        : padL + plotW * 0.5;
    ceilingSvg += `
      <g>
        <line
          x1="${padL}"
          y1="${ly.toFixed(1)}"
          x2="${lEndX.toFixed(1)}"
          y2="${ly.toFixed(1)}"
          stroke="#38BDF8"
          stroke-width="2.4"
          stroke-dasharray="8 6"
          opacity="0.92"
        />
        <rect x="${(padL + 6).toFixed(1)}" y="${(ly - 31).toFixed(1)}" width="114" height="28" rx="14" fill="rgba(8, 13, 24, 0.90)" stroke="#38BDF8" stroke-width="1.3" />
        <text x="${(padL + 63).toFixed(1)}" y="${(ly - 11.5).toFixed(1)}" text-anchor="middle" fill="#38BDF8" font-family="var(--font-mono)" font-size="22" font-weight="700">l_max=${leftMax}</text>
      </g>
    `;
  }

  if (rightMax > 0) {
    const ry = levelY(rightMax);
    const rStartX =
      rightIdx >= 0
        ? clamp(colCenterX(rightIdx) - barW * 0.55, padL, padL + plotW - 80)
        : padL + plotW * 0.5;
    const tagX = padL + plotW - 120;
    ceilingSvg += `
      <g>
        <line
          x1="${rStartX.toFixed(1)}"
          y1="${ry.toFixed(1)}"
          x2="${(padL + plotW).toFixed(1)}"
          y2="${ry.toFixed(1)}"
          stroke="#F87171"
          stroke-width="2.4"
          stroke-dasharray="8 6"
          opacity="0.92"
        />
        <rect x="${tagX.toFixed(1)}" y="${(ry - 31).toFixed(1)}" width="114" height="28" rx="14" fill="rgba(8, 13, 24, 0.90)" stroke="#F87171" stroke-width="1.3" />
        <text x="${(tagX + 57).toFixed(1)}" y="${(ry - 11.5).toFixed(1)}" text-anchor="middle" fill="#F87171" font-family="var(--font-mono)" font-size="22" font-weight="700">r_max=${rightMax}</text>
      </g>
    `;
  }

  // Moving L (cyan) and R (coral) pointer tags below bars
  let pointersSvg = "";
  const sameCol =
    leftIdx >= 0 && rightIdx >= 0 && Math.abs(leftIdx - rightIdx) < 0.6;
  const tagY = baseY + 34;

  if (leftIdx >= 0 && leftIdx < n) {
    const lx = colCenterX(leftIdx) + (sameCol ? -20 : 0);
    pointersSvg += `
      <g>
        <polygon points="${lx.toFixed(1)},${(tagY - 4).toFixed(1)} ${(lx - 6).toFixed(1)},${(tagY + 4).toFixed(1)} ${(lx + 6).toFixed(1)},${(tagY + 4).toFixed(1)}" fill="#38BDF8" />
        <rect x="${(lx - 21).toFixed(1)}" y="${(tagY + 3).toFixed(1)}" width="42" height="32" rx="10" fill="rgba(56,189,248,0.22)" stroke="#38BDF8" stroke-width="1.8" />
        <text x="${lx.toFixed(1)}" y="${(tagY + 26).toFixed(1)}" text-anchor="middle" fill="#E0F2FE" font-family="var(--font-mono)" font-size="22" font-weight="700">L</text>
      </g>
    `;
  }

  if (rightIdx >= 0 && rightIdx < n) {
    const rx = colCenterX(rightIdx) + (sameCol ? 20 : 0);
    pointersSvg += `
      <g>
        <polygon points="${rx.toFixed(1)},${(tagY - 4).toFixed(1)} ${(rx - 6).toFixed(1)},${(tagY + 4).toFixed(1)} ${(rx + 6).toFixed(1)},${(tagY + 4).toFixed(1)}" fill="#F87171" />
        <rect x="${(rx - 21).toFixed(1)}" y="${(tagY + 3).toFixed(1)}" width="42" height="32" rx="10" fill="rgba(248,113,113,0.22)" stroke="#F87171" stroke-width="1.8" />
        <text x="${rx.toFixed(1)}" y="${(tagY + 26).toFixed(1)}" text-anchor="middle" fill="#FEE2E2" font-family="var(--font-mono)" font-size="22" font-weight="700">R</text>
      </g>
    `;
  }

  // Prominent live tabular water counter pill at top-right
  const waterDisplay = isMasked ? "?" : String(totalWater);
  const badgeColor = isMasked ? "#F5C451" : "#38BDF8";
  const badgeBg = isMasked
    ? "rgba(245, 196, 81, 0.14)"
    : "rgba(56, 189, 248, 0.16)";
  const counterPulse = 0.5 + 0.5 * Math.sin(t * 4.5);

  return `
    <div
      class="cs-elevation-sim"
      style="position:absolute;left:${left}px;top:${y}px;width:${width}px;height:${height}px;border-radius:22px;background:#080D18;border:1.5px solid rgba(56,189,248,0.28);box-shadow:0 22px 54px rgba(0,0,0,0.62),0 0 28px rgba(56,189,248,0.10);overflow:hidden;"
    >
      <svg
        width="${width}"
        height="${height}"
        viewBox="0 0 ${width} ${height}"
        style="display:block;width:100%;height:100%;"
        role="img"
        aria-label="Trapping Rain Water elevation simulation"
      >
        <defs>
          <linearGradient id="${uid}_bar" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#475569" />
            <stop offset="100%" stop-color="#1E293B" />
          </linearGradient>
          <linearGradient id="${uid}_water" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.78" />
            <stop offset="100%" stop-color="#0284C7" stop-opacity="0.34" />
          </linearGradient>
          <clipPath id="${uid}_plotclip">
            <rect x="${padL}" y="${padT - 12}" width="${plotW}" height="${plotH + 16}" />
          </clipPath>
        </defs>

        <!-- Header HUD inside simulation -->
        <text
          x="${padL}"
          y="46"
          fill="#94A3B8"
          font-family="var(--font-mono)"
          font-size="24"
          font-weight="700"
        >height = [${arr.join(",")}]</text>

        <g>
          <rect
            x="${width - 332}"
            y="16"
            width="308"
            height="46"
            rx="23"
            fill="${badgeBg}"
            stroke="${badgeColor}"
            stroke-width="${(1.6 + 0.4 * counterPulse).toFixed(2)}"
          />
          <text
            x="${width - 178}"
            y="46"
            text-anchor="middle"
            fill="${badgeColor}"
            font-family="var(--font-mono)"
            font-size="30"
            font-weight="700"
            style="font-variant-numeric:tabular-nums;"
          >TRAPPED WATER: ${esc(waterDisplay)}</text>
        </g>

        ${gridSvg}
        ${rainSvg}
        ${scanSvg}
        ${waterSvg}
        ${barsSvg}
        ${ceilingSvg}
        ${indicesSvg}
        ${pointersSvg}
      </svg>
    </div>
  `;
}

/**
 * Crisp 3-6 word single-line synced subtitle directly above the code panel.
 */
export function renderKineticSubtitle({
  text = "",
  y = 840,
  enterP = 1,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001 || !text) return "";

  const sp = spring(p, 7.2, 11.8);
  const op = easeOutCubic(clamp(p * 1.6, 0, 1));
  const ty = (1 - sp) * 14;
  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);

  return `
    <div
      class="cs-kinetic-subtitle font-sans"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;text-align:center;font-size:48px;font-weight:700;line-height:1.15;letter-spacing:-0.015em;color:#F8FAFC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 4px 20px rgba(0,0,0,0.65);transform:translate3d(0,${ty.toFixed(2)}px,0);opacity:${op.toFixed(3)};"
    >
      ${richTextHTML(text)}
    </div>
  `;
}

// ---- Deterministic Python Syntax Tokenizer ----
const PY_KEYWORDS = new Set([
  "def",
  "return",
  "while",
  "if",
  "else",
  "elif",
  "for",
  "in",
  "and",
  "or",
  "not",
  "True",
  "False",
  "None",
  "class",
  "import",
  "from",
  "as",
  "break",
  "continue",
  "pass",
  "lambda",
  "with",
  "yield",
]);

const PY_BUILTINS = new Set([
  "len",
  "max",
  "min",
  "abs",
  "sum",
  "range",
  "int",
  "float",
  "list",
  "dict",
  "set",
  "tuple",
  "enumerate",
  "zip",
  "print",
]);

const PY_TOKEN_RE =
  /(#.*$)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b\d+(?:\.\d+)?\b)|(\b[A-Za-z_][A-Za-z0-9_]*\b)|(<=|>=|==|!=|\+=|-=|\*=|\/=|->|[=+\-*/<>:,\[\]().{}])|(\s+)/gm;

/**
 * Tokenize a single Python line into syntax-highlighted HTML spans matching styles.css
 * (.tok-kw, .tok-fn, .tok-num, .tok-var, .tok-op, .tok-cmt, .tok-str).
 */
export function tokenizePythonLine(line) {
  const src = String(line ?? "");
  if (!src) return " ";

  let out = "";
  let lastIndex = 0;
  let prevKeyword = "";
  PY_TOKEN_RE.lastIndex = 0;

  let match;
  while ((match = PY_TOKEN_RE.exec(src)) !== null) {
    if (match.index > lastIndex) {
      out += esc(src.slice(lastIndex, match.index));
    }
    const [full, cmt, str, num, ident, op, ws] = match;

    if (ws) {
      out += ws;
    } else if (cmt) {
      out += `<span class="tok-cmt">${esc(cmt)}</span>`;
    } else if (str) {
      out += `<span class="tok-str">${esc(str)}</span>`;
      prevKeyword = "";
    } else if (num) {
      out += `<span class="tok-num">${esc(num)}</span>`;
      prevKeyword = "";
    } else if (ident) {
      const nextChar = src[PY_TOKEN_RE.lastIndex] || "";
      if (PY_KEYWORDS.has(ident)) {
        out += `<span class="tok-kw">${esc(ident)}</span>`;
        prevKeyword = ident;
      } else if (
        prevKeyword === "def" ||
        PY_BUILTINS.has(ident) ||
        nextChar === "("
      ) {
        out += `<span class="tok-fn">${esc(ident)}</span>`;
        prevKeyword = "";
      } else {
        out += `<span class="tok-var">${esc(ident)}</span>`;
        prevKeyword = "";
      }
    } else if (op) {
      out += `<span class="tok-op">${esc(op)}</span>`;
      prevKeyword = "";
    } else {
      out += esc(full);
    }

    lastIndex = PY_TOKEN_RE.lastIndex;
  }

  if (lastIndex < src.length) {
    out += esc(src.slice(lastIndex));
  }
  return out;
}

function varBadgeColor(key) {
  const k = String(key).toLowerCase();
  if (k === "l" || k === "left" || k === "l_max" || k === "left_max") {
    return { fg: "#38BDF8", bd: "rgba(56,189,248,0.52)", bg: "rgba(56,189,248,0.13)" };
  }
  if (k === "r" || k === "right" || k === "r_max" || k === "right_max") {
    return { fg: "#F87171", bd: "rgba(248,113,113,0.52)", bg: "rgba(248,113,113,0.13)" };
  }
  if (k === "water" || k === "ans" || k === "res" || k === "total") {
    return { fg: "#34D399", bd: "rgba(52,211,153,0.56)", bg: "rgba(52,211,153,0.14)" };
  }
  return { fg: "#FBBF24", bd: "rgba(251,191,36,0.45)", bg: "rgba(251,191,36,0.12)" };
}

/**
 * IDE-grade dark Python code panel (`#0B1220`, 1px crisp border, live variable badges,
 * real Python syntax tokenizer, right-aligned line numbers, glowing active-line highlight).
 * `activeLines` accepts 0-based line indices into `lines`.
 */
export function renderLiveCodePanel({
  lines = [],
  activeLines = [],
  vars = {},
  y = 905,
  width = 930,
  enterP = 1,
  t = 0,
  x = SAFE_X_MIN,
  filename = "trap_rain_water.py",
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const sp = spring(p, 7.0, 11.0);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const ty = (1 - sp) * 20;

  // Enforce strict x = 64..930 safe zone for code in lower half (y >= 905)
  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);

  const lineList = Array.isArray(lines) ? lines : [];
  const activeSet = new Set(
    Array.isArray(activeLines) ? activeLines.map((n) => Number(n)) : []
  );

  // Phone-readable code may use the lower frame. Last row ends by y = 1620.
  const maxBodyH = Math.max(280, 1620 - y - 54);
  const dense = lineList.length > 13;
  const fontSize = dense ? 23 : 38;
  const lineHeight = dense ? 1.32 : 1.38;
  const rowPadV = dense ? 3 : 4.5;

  const pulse = 0.5 + 0.5 * Math.sin(t * 5.0);

  const varEntries =
    vars && typeof vars === "object" ? Object.entries(vars) : [];
  const varsHtml = varEntries
    .map(([k, v]) => {
      const vc = varBadgeColor(k);
      return `<span class="font-mono tabular-nums" style="padding:5px 12px;border-radius:8px;background:${vc.bg};border:1px solid ${vc.bd};color:${vc.fg};font-size:21px;font-weight:700;white-space:nowrap;">${esc(k)}=${esc(v)}</span>`;
    })
    .join("");

  const codeRowsHtml = lineList
    .map((rawLine, idx) => {
      const isActive = activeSet.has(idx);
      const activeStyle = isActive
        ? `background:rgba(56,189,248,${(0.18 + 0.06 * pulse).toFixed(3)});border-left-color:#38BDF8;box-shadow:inset 0 0 26px rgba(56,189,248,0.18);`
        : "";
      return `
        <div
          class="code-line${isActive ? " is-active" : ""}"
          style="font-size:${fontSize}px;line-height:${lineHeight};padding:${rowPadV}px 18px ${rowPadV}px 12px;${activeStyle}"
        ><span class="code-ln">${idx + 1}</span><span>${tokenizePythonLine(rawLine)}</span></div>
      `;
    })
    .join("");

  return `
    <div
      class="code-panel cs-live-code-panel"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;background:#0B1220;border:1px solid rgba(56,189,248,0.34);border-radius:20px;box-shadow:0 22px 54px rgba(0,0,0,0.62),0 0 28px rgba(56,189,248,0.12);overflow:hidden;transform:translate3d(0,${ty.toFixed(2)}px,0);opacity:${op.toFixed(3)};"
    >
      <!-- IDE Top Bar with Live Variable Badges -->
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 18px;background:rgba(15,23,42,0.92);border-bottom:1px solid rgba(148,163,184,0.16);">
        <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
          <span style="width:11px;height:11px;border-radius:50%;background:#F87171;opacity:0.85;"></span>
          <span style="width:11px;height:11px;border-radius:50%;background:#FBBF24;opacity:0.85;"></span>
          <span style="width:11px;height:11px;border-radius:50%;background:#34D399;opacity:0.85;"></span>
          <span class="font-mono" style="margin-left:6px;font-size:20px;font-weight:700;color:#94A3B8;">${esc(filename)}</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:flex-end;flex-wrap:wrap;gap:8px;min-width:0;">
          ${varsHtml}
        </div>
      </div>

      <!-- Syntax-Highlighted Python Body -->
      <div style="padding:10px 0 12px 0;max-height:${maxBodyH}px;overflow:hidden;">
        ${codeRowsHtml}
      </div>
    </div>
  `;
}
