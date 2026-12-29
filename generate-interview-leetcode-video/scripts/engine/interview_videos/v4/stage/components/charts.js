/**
 * Interview Videos v2 — Animated SVG Financial Payoff & Line Charts
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random(). Zero CDNs.
 */

import {
  clamp,
  easeOutCubic,
  formatSignedMoney,
  lerp,
  spring,
} from "../core.js";

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function formatAxisPrice(v) {
  const num = Number(v);
  if (!Number.isFinite(num)) return "$0";
  const rounded = Math.round(num);
  return `$${rounded}`;
}

/**
 * Compute polyline pixel points, exact total Euclidean length, and leading point
 * at normalized arc-length fraction `drawP` in [0, 1].
 */
function measurePolyline(pxPts, drawP) {
  if (!pxPts || pxPts.length === 0) {
    return {
      totalLen: 0,
      head: null,
      partialPts: [],
      fullD: "",
      partialD: "",
    };
  }
  if (pxPts.length === 1) {
    const [x0, y0] = pxPts[0];
    const d = `M ${x0.toFixed(2)} ${y0.toFixed(2)}`;
    return {
      totalLen: 0,
      head: [x0, y0],
      partialPts: [pxPts[0]],
      fullD: d,
      partialD: d,
    };
  }

  const segLens = [];
  let totalLen = 0;
  for (let i = 0; i < pxPts.length - 1; i += 1) {
    const dx = pxPts[i + 1][0] - pxPts[i][0];
    const dy = pxPts[i + 1][1] - pxPts[i][1];
    const len = Math.hypot(dx, dy);
    segLens.push(len);
    totalLen += len;
  }

  const fullD = pxPts
    .map(
      ([px, py], i) =>
        `${i === 0 ? "M" : "L"} ${px.toFixed(2)} ${py.toFixed(2)}`
    )
    .join(" ");

  const targetLen = clamp(drawP, 0, 1) * totalLen;
  let acc = 0;
  const partialPts = [pxPts[0]];
  let head = pxPts[0];

  for (let i = 0; i < segLens.length; i += 1) {
    const seg = segLens[i];
    if (acc + seg >= targetLen - 1e-6) {
      const frac = seg > 1e-6 ? clamp((targetLen - acc) / seg, 0, 1) : 1;
      const hx = lerp(pxPts[i][0], pxPts[i + 1][0], frac);
      const hy = lerp(pxPts[i][1], pxPts[i + 1][1], frac);
      head = [hx, hy];
      if (frac > 1e-5) partialPts.push(head);
      break;
    }
    acc += seg;
    partialPts.push(pxPts[i + 1]);
    head = pxPts[i + 1];
  }

  const partialD = partialPts
    .map(
      ([px, py], i) =>
        `${i === 0 ? "M" : "L"} ${px.toFixed(2)} ${py.toFixed(2)}`
    )
    .join(" ");

  return { totalLen, head, partialPts, fullD, partialD };
}

/**
 * Crisp SVG financial payoff / multi-series line chart with gridlines, zero axis,
 * dashed vertical strike line, exact stroke-dashoffset drawing, gradient fills,
 * and pulsing glowing tip dot at the leading edge.
 */
