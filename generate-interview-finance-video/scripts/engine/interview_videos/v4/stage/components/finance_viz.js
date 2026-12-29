/**
 * Interview Videos v4 — Finance Visualization Primitives
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random().
 * Every top-level block includes data-box="<id>" for automated safe-zone & overlap auditing.
 */

import {
  clamp,
  easeInOutCubic,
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

function toneHex(tone) {
  switch (tone) {
    case "good":
      return "#38D39F";
    case "warn":
      return "#EF5B5B";
    case "gold":
      return "#F2B84B";
    case "alt":
      return "#60A5FA";
    case "cream":
      return "#FAF3E3";
    case "muted":
      return "#B8A89A";
    default:
      return tone && tone.startsWith("#") ? tone : "#F2B84B";
  }
}

function polylineLength(pts) {
  let total = 0;
  for (let i = 1; i < pts.length; i += 1) {
    const dx = pts[i][0] - pts[i - 1][0];
    const dy = pts[i][1] - pts[i - 1][1];
    total += Math.hypot(dx, dy);
  }
  return Math.max(1, total);
}

/**
 * Deterministic 8-pass vertical label collision resolver.
 * Given an array of { y, ... } entries, pushes overlapping labels apart by at least minGap
 * while keeping every entry within [minY, maxY]. Returns an array of resolved Y values
 * aligned with the input indices.
 */
function resolveVerticalLabelCollisions(entries, minGap = 32, minY = 24, maxY = 440) {
  const n = Array.isArray(entries) ? entries.length : 0;
  if (n === 0) return [];
  const lo = Number(minY);
  const hi = Math.max(lo, Number(maxY));
  const items = entries.map((e, origIdx) => ({
    origIdx,
    y: clamp(Number(typeof e === "number" ? e : e.y) || lo, lo, hi),
  }));
  items.sort((a, b) => a.y - b.y || a.origIdx - b.origIdx);

  for (let pass = 0; pass < 8; pass += 1) {
    let moved = false;
    for (let k = 1; k < n; k += 1) {
      const prev = items[k - 1];
      const curr = items[k];
      const gap = curr.y - prev.y;
      if (gap < minGap) {
        const push = (minGap - gap) / 2;
        prev.y -= push;
        curr.y += push;
        moved = true;
      }
    }
    for (let k = 0; k < n; k += 1) {
      items[k].y = clamp(items[k].y, lo, hi);
    }
    if (!moved) break;
  }

  // Final forward/backward sweep to guarantee separation if vertical budget allows
  for (let k = 1; k < n; k += 1) {
    if (items[k].y < items[k - 1].y + minGap) {
      items[k].y = Math.min(hi, items[k - 1].y + minGap);
    }
  }
  for (let k = n - 2; k >= 0; k -= 1) {
    if (items[k].y > items[k + 1].y - minGap) {
      items[k].y = Math.max(lo, items[k + 1].y - minGap);
    }
  }

  const out = new Array(n);
  for (const item of items) {
    out[item.origIdx] = clamp(item.y, lo, hi);
  }
  return out;
}

/**
 * Minimalist dark-gridline SVG line chart with dashed baseline (e.g. 100),
 * animated stroke-dashoffset draw, glowing radial-halo endpoint dots,
 * right-side colored big-number labels, and optional gold-bordered parameter box.
 */
export function renderGlowLineChart({
  id = "glow-line-chart",
  title = "",
  series = [],
  baseline = 100,
  yLabels = null,
  calloutBox = null,
  x = 64,
  y = 415,
  width = 952,
  height = 470,
  drawP = 1,
  seriesDrawPs = null,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const dp = easeOutCubic(clamp(drawP, 0, 1));
  const hasSeriesDrawPs = Array.isArray(seriesDrawPs);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));

  const list = Array.isArray(series) ? series : [];
  const allVals = [];
  if (typeof baseline === "number") allVals.push(baseline);
  for (const s of list) {
    for (const v of s.values || []) {
      if (Number.isFinite(Number(v))) allVals.push(Number(v));
    }
  }
  const minVal = allVals.length ? Math.min(...allVals) : 95;
  const maxVal = allVals.length ? Math.max(...allVals) : 115;
  const padSpan = Math.max(2, (maxVal - minVal) * 0.18);
  const yMin = minVal - padSpan;
  const yMax = maxVal + padSpan;

  const padL = 78;
  const padR = 178;
  const padT = title ? 52 : 28;
  const padB = 42;
  const plotW = Math.max(100, width - padL - padR);
  const plotH = Math.max(100, height - padT - padB);

  const mapY = (val) =>
    padT + (1 - (val - yMin) / Math.max(1e-6, yMax - yMin)) * plotH;

  // Gridlines (deduplicated & vertically separated so auto ticks never collide with baseline)
  const rawGridTicks = Array.isArray(yLabels) && yLabels.length
    ? yLabels
    : [
        Math.round(yMin + (yMax - yMin) * 0.15),
        typeof baseline === "number" ? baseline : Math.round((yMin + yMax) / 2),
        Math.round(yMin + (yMax - yMin) * 0.85),
      ];
  const parsedTicks = rawGridTicks.map((tick) => {
    const val = typeof tick === "object" ? Number(tick.value) : Number(tick);
    const label = typeof tick === "object" ? tick.label : String(tick);
    const isBase = typeof baseline === "number" && Math.abs(val - baseline) < 1e-6;
    return { val, label, gy: mapY(val), isBase };
  });
  // Prioritize baseline tick first, then keep only ticks separated by >= 28px vertically
  parsedTicks.sort((a, b) => (b.isBase ? 1 : 0) - (a.isBase ? 1 : 0));
  const keptTicks = [];
  for (const tk of parsedTicks) {
    if (keptTicks.some((k) => Math.abs(k.gy - tk.gy) < 28)) continue;
    keptTicks.push(tk);
  }
  keptTicks.sort((a, b) => a.val - b.val);

  const gridSvg = keptTicks
    .map(({ label, gy, isBase }) => {
      return `
        <line
          x1="${padL}" y1="${gy.toFixed(1)}"
          x2="${(padL + plotW).toFixed(1)}" y2="${gy.toFixed(1)}"
          stroke="${isBase ? "rgba(250, 243, 227, 0.36)" : "rgba(250, 243, 227, 0.11)"}"
          stroke-width="${isBase ? 2 : 1.25}"
          ${isBase ? 'stroke-dasharray="8 8"' : ""}
        />
        <text
          x="${padL - 14}" y="${(gy + 7).toFixed(1)}"
          text-anchor="end"
          fill="${isBase ? "rgba(250, 243, 227, 0.78)" : "rgba(184, 168, 154, 0.65)"}"
          font-family="var(--font-sans)"
          font-size="22"
          font-weight="${isBase ? "700" : "400"}"
        >${esc(label)}</text>
      `;
    })
    .join("");

  const pulse = 1 + 0.1 * Math.sin(t * 4.5);

  // Precompute collision-free Y positions for right-side endpoint labels
  const labelYs = list.map((s) => {
    const vals = Array.isArray(s.values) ? s.values : [];
    return vals.length ? mapY(Number(vals[vals.length - 1])) : padT + plotH / 2;
  });
  const adjustedLabelY = resolveVerticalLabelCollisions(
    labelYs,
    84,
    padT + 44,
    padT + plotH - 34
  );

  const seriesSvg = list
    .map((s, idx) => {
      const vals = Array.isArray(s.values) ? s.values : [];
      if (vals.length === 0) return "";
      const rawSp = hasSeriesDrawPs
        ? clamp(Number(seriesDrawPs[idx] ?? 0), 0, 1)
        : clamp(drawP, 0, 1);
      if (hasSeriesDrawPs && rawSp <= 0.01) return "";
      const sDp = hasSeriesDrawPs ? easeOutCubic(rawSp) : dp;
      const color = toneHex(s.color || s.tone || (idx === 0 ? "good" : "gold"));
      const pts = vals.map((v, i) => {
        const px =
          vals.length === 1
            ? padL + plotW
            : padL + (i / (vals.length - 1)) * plotW;
        return [px, mapY(Number(v))];
      });
      const d = pts
        .map((pt, i) => `${i === 0 ? "M" : "L"}${pt[0].toFixed(1)},${pt[1].toFixed(1)}`)
        .join(" ");
      const len = polylineLength(pts);
      const dashOffset = len * (1 - sDp);
      const endPt = pts[pts.length - 1];
      const lblY = adjustedLabelY[idx];
      const dotOp = clamp((sDp - 0.72) / 0.28, 0, 1);

      return `
        <path
          d="${d}"
          fill="none"
          stroke="${color}"
          stroke-width="${s.strokeWidth || 6}"
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-opacity="0.24"
          stroke-dasharray="${len.toFixed(1)}"
          stroke-dashoffset="${dashOffset.toFixed(1)}"
          filter="url(#glow-${esc(id)})"
        />
        <path
          d="${d}"
          fill="none"
          stroke="${color}"
          stroke-width="${s.strokeWidth || 4.5}"
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-dasharray="${len.toFixed(1)}"
          stroke-dashoffset="${dashOffset.toFixed(1)}"
        />
        <g opacity="${dotOp.toFixed(3)}">
          <circle cx="${endPt[0].toFixed(1)}" cy="${endPt[1].toFixed(1)}" r="${(20 * pulse).toFixed(1)}" fill="${color}" fill-opacity="0.22" />
          <circle cx="${endPt[0].toFixed(1)}" cy="${endPt[1].toFixed(1)}" r="8.5" fill="${color}" stroke="#1E130D" stroke-width="2.5" />
          ${
            s.endLabel
              ? `<text
                  x="${(endPt[0] + 22).toFixed(1)}"
                  y="${(lblY - 2).toFixed(1)}"
                  fill="${color}"
                  font-family="var(--font-sans)"
                  font-size="38"
                  font-weight="700"
                >${esc(s.endLabel)}</text>`
              : ""
          }
          ${
            s.name
              ? `<text
                  x="${(endPt[0] + 22).toFixed(1)}"
                  y="${(lblY + 32).toFixed(1)}"
                  fill="rgba(250, 243, 227, 0.74)"
                  font-family="var(--font-serif)"
                  font-size="22"
                >${esc(s.name)}</text>`
              : ""
          }
        </g>
      `;
    })
    .join("");

  const calloutLines = calloutBox
    ? Array.isArray(calloutBox.lines)
      ? calloutBox.lines
      : typeof calloutBox === "string"
        ? [calloutBox]
        : []
    : [];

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
        border-radius:24px;
        background:rgba(20, 12, 8, 0.56);
        border:1.5px solid rgba(242, 184, 75, 0.24);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.34);
        overflow:hidden;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <defs>
          <filter id="glow-${esc(id)}" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        ${
          title
            ? `<text x="${padL}" y="36" fill="rgba(250,243,227,0.82)" font-family="var(--font-serif)" font-size="26" font-weight="700">${esc(title)}</text>`
            : ""
        }
        ${gridSvg}
        ${seriesSvg}
      </svg>
      ${
        calloutLines.length
          ? `<div style="
              position:absolute;
              left:${padL + 16}px;
              top:${padT + 14}px;
              padding:12px 18px;
              border-radius:14px;
              background:rgba(16, 10, 7, 0.88);
              border:1.5px solid rgba(242, 184, 75, 0.58);
              box-shadow:0 10px 26px rgba(0, 0, 0, 0.42);
              display:flex;
              flex-direction:column;
              gap:4px;
            ">
              ${calloutLines
                .map(
                  (ln) => `<div style="
                    font-family:var(--font-serif);
                    font-size:24px;
                    font-weight:700;
                    color:#FAF3E3;
                    line-height:1.22;
                  ">${richTextHTML(ln)}</div>`
                )
                .join("")}
            </div>`
          : ""
      }
    </div>
  `;
}

/**
 * Security Market Line (SML) chart: beta on X, return (%) on Y.
 * Gold SML line, glowing dots at rf, market, required, and actual,
 * plus coral-red alpha pill.
 */
export function renderSMLChart({
  id = "sml-chart",
  rf = 4,
  marketBeta = 1.0,
  marketReturn = 10,
  stockBeta = 1.5,
  stockReturn = 12,
  requiredReturn = 13,
  alphaLabel = "α -1%",
  x = 64,
  y = 415,
  width = 952,
  height = 470,
  drawP = 1,
  revealAlphaP = 1,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const dp = easeOutCubic(clamp(drawP, 0, 1));
  const ap = easeOutBack(clamp(revealAlphaP, 0, 1), 1.4);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));

  const padL = 94;
  const padR = 76;
  const padT = 44;
  const padB = 64;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const maxBeta = Math.max(2.0, stockBeta + 0.5, marketBeta + 0.8);
  const maxRet = Math.max(16, requiredReturn + 3, stockReturn + 3, marketReturn + 4);
  const minRet = 0;

  const mx = (b) => padL + (b / maxBeta) * plotW;
  const my = (r) => padT + (1 - (r - minRet) / (maxRet - minRet)) * plotH;

  const pRf = [mx(0), my(rf)];
  const pMkt = [mx(marketBeta), my(marketReturn)];
  const pReq = [mx(stockBeta), my(requiredReturn)];
  const pAct = [mx(stockBeta), my(stockReturn)];
  const pEnd = [mx(maxBeta), my(rf + maxBeta * (marketReturn - rf))];

  const lineLen = Math.hypot(pEnd[0] - pRf[0], pEnd[1] - pRf[1]);
  const dashOffset = lineLen * (1 - dp);
  const alphaOp = clamp(revealAlphaP * 2.2, 0, 1);

  // Collision-free vertical label positions for SML annotations
  const [smlTitleY, mktLabelY, reqLabelY] = resolveVerticalLabelCollisions(
    [pEnd[1] - 16, pMkt[1] - 18, pReq[1] - 18],
    32,
    padT + 20,
    padT + plotH - 24
  );
  const [alphaMidY, stockLabelY] = resolveVerticalLabelCollisions(
    [(pReq[1] + pAct[1]) / 2, pAct[1] + 44],
    44,
    padT + 30,
    padT + plotH - 12
  );
  const alphaPillY = clamp(alphaMidY - 24, padT + 4, padT + plotH - 52);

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
        border-radius:24px;
        background:rgba(20, 12, 8, 0.58);
        border:1.5px solid rgba(242, 184, 75, 0.28);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.36);
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <!-- Axes -->
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="rgba(250,243,227,0.34)" stroke-width="2" />
        <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="rgba(250,243,227,0.34)" stroke-width="2" />

        <!-- Axis labels -->
        <text x="${padL - 16}" y="${padT + 8}" text-anchor="end" fill="rgba(250,243,227,0.72)" font-family="var(--font-serif)" font-size="22">return</text>
        <text x="${padL + plotW}" y="${padT + plotH + 42}" text-anchor="end" fill="rgba(250,243,227,0.72)" font-family="var(--font-serif)" font-size="24">β (risk)</text>

        <!-- Beta tick guides -->
        ${[0, marketBeta, stockBeta]
          .map((b) => {
            const gx = mx(b);
            return `
              <line x1="${gx.toFixed(1)}" y1="${padT}" x2="${gx.toFixed(1)}" y2="${padT + plotH}" stroke="rgba(250,243,227,0.09)" stroke-dasharray="5 6" />
              <text x="${gx.toFixed(1)}" y="${padT + plotH + 30}" text-anchor="middle" fill="rgba(250,243,227,0.68)" font-family="var(--font-sans)" font-size="21">${b}</text>
            `;
          })
          .join("")}

        <!-- Gold Security Market Line -->
        <line
          x1="${pRf[0].toFixed(1)}" y1="${pRf[1].toFixed(1)}"
          x2="${pEnd[0].toFixed(1)}" y2="${pEnd[1].toFixed(1)}"
          stroke="#F2B84B"
          stroke-width="5"
          stroke-linecap="round"
          stroke-dasharray="${lineLen.toFixed(1)}"
          stroke-dashoffset="${dashOffset.toFixed(1)}"
        />
        <text
          x="${(pEnd[0] - 12).toFixed(1)}"
          y="${smlTitleY.toFixed(1)}"
          text-anchor="end"
          fill="#F2B84B"
          font-family="var(--font-serif)"
          font-size="24"
          font-weight="700"
          opacity="${clamp((dp - 0.5) * 2, 0, 1).toFixed(3)}"
        >the line (SML)</text>

        <!-- rf point -->
        <circle cx="${pRf[0].toFixed(1)}" cy="${pRf[1].toFixed(1)}" r="8" fill="#FAF3E3" stroke="#1E130D" stroke-width="2" />
        <text x="${(pRf[0] - 16).toFixed(1)}" y="${(pRf[1] + 7).toFixed(1)}" text-anchor="end" fill="#FAF3E3" font-family="var(--font-sans)" font-size="22" font-weight="700">${rf}%</text>

        <!-- Market point -->
        <g opacity="${clamp((dp - 0.25) / 0.35, 0, 1).toFixed(3)}">
          <circle cx="${pMkt[0].toFixed(1)}" cy="${pMkt[1].toFixed(1)}" r="15" fill="#60A5FA" fill-opacity="0.22" />
          <circle cx="${pMkt[0].toFixed(1)}" cy="${pMkt[1].toFixed(1)}" r="8" fill="#60A5FA" stroke="#1E130D" stroke-width="2" />
          <text x="${(pMkt[0] - 20).toFixed(1)}" y="${mktLabelY.toFixed(1)}" text-anchor="end" fill="#93C5FD" font-family="var(--font-serif)" font-size="22" font-weight="700">market ${marketReturn}%</text>
        </g>

        <!-- Required return point -->
        <g opacity="${clamp((dp - 0.55) / 0.35, 0, 1).toFixed(3)}">
          <circle cx="${pReq[0].toFixed(1)}" cy="${pReq[1].toFixed(1)}" r="16" fill="#F2B84B" fill-opacity="0.24" />
          <circle cx="${pReq[0].toFixed(1)}" cy="${pReq[1].toFixed(1)}" r="8.5" fill="#F2B84B" stroke="#1E130D" stroke-width="2" />
          <text x="${(pReq[0] - 18).toFixed(1)}" y="${reqLabelY.toFixed(1)}" text-anchor="end" fill="#F2B84B" font-family="var(--font-serif)" font-size="23" font-weight="700">required ${requiredReturn}%</text>
        </g>

        <!-- Alpha gap & actual stock point -->
        <g opacity="${alphaOp.toFixed(3)}">
          <line
            x1="${pReq[0].toFixed(1)}" y1="${pReq[1].toFixed(1)}"
            x2="${pAct[0].toFixed(1)}" y2="${pAct[1].toFixed(1)}"
            stroke="#EF5B5B"
            stroke-width="4"
            stroke-dasharray="6 5"
          />
          <circle cx="${pAct[0].toFixed(1)}" cy="${pAct[1].toFixed(1)}" r="18" fill="#EF5B5B" fill-opacity="0.26" />
          <circle cx="${pAct[0].toFixed(1)}" cy="${pAct[1].toFixed(1)}" r="9" fill="#EF5B5B" stroke="#1E130D" stroke-width="2.5" />
          <text x="${(pAct[0] + 18).toFixed(1)}" y="${stockLabelY.toFixed(1)}" text-anchor="start" fill="#FCA5A5" font-family="var(--font-serif)" font-size="23" font-weight="700">stock ${stockReturn}%</text>

          <!-- Coral-red alpha pill -->
          <g transform="translate(${(pAct[0] + 24).toFixed(1)}, ${alphaPillY.toFixed(1)}) scale(${clamp(ap, 0.2, 1.15).toFixed(3)})">
            <rect x="0" y="0" width="136" height="48" rx="14" fill="rgba(239, 91, 91, 0.24)" stroke="#EF5B5B" stroke-width="2.5" />
            <text x="68" y="33" text-anchor="middle" fill="#FF8A8A" font-family="var(--font-sans)" font-size="26" font-weight="700">${esc(alphaLabel)}</text>
          </g>
        </g>
      </svg>
    </div>
  `;
}

/**
 * Gold-bordered rounded formula card + stacked rows of color-coded rounded pills
 * paired with crisp serif definitions & values on the right.
 */
export function renderFormulaPillBreakdown({
  id = "formula-pills",
  formulaHtml = "",
  rows = [],
  revealCount = 99,
  itemRevealPs = null,
  x = 64,
  y = 415,
  width = 952,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(rows) ? rows : [];
  const hasRevealPs = Array.isArray(itemRevealPs);

  const pillStyles = {
    good: { bg: "rgba(56, 211, 159, 0.20)", border: "#38D39F", fg: "#6EE7B7" },
    cream: { bg: "rgba(250, 243, 227, 0.16)", border: "#FAF3E3", fg: "#FAF3E3" },
    alt: { bg: "rgba(96, 165, 250, 0.20)", border: "#60A5FA", fg: "#93C5FD" },
    gold: { bg: "rgba(242, 184, 75, 0.22)", border: "#F2B84B", fg: "#FCD34D" },
    warn: { bg: "rgba(239, 91, 91, 0.22)", border: "#EF5B5B", fg: "#FCA5A5" },
  };

  const rowsHtml = list
    .map((row, idx) => {
      const st = pillStyles[row.tone] || pillStyles.gold;
      let rowOpStr;
      let rowDxStr;
      let rowVisStyle = "";
      if (hasRevealPs) {
        const rp = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        if (rp <= 0.01) {
          rowOpStr = "0";
          rowDxStr = "20";
          rowVisStyle = "visibility:hidden;";
        } else {
          const rEase = easeOutCubic(rp);
          rowOpStr = rEase.toFixed(3);
          rowDxStr = lerp(20, 0, rEase).toFixed(1);
        }
      } else {
        const visible = idx < revealCount;
        rowOpStr = visible ? "1" : "0.14";
        rowDxStr = visible ? "0" : "18";
      }
      return `
        <div style="
          display:flex;
          align-items:center;
          gap:20px;
          padding:12px 18px;
          border-radius:16px;
          background:rgba(18, 11, 7, 0.72);
          border:1px solid rgba(250, 243, 227, 0.10);
          opacity:${rowOpStr};
          transform:translateX(${rowDxStr}px);
          ${rowVisStyle}
        ">
          <div style="
            min-width:128px;
            padding:8px 16px;
            border-radius:12px;
            background:${st.bg};
            border:2px solid ${st.border};
            color:${st.fg};
            font-family:var(--font-serif);
            font-size:28px;
            font-weight:700;
            text-align:center;
            white-space:nowrap;
          ">${richTextHTML(row.pill || "")}</div>
          <div style="
            flex:1;
            font-family:var(--font-serif);
            font-size:27px;
            color:#FAF3E3;
            line-height:1.2;
          ">${richTextHTML(row.label || "")}</div>
          ${
            row.value
              ? `<div class="tabular-nums" style="
                  font-family:var(--font-sans);
                  font-size:28px;
                  font-weight:700;
                  color:${st.fg};
                  white-space:nowrap;
                ">${richTextHTML(row.value)}</div>`
              : ""
          }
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
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        gap:16px;
      "
    >
      ${
        formulaHtml
          ? `<div style="
              padding:22px 28px;
              border-radius:20px;
              background:rgba(16, 10, 7, 0.88);
              border:2px solid rgba(242, 184, 75, 0.65);
              box-shadow:0 14px 36px rgba(0, 0, 0, 0.42), 0 0 28px rgba(242, 184, 75, 0.14);
              text-align:center;
              font-family:var(--font-serif);
              font-size:44px;
              font-weight:700;
              color:#FAF3E3;
              letter-spacing:0.01em;
            ">${richTextHTML(formulaHtml)}</div>`
          : ""
      }
      <div style="display:flex;flex-direction:column;gap:12px;">
        ${rowsHtml}
      </div>
    </div>
  `;
}

/**
 * Crosshair scatter plot with animated dots + red dashed trap slope vs solid gold regression line.
 */
export function renderScatterRegression({
  id = "scatter-regression",
  points = [],
  trapSlope = 1.6,
  trueSlope = 0.85,
  trapLabel = "naive slope",
  trueLabel = "true β",
  x = 64,
  y = 415,
  width = 952,
  height = 470,
  drawP = 1,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const dp = easeOutCubic(clamp(drawP, 0, 1));
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));

  const cx = width / 2;
  const cy = height / 2;
  const scaleX = (width - 160) / 10;
  const scaleY = (height - 120) / 10;

  const mx = (vx) => cx + vx * scaleX;
  const my = (vy) => cy - vy * scaleY;

  const pts = Array.isArray(points) ? points : [];
  const dotsSvg = pts
    .map((pt, idx) => {
      const px = Array.isArray(pt) ? pt[0] : pt.x;
      const py = Array.isArray(pt) ? pt[1] : pt.y;
      const dotP = clamp((dp - (idx / Math.max(1, pts.length)) * 0.45) / 0.35, 0, 1);
      const isOutlier = !Array.isArray(pt) && pt.outlier;
      return `<circle cx="${mx(px).toFixed(1)}" cy="${my(py).toFixed(1)}" r="${(isOutlier ? 8 : 6.5) * dotP}" fill="${isOutlier ? "#EF5B5B" : "#FAF3E3"}" fill-opacity="0.88" />`;
    })
    .join("");

  const xA = -4.2;
  const xB = 4.2;
  const lineP = clamp((dp - 0.35) / 0.65, 0, 1);
  const tx2 = lerp(xA, xB, lineP);
  const [trapLblY, trueLblY] = resolveVerticalLabelCollisions(
    [my(xB * trapSlope) - 12, my(xB * trueSlope) + 28],
    34,
    46,
    height - 36
  );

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
        border-radius:24px;
        background:rgba(20, 12, 8, 0.58);
        border:1.5px solid rgba(242, 184, 75, 0.26);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.36);
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <!-- Crosshair axes -->
        <line x1="60" y1="${cy}" x2="${width - 60}" y2="${cy}" stroke="rgba(250,243,227,0.28)" stroke-width="2" />
        <line x1="${cx}" y1="42" x2="${cx}" y2="${height - 42}" stroke="rgba(250,243,227,0.28)" stroke-width="2" />
        ${dotsSvg}
        <!-- Trap slope (red dashed) -->
        <line
          x1="${mx(xA).toFixed(1)}" y1="${my(xA * trapSlope).toFixed(1)}"
          x2="${mx(tx2).toFixed(1)}" y2="${my(tx2 * trapSlope).toFixed(1)}"
          stroke="#EF5B5B" stroke-width="4" stroke-dasharray="10 8"
        />
        <!-- True slope (solid gold) -->
        <line
          x1="${mx(xA).toFixed(1)}" y1="${my(xA * trueSlope).toFixed(1)}"
          x2="${mx(tx2).toFixed(1)}" y2="${my(tx2 * trueSlope).toFixed(1)}"
          stroke="#F2B84B" stroke-width="5" stroke-linecap="round"
        />
        <text x="${(mx(xB) - 10).toFixed(1)}" y="${trapLblY.toFixed(1)}" text-anchor="end" fill="#FCA5A5" font-family="var(--font-serif)" font-size="24" font-weight="700" opacity="${lineP.toFixed(3)}">${esc(trapLabel)}</text>
        <text x="${(mx(xB) - 10).toFixed(1)}" y="${trueLblY.toFixed(1)}" text-anchor="end" fill="#F2B84B" font-family="var(--font-serif)" font-size="24" font-weight="700" opacity="${lineP.toFixed(3)}">${esc(trueLabel)}</text>
      </svg>
    </div>
  `;
}

/**
 * Monthly/period return bars with upside-dimming animation and optional tilted red stamp.
 */
export function renderBarBreakdown({
  id = "bar-breakdown",
  bars = [],
  dimPositiveP = 0,
  highlightIdx = -1,
  stampText = "",
  stampP = 0,
  itemRevealPs = null,
  x = 64,
  y = 415,
  width = 952,
  height = 470,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(bars) ? bars : [];
  const hasRevealPs = Array.isArray(itemRevealPs);

  const absVals = [];
  for (const b of list) {
    const baseV = Number(typeof b === "object" && b !== null ? b.value : b) || 0;
    absVals.push(Math.abs(baseV));
    if (
      typeof b === "object" &&
      b !== null &&
      b.toValue !== undefined &&
      b.toValue !== null &&
      Number.isFinite(Number(b.toValue))
    ) {
      absVals.push(Math.abs(Number(b.toValue)));
    }
  }
  const maxAbs = Math.max(1, ...absVals);
  const padL = 56;
  const padR = 56;
  const zeroY = height * 0.56;
  const maxBarH = height * 0.36;
  const slotW = (width - padL - padR) / Math.max(1, list.length);
  const barW = Math.min(54, slotW * 0.66);

  const barsSvg = list
    .map((b, idx) => {
      const isObj = typeof b === "object" && b !== null;
      const baseVal = Number(isObj ? b.value : b) || 0;
      const hasTo =
        isObj &&
        b.toValue !== undefined &&
        b.toValue !== null &&
        Number.isFinite(Number(b.toValue));
      const morphP = isObj ? clamp(Number(b._morphP ?? 0), 0, 1) : 0;
      const val = hasTo
        ? lerp(baseVal, Number(b.toValue), easeInOutCubic(morphP))
        : baseVal;
      const label = isObj ? b.label || "" : "";
      const displayVal = isObj
        ? morphP > 0.5 && b.toDisplay != null
          ? String(b.toDisplay)
          : b.display != null
            ? String(b.display)
            : ""
        : "";
      const bx = padL + idx * slotW + (slotW - barW) / 2;

      if (hasRevealPs) {
        const rp = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        if (rp <= 0.01) {
          return `<g opacity="0"><rect x="${bx.toFixed(1)}" y="${zeroY.toFixed(1)}" width="${barW.toFixed(1)}" height="0" /></g>`;
        }
      }

      const grow = hasRevealPs
        ? easeOutCubic(clamp(Number(itemRevealPs[idx] ?? 0), 0, 1))
        : easeOutCubic(p);
      const revealOp = hasRevealPs
        ? easeOutCubic(clamp(Number(itemRevealPs[idx] ?? 0) * 2.2, 0, 1))
        : 1;
      const isPos = val >= 0;
      const bh = (Math.abs(val) / maxAbs) * maxBarH * grow;
      const by = isPos ? zeroY - bh : zeroY;
      const barOp =
        (isPos ? lerp(1, 0.22, clamp(dimPositiveP, 0, 1)) : 1) * revealOp;
      const isHi = idx === highlightIdx;
      const fill = isPos ? "#38D39F" : "#EF5B5B";
      const rectH = hasRevealPs ? Math.max(0, bh) : Math.max(3, bh);
      return `
        <g opacity="${barOp.toFixed(3)}">
          <rect
            x="${bx.toFixed(1)}" y="${by.toFixed(1)}"
            width="${barW.toFixed(1)}" height="${rectH.toFixed(1)}"
            rx="8"
            fill="${fill}"
            stroke="${isHi ? "#FFF2B2" : "none"}"
            stroke-width="${isHi ? 3 : 0}"
          />
          ${
            displayVal
              ? `<text x="${(bx + barW / 2).toFixed(1)}" y="${(isPos ? by - 10 : by + rectH + 22).toFixed(1)}" text-anchor="middle" fill="${fill}" font-family="var(--font-sans)" font-size="18" font-weight="700">${esc(displayVal)}</text>`
              : ""
          }
          ${
            label
              ? `<text x="${(bx + barW / 2).toFixed(1)}" y="${(zeroY + (isPos ? 26 : -12)).toFixed(1)}" text-anchor="middle" fill="rgba(250,243,227,0.72)" font-family="var(--font-sans)" font-size="18">${esc(label)}</text>`
              : ""
          }
        </g>
      `;
    })
    .join("");

  const sp = clamp(stampP, 0, 1);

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
        border-radius:24px;
        background:rgba(20, 12, 8, 0.58);
        border:1.5px solid rgba(242, 184, 75, 0.26);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.36);
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <line x1="${padL}" y1="${zeroY.toFixed(1)}" x2="${width - padR}" y2="${zeroY.toFixed(1)}" stroke="rgba(250,243,227,0.34)" stroke-width="2" />
        ${barsSvg}
      </svg>
      ${
        stampText && sp > 0.01
          ? `<div style="
              position:absolute;
              right:62px;
              top:46px;
              transform:rotate(-11deg) scale(${lerp(2.0, 1.0, easeOutBack(sp, 1.6)).toFixed(3)});
              opacity:${easeOutCubic(clamp(sp * 3, 0, 1)).toFixed(3)};
              padding:8px 22px;
              border:4px solid #EF5B5B;
              border-radius:10px;
              background:rgba(30, 8, 8, 0.86);
              color:#FF6B6B;
              font-family:var(--font-sans);
              font-size:32px;
              font-weight:700;
              letter-spacing:0.12em;
            ">${esc(stampText)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Compact dark gold-bordered metric table for the lower-right host zone.
 */