export function renderPayoffChart({
  x = 120,
  y = 470,
  width = 820,
  height = 380,
  xMin = 60,
  xMax = 140,
  yMin = -40,
  yMax = 40,
  strike = 100,
  series = [],
  enterP = 1,
  t = 0,
  title = "",
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const sp = spring(p, 6.8, 10.6);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const ty = (1 - sp) * 26;
  const sc = lerp(0.95, 1, sp);

  const padL = 82;
  const padR = 34;
  const padT = title ? 56 : 34;
  const padB = 54;
  const plotW = Math.max(100, width - padL - padR);
  const plotH = Math.max(80, height - padT - padB);

  const xSpan = Math.max(1e-6, xMax - xMin);
  const ySpan = Math.max(1e-6, yMax - yMin);

  const mapX = (xv) => padL + ((xv - xMin) / xSpan) * plotW;
  const mapY = (yv) => padT + ((yMax - yv) / ySpan) * plotH;

  // Deterministic X ticks: prefer strike-30, strike, strike+30 when in range
  const xTicks = [];
  if (
    typeof strike === "number" &&
    strike - 30 >= xMin &&
    strike + 30 <= xMax
  ) {
    xTicks.push(strike - 30, strike, strike + 30);
  } else {
    xTicks.push(xMin, (xMin + xMax) * 0.5, xMax);
  }

  // Deterministic Y ticks: prefer -30, 0, +30 when in range
  const yTicks = [];
  if (yMin <= -30 && yMax >= 30) {
    yTicks.push(-30, 0, 30);
  } else {
    yTicks.push(yMin, 0, yMax);
  }

  const zeroY = mapY(0);
  const strikeX =
    typeof strike === "number" && strike >= xMin && strike <= xMax
      ? mapX(strike)
      : null;

  // Build SVG <defs> for glow filters & optional area gradients
  const safeChartUid = `pc_${Math.round(x)}_${Math.round(y)}_${Math.round(width)}`;
  let defsSvg = `
    <filter id="${safeChartUid}_glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="4.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <clipPath id="${safeChartUid}_clip">
      <rect x="${padL}" y="${padT - 8}" width="${plotW}" height="${plotH + 16}" />
    </clipPath>
  `;

  // Horizontal gridlines + Y labels
  let gridSvg = "";
  for (const yv of yTicks) {
    const py = mapY(yv);
    const isZero = Math.abs(yv) < 1e-6;
    gridSvg += `
      <line
        x1="${padL}"
        y1="${py.toFixed(1)}"
        x2="${padL + plotW}"
        y2="${py.toFixed(1)}"
        stroke="${isZero ? "rgba(247,243,233,0.40)" : "rgba(247,243,233,0.11)"}"
        stroke-width="${isZero ? "1.8" : "1.1"}"
        ${isZero ? "" : 'stroke-dasharray="5 7"'}
      />
      <text
        x="${padL - 12}"
        y="${(py + 6).toFixed(1)}"
        text-anchor="end"
        fill="${isZero ? "#F7F3E9" : "#94A3B8"}"
        font-family="var(--font-mono)"
        font-size="28"
        font-weight="${isZero ? "700" : "400"}"
        style="font-variant-numeric:tabular-nums;"
      >${esc(formatSignedMoney(yv))}</text>
    `;
  }

  // Vertical gridlines + X labels
  for (const xv of xTicks) {
    const px = mapX(xv);
    const isStrike = strikeX !== null && Math.abs(xv - strike) < 1e-6;
    gridSvg += `
      <line
        x1="${px.toFixed(1)}"
        y1="${padT}"
        x2="${px.toFixed(1)}"
        y2="${padT + plotH}"
        stroke="${isStrike ? "rgba(245,196,81,0.52)" : "rgba(247,243,233,0.10)"}"
        stroke-width="${isStrike ? "1.8" : "1.1"}"
        stroke-dasharray="${isStrike ? "7 6" : "4 7"}"
      />
      <text
        x="${px.toFixed(1)}"
        y="${(padT + plotH + 30).toFixed(1)}"
        text-anchor="middle"
        fill="${isStrike ? "#F5C451" : "#94A3B8"}"
        font-family="var(--font-mono)"
        font-size="28"
        font-weight="${isStrike ? "700" : "400"}"
        style="font-variant-numeric:tabular-nums;"
      >${esc(formatAxisPrice(xv))}</text>
    `;
  }

  // Strike badge at top of vertical dashed strike line
  let strikeBadgeSvg = "";
  if (strikeX !== null) {
    strikeBadgeSvg = `
      <g>
        <rect
          x="${(strikeX - 56).toFixed(1)}"
          y="${(padT - 28).toFixed(1)}"
          width="112"
          height="28"
          rx="14"
          fill="rgba(245,196,81,0.18)"
          stroke="rgba(245,196,81,0.68)"
          stroke-width="1.2"
        />
        <text
          x="${strikeX.toFixed(1)}"
          y="${(padT - 8).toFixed(1)}"
          text-anchor="middle"
          fill="#F5C451"
          font-family="var(--font-mono)"
          font-size="22"
          font-weight="700"
          style="font-variant-numeric:tabular-nums;"
        >K=${esc(formatAxisPrice(strike))}</text>
      </g>
    `;
  }

  // Render each series
  let seriesSvg = "";
  let labelsSvg = "";

  (series || []).forEach((s, idx) => {
    const dp = clamp(s.drawP ?? 1, 0, 1);
    const sOp = clamp(s.opacity ?? 1, 0, 1);
    if (dp <= 0.001 || sOp <= 0.001 || !Array.isArray(s.points) || s.points.length < 2) {
      return;
    }

    const color = s.color || "#34D399";
    const strokeW = Number(s.strokeWidth) || 4.4;
    const dashed = Boolean(s.dashed);
    const fillArea = Boolean(s.fillArea);
    const glowHead = s.glowHead !== false;

    const pxPts = s.points.map(([xv, yv]) => [mapX(xv), mapY(yv)]);
    const { totalLen, head, partialPts, fullD, partialD } = measurePolyline(
      pxPts,
      dp
    );

    // Optional soft area fill to zero axis
    if (fillArea && partialPts.length >= 2) {
      const gradId = `${safeChartUid}_grad_${idx}`;
      defsSvg += `
        <linearGradient id="${gradId}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="${color}" stop-opacity="0.30" />
          <stop offset="50%" stop-color="${color}" stop-opacity="0.10" />
          <stop offset="100%" stop-color="${color}" stop-opacity="0.26" />
        </linearGradient>
      `;
      const firstPt = partialPts[0];
      const lastPt = partialPts[partialPts.length - 1];
      const areaD = `${partialD} L ${lastPt[0].toFixed(2)} ${zeroY.toFixed(2)} L ${firstPt[0].toFixed(2)} ${zeroY.toFixed(2)} Z`;
      seriesSvg += `<path d="${areaD}" fill="url(#${gradId})" opacity="${(sOp * 0.85).toFixed(3)}" clip-path="url(#${safeChartUid}_clip)" />`;
    }

    // Curve stroke: exact stroke-dashoffset for solid lines, clean partial path for dashed lines
    if (dashed) {
      seriesSvg += `
        <g opacity="${sOp.toFixed(3)}" clip-path="url(#${safeChartUid}_clip)">
          <path
            d="${partialD}"
            fill="none"
            stroke="${color}"
            stroke-width="${strokeW}"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="11 8"
          />
        </g>
      `;
    } else {
      const dashOffset = totalLen * (1 - dp);
      seriesSvg += `
        <g opacity="${sOp.toFixed(3)}" clip-path="url(#${safeChartUid}_clip)">
          <path
            d="${fullD}"
            fill="none"
            stroke="${color}"
            stroke-width="${(strokeW + 5).toFixed(1)}"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="${totalLen.toFixed(2)}"
            stroke-dashoffset="${dashOffset.toFixed(2)}"
            opacity="0.20"
          />
          <path
            d="${fullD}"
            fill="none"
            stroke="${color}"
            stroke-width="${strokeW}"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="${totalLen.toFixed(2)}"
            stroke-dashoffset="${dashOffset.toFixed(2)}"
            filter="url(#${safeChartUid}_glow)"
          />
        </g>
      `;
    }

    // Glowing pulsing tip dot at leading edge
    if (glowHead && head && dp > 0.01) {
      const pulse = 0.5 + 0.5 * Math.sin(t * 5.6 + idx * 1.3);
      const outerR = 9.5 + pulse * 4.5;
      seriesSvg += `
        <g opacity="${sOp.toFixed(3)}">
          <circle cx="${head[0].toFixed(2)}" cy="${head[1].toFixed(2)}" r="${outerR.toFixed(2)}" fill="${color}" opacity="${(0.26 + 0.16 * pulse).toFixed(3)}" />
          <circle cx="${head[0].toFixed(2)}" cy="${head[1].toFixed(2)}" r="6.2" fill="${color}" stroke="#FFFFFF" stroke-width="2.2" />
        </g>
      `;
    }

    // Optional inline series label pill
    if (s.label && dp > 0.25) {
      const lblOp = easeOutCubic(clamp((dp - 0.25) / 0.35, 0, 1)) * sOp;
      let lx;
      let ly;
      if (Array.isArray(s.labelPos) && s.labelPos.length >= 2) {
        lx = mapX(s.labelPos[0]);
        ly = mapY(s.labelPos[1]);
      } else if (head) {
        lx = clamp(head[0] - 58, padL + 56, padL + plotW - 64);
        ly = clamp(head[1] - 20, padT + 18, padT + plotH - 18);
      } else {
        lx = padL + plotW - 70;
        ly = padT + 26 + idx * 30;
      }

      const textStr = String(s.label);
      const pillW = Math.max(108, textStr.length * 13.2 + 28);
      const clampedLx = clamp(lx, padL + pillW * 0.5 + 4, padL + plotW - pillW * 0.5 - 4);
      const clampedLy = clamp(ly, padT + 16, padT + plotH - 16);

      labelsSvg += `
        <g opacity="${lblOp.toFixed(3)}">
          <rect
            x="${(clampedLx - pillW * 0.5).toFixed(1)}"
            y="${(clampedLy - 18).toFixed(1)}"
            width="${pillW.toFixed(1)}"
            height="36"
            rx="18"
            fill="rgba(10, 14, 22, 0.86)"
            stroke="${color}"
            stroke-width="1.5"
          />
          <text
            x="${clampedLx.toFixed(1)}"
            y="${(clampedLy + 6.8).toFixed(1)}"
            text-anchor="middle"
            fill="${color}"
            font-family="var(--font-sans)"
            font-size="26"
            font-weight="700"
          >${esc(textStr)}</text>
        </g>
      `;
    }
  });

  const titleSvg = title
    ? `
      <text
        x="${padL}"
        y="32"
        fill="var(--ink-primary)"
        font-family="var(--font-serif)"
        font-size="36"
        font-weight="700"
      >${esc(title)}</text>
    `
    : "";

  return `
    <div
      class="glass-box ch-payoff-chart"
      style="position:absolute;left:${x}px;top:${y}px;width:${width}px;height:${height}px;border-radius:24px;overflow:hidden;transform:translate3d(0,${ty.toFixed(2)}px,0) scale(${sc.toFixed(4)});opacity:${op.toFixed(3)};"
    >
      <svg
        width="${width}"
        height="${height}"
        viewBox="0 0 ${width} ${height}"
        style="display:block;width:100%;height:100%;"
        role="img"
        aria-label="${esc(title || "Financial payoff chart")}"
      >
        <defs>${defsSvg}</defs>
        ${titleSvg}
        ${gridSvg}
        ${strikeBadgeSvg}
        ${seriesSvg}
        ${labelsSvg}
      </svg>
    </div>
  `;
}