export function renderCompactMetricTable({
  id = "compact-table",
  columns = [],
  rows = [],
  itemRevealPs = null,
  x = 405,
  y = 960,
  width = 605,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));
  const cols = Array.isArray(columns) ? columns : [];
  const rlist = Array.isArray(rows) ? rows : [];
  const hasRevealPs = Array.isArray(itemRevealPs);

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        border-radius:18px;
        background:rgba(16, 10, 7, 0.86);
        border:1.5px solid rgba(242, 184, 75, 0.55);
        box-shadow:0 12px 30px rgba(0, 0, 0, 0.4);
        overflow:hidden;
      "
    >
      <table style="width:100%;border-collapse:collapse;font-family:var(--font-sans);">
        ${
          cols.length
            ? `<thead>
                <tr style="background:rgba(242, 184, 75, 0.14);border-bottom:1px solid rgba(242, 184, 75, 0.32);">
                  ${cols
                    .map(
                      (c, i) => `<th style="
                        padding:12px 14px;
                        text-align:${i === 0 ? "left" : "right"};
                        font-size:20px;
                        font-weight:700;
                        letter-spacing:0.06em;
                        text-transform:uppercase;
                        color:#F2B84B;
                      ">${esc(c)}</th>`
                    )
                    .join("")}
                </tr>
              </thead>`
            : ""
        }
        <tbody>
          ${rlist
            .map((row, rIdx) => {
              const cells = Array.isArray(row) ? row : row.cells || [];
              const hi = !Array.isArray(row) && row.highlight;
              let rowRevealStyle = "";
              if (hasRevealPs) {
                const rp = clamp(Number(itemRevealPs[rIdx] ?? 0), 0, 1);
                if (rp <= 0.01) {
                  rowRevealStyle =
                    "opacity:0;visibility:hidden;transform:translateY(12px);";
                } else {
                  const rEase = easeOutCubic(rp);
                  rowRevealStyle = `opacity:${rEase.toFixed(3)};transform:translateY(${lerp(12, 0, rEase).toFixed(1)}px);`;
                }
              }
              return `
                <tr style="
                  background:${hi ? "rgba(242, 184, 75, 0.12)" : rIdx % 2 === 1 ? "rgba(255,255,255,0.03)" : "transparent"};
                  border-bottom:${rIdx < rlist.length - 1 ? "1px solid rgba(250,243,227,0.09)" : "none"};
                  ${rowRevealStyle}
                ">
                  ${cells
                    .map(
                      (cell, cIdx) => `<td class="tabular-nums" style="
                        padding:12px 14px;
                        text-align:${cIdx === 0 ? "left" : "right"};
                        font-size:24px;
                        font-weight:${cIdx === 0 || hi ? "700" : "400"};
                        color:#FAF3E3;
                      ">${richTextHTML(cell)}</td>`
                    )
                    .join("")}
                </tr>
              `;
            })
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

function splitLabelLines(text, maxChars = 14) {
  const s = String(text ?? "").trim();
  if (!s) return [];
  if (s.includes("\n")) return s.split("\n").map((l) => l.trim()).filter(Boolean);
  if (s.length <= maxChars) return [s];
  const words = s.split(/\s+/);
  if (words.length === 1) return [s];
  let bestIdx = 1;
  let bestDiff = Infinity;
  for (let i = 1; i < words.length; i += 1) {
    const leftLen = words.slice(0, i).join(" ").length;
    const rightLen = words.slice(i).join(" ").length;
    const diff = Math.abs(leftLen - rightLen);
    if (diff < bestDiff) {
      bestDiff = diff;
      bestIdx = i;
    }
  }
  return [words.slice(0, bestIdx).join(" "), words.slice(bestIdx).join(" ")];
}

function vizToneHex(tone, fallback = "#E6B84C") {
  switch (tone) {
    case "good":
    case "green":
      return "#2FB86E";
    case "warn":
    case "coral":
    case "red":
      return "#EF5B5B";
    case "gold":
    case "amber":
      return "#E6B84C";
    case "alt":
    case "blue":
      return "#60A5FA";
    case "cream":
      return "#FAF3E3";
    case "muted":
      return "#B8A89A";
    default:
      return tone && String(tone).startsWith("#") ? String(tone) : fallback;
  }
}

function hexToRgba(hex, alpha) {
  const clean = String(hex || "#E6B84C").replace("#", "");
  if (clean.length !== 6) return `rgba(230, 184, 76, ${alpha})`;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

/**
 * Smooth Catmull-Rom to cubic Bezier SVG path through points [[x, y], ...].
 * Deterministic, passes cleanly through every point.
 */
function smoothCurvePath(pts, tension = 0.22) {
  if (!pts || pts.length === 0) return "";
  if (pts.length === 1) return `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  if (pts.length === 2) {
    return `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)} L${pts[1][0].toFixed(1)},${pts[1][1].toFixed(1)}`;
  }
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`;
  for (let i = 0; i < pts.length - 1; i += 1) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    const cp1x = p1[0] + (p2[0] - p0[0]) * tension;
    const cp1y = p1[1] + (p2[1] - p0[1]) * tension;
    const cp2x = p2[0] - (p3[0] - p1[0]) * tension;
    const cp2y = p2[1] - (p3[1] - p1[1]) * tension;
    d += ` C${cp1x.toFixed(1)},${cp1y.toFixed(1)} ${cp2x.toFixed(1)},${cp2y.toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d;
}

function sampleSmoothCurve(pts, u, tension = 0.22) {
  if (!pts || pts.length === 0) return [0, 0];
  if (pts.length === 1) return pts[0];
  const clampedU = clamp(u, 0, 1);
  const segCount = pts.length - 1;
  const scaled = clampedU * segCount;
  const i = Math.min(segCount - 1, Math.floor(scaled));
  const t = scaled - i;
  const p0 = pts[Math.max(0, i - 1)];
  const p1 = pts[i];
  const p2 = pts[i + 1];
  const p3 = pts[Math.min(pts.length - 1, i + 2)];
  const cp1x = p1[0] + (p2[0] - p0[0]) * tension;
  const cp1y = p1[1] + (p2[1] - p0[1]) * tension;
  const cp2x = p2[0] - (p3[0] - p1[0]) * tension;
  const cp2y = p2[1] - (p3[1] - p1[1]) * tension;
  const mt = 1 - t;
  const mt2 = mt * mt;
  const t2 = t * t;
  const x =
    mt2 * mt * p1[0] +
    3 * mt2 * t * cp1x +
    3 * mt * t2 * cp2x +
    t2 * t * p2[0];
  const y =
    mt2 * mt * p1[1] +
    3 * mt2 * t * cp1y +
    3 * mt * t2 * cp2y +
    t2 * t * p2[1];
  return [x, y];
}

function approxSmoothCurveLength(pts, tension = 0.22) {
  if (!pts || pts.length < 2) return 1;
  const samples = Math.max(24, pts.length * 10);
  const sampled = [];
  for (let i = 0; i <= samples; i += 1) {
    sampled.push(sampleSmoothCurve(pts, i / samples, tension));
  }
  return polylineLength(sampled);
}

/**
 * 1. Animated floating waterfall bridge (e.g. Equity Value + Debt - Cash = Enterprise Value)
 * with dashed horizontal connectors, crisp value labels, and optional animated shockStep.
 */
export function renderWaterfallBridge({
  id = "waterfall-bridge",
  title = "",
  steps = [],
  shockStep = null,
  shockP = 0,
  x = 64,
  y = 420,
  width = 952,
  height = 490,
  revealCount = null,
  itemRevealPs = null,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(steps) ? steps : [];
  const hasRevealPs = Array.isArray(itemRevealPs);
  const visibleLimit =
    revealCount === null || revealCount === undefined
      ? list.length
      : Math.max(0, Number(revealCount));

  const computeSeries = (valFn) => {
    let running = 0;
    return list.map((step) => {
      const kind = step.kind || "add";
      const rawVal = valFn(step);
      let start = 0;
      let end = 0;
      if (kind === "base") {
        start = 0;
        end = rawVal;
        running = end;
      } else if (kind === "total") {
        start = 0;
        end = rawVal !== 0 ? rawVal : running;
        running = end;
      } else if (kind === "sub") {
        const delta = -Math.abs(rawVal);
        start = running;
        end = running + delta;
        running = end;
      } else {
        const delta = Math.abs(rawVal);
        start = running;
        end = running + delta;
        running = end;
      }
      return { start, end, rawVal };
    });
  };

  // Compute initial, target (morphed), and effective running waterfall bounds
  const initialSeries = computeSeries((step) => Number(step.value) || 0);
  const targetSeries = computeSeries((step) => {
    const hasTo =
      step.toValue !== undefined &&
      step.toValue !== null &&
      Number.isFinite(Number(step.toValue));
    return hasTo ? Number(step.toValue) : Number(step.value) || 0;
  });
  const effectiveSeries = computeSeries((step) => {
    const baseVal = Number(step.value) || 0;
    const hasTo =
      step.toValue !== undefined &&
      step.toValue !== null &&
      Number.isFinite(Number(step.toValue));
    const mp = clamp(Number(step._morphP ?? 0), 0, 1);
    return hasTo ? lerp(baseVal, Number(step.toValue), easeInOutCubic(mp)) : baseVal;
  });

  const computed = list.map((step, idx) => {
    const kind = step.kind || "add";
    const eff = effectiveSeries[idx];
    const morphP = clamp(Number(step._morphP ?? 0), 0, 1);
    const defaultTone =
      kind === "add" ? "warn" : kind === "sub" ? "good" : "gold";
    const color = vizToneHex(step.tone || defaultTone);
    const display =
      morphP > 0.5 && step.toDisplay != null
        ? String(step.toDisplay)
        : step.display != null
          ? String(step.display)
          : String(Number(step.value) || 0);
    return {
      ...step,
      kind,
      start: eff.start,
      end: eff.end,
      morphP,
      color,
      display,
    };
  });

  // Union of initial, morphed target, and effective values keeps Y-axis rock-solid
  const allVals = [0];
  for (const s of initialSeries) allVals.push(s.start, s.end);
  for (const s of targetSeries) allVals.push(s.start, s.end);
  for (const s of effectiveSeries) allVals.push(s.start, s.end);
  const minVal = Math.min(...allVals);
  const maxVal = Math.max(...allVals);
  const span = Math.max(1, maxVal - minVal);
  const yMin = minVal < 0 ? minVal - span * 0.14 : 0;
  const yMax = maxVal + span * 0.22;

  const padL = 44;
  const padR = 44;
  const padT = title ? 76 : 48;
  const padB = 90;
  const plotW = Math.max(120, width - padL - padR);
  const plotH = Math.max(120, height - padT - padB);

  const mapY = (val) =>
    padT + (1 - (val - yMin) / Math.max(1e-6, yMax - yMin)) * plotH;
  const zeroY = mapY(0);

  const slotW = plotW / Math.max(1, computed.length);
  const barW = Math.min(138, slotW * 0.58);

  const connectorsSvg = computed
    .map((item, idx) => {
      if (idx >= computed.length - 1) return "";
      const x1 = padL + idx * slotW + (slotW + barW) / 2;
      const x2 = padL + (idx + 1) * slotW + (slotW - barW) / 2;
      const cy = mapY(item.end);
      let connOp;
      if (hasRevealPs) {
        const rpCur = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        const rpNext = clamp(Number(itemRevealPs[idx + 1] ?? 0), 0, 1);
        const connRp = Math.min(rpCur, rpNext);
        if (connRp <= 0.01) return "";
        connOp = easeOutCubic(clamp(connRp * 2, 0, 1));
      } else {
        const vis = idx < visibleLimit && idx + 1 < visibleLimit;
        connOp = vis ? easeOutCubic(p) : 0.12;
      }
      return `
        <line
          x1="${x1.toFixed(1)}" y1="${cy.toFixed(1)}"
          x2="${x2.toFixed(1)}" y2="${cy.toFixed(1)}"
          stroke="rgba(250, 243, 227, 0.36)"
          stroke-width="2"
          stroke-dasharray="6 6"
          opacity="${connOp.toFixed(3)}"
        />
      `;
    })
    .join("");

  const barsSvg = computed
    .map((item, idx) => {
      const bx = padL + idx * slotW + (slotW - barW) / 2;
      const cx = bx + barW / 2;
      const isTotal = item.kind === "total" || item.kind === "base";

      let barOp;
      let grow;
      if (hasRevealPs) {
        const rp = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        if (rp <= 0.01) {
          const baseY = mapY(item.start);
          return `<g data-step="${idx}" opacity="0"><rect x="${bx.toFixed(1)}" y="${baseY.toFixed(1)}" width="${barW.toFixed(1)}" height="0" /></g>`;
        }
        grow = easeOutCubic(rp);
        barOp = easeOutCubic(clamp(rp * 2.2, 0, 1));
      } else {
        const vis = idx < visibleLimit;
        barOp = vis ? 1 : 0.16;
        grow = easeOutCubic(clamp((p - idx * 0.06) / 0.72, 0, 1));
      }

      const curEnd = lerp(item.start, item.end, grow);
      const yTop = Math.min(mapY(item.start), mapY(curEnd));
      const yBot = Math.max(mapY(item.start), mapY(curEnd));
      const bh = hasRevealPs ? Math.max(0, yBot - yTop) : Math.max(4, yBot - yTop);
      const valY = Math.max(padT + 22, yTop - 14);
      const lines = splitLabelLines(item.label, 14);

      let deltaTagSvg = "";
      if (item.morphP > 0.08 && item.deltaTag) {
        const tagText = String(item.deltaTag);
        const tagOp = easeOutCubic(clamp((item.morphP - 0.08) / 0.25, 0, 1));
        const tagW = Math.max(66, tagText.length * 10 + 22);
        const tagH = 26;
        const minTagY = title ? 48 : 8;
        const tagY = Math.max(minTagY, valY - 52);
        deltaTagSvg = `
          <g opacity="${tagOp.toFixed(3)}">
            <rect
              x="${(cx - tagW / 2).toFixed(1)}" y="${tagY.toFixed(1)}"
              width="${tagW.toFixed(1)}" height="${tagH}"
              rx="13"
              fill="${hexToRgba(item.color, 0.22)}"
              stroke="${item.color}"
              stroke-width="1.5"
            />
            <text
              x="${cx.toFixed(1)}" y="${(tagY + 18).toFixed(1)}"
              text-anchor="middle"
              fill="${item.color}"
              font-family="var(--font-sans)"
              font-size="16"
              font-weight="700"
            >${esc(tagText)}</text>
          </g>
        `;
      }

      return `
        <g data-step="${idx}" opacity="${barOp.toFixed(3)}">
          ${
            isTotal
              ? `<rect
                  x="${(bx - 3).toFixed(1)}" y="${(yTop - 3).toFixed(1)}"
                  width="${(barW + 6).toFixed(1)}" height="${(bh + 6).toFixed(1)}"
                  rx="13"
                  fill="${hexToRgba(item.color, 0.16)}"
                />`
              : ""
          }
          <rect
            x="${bx.toFixed(1)}" y="${yTop.toFixed(1)}"
            width="${barW.toFixed(1)}" height="${bh.toFixed(1)}"
            rx="10"
            fill="${hexToRgba(item.color, isTotal ? 0.88 : 0.78)}"
            stroke="${item.color}"
            stroke-width="${isTotal ? 2.5 : 2}"
          />
          ${deltaTagSvg}
          <text
            x="${cx.toFixed(1)}" y="${valY.toFixed(1)}"
            text-anchor="middle"
            fill="${item.color}"
            font-family="var(--font-sans)"
            font-size="27"
            font-weight="700"
            opacity="${clamp(grow * 1.4, 0, 1).toFixed(3)}"
          >${esc(item.display)}</text>
          ${lines
            .map(
              (ln, lIdx) => `<text
                x="${cx.toFixed(1)}"
                y="${(padT + plotH + 30 + lIdx * 24).toFixed(1)}"
                text-anchor="middle"
                fill="${isTotal ? "#FAF3E3" : "rgba(250, 243, 227, 0.82)"}"
                font-family="var(--font-serif)"
                font-size="21"
                font-weight="${isTotal ? "700" : "400"}"
              >${esc(ln)}</text>`
            )
            .join("")}
        </g>
      `;
    })
    .join("");

  const sp = clamp(shockP, 0, 1);
  const shockScale = easeOutBack(sp, 1.45);
  const shockOp = easeOutCubic(clamp(sp * 2.2, 0, 1));
  const shockColor = shockStep ? vizToneHex(shockStep.tone || "warn") : "#EF5B5B";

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
        border-radius:24px;
        background:rgba(42, 27, 19, 0.78);
        border:1.5px solid rgba(230, 184, 76, 0.30);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.38);
        overflow:hidden;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        ${
          title
            ? `<text x="${padL}" y="42" fill="#FAF3E3" font-family="var(--font-serif)" font-size="27" font-weight="700">${esc(title)}</text>`
            : ""
        }
        <!-- Zero baseline -->
        <line
          x1="${padL}" y1="${zeroY.toFixed(1)}"
          x2="${(width - padR).toFixed(1)}" y2="${zeroY.toFixed(1)}"
          stroke="rgba(250, 243, 227, 0.30)"
          stroke-width="2"
        />
        ${connectorsSvg}
        ${barsSvg}
      </svg>
      ${
        shockStep && sp > 0.01
          ? `<div style="
              position:absolute;
              right:28px;
              top:20px;
              padding:12px 18px;
              border-radius:16px;
              background:rgba(20, 12, 8, 0.92);
              border:2px solid ${shockColor};
              box-shadow:0 12px 28px rgba(0, 0, 0, 0.45), 0 0 22px ${hexToRgba(shockColor, 0.24)};
              opacity:${shockOp.toFixed(3)};
              transform:scale(${clamp(shockScale, 0.4, 1.12).toFixed(3)});
              transform-origin:top right;
              display:flex;
              flex-direction:column;
              gap:3px;
              max-width:340px;
            ">
              ${
                shockStep.label
                  ? `<div style="font-family:var(--font-sans);font-size:17px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:rgba(250,243,227,0.74);">${esc(shockStep.label)}</div>`
                  : ""
              }
              ${
                shockStep.deltaDisplay
                  ? `<div class="tabular-nums" style="font-family:var(--font-sans);font-size:30px;font-weight:700;color:${shockColor};line-height:1.1;">${esc(shockStep.deltaDisplay)}</div>`
                  : ""
              }
              ${
                shockStep.note
                  ? `<div style="font-family:var(--font-serif);font-size:19px;color:#FAF3E3;line-height:1.2;">${richTextHTML(shockStep.note)}</div>`
                  : ""
              }
            </div>`
          : ""
      }
    </div>
  `;
}

/**
 * 2. Smooth SVG quadratic/cubic curve chart for Fixed Income (Bond Price vs Yield convexity,
 * Yield Curves) and Efficient Frontier. Supports animated stroke-dashoffset draw, glowing dots,
 * and an animated shockPoint gliding along a curve.
 */
export function renderCurveChart({
  id = "curve-chart",
  title = "",
  curves = [],
  xLabel = "",
  yLabel = "",
  shockPoint = null,
  shockP = 0,
  x = 64,
  y = 420,
  width = 952,
  height = 490,
  drawP = 1,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const dp = easeOutCubic(clamp(drawP, 0, 1));
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(curves) ? curves : [];

  const curveTitles = list.map((c) => String(c.endLabel || c.label || c.name || "").trim());
  const maxCurveLabelLen = curveTitles.reduce((acc, s) => Math.max(acc, s.length), 0);
  const hasCurveLabels = maxCurveLabelLen > 0;

  const padL = 88;
  const padR = hasCurveLabels ? clamp(Math.round(maxCurveLabelLen * 12.2 + 34), 160, 220) : 72;
  const padT = title ? 68 : 42;
  const padB = 68;
  const plotW = Math.max(120, width - padL - padR);
  const plotH = Math.max(120, height - padT - padB);

  // Normalize points across all curves
  const allX = [];
  const allY = [];
  const normalizedCurves = list.map((c, idx) => {
    const rawPts = Array.isArray(c.points) ? c.points : [];
    const pts = rawPts.map((pt, pIdx) => {
      const px = Array.isArray(pt) ? Number(pt[0]) : Number(pt.x ?? pIdx);
      const py = Array.isArray(pt) ? Number(pt[1]) : Number(pt.y ?? 0);
      if (Number.isFinite(px)) allX.push(px);
      if (Number.isFinite(py)) allY.push(py);
      return {
        x: Number.isFinite(px) ? px : pIdx,
        y: Number.isFinite(py) ? py : 0,
        label: !Array.isArray(pt) ? pt.label || "" : "",
        highlight: !Array.isArray(pt) && Boolean(pt.highlight),
      };
    });
    const defaultTones = ["gold", "good", "alt", "warn"];
    const color = vizToneHex(c.color || c.tone || defaultTones[idx % defaultTones.length]);
    return { ...c, pts, color };
  });

  if (shockPoint && Array.isArray(shockPoint.from)) {
    allX.push(Number(shockPoint.from[0]));
    allY.push(Number(shockPoint.from[1]));
  }
  if (shockPoint && Array.isArray(shockPoint.to)) {
    allX.push(Number(shockPoint.to[0]));
    allY.push(Number(shockPoint.to[1]));
  }
  if (shockPoint && Number.isFinite(Number(shockPoint.x)) && Number.isFinite(Number(shockPoint.y))) {
    allX.push(Number(shockPoint.x));
    allY.push(Number(shockPoint.y));
  }

  const rawMinX = allX.length ? Math.min(...allX) : 0;
  const rawMaxX = allX.length ? Math.max(...allX) : 10;
  const rawMinY = allY.length ? Math.min(...allY) : 0;
  const rawMaxY = allY.length ? Math.max(...allY) : 100;
  const spanX = Math.max(1e-6, rawMaxX - rawMinX);
  const spanY = Math.max(1e-6, rawMaxY - rawMinY);
  const xMin = rawMinX - spanX * 0.04;
  const xMax = rawMaxX + spanX * 0.06;
  const yMin = rawMinY - spanY * 0.12;
  const yMax = rawMaxY + spanY * 0.14;

  const mx = (vx) => padL + ((vx - xMin) / Math.max(1e-6, xMax - xMin)) * plotW;
  const my = (vy) => padT + (1 - (vy - yMin) / Math.max(1e-6, yMax - yMin)) * plotH;

  // Subtle 4-line horizontal + vertical grid
  const gridSvg = [0.25, 0.5, 0.75]
    .map((frac) => {
      const gy = padT + plotH * frac;
      const gx = padL + plotW * frac;
      return `
        <line x1="${padL}" y1="${gy.toFixed(1)}" x2="${(padL + plotW).toFixed(1)}" y2="${gy.toFixed(1)}" stroke="rgba(250,243,227,0.09)" stroke-width="1.25" />
        <line x1="${gx.toFixed(1)}" y1="${padT}" x2="${gx.toFixed(1)}" y2="${(padT + plotH).toFixed(1)}" stroke="rgba(250,243,227,0.07)" stroke-width="1.25" stroke-dasharray="5 7" />
      `;
    })
    .join("");

  const mappedCurves = normalizedCurves.map((c, idx) => {
    const screenPts = c.pts.map((pt) => [mx(pt.x), my(pt.y)]);
    return { ...c, screenPts, curveTitle: curveTitles[idx] || "" };
  });

  // Compute shockPoint geometry first so interior point labels can avoid it
  let shockSvg = "";
  let shockBadgeBox = null;
  const spVal = clamp(shockP, 0, 1);
  if (shockPoint && spVal > 0.01) {
    const spEase = easeOutCubic(spVal);
    const sColor = vizToneHex(shockPoint.tone || "warn");
    let sx = padL + plotW * 0.5;
    let sy = padT + plotH * 0.5;
    let originPt = null;

    const targetCurve = mappedCurves[shockPoint.curveIndex ?? 0];
    if (
      targetCurve &&
      targetCurve.screenPts.length >= 2 &&
      (shockPoint.fromT !== undefined || shockPoint.toT !== undefined)
    ) {
      const fromT = clamp(shockPoint.fromT ?? 0.25, 0, 1);
      const toT = clamp(shockPoint.toT ?? 0.78, 0, 1);
      originPt = sampleSmoothCurve(targetCurve.screenPts, fromT, 0.22);
      const curPt = sampleSmoothCurve(
        targetCurve.screenPts,
        lerp(fromT, toT, spEase),
        0.22
      );
      sx = curPt[0];
      sy = curPt[1];
    } else if (Array.isArray(shockPoint.from) && Array.isArray(shockPoint.to)) {
      const f = [mx(shockPoint.from[0]), my(shockPoint.from[1])];
      const tPt = [mx(shockPoint.to[0]), my(shockPoint.to[1])];
      originPt = f;
      sx = lerp(f[0], tPt[0], spEase);
      sy = lerp(f[1], tPt[1], spEase);
    } else if (
      Number.isFinite(Number(shockPoint.x)) &&
      Number.isFinite(Number(shockPoint.y))
    ) {
      sx = mx(Number(shockPoint.x));
      sy = my(Number(shockPoint.y));
    }

    const shockOp = easeOutCubic(clamp(spVal * 2.5, 0, 1));
    const badgeText = shockPoint.deltaLabel || shockPoint.label || "";
    const badgeW = Math.max(126, badgeText.length * 13 + 32);
    const badgeX = clamp(sx + 18, padL + 8, padL + plotW - badgeW - 6);
    const badgeY = clamp(sy - 56, padT + 6, padT + plotH - 54);
    if (badgeText) {
      shockBadgeBox = { x1: badgeX - 6, y1: badgeY - 6, x2: badgeX + badgeW + 6, y2: badgeY + 50 };
    }

    shockSvg = `
      <g opacity="${shockOp.toFixed(3)}">
        ${
          originPt
            ? `<circle cx="${originPt[0].toFixed(1)}" cy="${originPt[1].toFixed(1)}" r="6" fill="rgba(250,243,227,0.45)" stroke="#FAF3E3" stroke-width="2" />`
            : ""
        }
        <line x1="${sx.toFixed(1)}" y1="${sy.toFixed(1)}" x2="${sx.toFixed(1)}" y2="${(padT + plotH).toFixed(1)}" stroke="${hexToRgba(sColor, 0.52)}" stroke-width="2" stroke-dasharray="5 5" />
        <line x1="${padL}" y1="${sy.toFixed(1)}" x2="${sx.toFixed(1)}" y2="${sy.toFixed(1)}" stroke="${hexToRgba(sColor, 0.52)}" stroke-width="2" stroke-dasharray="5 5" />
        <circle cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="22" fill="${sColor}" fill-opacity="0.24" />
        <circle cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="9.5" fill="${sColor}" stroke="#2A1B13" stroke-width="2.5" />
        ${
          badgeText
            ? `<g transform="translate(${badgeX.toFixed(1)}, ${badgeY.toFixed(1)})">
                <rect x="0" y="0" width="${badgeW.toFixed(1)}" height="44" rx="12" fill="rgba(20, 12, 8, 0.92)" stroke="${sColor}" stroke-width="2" />
                <text x="${(badgeW / 2).toFixed(1)}" y="29" text-anchor="middle" fill="${sColor}" font-family="var(--font-sans)" font-size="22" font-weight="700">${esc(badgeText)}</text>
              </g>`
            : ""
        }
      </g>
    `;
  }

  // Collision-free right-margin Y placement for curve endpoint titles
  const labeledCurveIndices = [];
  const curveEndYs = [];
  mappedCurves.forEach((c, idx) => {
    if (c.curveTitle && c.screenPts.length > 0) {
      labeledCurveIndices.push(idx);
      curveEndYs.push(c.screenPts[c.screenPts.length - 1][1] + 6);
    }
  });
  const resolvedCurveTitleYs = resolveVerticalLabelCollisions(
    curveEndYs,
    32,
    padT + 22,
    padT + plotH - 10
  );
  const curveTitleYByIdx = new Map();
  labeledCurveIndices.forEach((cIdx, pos) => {
    curveTitleYByIdx.set(cIdx, resolvedCurveTitleYs[pos]);
  });

  // Collect & separate interior point labels (right-edge flip + vertical separation vs siblings & shockBadgeBox)
  const interiorLabels = [];
  mappedCurves.forEach((c, cIdx) => {
    c.pts.forEach((pt, pIdx) => {
      if (!pt.label) return;
      const sp = c.screenPts[pIdx];
      const estW = pt.label.length * 12.2 + 8;
      const flipLeft = sp[0] + 14 + estW > padL + plotW - 4;
      const lx = flipLeft ? Math.max(padL + 10, sp[0] - 14) : sp[0] + 14;
      const anchor = flipLeft ? "end" : "start";
      const x1 = flipLeft ? lx - estW : lx;
      const x2 = flipLeft ? lx : lx + estW;
      let ly = clamp(sp[1] - 12, padT + 24, padT + plotH - 12);
      if (
        shockBadgeBox &&
        x2 > shockBadgeBox.x1 &&
        x1 < shockBadgeBox.x2 &&
        ly > shockBadgeBox.y1 &&
        ly - 24 < shockBadgeBox.y2
      ) {
        const belowY = shockBadgeBox.y2 + 24;
        const aboveY = shockBadgeBox.y1 - 8;
        ly = belowY <= padT + plotH - 10 ? belowY : Math.max(padT + 24, aboveY);
      }
      interiorLabels.push({ key: `${cIdx}:${pIdx}`, x: lx, y: ly, x1, x2, anchor });
    });
  });

  // Pairwise horizontal-overlap-aware vertical separation for interior point labels
  for (let pass = 0; pass < 8; pass += 1) {
    let moved = false;
    for (let i = 0; i < interiorLabels.length; i += 1) {
      for (let j = i + 1; j < interiorLabels.length; j += 1) {
        const a = interiorLabels[i];
        const b = interiorLabels[j];
        if (a.x2 + 8 <= b.x1 || b.x2 + 8 <= a.x1) continue;
        const dy = b.y - a.y;
        if (Math.abs(dy) < 28) {
          const dir = dy >= 0 ? 1 : -1;
          const push = (28 - Math.abs(dy)) / 2;
          a.y = clamp(a.y - dir * push, padT + 24, padT + plotH - 12);
          b.y = clamp(b.y + dir * push, padT + 24, padT + plotH - 12);
          moved = true;
        }
      }
    }
    if (!moved) break;
  }
  const interiorLabelMap = new Map(interiorLabels.map((item) => [item.key, item]));

  const curvesSvg = mappedCurves
    .map((c, cIdx) => {
      if (c.screenPts.length === 0) return "";
      const pathD = smoothCurvePath(c.screenPts, 0.22);
      const len = approxSmoothCurveLength(c.screenPts, 0.22);
      const dashOffset = len * (1 - dp);
      const isDashed = Boolean(c.dashed);
      const endPt = c.screenPts[c.screenPts.length - 1];
      const dotOp = clamp((dp - 0.65) / 0.35, 0, 1);

      const keyDots = c.pts
        .map((pt, pIdx) => {
          const isEnd = pIdx === c.pts.length - 1 && !isDashed;
          if (!pt.highlight && !pt.label && !isEnd) return "";
          const sp = c.screenPts[pIdx];
          const lbl = pt.label ? interiorLabelMap.get(`${cIdx}:${pIdx}`) : null;
          return `
            <g opacity="${dotOp.toFixed(3)}">
              <circle cx="${sp[0].toFixed(1)}" cy="${sp[1].toFixed(1)}" r="15" fill="${c.color}" fill-opacity="0.22" />
              <circle cx="${sp[0].toFixed(1)}" cy="${sp[1].toFixed(1)}" r="7" fill="${c.color}" stroke="#2A1B13" stroke-width="2.5" />
              ${
                lbl
                  ? `<text x="${lbl.x.toFixed(1)}" y="${lbl.y.toFixed(1)}" text-anchor="${lbl.anchor}" fill="#FAF3E3" font-family="var(--font-sans)" font-size="21" font-weight="700">${esc(pt.label)}</text>`
                  : ""
              }
            </g>
          `;
        })
        .join("");

      const curveTitle = c.curveTitle;
      const titleFontSize = curveTitle.length > 18 ? 18 : curveTitle.length > 14 ? 20 : 22;
      const titleY = curveTitleYByIdx.get(cIdx) ?? (endPt[1] + 6);
      const titleX = padL + plotW + 14;
      const needsLeader = curveTitle && (Math.abs(titleY - 6 - endPt[1]) > 12 || titleX - endPt[0] > 24);

      return `
        ${
          !isDashed
            ? `<path
                d="${pathD}"
                fill="none"
                stroke="${c.color}"
                stroke-width="${(c.strokeWidth || 4.5) + 4}"
                stroke-linecap="round"
                stroke-opacity="0.22"
                stroke-dasharray="${len.toFixed(1)}"
                stroke-dashoffset="${dashOffset.toFixed(1)}"
                filter="url(#curve-glow-${esc(id)})"
              />`
            : ""
        }
        <path
          d="${pathD}"
          fill="none"
          stroke="${c.color}"
          stroke-width="${c.strokeWidth || (isDashed ? 3.2 : 4.5)}"
          stroke-linecap="round"
          ${
            isDashed
              ? `stroke-dasharray="10 8" opacity="${dp.toFixed(3)}"`
              : `stroke-dasharray="${len.toFixed(1)}" stroke-dashoffset="${dashOffset.toFixed(1)}"`
          }
        />
        ${keyDots}
        ${
          needsLeader
            ? `<line
                x1="${(endPt[0] + 8).toFixed(1)}" y1="${endPt[1].toFixed(1)}"
                x2="${(titleX - 6).toFixed(1)}" y2="${(titleY - 6).toFixed(1)}"
                stroke="${hexToRgba(c.color, 0.55)}"
                stroke-width="1.6"
                stroke-dasharray="4 3"
                opacity="${dotOp.toFixed(3)}"
              />`
            : ""
        }
        ${
          curveTitle
            ? `<text
                x="${titleX.toFixed(1)}"
                y="${titleY.toFixed(1)}"
                text-anchor="start"
                fill="${c.color}"
                font-family="var(--font-serif)"
                font-size="${titleFontSize}"
                font-weight="700"
                opacity="${dotOp.toFixed(3)}"
              >${esc(curveTitle)}</text>`
            : ""
        }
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
        border-radius:24px;
        background:rgba(42, 27, 19, 0.78);
        border:1.5px solid rgba(230, 184, 76, 0.30);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.38);
        overflow:hidden;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <defs>
          <filter id="curve-glow-${esc(id)}" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        ${
          title
            ? `<text x="${padL}" y="40" fill="#FAF3E3" font-family="var(--font-serif)" font-size="27" font-weight="700">${esc(title)}</text>`
            : ""
        }
        ${gridSvg}
        <!-- Axes -->
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${(padT + plotH).toFixed(1)}" stroke="rgba(250,243,227,0.36)" stroke-width="2" />
        <line x1="${padL}" y1="${(padT + plotH).toFixed(1)}" x2="${(padL + plotW).toFixed(1)}" y2="${(padT + plotH).toFixed(1)}" stroke="rgba(250,243,227,0.36)" stroke-width="2" />
        ${
          yLabel
            ? `<text x="${padL - 14}" y="${padT + 14}" text-anchor="end" fill="rgba(250,243,227,0.78)" font-family="var(--font-serif)" font-size="22" font-weight="700">${esc(yLabel)}</text>`
            : ""
        }
        ${
          xLabel
            ? `<text x="${(padL + plotW).toFixed(1)}" y="${(padT + plotH + 42).toFixed(1)}" text-anchor="end" fill="rgba(250,243,227,0.78)" font-family="var(--font-serif)" font-size="22" font-weight="700">${esc(xLabel)}</text>`
            : ""
        }
        ${curvesSvg}
        ${shockSvg}
      </svg>
    </div>
  `;
}

/**
 * 3. 3-column flow/stack diagram for 3-Statement Accounting
 * (Income Statement → Cash Flow → Balance Sheet) or Capital Structure stacks
 * (Debt / Equity / EV), with colored line-item pills, active column highlight,
 * and directional connector arrows between columns.
 */
export function renderCapitalStack({
  id = "capital-stack",
  title = "",
  columns = [],
  arrows = [],
  activeCol = -1,
  itemRevealPs = null,
  x = 64,
  y = 420,
  width = 952,
  height = 490,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const cols = Array.isArray(columns) ? columns : [];
  const hasActive = typeof activeCol === "number" && activeCol >= 0 && activeCol < cols.length;
  const hasColRevealPs = Array.isArray(itemRevealPs);

  const arrowList =
    Array.isArray(arrows) && arrows.length > 0
      ? arrows
      : cols.length > 1
        ? cols.slice(0, -1).map((_, i) => ({ from: i, to: i + 1, tone: "gold" }))
        : [];

  const arrowBetween = (idx) =>
    arrowList.find((a) => a.from === idx && a.to === idx + 1) || null;

  const defaultColTones = ["gold", "alt", "good", "warn"];

  const colsHtml = cols
    .map((col, idx) => {
      const colTone = vizToneHex(col.tone || defaultColTones[idx % defaultColTones.length]);
      const isActive = idx === activeCol;
      const baseColOp = hasActive ? (isActive ? 1 : 0.62) : 1;
      const colScale = isActive ? 1.02 : 1;
      const colRp = hasColRevealPs
        ? clamp(Number(itemRevealPs[idx] ?? 0), 0, 1)
        : 1;
      const colHidden = hasColRevealPs && colRp <= 0.01;
      const colOp = colHidden ? 0 : baseColOp * (hasColRevealPs ? easeOutCubic(colRp) : 1);
      const colDy = hasColRevealPs ? lerp(14, 0, easeOutCubic(colRp)) : 0;
      const items = Array.isArray(col.items) ? col.items : [];
      const arrow = idx < cols.length - 1 ? arrowBetween(idx) : null;
      const arrowColor = arrow ? vizToneHex(arrow.tone || "gold") : "#E6B84C";

      const itemsHtml = items
        .map((item) => {
          const hasItemReveal =
            item._revealP !== undefined && item._revealP !== null;
          const itRp = hasItemReveal ? clamp(Number(item._revealP), 0, 1) : 1;
          const itHidden = hasItemReveal && itRp <= 0.01;
          const itRevealStyle = hasItemReveal
            ? itHidden
              ? "opacity:0;visibility:hidden;transform:translateX(12px);"
              : `opacity:${easeOutCubic(itRp).toFixed(3)};transform:translateX(${lerp(12, 0, easeOutCubic(itRp)).toFixed(1)}px);`
            : "";

          const morphP = clamp(Number(item._morphP ?? 0), 0, 1);
          const morphEase = easeInOutCubic(morphP);
          const activeToneKey =
            item.toTone && morphP > 0.5
              ? item.toTone
              : item.tone || (item.highlight ? "gold" : "cream");
          const itTone = vizToneHex(activeToneKey);
          const isHi = Boolean(item.highlight) || (morphP > 0.08 && morphP < 0.99);

          let rawVal = item.value ?? item.delta;
          if (item.toValue !== undefined && item.toValue !== null && morphP > 0.01) {
            if (typeof rawVal === "number" && typeof item.toValue === "number") {
              rawVal = Math.round(lerp(rawVal, item.toValue, morphEase));
            } else if (morphP > 0.5) {
              rawVal = item.toValue;
            }
          }
          const valPulse =
            morphP > 0.01 && morphP < 0.99
              ? 1 + 0.08 * Math.sin(Math.PI * morphEase)
              : 1;

          return `
            <div style="
              display:flex;
              align-items:center;
              justify-content:space-between;
              gap:8px;
              padding:9px 12px;
              border-radius:11px;
              background:${isHi ? hexToRgba(itTone, 0.20) : "rgba(250, 243, 227, 0.06)"};
              border:1.5px solid ${isHi ? itTone : hexToRgba(itTone, 0.34)};
              ${itRevealStyle}
            ">
              <span style="
                font-family:var(--font-serif);
                font-size:20px;
                font-weight:${isHi ? "700" : "400"};
                color:#FAF3E3;
                line-height:1.15;
              ">${richTextHTML(item.label || "")}</span>
              ${
                rawVal !== undefined && rawVal !== null && rawVal !== ""
                  ? `<span class="tabular-nums" style="
                      font-family:var(--font-sans);
                      font-size:20px;
                      font-weight:700;
                      color:${itTone};
                      white-space:nowrap;
                      transform:scale(${valPulse.toFixed(3)});
                    ">${esc(rawVal)}</span>`
                  : ""
              }
            </div>
          `;
        })
        .join("");

      const cardHtml = `
        <div style="
          flex:1;
          min-width:0;
          height:100%;
          display:flex;
          flex-direction:column;
          gap:10px;
          padding:16px 14px;
          border-radius:18px;
          background:${isActive ? "rgba(24, 15, 10, 0.94)" : "rgba(18, 11, 7, 0.80)"};
          border:${isActive ? "2.5px" : "1.5px"} solid ${isActive ? colTone : hexToRgba(colTone, 0.42)};
          box-shadow:${isActive ? `0 0 28px ${hexToRgba(colTone, 0.28)}, 0 12px 28px rgba(0,0,0,0.45)` : "0 8px 20px rgba(0,0,0,0.28)"};
          opacity:${colOp.toFixed(3)};
          transform:translateY(${colDy.toFixed(1)}px) scale(${colScale.toFixed(3)});
          ${colHidden ? "visibility:hidden;" : ""}
          box-sizing:border-box;
        ">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding-bottom:6px;border-bottom:1px solid ${hexToRgba(colTone, 0.30)};">
            <div>
              <div style="font-family:var(--font-serif);font-size:23px;font-weight:700;color:${colTone};line-height:1.15;">${esc(col.title || "")}</div>
              ${
                col.subtitle
                  ? `<div style="font-family:var(--font-sans);font-size:15px;color:rgba(250,243,227,0.62);margin-top:2px;">${esc(col.subtitle)}</div>`
                  : ""
              }
            </div>
            ${
              col.badge
                ? `<div style="padding:3px 9px;border-radius:8px;background:${hexToRgba(colTone, 0.2)};border:1px solid ${colTone};font-family:var(--font-sans);font-size:15px;font-weight:700;color:${colTone};">${esc(col.badge)}</div>`
                : ""
            }
          </div>
          <div style="flex:1;display:flex;flex-direction:column;gap:8px;justify-content:center;">
            ${itemsHtml}
          </div>
          ${
            col.footer
              ? `<div style="
                  padding-top:8px;
                  border-top:1px dashed rgba(250,243,227,0.20);
                  font-family:var(--font-sans);
                  font-size:18px;
                  font-weight:700;
                  color:${colTone};
                  text-align:center;
                ">${richTextHTML(col.footer)}</div>`
              : ""
          }
        </div>
      `;

      const arrRp = hasColRevealPs
        ? Math.min(colRp, clamp(Number(itemRevealPs[idx + 1] ?? 0), 0, 1))
        : 1;
      const arrOp = hasColRevealPs
        ? arrRp <= 0.01
          ? 0
          : easeOutCubic(arrRp)
        : 1;

      const arrowHtml =
        idx < cols.length - 1
          ? `<div style="
              width:42px;
              flex:0 0 42px;
              display:flex;
              flex-direction:column;
              align-items:center;
              justify-content:center;
              gap:4px;
              opacity:${arrOp.toFixed(3)};
              ${hasColRevealPs && arrRp <= 0.01 ? "visibility:hidden;" : ""}
            ">
              ${
                arrow && arrow.label
                  ? `<div style="font-family:var(--font-sans);font-size:14px;font-weight:700;color:${arrowColor};text-align:center;line-height:1.1;">${esc(arrow.label)}</div>`
                  : ""
              }
              <svg width="36" height="28" viewBox="0 0 36 28" style="display:block;">
                <line x1="2" y1="14" x2="26" y2="14" stroke="${arrowColor}" stroke-width="3.2" stroke-linecap="round" />
                <path d="M20 6 L31 14 L20 22" fill="none" stroke="${arrowColor}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
            </div>`
          : "";

      return cardHtml + arrowHtml;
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
        border-radius:24px;
        background:rgba(42, 27, 19, 0.78);
        border:1.5px solid rgba(230, 184, 76, 0.30);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.38);
        padding:22px 24px;
        box-sizing:border-box;
        display:flex;
        flex-direction:column;
        gap:16px;
      "
    >
      ${
        title
          ? `<div style="font-family:var(--font-serif);font-size:27px;font-weight:700;color:#FAF3E3;line-height:1.15;">${esc(title)}</div>`
          : ""
      }
      <div style="flex:1;min-height:0;display:flex;align-items:stretch;">
        ${colsHtml}
      </div>
    </div>
  `;
}

/**
 * 4. 3 color-bordered rounded price cards (stock gold, call green, put coral)
 * with optional subtitle ("same date · rates = 0") and quizPrompt ("Your turn · comment your answer ↓")
 * for Options/Arbitrage setup & animated ? outro quiz.
 */
export function renderPriceCards({
  id = "price-cards",
  cards = [],
  subtitle = "",
  quizPrompt = "",
  itemRevealPs = null,
  x = 64,
  y = 430,
  width = 952,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(cards) ? cards : [];
  const hasRevealPs = Array.isArray(itemRevealPs);
  const fallbackTones = ["gold", "good", "warn"];

  const cardsHtml = list
    .map((card, idx) => {
      let cardOp = 1;
      let cardScale;
      let cardHidden = false;
      if (hasRevealPs) {
        const rp = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        if (rp <= 0.01) {
          cardOp = 0;
          cardScale = 0.82;
          cardHidden = true;
        } else {
          cardOp = easeOutCubic(clamp(rp * 2, 0, 1));
          cardScale = clamp(easeOutBack(rp, 1.35), 0.72, 1.06);
        }
      } else {
        cardScale = clamp(
          easeOutBack(clamp((p - idx * 0.08) / 0.72, 0, 1), 1.35),
          0.72,
          1.06
        );
      }

      const morphP = clamp(Number(card._morphP ?? 0), 0, 1);
      const flipped = morphP > 0.5;
      const flipScaleX =
        morphP > 0.001 && morphP < 0.999
          ? Math.max(0.06, Math.abs(Math.cos(Math.PI * easeInOutCubic(morphP))))
          : 1;

      const color = vizToneHex(card.tone || fallbackTones[idx % fallbackTones.length]);
      const isMystery =
        card.toMystery !== undefined && flipped
          ? Boolean(card.toMystery)
          : Boolean(card.isMystery);
      const rawVal =
        card.toValue !== undefined && flipped ? card.toValue : card.value;
      const valText = isMystery ? rawVal || "?" : rawVal ?? "";

      return `
        <div style="
          flex:1;
          min-width:0;
          padding:24px 18px 26px;
          border-radius:22px;
          background:rgba(42, 27, 19, 0.88);
          border:2.5px solid ${color};
          box-shadow:0 14px 32px rgba(0, 0, 0, 0.40), 0 0 24px ${hexToRgba(color, isMystery ? 0.28 : 0.14)};
          display:flex;
          flex-direction:column;
          align-items:center;
          justify-content:center;
          gap:8px;
          text-align:center;
          opacity:${cardOp.toFixed(3)};
          transform:scale(${cardScale.toFixed(3)}) scaleX(${flipScaleX.toFixed(3)});
          ${cardHidden ? "visibility:hidden;" : ""}
          box-sizing:border-box;
        ">
          <div style="
            font-family:var(--font-sans);
            font-size:21px;
            font-weight:700;
            letter-spacing:0.08em;
            text-transform:uppercase;
            color:${color};
          ">${esc(card.label || "")}</div>
          ${
            card.sublabel
              ? `<div style="
                  font-family:var(--font-serif);
                  font-size:20px;
                  color:rgba(250, 243, 227, 0.68);
                  line-height:1.15;
                ">${esc(card.sublabel)}</div>`
              : ""
          }
          ${
            isMystery
              ? `<div style="
                  margin-top:8px;
                  width:86px;
                  height:86px;
                  border-radius:50%;
                  background:${hexToRgba(color, 0.18)};
                  border:2.5px dashed ${color};
                  display:flex;
                  align-items:center;
                  justify-content:center;
                  font-family:var(--font-sans);
                  font-size:52px;
                  font-weight:700;
                  color:${color};
                  box-shadow:0 0 22px ${hexToRgba(color, 0.30)};
                ">${esc(valText)}</div>`
              : `<div class="tabular-nums" style="
                  margin-top:6px;
                  font-family:var(--font-sans);
                  font-size:56px;
                  font-weight:700;
                  color:#FAF3E3;
                  line-height:1.05;
                ">${esc(valText)}</div>`
          }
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
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        align-items:center;
        gap:18px;
      "
    >
      <div style="width:100%;display:flex;gap:20px;align-items:stretch;">
        ${cardsHtml}
      </div>
      ${
        subtitle
          ? `<div style="
              font-family:var(--font-serif);
              font-size:25px;
              color:rgba(250, 243, 227, 0.76);
              letter-spacing:0.02em;
              text-align:center;
            ">${richTextHTML(subtitle)}</div>`
          : ""
      }
      ${
        quizPrompt
          ? `<div style="
              padding:12px 28px;
              border-radius:999px;
              background:rgba(42, 27, 19, 0.90);
              border:2px solid rgba(230, 184, 76, 0.72);
              box-shadow:0 10px 24px rgba(0, 0, 0, 0.36);
              font-family:var(--font-serif);
              font-size:26px;
              font-weight:700;
              color:#E6B84C;
              text-align:center;
            ">${richTextHTML(quizPrompt)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * 5. Espresso-styled payoff chart supporting side-by-side Buy Call (green hockey-stick) +
 * Sell Put (coral hockey-stick) smoothly merging (mergeP: 0..1) into the diagonal amber
 * S − K line across (strike-30 / strike / strike+30), plus optional deterministic confetti burst.
 */
export function renderPayoffChart({
  id = "payoff-chart",
  title = "",
  mode = "merged",
  strike = 100,
  callLabel = "Buy Call",
  putLabel = "Sell Put",
  mergedLabel = "S − K",
  mergeP = 1,
  showConfetti = false,
  confettiP = 0,
  x = 64,
  y = 420,
  width = 952,
  height = 490,
  drawP = 1,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const dp = easeOutCubic(clamp(drawP, 0, 1));
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const mp = mode === "split" ? 0 : easeOutCubic(clamp(mergeP, 0, 1));

  const k = Number(strike) || 100;
  const sLow = k - 30;
  const sHigh = k + 30;

  const padT = title ? 72 : 44;
  const padB = 72;
  const plotH = Math.max(120, height - padT - padB);
  const zeroY = padT + plotH * 0.5;
  const payMax = 34;

  const mapPayY = (pay) => zeroY - (pay / payMax) * (plotH * 0.45);

  // Split boxes (left = Buy Call, right = Sell Put) smoothly morphing into unified center box
  const unifiedX = 88;
  const unifiedW = width - 176;
  const splitGap = 64;
  const splitW = (unifiedW - splitGap) / 2;
  const splitLeftX = unifiedX;
  const splitRightX = unifiedX + splitW + splitGap;

  const callBoxX = lerp(splitLeftX, unifiedX, mp);
  const callBoxW = lerp(splitW, unifiedW, mp);
  const putBoxX = lerp(splitRightX, unifiedX, mp);
  const putBoxW = lerp(splitW, unifiedW, mp);

  const mapS = (sVal, bx, bw) => bx + ((sVal - sLow) / (sHigh - sLow)) * bw;

  // Buy Call hockey-stick: (sLow, 0) -> (k, 0) -> (sHigh, +30)
  const callPts = [
    [mapS(sLow, callBoxX, callBoxW), mapPayY(0)],
    [mapS(k, callBoxX, callBoxW), mapPayY(0)],
    [mapS(sHigh, callBoxX, callBoxW), mapPayY(30)],
  ];
  const callD = callPts
    .map((pt, i) => `${i === 0 ? "M" : "L"}${pt[0].toFixed(1)},${pt[1].toFixed(1)}`)
    .join(" ");
  const callLen = polylineLength(callPts);

  // Sell Put hockey-stick: (sLow, -30) -> (k, 0) -> (sHigh, 0)
  const putPts = [
    [mapS(sLow, putBoxX, putBoxW), mapPayY(-30)],
    [mapS(k, putBoxX, putBoxW), mapPayY(0)],
    [mapS(sHigh, putBoxX, putBoxW), mapPayY(0)],
  ];
  const putD = putPts
    .map((pt, i) => `${i === 0 ? "M" : "L"}${pt[0].toFixed(1)},${pt[1].toFixed(1)}`)
    .join(" ");
  const putLen = polylineLength(putPts);

  // Merged S - K diagonal: (sLow, -30) -> (sHigh, +30)
  const mergedPts = [
    [mapS(sLow, unifiedX, unifiedW), mapPayY(-30)],
    [mapS(sHigh, unifiedX, unifiedW), mapPayY(30)],
  ];
  const mergedD = `M${mergedPts[0][0].toFixed(1)},${mergedPts[0][1].toFixed(1)} L${mergedPts[1][0].toFixed(1)},${mergedPts[1][1].toFixed(1)}`;
  const mergedLen = polylineLength(mergedPts);
  const mergedShow = clamp((mp - 0.35) / 0.65, 0, 1);
  const legOp = lerp(1, 0.38, mergedShow);

  const renderAxesForBox = (bx, bw, alpha) => {
    if (alpha <= 0.01) return "";
    const kx = mapS(k, bx, bw);
    return `
      <g opacity="${alpha.toFixed(3)}">
        <line x1="${bx.toFixed(1)}" y1="${zeroY.toFixed(1)}" x2="${(bx + bw).toFixed(1)}" y2="${zeroY.toFixed(1)}" stroke="rgba(250,243,227,0.34)" stroke-width="2" />
        <line x1="${kx.toFixed(1)}" y1="${padT}" x2="${kx.toFixed(1)}" y2="${(padT + plotH).toFixed(1)}" stroke="rgba(250,243,227,0.24)" stroke-width="1.8" stroke-dasharray="6 6" />
        ${[sLow, k, sHigh]
          .map((tick) => {
            const tx = mapS(tick, bx, bw);
            return `<text x="${tx.toFixed(1)}" y="${(padT + plotH + 34).toFixed(1)}" text-anchor="middle" fill="${tick === k ? "#E6B84C" : "rgba(250,243,227,0.72)"}" font-family="var(--font-sans)" font-size="21" font-weight="${tick === k ? "700" : "400"}">${tick}</text>`;
          })
          .join("")}
      </g>
    `;
  };

  // Deterministic celebratory confetti burst
  let confettiSvg = "";
  const cp = clamp(confettiP, 0, 1);
  if (showConfetti && cp > 0.01) {
    const colors = ["#E6B84C", "#2FB86E", "#EF5B5B", "#60A5FA", "#FAF3E3"];
    const originX = mapS(k, unifiedX, unifiedW);
    const originY = zeroY;
    const count = 28;
    const fade = cp < 0.72 ? 1 : clamp(1 - (cp - 0.72) / 0.28, 0, 1);
    const pieces = [];
    for (let i = 0; i < count; i += 1) {
      const angle = ((i * 137.508) % 360) * (Math.PI / 180);
      const speed = 130 + ((i * 53) % 190);
      const dist = speed * easeOutCubic(cp);
      const px = originX + Math.cos(angle) * dist;
      const py = originY + Math.sin(angle) * dist * 0.78 + 115 * cp * cp;
      const rot = (i * 47 + cp * 260) % 360;
      const rw = 8 + (i % 4) * 2.5;
      const rh = 4.5 + (i % 3) * 1.5;
      const col = colors[i % colors.length];
      pieces.push(
        `<rect x="${(-rw / 2).toFixed(1)}" y="${(-rh / 2).toFixed(1)}" width="${rw.toFixed(1)}" height="${rh.toFixed(1)}" rx="2" fill="${col}" transform="translate(${px.toFixed(1)}, ${py.toFixed(1)}) rotate(${rot.toFixed(1)})" />`
      );
    }
    confettiSvg = `<g opacity="${fade.toFixed(3)}">${pieces.join("")}</g>`;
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
        border-radius:24px;
        background:rgba(42, 27, 19, 0.78);
        border:1.5px solid rgba(230, 184, 76, 0.30);
        box-shadow:0 18px 42px rgba(0, 0, 0, 0.38);
        overflow:hidden;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        <defs>
          <filter id="payoff-glow-${esc(id)}" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        ${
          title
            ? `<text x="${unifiedX}" y="42" fill="#FAF3E3" font-family="var(--font-serif)" font-size="27" font-weight="700">${esc(title)}</text>`
            : ""
        }

        <!-- Split axes fade out as unified axis fades in -->
        ${renderAxesForBox(splitLeftX, splitW, 1 - mp)}
        ${renderAxesForBox(splitRightX, splitW, 1 - mp)}
        ${renderAxesForBox(unifiedX, unifiedW, mp)}

        <!-- Plus sign between split charts -->
        ${
          1 - mp > 0.02
            ? `<text x="${(width / 2).toFixed(1)}" y="${(zeroY + 12).toFixed(1)}" text-anchor="middle" fill="#E6B84C" font-family="var(--font-sans)" font-size="40" font-weight="700" opacity="${(1 - mp).toFixed(3)}">+</text>`
            : ""
        }

        <!-- Buy Call (green hockey-stick) -->
        <g opacity="${legOp.toFixed(3)}">
          <path
            d="${callD}"
            fill="none"
            stroke="#2FB86E"
            stroke-width="5"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="${callLen.toFixed(1)}"
            stroke-dashoffset="${(callLen * (1 - dp)).toFixed(1)}"
          />
          <text
            x="${(callPts[2][0] - 6).toFixed(1)}"
            y="${(callPts[2][1] - 14).toFixed(1)}"
            text-anchor="end"
            fill="#2FB86E"
            font-family="var(--font-serif)"
            font-size="23"
            font-weight="700"
          >${esc(callLabel)}</text>
        </g>

        <!-- Sell Put (coral hockey-stick) -->
        <g opacity="${legOp.toFixed(3)}">
          <path
            d="${putD}"
            fill="none"
            stroke="#EF5B5B"
            stroke-width="5"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="${putLen.toFixed(1)}"
            stroke-dashoffset="${(putLen * (1 - dp)).toFixed(1)}"
          />
          <text
            x="${(putPts[0][0] + 6).toFixed(1)}"
            y="${(putPts[0][1] + 28).toFixed(1)}"
            text-anchor="start"
            fill="#EF5B5B"
            font-family="var(--font-serif)"
            font-size="23"
            font-weight="700"
          >${esc(putLabel)}</text>
        </g>

        <!-- Merged S - K diagonal (amber/gold) -->
        ${
          mergedShow > 0.01
            ? `<g opacity="${mergedShow.toFixed(3)}">
                <path
                  d="${mergedD}"
                  fill="none"
                  stroke="#E6B84C"
                  stroke-width="11"
                  stroke-linecap="round"
                  stroke-opacity="0.26"
                  stroke-dasharray="${mergedLen.toFixed(1)}"
                  stroke-dashoffset="${(mergedLen * (1 - dp * mergedShow)).toFixed(1)}"
                  filter="url(#payoff-glow-${esc(id)})"
                />
                <path
                  d="${mergedD}"
                  fill="none"
                  stroke="#E6B84C"
                  stroke-width="5.5"
                  stroke-linecap="round"
                  stroke-dasharray="${mergedLen.toFixed(1)}"
                  stroke-dashoffset="${(mergedLen * (1 - dp * mergedShow)).toFixed(1)}"
                />
                <circle cx="${mapS(k, unifiedX, unifiedW).toFixed(1)}" cy="${zeroY.toFixed(1)}" r="8" fill="#E6B84C" stroke="#2A1B13" stroke-width="2.5" />
                <g transform="translate(${(mergedPts[1][0] - 128).toFixed(1)}, ${(mergedPts[1][1] + 14).toFixed(1)})">
                  <rect x="0" y="0" width="122" height="44" rx="12" fill="rgba(20, 12, 8, 0.90)" stroke="#E6B84C" stroke-width="2" />
                  <text x="61" y="30" text-anchor="middle" fill="#E6B84C" font-family="var(--font-serif)" font-size="25" font-weight="700">${esc(mergedLabel)}</text>
                </g>
              </g>`
            : ""
        }

        ${confettiSvg}
      </svg>
    </div>
  `;
}
