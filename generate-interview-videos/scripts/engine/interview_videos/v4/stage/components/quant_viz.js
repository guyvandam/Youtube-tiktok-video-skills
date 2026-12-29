/**
 * Interview Videos v4 — Quant Visualization Primitives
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

function tonePalette(tone) {
  switch (tone) {
    case "good":
    case "green":
      return { solid: "#34D399", fill: "rgba(52, 211, 153, 0.24)", border: "rgba(52, 211, 153, 0.72)", text: "#6EE7B7" };
    case "warn":
    case "red":
      return { solid: "#F87171", fill: "rgba(248, 113, 113, 0.24)", border: "rgba(248, 113, 113, 0.72)", text: "#FCA5A5" };
    case "alt":
    case "blue":
      return { solid: "#60A5FA", fill: "rgba(96, 165, 250, 0.24)", border: "rgba(96, 165, 250, 0.72)", text: "#93C5FD" };
    case "gold":
      return { solid: "#F5C451", fill: "rgba(245, 196, 81, 0.22)", border: "rgba(245, 196, 81, 0.75)", text: "#FDE68A" };
    default:
      return { solid: "#F7F3E9", fill: "rgba(247, 243, 233, 0.16)", border: "rgba(247, 243, 233, 0.55)", text: "#F7F3E9" };
  }
}

/**
 * Clean 0–50–100 number line with plotted white (small) & emerald (big) dots,
 * sliding dashed gold vertical threshold line, and translucent red/blue/green interval band(s).
 */
export function renderNumberLineThreshold({
  id = "number-line",
  min = 0,
  max = 100,
  mid = 50,
  points = [],
  pointsRevealP = 1,
  threshold = null,
  thresholdLabel = "my threshold",
  band = null,
  bands = null,
  infinityStretchP = 0,
  x = 64,
  y = 650,
  width = 952,
  height = 240,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const padL = 56;
  const padR = 56;
  const lineY = Math.round(height * 0.54);
  const trackW = Math.max(100, width - padL - padR);
  const span = Math.max(1e-6, max - min);
  const mapX = (v) => padL + clamp((Number(v) - min) / span, 0, 1) * trackW;

  const isp = clamp(infinityStretchP, 0, 1);
  const isInfinityMode = isp > 0.02;
  const easedInf = isInfinityMode ? easeInOutCubic(isp) : 0;
  const endTickOp = isInfinityMode ? lerp(1, 0, clamp(easedInf * 1.6, 0, 1)) : 1;
  const infLabelOp = isInfinityMode ? easeOutCubic(clamp((isp - 0.14) / 0.86, 0, 1)) : 0;
  const rayReach = isInfinityMode ? lerp(0, 34, easedInf) : 0;

  const bandList = [];
  if (band) bandList.push(band);
  if (Array.isArray(bands)) bandList.push(...bands);

  const bandsSvg = bandList
    .map((b) => {
      const pal = tonePalette(b.tone || "good");
      const x1 = mapX(Math.min(b.from, b.to));
      const x2 = mapX(Math.max(b.from, b.to));
      const bw = Math.max(4, x2 - x1);
      const midX = x1 + bw / 2;
      return `
        <g>
          <rect
            x="${x1.toFixed(1)}" y="${(lineY - 34).toFixed(1)}"
            width="${bw.toFixed(1)}" height="68"
            rx="12"
            fill="${pal.fill}"
            stroke="${pal.border}"
            stroke-width="2"
          />
          ${
            b.label
              ? `<text
                  x="${midX.toFixed(1)}"
                  y="${(lineY + 62).toFixed(1)}"
                  text-anchor="middle"
                  fill="${pal.text}"
                  font-family="var(--font-serif)"
                  font-size="24"
                  font-weight="700"
                >${esc(b.label)}</text>`
              : ""
          }
        </g>
      `;
    })
    .join("");

  const pts = Array.isArray(points) ? points : [];
  const hasDelayedPts = pts.some((pt) => pt && pt.delayed === true);
  const prp = clamp(pointsRevealP, 0, 1);
  const pulse = 1 + 0.08 * Math.sin(t * 4.5);
  const dotsSvg = pts
    .map((pt) => {
      const ptReveal = hasDelayedPts ? (pt.delayed ? prp : 1) : prp;
      if (ptReveal <= 0.02) return "";
      const ptOp = easeOutCubic(clamp(ptReveal * 1.3, 0, 1));
      const px = mapX(pt.value);
      const pal = tonePalette(pt.tone || "white");
      const labelAbove = pt.labelAbove !== false;
      return `
        <g opacity="${ptOp.toFixed(3)}">
          <circle cx="${px.toFixed(1)}" cy="${lineY}" r="${(18 * pulse).toFixed(1)}" fill="${pal.solid}" fill-opacity="0.22" />
          <circle cx="${px.toFixed(1)}" cy="${lineY}" r="10.5" fill="${pal.solid}" stroke="#0B0F17" stroke-width="3" />
          ${
            pt.label
              ? `<text
                  x="${px.toFixed(1)}"
                  y="${(labelAbove ? lineY - 26 : lineY + 42).toFixed(1)}"
                  text-anchor="middle"
                  fill="${pal.text}"
                  font-family="var(--font-sans)"
                  font-size="24"
                  font-weight="700"
                >${esc(pt.label)}</text>`
              : ""
          }
        </g>
      `;
    })
    .join("");

  const ticks = [min, ...(typeof mid === "number" ? [mid] : []), max];
  const ticksSvg = ticks
    .map((tk) => {
      const tx = mapX(tk);
      const isEndpoint = tk === min || tk === max;
      const tickOp = isEndpoint ? endTickOp : 1;
      if (tickOp <= 0.005) return "";
      return `
        <g opacity="${tickOp.toFixed(3)}">
          <line x1="${tx.toFixed(1)}" y1="${lineY - 12}" x2="${tx.toFixed(1)}" y2="${lineY + 12}" stroke="rgba(247,243,233,0.52)" stroke-width="2.5" />
          <text x="${tx.toFixed(1)}" y="${lineY + 42}" text-anchor="middle" fill="rgba(247,243,233,0.74)" font-family="var(--font-sans)" font-size="22" font-weight="700">${esc(tk)}</text>
        </g>
      `;
    })
    .join("");

  let infinitySvg = "";
  if (isInfinityMode) {
    const leftStart = padL;
    const leftTip = Math.max(12, padL - rayReach);
    const rightStart = padL + trackW;
    const rightTip = Math.min(width - 12, padL + trackW + rayReach);
    const arrowSz = lerp(4, 11, easedInf);
    const infPulse = 1 + 0.04 * Math.sin(t * 4.2);
    infinitySvg = `
      <g>
        <line
          x1="${leftStart.toFixed(1)}" y1="${lineY}"
          x2="${leftTip.toFixed(1)}" y2="${lineY}"
          stroke="#F0BE4F"
          stroke-width="4"
          stroke-linecap="round"
          opacity="${easedInf.toFixed(3)}"
        />
        <polyline
          points="${(leftTip + arrowSz).toFixed(1)},${(lineY - arrowSz * 0.72).toFixed(1)} ${leftTip.toFixed(1)},${lineY} ${(leftTip + arrowSz).toFixed(1)},${(lineY + arrowSz * 0.72).toFixed(1)}"
          fill="none"
          stroke="#F0BE4F"
          stroke-width="4"
          stroke-linecap="round"
          stroke-linejoin="round"
          opacity="${easedInf.toFixed(3)}"
        />
        <line
          x1="${rightStart.toFixed(1)}" y1="${lineY}"
          x2="${rightTip.toFixed(1)}" y2="${lineY}"
          stroke="#F0BE4F"
          stroke-width="4"
          stroke-linecap="round"
          opacity="${easedInf.toFixed(3)}"
        />
        <polyline
          points="${(rightTip - arrowSz).toFixed(1)},${(lineY - arrowSz * 0.72).toFixed(1)} ${rightTip.toFixed(1)},${lineY} ${(rightTip - arrowSz).toFixed(1)},${(lineY + arrowSz * 0.72).toFixed(1)}"
          fill="none"
          stroke="#F0BE4F"
          stroke-width="4"
          stroke-linecap="round"
          stroke-linejoin="round"
          opacity="${easedInf.toFixed(3)}"
        />
        <g opacity="${infLabelOp.toFixed(3)}">
          <text
            x="${(padL - 4).toFixed(1)}"
            y="${lineY + 48}"
            text-anchor="middle"
            fill="#F0BE4F"
            font-family="var(--font-serif)"
            font-size="${(31 * infPulse).toFixed(1)}"
            font-weight="800"
          >−∞</text>
          <text
            x="${(padL + trackW + 4).toFixed(1)}"
            y="${lineY + 48}"
            text-anchor="middle"
            fill="#F0BE4F"
            font-family="var(--font-serif)"
            font-size="${(31 * infPulse).toFixed(1)}"
            font-weight="800"
          >+∞</text>
        </g>
      </g>
    `;
  }

  let thresholdSvg = "";
  if (threshold !== null && threshold !== undefined && Number.isFinite(Number(threshold))) {
    const tx = mapX(threshold);
    thresholdSvg = `
      <g>
        <line
          x1="${tx.toFixed(1)}" y1="26"
          x2="${tx.toFixed(1)}" y2="${height - 26}"
          stroke="#F5C451"
          stroke-width="3.5"
          stroke-dasharray="9 7"
        />
        <rect
          x="${(tx - 102).toFixed(1)}" y="6"
          width="204" height="34"
          rx="10"
          fill="rgba(16, 22, 34, 0.92)"
          stroke="rgba(245, 196, 81, 0.72)"
          stroke-width="1.5"
        />
        <text
          x="${tx.toFixed(1)}" y="29"
          text-anchor="middle"
          fill="#F5C451"
          font-family="var(--font-serif)"
          font-size="21"
          font-weight="700"
        >${esc(thresholdLabel)}</text>
      </g>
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
        border-radius:22px;
        background:rgba(13, 19, 30, 0.68);
        border:1.5px solid rgba(245, 196, 81, 0.24);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;">
        ${bandsSvg}
        <line
          x1="${padL}" y1="${lineY}"
          x2="${(padL + trackW).toFixed(1)}" y2="${lineY}"
          stroke="rgba(247, 243, 233, 0.78)"
          stroke-width="4"
          stroke-linecap="round"
        />
        ${ticksSvg}
        ${infinitySvg}
        ${thresholdSvg}
        ${dotsSvg}
      </svg>
    </div>
  `;
}

/**
 * Clean ivory & mint rounded number cards (e.g., 37 and 71, or "?" before flip).
 */
export function renderCardPair({
  id = "card-pair",
  cards = [],
  x = 140,
  y = 410,
  width = 800,
  enterP = 1,
  flipP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const list = Array.isArray(cards) ? cards : [];

  const cardsHtml = list
    .map((card, idx) => {
      const obj = typeof card === "object" && card !== null ? card : { value: card };
      const revealed = obj.revealed !== false;
      const alreadyRevealed = Boolean(obj.alreadyRevealed);
      const fp = alreadyRevealed ? 1 : revealed ? clamp(flipP, 0, 1) : 0;
      const easedFp = easeInOutCubic(fp);
      const cosVal = Math.abs(Math.cos(easedFp * Math.PI));
      const showFace = alreadyRevealed || (revealed && easedFp >= 0.5);
      const scaleX = alreadyRevealed ? 1 : revealed ? Math.max(0.06, cosVal) : 1;
      const isMidFlip = !alreadyRevealed && revealed && fp > 0.01 && fp < 0.99;
      const edgeGlow = isMidFlip ? Math.max(0, 1 - cosVal * 3.0) : 0;
      const isMint = obj.tone === "mint" || obj.tone === "good" || idx === 1;

      const bg = showFace
        ? isMint
          ? "linear-gradient(160deg, #E2F8EF 0%, #BFEFD9 100%)"
          : "linear-gradient(160deg, #FDF9EE 0%, #EFE6D0 100%)"
        : "linear-gradient(160deg, #1B273B 0%, #101827 100%)";
      const border = edgeGlow > 0.2
        ? "3.5px solid #F5C451"
        : showFace
          ? isMint
            ? "3px solid #34D399"
            : "3px solid #F5C451"
          : "2.5px solid rgba(245, 196, 81, 0.52)";
      const shadow = edgeGlow > 0.05
        ? `0 16px 36px rgba(0, 0, 0, 0.42), 0 0 28px rgba(245, 196, 81, ${(0.58 * edgeGlow).toFixed(2)})`
        : "0 16px 36px rgba(0, 0, 0, 0.42)";
      const numColor = showFace ? (isMint ? "#0D3B2A" : "#1B150E") : "#F5C451";
      const displayVal = showFace ? String(obj.value ?? "") : String(obj.hiddenLabel ?? "?");

      return `
        <div style="
          display:flex;
          flex-direction:column;
          align-items:center;
          gap:10px;
        ">
          <div style="
            position:relative;
            width:210px;
            height:192px;
            border-radius:24px;
            background:${bg};
            border:${border};
            box-shadow:${shadow};
            display:flex;
            flex-direction:column;
            align-items:center;
            justify-content:center;
            transform:scaleX(${scaleX.toFixed(4)});
          ">
            <span class="tabular-nums" style="
              font-family:var(--font-serif);
              font-size:84px;
              font-weight:700;
              color:${numColor};
              line-height:1;
            ">${esc(displayVal)}</span>
            ${
              obj.badge && showFace
                ? `<span style="
                    position:absolute;
                    top:-14px;
                    right:-12px;
                    padding:5px 12px;
                    border-radius:999px;
                    background:#F5C451;
                    color:#111622;
                    font-family:var(--font-sans);
                    font-size:18px;
                    font-weight:700;
                  ">${esc(obj.badge)}</span>`
                : ""
            }
          </div>
          ${
            obj.label
              ? `<div style="
                  font-family:var(--font-serif);
                  font-size:24px;
                  font-weight:700;
                  color:rgba(247, 243, 233, 0.86);
                ">${richTextHTML(obj.label)}</div>`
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
        align-items:flex-start;
        justify-content:center;
        gap:64px;
      "
    >
      ${cardsHtml}
    </div>
  `;
}

/**
 * Reusable 3-card fan for Bayes / card puzzles.
 */
export function renderCardFan({
  id = "card-fan",
  cards = [],
  x = 64,
  y = 420,
  width = 952,
  enterP = 1,
  highlightIndex = -1,
  biasLabel = "",
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const list = Array.isArray(cards) ? cards : [];
  const angles = [-10, 0, 10];

  const cardsHtml = list
    .map((c, idx) => {
      const ang = (angles[idx] ?? (idx - 1) * 8) * easeOutBack(p, 1.2);
      const isHi = idx === highlightIndex;
      const lift = isHi ? -14 + Math.sin(t * 4) * 3 : 0;
      const frontColor = c.frontColor === "red" || c.frontColor === "warn" ? "#EF5B5B" : "#1E293B";
      const backColor = c.backColor === "red" || c.backColor === "warn" ? "#EF5B5B" : "#1E293B";
      return `
        <div style="
          width:200px;
          height:270px;
          border-radius:22px;
          background:linear-gradient(160deg, #FAF3E3 0%, #EAE0C8 100%);
          border:${isHi ? "4px solid #F5C451" : "2.5px solid rgba(255,255,255,0.45)"};
          box-shadow:${isHi ? "0 18px 40px rgba(245, 196, 81, 0.32)" : "0 14px 30px rgba(0, 0, 0, 0.4)"};
          transform:rotate(${ang.toFixed(1)}deg) translateY(${lift.toFixed(1)}px);
          display:flex;
          flex-direction:column;
          align-items:center;
          justify-content:space-between;
          padding:20px 16px;
        ">
          <div style="font-family:var(--font-sans);font-size:20px;font-weight:700;color:#1E293B;letter-spacing:0.06em;">${esc(c.title || `Card ${idx + 1}`)}</div>
          <div style="display:flex;gap:14px;align-items:center;">
            <div style="width:54px;height:54px;border-radius:14px;background:${frontColor};border:2px solid rgba(0,0,0,0.2);"></div>
            <div style="width:54px;height:54px;border-radius:14px;background:${backColor};border:2px solid rgba(0,0,0,0.2);"></div>
          </div>
          <div style="font-family:var(--font-serif);font-size:22px;font-weight:700;color:#1E293B;">${esc(c.subtitle || "")}</div>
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
        display:flex;
        flex-direction:column;
        align-items:center;
        gap:22px;
      "
    >
      <div style="display:flex;align-items:center;justify-content:center;gap:34px;padding-top:16px;">
        ${cardsHtml}
      </div>
      ${
        biasLabel
          ? `<div style="
              padding:10px 24px;
              border-radius:999px;
              background:rgba(245, 196, 81, 0.16);
              border:1.5px solid rgba(245, 196, 81, 0.62);
              font-family:var(--font-sans);
              font-size:24px;
              font-weight:700;
              color:#F5C451;
            ">${richTextHTML(biasLabel)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Reusable equal-weight slot matrix (e.g. Bayes sample-space outcomes).
 */
export function renderSlotMatrix({
  id = "slot-matrix",
  rows = [],
  itemRevealPs = null,
  x = 64,
  y = 420,
  width = 952,
  enterP = 1,
  revealP = 1,
  filterP = 0,
  flipP = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const list = Array.isArray(rows) ? rows : [];
  const hasItemReveal = Array.isArray(itemRevealPs);

  const rowsHtml = list
    .map((row, rowIdx) => {
      const rawRp = hasItemReveal
        ? clamp(Number(itemRevealPs[rowIdx] ?? 0), 0, 1)
        : 1;
      const rowEased = easeOutCubic(rawRp);
      const rowOp = hasItemReveal ? easeOutCubic(clamp(rawRp * 1.4, 0, 1)) : 1;
      const rowDy = hasItemReveal ? lerp(16, 0, rowEased) : 0;

      const cells = Array.isArray(row.cells) ? row.cells : [];
      const cellsHtml = cells
        .map((cell, idx) => {
          const shown = idx / Math.max(1, cells.length) <= clamp(revealP, 0, 1);
          const filteredOut = filterP > 0.05 && cell.keep === false;
          const pal = tonePalette(flipP > 0.5 && cell.flipTone ? cell.flipTone : cell.tone || "gold");
          const cellOp = shown ? (filteredOut ? lerp(1, 0.18, clamp(filterP, 0, 1)) : 1) : 0.08;
          return `
            <div style="
              flex:1;
              height:66px;
              border-radius:14px;
              background:${pal.fill};
              border:2px solid ${pal.border};
              color:${pal.text};
              opacity:${cellOp.toFixed(3)};
              display:flex;
              align-items:center;
              justify-content:center;
              font-family:var(--font-sans);
              font-size:24px;
              font-weight:700;
            ">${esc(flipP > 0.5 && cell.flipLabel ? cell.flipLabel : cell.label || "")}</div>
          `;
        })
        .join("");

      return `
        <div style="display:flex;align-items:center;gap:16px;opacity:${rowOp.toFixed(3)};transform:translateY(${rowDy.toFixed(1)}px);">
          <div style="width:170px;font-family:var(--font-serif);font-size:25px;font-weight:700;color:#F7F3E9;">${richTextHTML(row.label || "")}</div>
          <div style="flex:1;display:flex;gap:10px;">${cellsHtml}</div>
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
        padding:22px 24px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.74);
        border:1.5px solid rgba(245, 196, 81, 0.28);
        display:flex;
        flex-direction:column;
        gap:16px;
      "
    >
      ${rowsHtml}
    </div>
  `;
}

/**
 * Reusable grid for lightbulb / prime / box puzzles.
 * Supports optional SVG micro-grid zoom-out mode (zoomOutP > 0.02) for N = 1,000 bulbs outro twists.
 */
export function renderGridToggle({
  id = "grid-toggle",
  rows = 5,
  cols = 10,
  litCells = [],
  highlightCells = [],
  label = "",
  zoomOutP = 0,
  targetRows = 25,
  targetCols = 40,
  zoomBadge = "N = 1,000 bulbs · how many stay ON?",
  x = 64,
  y = 420,
  width = 952,
  height = 460,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const litSet = new Set(litCells || []);
  const hiSet = new Set(highlightCells || []);
  const total = Math.max(1, rows * cols);

  const zp = clamp(zoomOutP, 0, 1);
  const isZoomMode = zp > 0.02;

  const cellsHtml = [];
  for (let i = 1; i <= total; i += 1) {
    const lit = litSet.has(i);
    const hi = hiSet.has(i);
    cellsHtml.push(`
      <div class="tabular-nums" style="
        border-radius:10px;
        background:${lit ? "rgba(245, 196, 81, 0.28)" : "rgba(255, 255, 255, 0.05)"};
        border:${hi ? "2px solid #34D399" : lit ? "1.5px solid #F5C451" : "1px solid rgba(255,255,255,0.10)"};
        color:${lit ? "#FDE68A" : "rgba(148, 163, 184, 0.65)"};
        display:flex;
        align-items:center;
        justify-content:center;
        font-family:var(--font-sans);
        font-size:${cols > 10 ? 14 : 20}px;
        font-weight:700;
      ">${i}</div>
    `);
  }

  if (!isZoomMode) {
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
          padding:20px;
          border-radius:22px;
          background:rgba(13, 19, 30, 0.72);
          border:1.5px solid rgba(245, 196, 81, 0.25);
          display:flex;
          flex-direction:column;
          gap:12px;
        "
      >
        ${
          label
            ? `<div style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:#F7F3E9;text-align:center;">${richTextHTML(label)}</div>`
            : ""
        }
        <div style="
          flex:1;
          display:grid;
          grid-template-columns:repeat(${cols}, 1fr);
          grid-template-rows:repeat(${rows}, 1fr);
          gap:8px;
        ">${cellsHtml.join("")}</div>
      </div>
    `;
  }

  const easedZ = easeInOutCubic(zp);
  const baseGridOp = lerp(1, 0, clamp(easedZ * 1.45, 0, 1));
  const baseGridScale = lerp(1, 0.42, easedZ);
  const microOp = easeOutCubic(clamp((zp - 0.06) / 0.94, 0, 1));
  const microScale = lerp(1.12, 1, easedZ);
  const badgeOp = easeOutCubic(clamp((zp - 0.22) / 0.78, 0, 1));

  const tRows = Math.max(1, Math.round(targetRows));
  const tCols = Math.max(1, Math.round(targetCols));
  const svgW = Math.max(200, width - 40);
  const svgH = Math.max(160, height - (label ? 84 : 40) - 56);
  const cellW = svgW / tCols;
  const cellH = svgH / tRows;
  const gap = Math.min(2.2, Math.min(cellW, cellH) * 0.16);
  const rw = Math.max(2, cellW - gap);
  const rh = Math.max(2, cellH - gap);
  const radius = Math.min(3, Math.min(rw, rh) * 0.24);
  const qFontSize = Math.max(7.5, Math.min(rw, rh) * 0.78);

  const regularRects = [];
  const squareEls = [];
  const totalTarget = tRows * tCols;
  for (let idx = 1; idx <= totalTarget; idx += 1) {
    const r = Math.floor((idx - 1) / tCols);
    const c = (idx - 1) % tCols;
    const rx = c * cellW + gap * 0.5;
    const ry = r * cellH + gap * 0.5;
    const root = Math.round(Math.sqrt(idx));
    if (root * root === idx) {
      const pulse = 0.62 + 0.38 * Math.sin(t * 4.2 + root * 0.52);
      const cx = rx + rw * 0.5;
      const cy = ry + rh * 0.5;
      squareEls.push(`
        <g>
          <rect
            x="${(rx - 1.5).toFixed(1)}" y="${(ry - 1.5).toFixed(1)}"
            width="${(rw + 3).toFixed(1)}" height="${(rh + 3).toFixed(1)}"
            rx="${(radius + 1).toFixed(1)}"
            fill="#F0BE4F"
            fill-opacity="${(0.24 * pulse).toFixed(3)}"
          />
          <rect
            x="${rx.toFixed(1)}" y="${ry.toFixed(1)}"
            width="${rw.toFixed(1)}" height="${rh.toFixed(1)}"
            rx="${radius.toFixed(1)}"
            fill="#F0BE4F"
            fill-opacity="${(0.56 + 0.36 * pulse).toFixed(3)}"
            stroke="#FDE68A"
            stroke-width="1"
          />
          <text
            data-allow-overlap="true"
            x="${cx.toFixed(1)}"
            y="${(cy + qFontSize * 0.35).toFixed(1)}"
            text-anchor="middle"
            fill="#0B0F17"
            font-family="var(--font-sans)"
            font-size="${qFontSize.toFixed(1)}"
            font-weight="800"
          >?</text>
        </g>
      `);
    } else {
      regularRects.push(
        `<rect x="${rx.toFixed(1)}" y="${ry.toFixed(1)}" width="${rw.toFixed(1)}" height="${rh.toFixed(1)}" rx="${radius.toFixed(1)}" fill="rgba(255,255,255,0.065)" stroke="rgba(255,255,255,0.10)" stroke-width="0.6" />`
      );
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
        padding:20px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.74);
        border:1.5px solid rgba(240, 190, 79, 0.32);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        gap:12px;
      "
    >
      ${
        label
          ? `<div style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:#F7F3E9;text-align:center;">${richTextHTML(label)}</div>`
          : ""
      }
      <div style="position:relative;flex:1;overflow:hidden;">
        ${
          baseGridOp > 0.01
            ? `<div style="
                position:absolute;
                inset:0;
                display:grid;
                grid-template-columns:repeat(${cols}, 1fr);
                grid-template-rows:repeat(${rows}, 1fr);
                gap:8px;
                opacity:${baseGridOp.toFixed(3)};
                transform:scale(${baseGridScale.toFixed(3)});
                transform-origin:center center;
              ">${cellsHtml.join("")}</div>`
            : ""
        }
        <div style="
          position:absolute;
          inset:0;
          display:flex;
          flex-direction:column;
          align-items:center;
          justify-content:space-between;
          opacity:${microOp.toFixed(3)};
        ">
          <svg
            width="${svgW}"
            height="${svgH}"
            viewBox="0 0 ${svgW} ${svgH}"
            style="display:block;transform:scale(${microScale.toFixed(3)});transform-origin:center center;"
          >
            ${regularRects.join("")}
            ${squareEls.join("")}
          </svg>
          ${
            zoomBadge
              ? `<div style="
                  opacity:${badgeOp.toFixed(3)};
                  padding:7px 22px;
                  border-radius:999px;
                  background:rgba(240, 190, 79, 0.16);
                  border:1.5px solid rgba(240, 190, 79, 0.72);
                  box-shadow:0 6px 20px rgba(240, 190, 79, 0.14);
                  font-family:var(--font-sans);
                  font-size:21px;
                  font-weight:700;
                  color:#FDE68A;
                  letter-spacing:0.01em;
                ">${richTextHTML(zoomBadge)}</div>`
              : ""
          }
        </div>
      </div>
    </div>
  `;
}

/**
 * Clean horizontal probability comparison bars.
 */
export function renderComparisonBars({
  id = "comparison-bars",
  items = [],
  itemRevealPs = null,
  x = 64,
  y = 430,
  width = 952,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const list = Array.isArray(items) ? items : [];
  const hasItemReveal = Array.isArray(itemRevealPs);

  const barsHtml = list
    .map((item, idx) => {
      const rawRp = hasItemReveal
        ? clamp(Number(itemRevealPs[idx] ?? 0), 0, 1)
        : 1;
      const itemEased = easeOutCubic(rawRp);
      const itemOp = hasItemReveal ? easeOutCubic(clamp(rawRp * 1.4, 0, 1)) : 1;
      const itemDy = hasItemReveal ? lerp(14, 0, itemEased) : 0;
      const pal = tonePalette(item.tone || "gold");
      const pct = clamp(Number(item.pct ?? item.value ?? 0), 0, 100) * easeOutCubic(p) * itemEased;
      return `
        <div style="display:flex;flex-direction:column;gap:8px;opacity:${itemOp.toFixed(3)};transform:translateY(${itemDy.toFixed(1)}px);">
          <div style="display:flex;justify-content:space-between;align-items:baseline;">
            <span style="font-family:var(--font-serif);font-size:28px;font-weight:700;color:#F7F3E9;">${richTextHTML(item.label || "")}</span>
            <span class="tabular-nums" style="font-family:var(--font-sans);font-size:30px;font-weight:700;color:${pal.text};">${esc(item.valueLabel || `${Math.round(Number(item.pct ?? 0))}%`)}</span>
          </div>
          <div style="
            width:100%;
            height:28px;
            border-radius:999px;
            background:rgba(255, 255, 255, 0.08);
            overflow:hidden;
          ">
            <div style="
              width:${pct.toFixed(2)}%;
              height:100%;
              border-radius:999px;
              background:linear-gradient(90deg, ${pal.solid}, ${pal.text});
              box-shadow:0 0 18px ${pal.fill};
            "></div>
          </div>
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
        padding:26px 28px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.76);
        border:1.5px solid rgba(245, 196, 81, 0.28);
        display:flex;
        flex-direction:column;
        gap:22px;
      "
    >
      ${barsHtml}
    </div>
  `;
}

function shadeHex(hex, factor) {
  const clean = String(hex || "#E2E8F0").replace("#", "").trim();
  const full =
    clean.length === 3
      ? clean[0] + clean[0] + clean[1] + clean[1] + clean[2] + clean[2]
      : clean.padEnd(6, "0").slice(0, 6);
  const num = parseInt(full, 16);
  if (!Number.isFinite(num)) return hex;
  const r = clamp(Math.round(((num >> 16) & 255) * factor), 0, 255);
  const g = clamp(Math.round(((num >> 8) & 255) * factor), 0, 255);
  const b = clamp(Math.round((num & 255) * factor), 0, 255);
  return `#${r.toString(16).padStart(2, "0")}${g.toString(16).padStart(2, "0")}${b.toString(16).padStart(2, "0")}`;
}

/**
 * Clean SVG probability / Markov state tree for Expected Value, Coin Streaks (HH vs HT),
 * Monty Hall, and Dice Stopping puzzles.
 * Nodes: { id, x, y, label, sublabel, tone, depth? } (x, y normalized 0..1)
 * Edges: { from, to, prob, tone, curved? }
 */
export function renderProbTree({
  id = "prob-tree",
  title = "",
  nodes = [],
  edges = [],
  revealDepth = 99,
  highlightPath = [],
  x = 64,
  y = 380,
  width = 952,
  height = 490,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const nodeList = Array.isArray(nodes) ? nodes : [];
  const edgeList = Array.isArray(edges) ? edges : [];
  const hiPath = Array.isArray(highlightPath) ? highlightPath : [];
  const hasHi = hiPath.length > 0;
  const hiNodeSet = new Set(hiPath);
  const hiEdgePairs = new Set();
  for (let i = 0; i < hiPath.length - 1; i += 1) {
    hiEdgePairs.add(`${hiPath[i]}->${hiPath[i + 1]}`);
  }

  const svgPadX = 16;
  const headerH = title ? 56 : 0;
  const svgW = Math.max(200, width - svgPadX * 2);
  const svgH = Math.max(180, height - headerH - 32);
  const innerPadX = 88;
  const innerPadY = 58;
  const innerW = Math.max(80, svgW - innerPadX * 2);
  const innerH = Math.max(80, svgH - innerPadY * 2);

  // Compute node positions & dimensions
  const nodeMap = new Map();
  const adj = new Map();
  const inDeg = new Map();
  for (const n of nodeList) {
    if (!n || n.id === undefined || n.id === null) continue;
    const key = String(n.id);
    const labelStr = String(n.label ?? key);
    const subStr = n.sublabel ? String(n.sublabel) : "";
    const pillW = clamp(Math.max(labelStr.length * 14 + 34, subStr.length * 10.5 + 30, 86), 86, 190);
    const pillH = subStr ? 66 : 50;
    nodeMap.set(key, {
      ...n,
      id: key,
      px: innerPadX + clamp(Number(n.x ?? 0.5), 0, 1) * innerW,
      py: innerPadY + clamp(Number(n.y ?? 0.5), 0, 1) * innerH,
      w: pillW,
      h: pillH,
    });
    adj.set(key, []);
    inDeg.set(key, 0);
  }

  const edgeKeySet = new Set();
  for (const e of edgeList) {
    if (!e) continue;
    const fromKey = String(e.from ?? "");
    const toKey = String(e.to ?? "");
    if (!nodeMap.has(fromKey) || !nodeMap.has(toKey)) continue;
    edgeKeySet.add(`${fromKey}->${toKey}`);
    if (fromKey !== toKey) {
      adj.get(fromKey).push(toKey);
      inDeg.set(toKey, (inDeg.get(toKey) || 0) + 1);
    }
  }

  // Deterministic BFS depth for revealDepth when node.depth is not explicitly given
  const depthMap = new Map();
  const queue = [];
  for (const n of nodeMap.values()) {
    if (typeof n.depth === "number" && Number.isFinite(n.depth)) {
      depthMap.set(n.id, n.depth);
    } else if ((inDeg.get(n.id) || 0) === 0) {
      depthMap.set(n.id, 0);
      queue.push(n.id);
    }
  }
  if (queue.length === 0 && nodeList.length > 0) {
    const firstId = String(nodeList[0].id);
    if (!depthMap.has(firstId)) {
      depthMap.set(firstId, 0);
      queue.push(firstId);
    }
  }
  let head = 0;
  while (head < queue.length) {
    const cur = queue[head++];
    const d = depthMap.get(cur) ?? 0;
    for (const nxt of adj.get(cur) || []) {
      if (!depthMap.has(nxt)) {
        depthMap.set(nxt, d + 1);
        queue.push(nxt);
      }
    }
  }
  for (const key of nodeMap.keys()) {
    if (!depthMap.has(key)) depthMap.set(key, 0);
  }

  const safeId = String(id).replace(/[^a-zA-Z0-9_-]/g, "_");
  const markerTones = ["default", "gold", "good", "warn", "alt"];
  const defsSvg = markerTones
    .map((tk) => {
      const col = tk === "default" ? "rgba(247,243,233,0.75)" : tonePalette(tk).solid;
      return `
        <marker id="pt-arrow-${safeId}-${tk}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="${col}" />
        </marker>
      `;
    })
    .join("");

  const resolveMarkerTone = (tone, isHi) => {
    if (isHi && !tone) return "gold";
    if (tone === "good" || tone === "green") return "good";
    if (tone === "warn" || tone === "red") return "warn";
    if (tone === "alt" || tone === "blue") return "alt";
    if (tone === "gold") return "gold";
    return "default";
  };

  // Render edges
  const edgesSvg = edgeList
    .map((e) => {
      if (!e) return "";
      const fromKey = String(e.from ?? "");
      const toKey = String(e.to ?? "");
      const a = nodeMap.get(fromKey);
      const b = nodeMap.get(toKey);
      if (!a || !b) return "";

      const edgeDepth = Math.max(depthMap.get(fromKey) ?? 0, depthMap.get(toKey) ?? 0);
      const rev = clamp(revealDepth - edgeDepth + 1, 0, 1);
      if (rev <= 0.01) return "";

      const isHi =
        hiEdgePairs.has(`${fromKey}->${toKey}`) ||
        (e.id !== undefined && hiNodeSet.has(String(e.id)));
      const pal = tonePalette(e.tone || (isHi ? "gold" : "default"));
      const mTone = resolveMarkerTone(e.tone, isHi);
      const edgeOp = easeOutCubic(rev) * (hasHi && !isHi ? 0.34 : 0.96);
      const strokeW = isHi ? 3.8 : 2.5;
      const strokeCol = isHi ? (e.tone ? pal.solid : "#F0BE4F") : e.tone ? pal.solid : "rgba(247, 243, 233, 0.56)";

      let pathD = "";
      let labelX = 0;
      let labelY = 0;

      if (fromKey === toKey) {
        // Self-loop above the node (Markov chains)
        const sx = a.px - 16;
        const sy = a.py - a.h * 0.5;
        const ex = a.px + 16;
        const ey = a.py - a.h * 0.5;
        const loopH = 58;
        pathD = `M ${sx.toFixed(1)} ${sy.toFixed(1)} C ${(sx - 28).toFixed(1)} ${(sy - loopH).toFixed(1)}, ${(ex + 28).toFixed(1)} ${(ey - loopH).toFixed(1)}, ${ex.toFixed(1)} ${(ey - 2).toFixed(1)}`;
        labelX = a.px;
        labelY = sy - loopH * 0.78;
      } else {
        const dx = b.px - a.px;
        const dy2 = b.py - a.py;
        const dist = Math.hypot(dx, dy2) || 1;
        const ux = dx / dist;
        const uy = dy2 / dist;

        // Trim endpoints to node pill borders
        const trimA = Math.min(dist * 0.38, Math.hypot(ux * (a.w * 0.5), uy * (a.h * 0.5)) + 4);
        const trimB = Math.min(dist * 0.38, Math.hypot(ux * (b.w * 0.5), uy * (b.h * 0.5)) + 7);
        const x1 = a.px + ux * trimA;
        const y1 = a.py + uy * trimA;
        const x2 = b.px - ux * trimB;
        const y2 = b.py - uy * trimB;

        const hasReverse = edgeKeySet.has(`${toKey}->${fromKey}`);
        const wantCurve = hasReverse || e.curved === true || typeof e.curve === "number";
        if (wantCurve) {
          const bend =
            typeof e.curve === "number"
              ? e.curve
              : hasReverse
                ? Math.min(46, dist * 0.22)
                : Math.min(30, dist * 0.14);
          const nx = -uy;
          const ny = ux;
          const cx = (x1 + x2) * 0.5 + nx * bend;
          const cy = (y1 + y2) * 0.5 + ny * bend;
          pathD = `M ${x1.toFixed(1)} ${y1.toFixed(1)} Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${x2.toFixed(1)} ${y2.toFixed(1)}`;
          // Quadratic Bezier midpoint at t=0.5
          labelX = 0.25 * x1 + 0.5 * cx + 0.25 * x2;
          labelY = 0.25 * y1 + 0.5 * cy + 0.25 * y2;
        } else {
          pathD = `M ${x1.toFixed(1)} ${y1.toFixed(1)} L ${x2.toFixed(1)} ${y2.toFixed(1)}`;
          labelX = (x1 + x2) * 0.5;
          labelY = (y1 + y2) * 0.5;
        }
      }

      const probText = e.prob !== undefined && e.prob !== null && String(e.prob).trim() !== "" ? String(e.prob) : "";
      const pillW = Math.max(46, probText.length * 11.5 + 18);

      return `
        <g opacity="${edgeOp.toFixed(3)}">
          ${
            isHi
              ? `<path d="${pathD}" fill="none" stroke="${strokeCol}" stroke-width="10" stroke-opacity="0.24" stroke-linecap="round" />`
              : ""
          }
          <path
            d="${pathD}"
            fill="none"
            stroke="${strokeCol}"
            stroke-width="${strokeW}"
            stroke-linecap="round"
            marker-end="url(#pt-arrow-${safeId}-${mTone})"
          />
          ${
            probText
              ? `<g>
                  <rect
                    x="${(labelX - pillW * 0.5).toFixed(1)}"
                    y="${(labelY - 14).toFixed(1)}"
                    width="${pillW.toFixed(1)}"
                    height="28"
                    rx="9"
                    fill="#0B0F17"
                    fill-opacity="0.94"
                    stroke="${isHi ? strokeCol : "rgba(247, 243, 233, 0.28)"}"
                    stroke-width="${isHi ? "1.6" : "1.1"}"
                  />
                  <text
                    x="${labelX.toFixed(1)}"
                    y="${(labelY + 6).toFixed(1)}"
                    text-anchor="middle"
                    fill="${isHi ? "#FDE68A" : e.tone ? pal.text : "#F7F3E9"}"
                    font-family="var(--font-sans)"
                    font-size="18"
                    font-weight="700"
                  >${esc(probText)}</text>
                </g>`
              : ""
          }
        </g>
      `;
    })
    .join("");

  // Render nodes
  const nodesSvg = Array.from(nodeMap.values())
    .map((n) => {
      const d = depthMap.get(n.id) ?? 0;
      const rev = clamp(revealDepth - d + 1, 0, 1);
      if (rev <= 0.01) return "";
      const isHi = hiNodeSet.has(n.id);
      const pal = tonePalette(n.tone || (isHi ? "gold" : "default"));
      const nodeOp = easeOutCubic(rev) * (hasHi && !isHi ? 0.44 : 1);
      const rx = n.px - n.w * 0.5;
      const ry = n.py - n.h * 0.5;
      const borderCol = isHi ? (n.tone ? pal.solid : "#F0BE4F") : pal.border;
      const labelY = n.sublabel ? n.py - 5 : n.py + 8;

      return `
        <g opacity="${nodeOp.toFixed(3)}">
          ${
            isHi
              ? `<rect
                  x="${(rx - 5).toFixed(1)}" y="${(ry - 5).toFixed(1)}"
                  width="${(n.w + 10).toFixed(1)}" height="${(n.h + 10).toFixed(1)}"
                  rx="20"
                  fill="${borderCol}"
                  fill-opacity="0.22"
                />`
              : ""
          }
          <rect
            x="${rx.toFixed(1)}" y="${ry.toFixed(1)}"
            width="${n.w.toFixed(1)}" height="${n.h.toFixed(1)}"
            rx="16"
            fill="#0F172A"
          />
          <rect
            x="${rx.toFixed(1)}" y="${ry.toFixed(1)}"
            width="${n.w.toFixed(1)}" height="${n.h.toFixed(1)}"
            rx="16"
            fill="${pal.fill}"
            stroke="${borderCol}"
            stroke-width="${isHi ? "3" : "2"}"
          />
          <text
            x="${n.px.toFixed(1)}"
            y="${labelY.toFixed(1)}"
            text-anchor="middle"
            fill="${isHi ? "#FDE68A" : pal.text}"
            font-family="var(--font-sans)"
            font-size="22"
            font-weight="700"
          >${esc(n.label ?? n.id)}</text>
          ${
            n.sublabel
              ? `<text
                  x="${n.px.toFixed(1)}"
                  y="${(n.py + 19).toFixed(1)}"
                  text-anchor="middle"
                  fill="rgba(247, 243, 233, 0.78)"
                  font-family="var(--font-sans)"
                  font-size="16"
                  font-weight="600"
                >${esc(n.sublabel)}</text>`
              : ""
          }
        </g>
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
        padding:16px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.76);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        gap:8px;
      "
    >
      ${
        title
          ? `<div style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:#F7F3E9;text-align:center;line-height:1.2;padding:4px 0;">${richTextHTML(title)}</div>`
          : ""
      }
      <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;flex:1;">
        <defs>${defsSvg}</defs>
        ${edgesSvg}
        ${nodesSvg}
      </svg>
    </div>
  `;
}

function normalizeCubeCategory(raw) {
  const s = String(raw ?? "all").trim().toLowerCase();
  if (!s || s === "all" || s === "none") return "all";
  if (s === "corner" || s === "corners") return "corners";
  if (s === "edge" || s === "edges") return "edges";
  if (s === "face" || s === "faces" || s === "center" || s === "centers") return "centers";
  if (s === "core" || s === "cores" || s === "inner" || s === "interior" || s === "unpainted") return "core";
  return "all";
}

/**
 * Iconic isometric N×N×N painted cube (default 3×3×3 = 27 sub-cubes drawn in back-to-front painter's order).
 * Supports explodeP (0..1) separation, highlightCategory ("all"|"corners"|"edges"|"centers"|"core" + aliases),
 * smooth beat-triggered transitions via prevHighlightCategory + highlightP (0..1),
 * and animated scaleToN + scaleP (0..1) outro twist (e.g. 10×10×10).
 */
export function renderIsometricCube({
  id = "isometric-cube",
  size = 3,
  paintedColor = "#EF5B5B",
  coreColor = "#E2E8F0",
  explodeP = 0,
  highlightCategory = "all",
  prevHighlightCategory = null,
  highlightP = 1,
  scaleToN = null,
  scaleP = 0,
  x = 64,
  y = 380,
  width = 952,
  height = 500,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));

  const N = Math.max(2, Math.round(Number(size) || 3));
  const ep = easeInOutCubic(clamp(explodeP, 0, 1));
  const spRaw = scaleToN ? clamp(scaleP, 0, 1) : 0;
  const isScaleOutro = Boolean(scaleToN) && spRaw > 0.02;
  const sp = isScaleOutro ? easeInOutCubic(spRaw) : 0;

  const svgW = Math.max(240, width - 32);
  const svgH = Math.max(220, height - 32);
  const cos30 = 0.8660254037844386;
  const sin30 = 0.5;
  const floatY = Math.sin(t * 2.2) * 3.5;

  // Base cube unit size scaled to fit container cleanly even when fully exploded
  const maxSpan = Math.min(svgW * 0.78, (svgH - (isScaleOutro ? 56 : 16)) * 0.88);
  const baseUnit = maxSpan / (N * 2.15);
  const u = baseUnit * lerp(1, 0.72, ep);
  const centerIdx = (N - 1) / 2;
  const spread = 1 + ep * 0.74;
  const originX = svgW * 0.5;
  const originY = svgH * (isScaleOutro ? 0.46 : 0.51) + floatY;

  const project = (px, py, pz, unit = u, ox = originX, oy = originY) => [
    ox + (px - py) * cos30 * unit,
    oy + (px + py) * sin30 * unit - pz * unit,
  ];
  const polyPts = (pts) => pts.map(([ax, ay]) => `${ax.toFixed(1)},${ay.toFixed(1)}`).join(" ");

  const paintTop = shadeHex(paintedColor, 1.12);
  const paintLeft = shadeHex(paintedColor, 0.90);
  const paintRight = shadeHex(paintedColor, 0.72);

  const coreTop = shadeHex(coreColor, 1.04);
  const coreLeft = shadeHex(coreColor, 0.84);
  const coreRight = shadeHex(coreColor, 0.66);

  const goldTop = "#F5C451";
  const goldLeft = "#DDA632";
  const goldRight = "#B8841E";

  const cat = normalizeCubeCategory(highlightCategory);
  const prevCat =
    prevHighlightCategory !== null && prevHighlightCategory !== undefined
      ? normalizeCubeCategory(prevHighlightCategory)
      : cat;
  const hp = prevCat === cat ? 1 : easeInOutCubic(clamp(highlightP, 0, 1));
  const baseCubeOp = isScaleOutro ? lerp(1, 0, clamp(sp * 1.45, 0, 1)) : 1;

  // Build sub-cubes in strict back-to-front painter's order (ascending ix + iy + iz)
  let baseCubesSvg = "";
  if (baseCubeOp > 0.01) {
    const cubes = [];
    for (let ix = 0; ix < N; ix += 1) {
      for (let iy = 0; iy < N; iy += 1) {
        for (let iz = 0; iz < N; iz += 1) {
          cubes.push({ ix, iy, iz, depth: ix + iy + iz });
        }
      }
    }
    cubes.sort((a, b) => a.depth - b.depth || a.iz - b.iz || a.ix - b.ix || a.iy - b.iy);

    const pulseCore = 1 + 0.09 * Math.sin(t * 4.5);
    const pieces = cubes.map(({ ix, iy, iz }) => {
      const paintedFaces =
        (ix === 0 || ix === N - 1 ? 1 : 0) +
        (iy === 0 || iy === N - 1 ? 1 : 0) +
        (iz === 0 || iz === N - 1 ? 1 : 0);

      let pieceCat = "core";
      if (paintedFaces === 3) pieceCat = "corners";
      else if (paintedFaces === 2) pieceCat = "edges";
      else if (paintedFaces === 1) pieceCat = "centers";

      const prevSelected = prevCat === "all" || prevCat === pieceCat;
      const currSelected = cat === "all" || cat === pieceCat;
      const prevPieceOp = prevSelected ? 1 : 0.16;
      const currPieceOp = currSelected ? 1 : 0.16;
      const pieceOp = prevCat === cat ? currPieceOp : lerp(prevPieceOp, currPieceOp, hp);

      const coreGlowStrength =
        pieceCat !== "core"
          ? 0
          : lerp(prevCat === "core" ? 1 : 0, cat === "core" ? 1 : 0, hp);
      const isGlowingCore = coreGlowStrength > 0.5;
      const isActiveAccent =
        (currSelected && cat !== "all" && hp >= 0.5) ||
        (prevSelected && prevCat !== "all" && hp < 0.5);

      // Center each cube around (0, 0, 0) in grid space so explosion is radial
      const gx = (ix - centerIdx) * spread - 0.5;
      const gy = (iy - centerIdx) * spread - 0.5;
      const gz = (iz - centerIdx) * spread - 0.5;

      const extTop = iz === N - 1;
      const extRight = ix === N - 1;
      const extLeft = iy === N - 1;

      const fTop = isGlowingCore ? goldTop : extTop ? paintTop : coreTop;
      const fLeft = isGlowingCore ? goldLeft : extLeft ? paintLeft : coreLeft;
      const fRight = isGlowingCore ? goldRight : extRight ? paintRight : coreRight;

      const strokeCol = isGlowingCore
        ? "#FEF08A"
        : isActiveAccent
          ? "#FDE68A"
          : "#0B0F17";
      const strokeW = isGlowingCore ? 2.2 : isActiveAccent ? 1.6 : 1.3;

      const topPoly = polyPts([
        project(gx, gy, gz + 1),
        project(gx + 1, gy, gz + 1),
        project(gx + 1, gy + 1, gz + 1),
        project(gx, gy + 1, gz + 1),
      ]);
      const leftPoly = polyPts([
        project(gx, gy + 1, gz + 1),
        project(gx + 1, gy + 1, gz + 1),
        project(gx + 1, gy + 1, gz),
        project(gx, gy + 1, gz),
      ]);
      const rightPoly = polyPts([
        project(gx + 1, gy, gz + 1),
        project(gx + 1, gy + 1, gz + 1),
        project(gx + 1, gy + 1, gz),
        project(gx + 1, gy, gz),
      ]);

      let auraSvg = "";
      if (coreGlowStrength > 0.02) {
        const [acx, acy] = project(gx + 0.5, gy + 0.5, gz + 0.5);
        auraSvg = `
          <circle cx="${acx.toFixed(1)}" cy="${acy.toFixed(1)}" r="${(u * 1.45 * pulseCore).toFixed(1)}" fill="#F0BE4F" fill-opacity="${(0.24 * coreGlowStrength).toFixed(3)}" />
          <circle cx="${acx.toFixed(1)}" cy="${acy.toFixed(1)}" r="${(u * 0.95 * pulseCore).toFixed(1)}" fill="#FDE68A" fill-opacity="${(0.22 * coreGlowStrength).toFixed(3)}" />
        `;
      }

      return `
        <g opacity="${pieceOp.toFixed(3)}">
          ${auraSvg}
          <polygon points="${topPoly}" fill="${fTop}" stroke="${strokeCol}" stroke-width="${strokeW}" stroke-linejoin="round" />
          <polygon points="${leftPoly}" fill="${fLeft}" stroke="${strokeCol}" stroke-width="${strokeW}" stroke-linejoin="round" />
          <polygon points="${rightPoly}" fill="${fRight}" stroke="${strokeCol}" stroke-width="${strokeW}" stroke-linejoin="round" />
        </g>
      `;
    });

    baseCubesSvg = `<g opacity="${baseCubeOp.toFixed(3)}">${pieces.join("")}</g>`;
  }

  // Scaled N×N×N outro cube (e.g., 10×10×10 = 1,000 pieces)
  let scaledCubeSvg = "";
  if (isScaleOutro) {
    const targetN = Math.max(3, Math.round(Number(scaleToN) || 10));
    const outOp = easeOutCubic(clamp((spRaw - 0.1) / 0.9, 0, 1));
    const scaleAnim = lerp(0.84, 1, sp);
    const bigSpan = Math.min(svgW * 0.72, (svgH - 64) * 0.86) * scaleAnim;
    const bigU = bigSpan / (targetN * 2.05);
    const half = targetN / 2;
    const ox = svgW * 0.5;
    const oy = svgH * 0.44 + floatY;

    const projBig = (px, py, pz) => project(px - half, py - half, pz - half, bigU, ox, oy);
    const quads = [];

    // Top face (z = targetN)
    for (let ix = 0; ix < targetN; ix += 1) {
      for (let iy = 0; iy < targetN; iy += 1) {
        const pts = polyPts([
          projBig(ix, iy, targetN),
          projBig(ix + 1, iy, targetN),
          projBig(ix + 1, iy + 1, targetN),
          projBig(ix, iy + 1, targetN),
        ]);
        quads.push(`<polygon points="${pts}" fill="${paintTop}" fill-opacity="0.82" stroke="#0B0F17" stroke-width="0.9" stroke-linejoin="round" />`);
      }
    }
    // Left face (y = targetN)
    for (let ix = 0; ix < targetN; ix += 1) {
      for (let iz = 0; iz < targetN; iz += 1) {
        const pts = polyPts([
          projBig(ix, targetN, iz + 1),
          projBig(ix + 1, targetN, iz + 1),
          projBig(ix + 1, targetN, iz),
          projBig(ix, targetN, iz),
        ]);
        quads.push(`<polygon points="${pts}" fill="${paintLeft}" fill-opacity="0.82" stroke="#0B0F17" stroke-width="0.9" stroke-linejoin="round" />`);
      }
    }
    // Right face (x = targetN)
    for (let iy = 0; iy < targetN; iy += 1) {
      for (let iz = 0; iz < targetN; iz += 1) {
        const pts = polyPts([
          projBig(targetN, iy, iz + 1),
          projBig(targetN, iy + 1, iz + 1),
          projBig(targetN, iy + 1, iz),
          projBig(targetN, iy, iz),
        ]);
        quads.push(`<polygon points="${pts}" fill="${paintRight}" fill-opacity="0.82" stroke="#0B0F17" stroke-width="0.9" stroke-linejoin="round" />`);
      }
    }

    // Inner (N-2)^3 glowing wireframe hint + pulsing gold "?"
    const innerTop = polyPts([
      projBig(1, 1, targetN - 1),
      projBig(targetN - 1, 1, targetN - 1),
      projBig(targetN - 1, targetN - 1, targetN - 1),
      projBig(1, targetN - 1, targetN - 1),
    ]);
    const innerLeft = polyPts([
      projBig(1, targetN - 1, targetN - 1),
      projBig(targetN - 1, targetN - 1, targetN - 1),
      projBig(targetN - 1, targetN - 1, 1),
      projBig(1, targetN - 1, 1),
    ]);
    const innerRight = polyPts([
      projBig(targetN - 1, 1, targetN - 1),
      projBig(targetN - 1, targetN - 1, targetN - 1),
      projBig(targetN - 1, targetN - 1, 1),
      projBig(targetN - 1, 1, 1),
    ]);
    const qPulse = 1 + 0.06 * Math.sin(t * 4.4);

    scaledCubeSvg = `
      <g opacity="${outOp.toFixed(3)}">
        ${quads.join("")}
        <polygon points="${innerTop}" fill="#F0BE4F" fill-opacity="0.16" stroke="#FDE68A" stroke-width="2" stroke-dasharray="6 4" />
        <polygon points="${innerLeft}" fill="#F0BE4F" fill-opacity="0.12" stroke="#FDE68A" stroke-width="2" stroke-dasharray="6 4" />
        <polygon points="${innerRight}" fill="#F0BE4F" fill-opacity="0.10" stroke="#FDE68A" stroke-width="2" stroke-dasharray="6 4" />
        <circle cx="${ox.toFixed(1)}" cy="${oy.toFixed(1)}" r="${(34 * qPulse).toFixed(1)}" fill="rgba(11, 15, 23, 0.86)" stroke="#F0BE4F" stroke-width="2.5" />
        <text
          x="${ox.toFixed(1)}"
          y="${(oy + 15).toFixed(1)}"
          text-anchor="middle"
          fill="#F0BE4F"
          font-family="var(--font-serif)"
          font-size="44"
          font-weight="800"
        >?</text>
      </g>
    `;
  }

  // Category legend pill (supports smooth crossfade when prevHighlightCategory !== highlightCategory)
  let catBadgeHtml = "";
  if (!isScaleOutro || sp < 0.35) {
    const innerN = Math.max(0, N - 2);
    const catMetaMap = {
      corners: { label: "Corners · 3 painted faces", count: 8, tone: "warn" },
      edges: { label: "Edges · 2 painted faces", count: 12 * innerN, tone: "alt" },
      centers: { label: "Centers · 1 painted face", count: 6 * innerN * innerN, tone: "good" },
      core: { label: "Core · 0 painted faces", count: innerN * innerN * innerN, tone: "gold" },
    };
    const outroFade = isScaleOutro ? lerp(1, 0, clamp(sp * 3, 0, 1)) : 1;
    const renderPill = (cKey, alpha) => {
      const meta = catMetaMap[cKey];
      if (!meta || alpha <= 0.01) return "";
      const pal = tonePalette(meta.tone);
      return `
        <div style="
          position:absolute;
          top:16px;
          right:18px;
          opacity:${(alpha * outroFade).toFixed(3)};
          padding:7px 18px;
          border-radius:999px;
          background:${pal.fill};
          border:1.5px solid ${pal.border};
          font-family:var(--font-sans);
          font-size:19px;
          font-weight:700;
          color:${pal.text};
        ">${esc(meta.label)} · <span class="tabular-nums">${meta.count}</span></div>
      `;
    };
    if (prevCat !== cat) {
      catBadgeHtml =
        (prevCat !== "all" ? renderPill(prevCat, 1 - hp) : "") +
        (cat !== "all" ? renderPill(cat, hp) : "");
    } else if (cat !== "all") {
      catBadgeHtml = renderPill(cat, 1);
    }
  }

  // Outro twist badge for scaleToN
  let scaleBadgeHtml = "";
  if (isScaleOutro) {
    const targetN = Math.max(3, Math.round(Number(scaleToN) || 10));
    const badgeOp = easeOutCubic(clamp((spRaw - 0.22) / 0.78, 0, 1));
    scaleBadgeHtml = `
      <div style="
        position:absolute;
        left:50%;
        bottom:16px;
        transform:translateX(-50%);
        white-space:nowrap;
        opacity:${badgeOp.toFixed(3)};
        padding:8px 24px;
        border-radius:999px;
        background:rgba(240, 190, 79, 0.16);
        border:1.5px solid rgba(240, 190, 79, 0.76);
        box-shadow:0 8px 24px rgba(0, 0, 0, 0.36);
        font-family:var(--font-sans);
        font-size:21px;
        font-weight:700;
        color:#FDE68A;
      ">Now scale to ${targetN} × ${targetN} × ${targetN}: how many have 0 painted faces?</div>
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
        padding:16px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.74);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        align-items:center;
        justify-content:center;
      "
    >
      <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;">
        ${baseCubesSvg}
        ${scaledCubeSvg}
      </svg>
      ${catBadgeHtml}
      ${scaleBadgeHtml}
    </div>
  `;
}


function scoreboardBumpScale(bumpP) {
  const u = clamp(Number(bumpP) || 0, 0, 1);
  if (u <= 0.001 || u >= 0.999) return 1;
  return 1 + 0.24 * Math.sin(Math.PI * Math.pow(u, 0.72));
}

function renderScoreboardBar(scoreboard, { leftBumpP = 0, rightBumpP = 0 } = {}) {
  if (!scoreboard || typeof scoreboard !== "object") return "";
  const leftName = String(scoreboard.leftName ?? "Host");
  const leftScore = scoreboard.leftScore ?? scoreboard.host ?? 0;
  const rightName = String(scoreboard.rightName ?? "You");
  const rightScore = scoreboard.rightScore ?? scoreboard.you ?? 0;
  const leftScale = scoreboardBumpScale(leftBumpP);
  const rightScale = scoreboardBumpScale(rightBumpP);
  const leftShadow = leftScale > 1.02 ? "text-shadow:0 0 18px rgba(240, 190, 79, 0.78);" : "";
  const rightShadow = rightScale > 1.02 ? "text-shadow:0 0 18px rgba(96, 165, 250, 0.82);" : "";
  return `
    <div data-scoreboard="true" style="
      align-self:center;
      display:inline-flex;
      align-items:center;
      gap:18px;
      padding:8px 26px;
      border-radius:999px;
      background:rgba(11, 15, 23, 0.86);
      border:1.5px solid rgba(240, 190, 79, 0.44);
      box-shadow:0 8px 20px rgba(0, 0, 0, 0.32);
    ">
      <span style="font-family:var(--font-sans);font-size:22px;font-weight:700;color:rgba(247, 243, 233, 0.84);">${esc(leftName)}</span>
      <span class="tabular-nums" data-score-side="left" data-bump-scale="${leftScale.toFixed(3)}" style="display:inline-block;transform:scale(${leftScale.toFixed(3)});${leftShadow}font-family:var(--font-serif);font-size:30px;font-weight:800;color:#F0BE4F;line-height:1;">${esc(leftScore)}</span>
      <span style="font-family:var(--font-sans);font-size:22px;font-weight:700;color:rgba(247, 243, 233, 0.42);">—</span>
      <span class="tabular-nums" data-score-side="right" data-bump-scale="${rightScale.toFixed(3)}" style="display:inline-block;transform:scale(${rightScale.toFixed(3)});${rightShadow}font-family:var(--font-serif);font-size:30px;font-weight:800;color:#60A5FA;line-height:1;">${esc(rightScore)}</span>
      <span style="font-family:var(--font-sans);font-size:22px;font-weight:700;color:rgba(247, 243, 233, 0.84);">${esc(rightName)}</span>
    </div>
  `;
}

/**
 * Archetype #6: Binomial / Coin-Flip Bet — crisp rows×cols grid of metallic coins (H gold, T silver, ? slate)
 * with parabolic toss arc + multi-half-turn spin, optional top scoreboard with score-pop, simSummary badge, and biasLabel.
 */
export function renderCoinGrid({
  id = "coin-grid",
  rows = 2,
  cols = 5,
  coins = [],
  flipP = 1,
  tossP = null,
  matchGlowP = 1,
  trialIndex = 0,
  scoreboard = null,
  leftBumpP = 0,
  rightBumpP = 0,
  simSummary = "",
  biasLabel = "",
  x = 64,
  y = 380,
  width = 952,
  height = 480,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const rCount = Math.max(1, Math.round(Number(rows) || 2));
  const cCount = Math.max(1, Math.round(Number(cols) || 5));
  const total = rCount * cCount;
  const hasToss = typeof tossP === "number" && Number.isFinite(tossP);
  const fp = clamp(Number(hasToss ? tossP : (flipP ?? 1)), 0, 1);
  const glowP = easeOutCubic(clamp(Number(matchGlowP ?? 1), 0, 1));
  const trIdx = Number(trialIndex) || 0;
  const coinList = Array.isArray(coins) ? coins : [];

  const headerH = scoreboard ? 62 : 0;
  const footerH = simSummary || biasLabel ? 58 : 0;
  const availW = Math.max(180, width - 64);
  const availH = Math.max(140, height - 48 - headerH - footerH);
  const gapX = cCount > 6 ? 14 : 24;
  const gapY = rCount > 3 ? 14 : 22;
  const cellW = (availW - gapX * (cCount - 1)) / cCount;
  const cellH = (availH - gapY * (rCount - 1)) / rCount;
  const coinSz = Math.max(44, Math.min(118, Math.floor(Math.min(cellW, cellH))));
  const fontSize = Math.round(coinSz * 0.48);

  const coinsHtml = [];
  for (let i = 0; i < total; i += 1) {
    const raw = coinList[i];
    const obj = typeof raw === "object" && raw !== null ? raw : { side: raw };
    const sideStr = String(obj.side ?? obj.face ?? obj.value ?? "?").trim().toUpperCase();
    const side = sideStr === "H" || sideStr === "HEADS" ? "H" : sideStr === "T" || sideStr === "TAILS" ? "T" : "?";
    const isHi = Boolean(obj.highlight) && glowP > 0.05;

    const delay = hasToss
      ? (total > 1 ? (i / (total - 1)) * 0.14 : 0)
      : (total > 1 ? (i / (total - 1)) * 0.22 : 0);
    const flightEnd = hasToss ? 0.58 + delay : 1;
    const itemFp =
      typeof obj.flipP === "number"
        ? clamp(obj.flipP, 0, 1)
        : fp >= 0.999
          ? 1
          : fp <= 0.001
            ? 0
            : hasToss
              ? fp
              : clamp((fp - delay) / 0.78, 0, 1);

    const isMidAir = side !== "?" && itemFp > 0.005 && itemFp < 0.995;
    let scaleX = 1;
    let tossY = 0;
    let displaySide = side;
    let showFace = side !== "?" && itemFp >= 0.5;
    let midEdge = 0;

    if (hasToss && isMidAir) {
      // Parabolic vertical toss arc + multi-half-turn spin with mid-air H/T alternation.
      // All coins land by fp = 0.72 (flightEnd in [0.58, 0.72]) so landed faces match post-landing glow & score pop.
      if (itemFp < delay) {
        tossY = 0;
        scaleX = 1;
        showFace = false;
      } else if (itemFp < flightEnd) {
        const u = clamp((itemFp - delay) / Math.max(1e-6, flightEnd - delay), 0, 1);
        tossY = -4 * u * (1 - u) * 34;
        const spinAngle = easeInOutCubic(u) * Math.PI * 3;
        const cosVal = Math.abs(Math.cos(spinAngle));
        scaleX = Math.max(0.08, cosVal);
        midEdge = Math.max(0, 1 - cosVal * 2.8);
        const halfTurn = Math.floor(spinAngle / Math.PI + i + trIdx);
        displaySide = halfTurn % 2 === 0 ? "H" : "T";
        showFace = true;
      } else {
        const s = clamp((itemFp - flightEnd) / Math.max(1e-6, 1 - flightEnd), 0, 1);
        tossY = -Math.sin(s * Math.PI) * (1 - s) * 6;
        scaleX = 1;
        displaySide = side;
        showFace = true;
      }
    } else if (side !== "?") {
      const easedFp = easeInOutCubic(itemFp);
      const cosVal = Math.abs(Math.cos(easedFp * Math.PI));
      scaleX = Math.max(0.08, cosVal);
      showFace = easedFp >= 0.5;
      midEdge = isMidAir ? Math.max(0, 1 - cosVal * 2.8) : 0;
      tossY = isMidAir ? -4 * itemFp * (1 - itemFp) * 18 : 0;
    }

    const pulse = isHi ? 1 + 0.04 * glowP * Math.sin(t * 5.0 + i * 0.6) : 1;

    let bg = "radial-gradient(circle at 32% 28%, #263449 0%, #111827 72%, #0B0F17 100%)";
    let rimColor = "rgba(240, 190, 79, 0.45)";
    let innerRim = "rgba(240, 190, 79, 0.22)";
    let textColor = "#F0BE4F";
    let glyph = "?";
    let glow = "0 10px 22px rgba(0, 0, 0, 0.42)";

    if (showFace && displaySide === "H") {
      bg = "radial-gradient(circle at 30% 25%, #FEF08A 0%, #F0BE4F 48%, #B47B1B 100%)";
      rimColor = "#FDE68A";
      innerRim = "rgba(11, 15, 23, 0.26)";
      textColor = "#0B0F17";
      glyph = "H";
      glow = isHi
        ? `0 0 28px rgba(240, 190, 79, ${(0.62 * glowP).toFixed(2)}), 0 10px 22px rgba(0, 0, 0, 0.45)`
        : "0 0 16px rgba(240, 190, 79, 0.26), 0 10px 20px rgba(0, 0, 0, 0.4)";
    } else if (showFace && displaySide === "T") {
      bg = "radial-gradient(circle at 30% 25%, #F1F5F9 0%, #94A3B8 52%, #475569 100%)";
      rimColor = "#CBD5E1";
      innerRim = "rgba(11, 15, 23, 0.24)";
      textColor = "#0B0F17";
      glyph = "T";
      glow = isHi
        ? `0 0 24px rgba(148, 163, 184, ${(0.56 * glowP).toFixed(2)}), 0 10px 22px rgba(0, 0, 0, 0.45)`
        : "0 10px 20px rgba(0, 0, 0, 0.42)";
    }

    if (midEdge > 0.15) {
      glow = `0 0 26px rgba(240, 190, 79, ${(0.55 * midEdge).toFixed(2)}), 0 10px 20px rgba(0, 0, 0, 0.4)`;
    }

    coinsHtml.push(`
      <div style="display:flex;align-items:center;justify-content:center;">
        <div data-coin-idx="${i}" data-coin-face="${glyph}" style="
          width:${coinSz}px;
          height:${coinSz}px;
          border-radius:50%;
          background:${bg};
          border:3px solid ${rimColor};
          box-shadow:${glow};
          transform:translateY(${tossY.toFixed(1)}px) scaleX(${scaleX.toFixed(4)}) scale(${pulse.toFixed(3)});
          display:flex;
          align-items:center;
          justify-content:center;
          position:relative;
        ">
          <div style="
            position:absolute;
            inset:6px;
            border-radius:50%;
            border:1.5px solid ${innerRim};
            pointer-events:none;
          "></div>
          <span style="
            font-family:var(--font-serif);
            font-size:${fontSize}px;
            font-weight:800;
            color:${textColor};
            line-height:1;
            user-select:none;
          ">${glyph}</span>
        </div>
      </div>
    `);
  }

  const footerItems = [];
  if (simSummary) {
    footerItems.push(`
      <div style="
        padding:8px 22px;
        border-radius:999px;
        background:rgba(52, 211, 153, 0.18);
        border:1.5px solid rgba(52, 211, 153, 0.7);
        font-family:var(--font-sans);
        font-size:21px;
        font-weight:700;
        color:#6EE7B7;
      ">${richTextHTML(simSummary)}</div>
    `);
  }
  if (biasLabel) {
    footerItems.push(`
      <div style="
        padding:8px 22px;
        border-radius:999px;
        background:rgba(240, 190, 79, 0.16);
        border:1.5px solid rgba(240, 190, 79, 0.65);
        font-family:var(--font-sans);
        font-size:21px;
        font-weight:700;
        color:#FDE68A;
      ">${richTextHTML(biasLabel)}</div>
    `);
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
        padding:22px 28px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.76);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        justify-content:space-between;
        gap:14px;
      "
    >
      ${renderScoreboardBar(scoreboard, { leftBumpP, rightBumpP })}
      <div style="
        flex:1;
        display:grid;
        grid-template-columns:repeat(${cCount}, 1fr);
        grid-template-rows:repeat(${rCount}, 1fr);
        column-gap:${gapX}px;
        row-gap:${gapY}px;
        align-items:center;
        justify-items:center;
      ">
        ${coinsHtml.join("")}
      </div>
      ${
        footerItems.length > 0
          ? `<div style="display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;">${footerItems.join("")}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Archetype #6: Vertical Binomial / Probability Histogram.
 * Highlights modeIndex in sky-blue (#60A5FA) and highlightIndices in warm ivory/gold,
 * with percentage labels above bars, optional bottom callout, and per-bar itemRevealPs speech sync.
 */
export function renderDistributionBars({
  id = "distribution-bars",
  title = "",
  labels = [],
  values = [],
  highlightIndices = [],
  modeIndex = -1,
  callout = "",
  itemRevealPs = null,
  x = 64,
  y = 380,
  width = 952,
  height = 480,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const valList = Array.isArray(values) ? values.map((v) => Math.max(0, Number(v) || 0)) : [];
  const lblList = Array.isArray(labels) ? labels : [];
  const count = Math.max(valList.length, lblList.length);
  const hiSet = new Set(Array.isArray(highlightIndices) ? highlightIndices : []);
  const hasItemReveal = Array.isArray(itemRevealPs);

  const maxVal = Math.max(...valList, 1e-6);
  const isUnitProb = maxVal <= 1.0001 && valList.some((v) => v > 0 && v < 1);

  const headerH = title ? 44 : 0;
  const footerH = callout ? 52 : 0;
  const svgW = Math.max(240, width - 44);
  const svgH = Math.max(160, height - 40 - headerH - footerH);

  const padL = 24;
  const padR = 24;
  const padTop = 40;
  const padBottom = 42;
  const plotW = Math.max(100, svgW - padL - padR);
  const plotH = Math.max(80, svgH - padTop - padBottom);
  const baseY = padTop + plotH;

  const slotW = count > 0 ? plotW / count : plotW;
  const barGap = Math.max(6, Math.min(18, slotW * 0.2));
  const barW = Math.max(10, slotW - barGap);
  const pctFontSize = count > 11 ? 15 : count > 8 ? 18 : 21;
  const xFontSize = count > 11 ? 17 : 21;

  // Faint horizontal reference guides
  const gridSvg = [0.25, 0.5, 0.75, 1]
    .map((frac) => {
      const gy = baseY - plotH * frac;
      return `<line x1="${padL}" y1="${gy.toFixed(1)}" x2="${(padL + plotW).toFixed(1)}" y2="${gy.toFixed(1)}" stroke="rgba(247, 243, 233, 0.08)" stroke-width="1" stroke-dasharray="5 5" />`;
    })
    .join("");

  const safeId = String(id).replace(/[^a-zA-Z0-9_-]/g, "_");
  const defsSvg = `
    <linearGradient id="dist-mode-${safeId}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#93C5FD" />
      <stop offset="100%" stop-color="#3B82F6" />
    </linearGradient>
    <linearGradient id="dist-hi-${safeId}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FEF08A" />
      <stop offset="100%" stop-color="#F0BE4F" />
    </linearGradient>
    <linearGradient id="dist-base-${safeId}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="rgba(247, 243, 233, 0.34)" />
      <stop offset="100%" stop-color="rgba(148, 163, 184, 0.16)" />
    </linearGradient>
  `;

  const barsSvg = [];
  for (let i = 0; i < count; i += 1) {
    const rawV = valList[i] ?? 0;
    const rawRp = hasItemReveal ? clamp(Number(itemRevealPs[i] ?? 0), 0, 1) : 1;
    const barScale = easeOutCubic(p) * easeOutCubic(rawRp);
    const lblOp = hasItemReveal ? easeOutCubic(clamp(rawRp * 1.4, 0, 1)) : 1;

    const bh = Math.max(rawV > 0 ? 3 : 0, (rawV / maxVal) * plotH * 0.94 * barScale);
    const bx = padL + i * slotW + barGap * 0.5;
    const by = baseY - bh;
    const cx = bx + barW * 0.5;

    const isMode = i === modeIndex;
    const isHi = !isMode && hiSet.has(i);
    const fillRef = isMode
      ? `url(#dist-mode-${safeId})`
      : isHi
        ? `url(#dist-hi-${safeId})`
        : `url(#dist-base-${safeId})`;
    const strokeCol = isMode
      ? "#93C5FD"
      : isHi
        ? "#FDE68A"
        : "rgba(247, 243, 233, 0.32)";
    const valCol = isMode ? "#93C5FD" : isHi ? "#FDE68A" : "rgba(247, 243, 233, 0.72)";

    const pctNum = isUnitProb ? rawV * 100 : rawV;
    const pctText =
      pctNum <= 0
        ? "0%"
        : pctNum >= 10
          ? `${Math.round(pctNum * 10) / 10}%`
          : `${pctNum.toFixed(1)}%`;
    const xLabel = lblList[i] !== undefined ? String(lblList[i]) : String(i);

    barsSvg.push(`
      <g opacity="${lblOp.toFixed(3)}">
        ${
          isMode
            ? `<rect x="${(bx - 3).toFixed(1)}" y="${(by - 3).toFixed(1)}" width="${(barW + 6).toFixed(1)}" height="${(bh + 3).toFixed(1)}" rx="10" fill="#60A5FA" fill-opacity="0.22" />`
            : ""
        }
        <rect
          x="${bx.toFixed(1)}"
          y="${by.toFixed(1)}"
          width="${barW.toFixed(1)}"
          height="${bh.toFixed(1)}"
          rx="8"
          fill="${fillRef}"
          stroke="${strokeCol}"
          stroke-width="${isMode || isHi ? "2" : "1.2"}"
        />
        <text
          x="${cx.toFixed(1)}"
          y="${Math.max(18, by - 10).toFixed(1)}"
          text-anchor="middle"
          fill="${valCol}"
          font-family="var(--font-sans)"
          font-size="${pctFontSize}"
          font-weight="${isMode || isHi ? "800" : "600"}"
        >${esc(pctText)}</text>
        <text
          x="${cx.toFixed(1)}"
          y="${(baseY + 28).toFixed(1)}"
          text-anchor="middle"
          fill="${isMode ? "#93C5FD" : isHi ? "#FDE68A" : "rgba(247, 243, 233, 0.8)"}"
          font-family="var(--font-sans)"
          font-size="${xFontSize}"
          font-weight="${isMode || isHi ? "800" : "700"}"
        >${esc(xLabel)}</text>
      </g>
    `);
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
        padding:20px 22px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.76);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:space-between;
        gap:8px;
      "
    >
      ${
        title
          ? `<div style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:#F7F3E9;text-align:center;line-height:1.2;">${richTextHTML(title)}</div>`
          : ""
      }
      <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;flex:1;">
        <defs>${defsSvg}</defs>
        ${gridSvg}
        <line x1="${padL}" y1="${baseY.toFixed(1)}" x2="${(padL + plotW).toFixed(1)}" y2="${baseY.toFixed(1)}" stroke="rgba(247, 243, 233, 0.48)" stroke-width="2" />
        ${barsSvg.join("")}
      </svg>
      ${
        callout
          ? `<div style="
              padding:7px 24px;
              border-radius:999px;
              background:rgba(96, 165, 250, 0.16);
              border:1.5px solid rgba(96, 165, 250, 0.68);
              font-family:var(--font-serif);
              font-size:22px;
              font-weight:700;
              color:#93C5FD;
            ">${richTextHTML(callout)}</div>`
          : ""
      }
    </div>
  `;
}

function parsePlayingCard(raw, fallbackIdx) {
  const defaultSuits = ["♠", "♥", "♦", "♣"];
  const defaultRanks = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"];
  if (raw === undefined || raw === null || raw === "") {
    const suit = defaultSuits[Math.floor(fallbackIdx / 13) % 4];
    const rank = defaultRanks[fallbackIdx % 13];
    return { rank, suit, isRed: suit === "♥" || suit === "♦" };
  }
  const mapSuit = (s) => {
    const u = String(s || "").trim().toUpperCase();
    if (u === "H" || u === "♥") return "♥";
    if (u === "D" || u === "♦") return "♦";
    if (u === "C" || u === "♣") return "♣";
    if (u === "S" || u === "♠") return "♠";
    return u;
  };
  if (typeof raw === "object") {
    const suit = mapSuit(raw.suit ?? "♠");
    const rank = String(raw.rank ?? raw.value ?? "A").toUpperCase();
    const isRed =
      raw.color === "red" ||
      raw.red === true ||
      suit === "♥" ||
      suit === "♦";
    return { rank, suit, isRed };
  }
  const str = String(raw).trim();
  const match = str.match(/^(10|[2-9AJQKajqk])\s*([♠♥♦♣SHDCshdc]?)$/);
  if (match) {
    const rank = match[1].toUpperCase();
    const suit = match[2] ? mapSuit(match[2]) : defaultSuits[Math.floor(fallbackIdx / 13) % 4];
    return { rank, suit, isRed: suit === "♥" || suit === "♦" };
  }
  const suit = str.includes("♥") || str.includes("♦") ? (str.includes("♥") ? "♥" : "♦") : "";
  return { rank: str.slice(0, 3), suit, isRed: suit === "♥" || suit === "♦" };
}

/**
 * Archetype #7: Compact 4×13 Shuffled 52-Card Deck.
 * Deals row-by-row up to revealCount, with bright pulsing gold highlight frames around matchPairs
 * (e.g. [[4,5], [18,19]]) and optional scoreLabel pill.
 */
export function renderDeckGrid({
  id = "deck-grid",
  cards = [],
  revealCount = 52,
  dealP = null,
  matchPairs = [],
  matchGlowP = 1,
  scoreboard = null,
  leftBumpP = 0,
  rightBumpP = 0,
  scoreLabel = "",
  x = 64,
  y = 380,
  width = 952,
  height = 480,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const rows = 4;
  const cols = 13;
  const total = rows * cols;
  const hasDeal = typeof dealP === "number" && Number.isFinite(dealP);
  const dp = hasDeal ? clamp(dealP, 0, 1) : 1;
  const effectiveRevNum = hasDeal && dp < 0.72 ? (dp / 0.72) * total : Number(revealCount ?? 52);
  const revNum = effectiveRevNum;
  const glowP = easeOutCubic(clamp(Number(matchGlowP ?? 1), 0, 1));
  const srcCards = Array.isArray(cards) ? cards : [];

  const pairs = [];
  const matchedIndices = new Set();
  if (Array.isArray(matchPairs)) {
    for (const item of matchPairs) {
      if (Array.isArray(item) && item.length >= 2) {
        const a = Number(item[0]);
        const b = Number(item[1]);
        if (Number.isInteger(a) && Number.isInteger(b)) {
          pairs.push([Math.min(a, b), Math.max(a, b)]);
          matchedIndices.add(a);
          matchedIndices.add(b);
        }
      } else if (typeof item === "number" && Number.isInteger(item)) {
        matchedIndices.add(item);
      }
    }
  }

  const headerH = scoreboard ? 62 : 0;
  const footerH = scoreLabel ? 54 : 0;
  const svgW = Math.max(300, width - 36);
  const svgH = Math.max(180, height - 36 - headerH - footerH);
  const padX = 10;
  const padY = 10;
  const gapX = 7;
  const gapY = 10;
  const cardW = (svgW - padX * 2 - gapX * (cols - 1)) / cols;
  const cardH = (svgH - padY * 2 - gapY * (rows - 1)) / rows;
  const rankFont = Math.max(14, Math.min(24, Math.round(cardW * 0.36)));
  const suitFont = Math.max(13, Math.min(22, Math.round(cardW * 0.34)));

  const cardPos = (idx) => {
    const r = Math.floor(idx / cols);
    const c = idx % cols;
    return {
      cx: padX + c * (cardW + gapX),
      cy: padY + r * (cardH + gapY),
      r,
      c,
    };
  };

  const pulse = 0.65 + 0.35 * Math.sin(t * 5.2);
  const cardsSvg = [];

  for (let i = 0; i < total; i += 1) {
    const { cx, cy } = cardPos(i);
    const rev = clamp(revNum - i, 0, 1);
    if (rev <= 0.01) {
      cardsSvg.push(`
        <rect
          x="${cx.toFixed(1)}" y="${cy.toFixed(1)}"
          width="${cardW.toFixed(1)}" height="${cardH.toFixed(1)}"
          rx="7"
          fill="rgba(255, 255, 255, 0.035)"
          stroke="rgba(255, 255, 255, 0.10)"
          stroke-width="1"
        />
      `);
      continue;
    }

    const cOp = easeOutCubic(rev);
    const dealSlideX = hasDeal && rev < 0.999 ? lerp(-10, 0, cOp) : 0;
    const dealSlideY = hasDeal && rev < 0.999 ? lerp(-12, 0, cOp) : 0;
    const card = parsePlayingCard(srcCards[i], i);
    const isMatched = matchedIndices.has(i) && glowP > 0.05;
    const ink = card.isRed ? "#DC2626" : "#0F172A";
    const midX = cx + cardW * 0.5;
    const midY = cy + cardH * 0.5;

    cardsSvg.push(`
      <g opacity="${cOp.toFixed(3)}" transform="translate(${dealSlideX.toFixed(1)}, ${dealSlideY.toFixed(1)})">
        <rect
          x="${cx.toFixed(1)}" y="${cy.toFixed(1)}"
          width="${cardW.toFixed(1)}" height="${cardH.toFixed(1)}"
          rx="7"
          fill="${isMatched ? "#FFFBEB" : "#F8FAFC"}"
          stroke="${isMatched ? "#F0BE4F" : "rgba(15, 23, 42, 0.32)"}"
          stroke-width="${isMatched ? "2.4" : "1.1"}"
        />
        <text
          x="${midX.toFixed(1)}"
          y="${(midY - cardH * 0.08).toFixed(1)}"
          text-anchor="middle"
          fill="${ink}"
          font-family="var(--font-sans)"
          font-size="${rankFont}"
          font-weight="800"
        >${esc(card.rank)}</text>
        ${
          card.suit
            ? `<text
                x="${midX.toFixed(1)}"
                y="${(midY + cardH * 0.30).toFixed(1)}"
                text-anchor="middle"
                fill="${ink}"
                font-family="var(--font-sans)"
                font-size="${suitFont}"
                font-weight="700"
              >${esc(card.suit)}</text>`
            : ""
        }
      </g>
    `);
  }

  // Pulsing gold highlight frames around matching pairs (gated by matchGlowP)
  const pairFramesSvg = glowP <= 0.01 ? "" : pairs
    .map(([a, b]) => {
      if (revNum <= b) return "";
      const pa = cardPos(a);
      const pb = cardPos(b);
      const sameRowAdjacent = pa.r === pb.r && pb.c === pa.c + 1;
      if (sameRowAdjacent) {
        const fx = pa.cx - 3.5;
        const fy = pa.cy - 3.5;
        const fw = cardW * 2 + gapX + 7;
        const fh = cardH + 7;
        return `
          <g data-pair-glow="${glowP.toFixed(3)}" opacity="${glowP.toFixed(3)}">
            <rect
              x="${(fx - 2).toFixed(1)}" y="${(fy - 2).toFixed(1)}"
              width="${(fw + 4).toFixed(1)}" height="${(fh + 4).toFixed(1)}"
              rx="11"
              fill="none"
              stroke="#F0BE4F"
              stroke-width="6"
              stroke-opacity="${(0.28 * pulse).toFixed(3)}"
            />
            <rect
              x="${fx.toFixed(1)}" y="${fy.toFixed(1)}"
              width="${fw.toFixed(1)}" height="${fh.toFixed(1)}"
              rx="10"
              fill="none"
              stroke="#FDE68A"
              stroke-width="3"
              stroke-opacity="${(0.76 + 0.24 * pulse).toFixed(3)}"
            />
          </g>
        `;
      }
      // Non-adjacent or wrapped pair: outline each card individually in pulsing gold
      return [pa, pb]
        .map(
          (pos) => `
          <rect
            x="${(pos.cx - 3).toFixed(1)}" y="${(pos.cy - 3).toFixed(1)}"
            width="${(cardW + 6).toFixed(1)}" height="${(cardH + 6).toFixed(1)}"
            rx="10"
            fill="none"
            stroke="#F0BE4F"
            stroke-width="3"
            stroke-opacity="${((0.75 + 0.25 * pulse) * glowP).toFixed(3)}"
          />
        `
        )
        .join("");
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
        padding:18px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.78);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:space-between;
        gap:10px;
      "
    >
      ${renderScoreboardBar(scoreboard, { leftBumpP, rightBumpP })}
      <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;flex:1;">
        ${cardsSvg.join("")}
        ${pairFramesSvg}
      </svg>
      ${
        scoreLabel
          ? `<div style="
              padding:7px 24px;
              border-radius:999px;
              background:rgba(240, 190, 79, 0.16);
              border:1.5px solid rgba(240, 190, 79, 0.72);
              font-family:var(--font-sans);
              font-size:21px;
              font-weight:700;
              color:#FDE68A;
            ">${richTextHTML(scoreLabel)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Archetype #7: Monte Carlo Bankroll Ruin Trajectories.
 * Dark SVG line plot with dashed ruinVal threshold, multiple deterministic paths animating via stroke-dashoffset (drawP),
 * coral-red (#F87171) for paths hitting <= ruinVal, sky-blue (#60A5FA) for survivors, plus bold ruinStat callout.
 */
export function renderBankrollPaths({
  id = "bankroll-paths",
  title = "",
  paths = [],
  startVal = 10,
  ruinVal = 0,
  drawP = 1,
  ruinStat = "",
  x = 64,
  y = 380,
  width = 952,
  height = 480,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));
  const dp = clamp(Number(drawP ?? 1), 0, 1);

  const rawPaths = Array.isArray(paths) ? paths : [];
  const normPaths = rawPaths
    .map((entry) => {
      if (Array.isArray(entry)) {
        const vals = entry.map((v) => Number(v)).filter((v) => Number.isFinite(v));
        return { values: vals, ruined: vals.some((v) => v <= ruinVal) };
      }
      if (entry && Array.isArray(entry.values)) {
        const vals = entry.values.map((v) => Number(v)).filter((v) => Number.isFinite(v));
        return {
          values: vals,
          ruined: entry.ruined !== undefined ? Boolean(entry.ruined) : vals.some((v) => v <= ruinVal),
        };
      }
      return null;
    })
    .filter((item) => item && item.values.length >= 2);

  let minY = Math.min(Number(ruinVal) || 0, Number(startVal) || 0);
  let maxY = Math.max(Number(startVal) || 10, (Number(ruinVal) || 0) + 5);
  let maxSteps = 2;
  for (const np of normPaths) {
    maxSteps = Math.max(maxSteps, np.values.length);
    for (const v of np.values) {
      if (v < minY) minY = v;
      if (v > maxY) maxY = v;
    }
  }
  const ySpan = Math.max(1, maxY - minY);
  const yFloor = minY - ySpan * 0.08;
  const yCeil = maxY + ySpan * 0.12;

  const headerH = title ? 44 : 0;
  const svgW = Math.max(260, width - 36);
  const svgH = Math.max(180, height - 36 - headerH);
  const padL = 62;
  const padR = 28;
  const padT = 24;
  const padB = 34;
  const plotW = Math.max(100, svgW - padL - padR);
  const plotH = Math.max(80, svgH - padT - padB);

  const mapX = (stepIdx, len) => {
    const denom = Math.max(1, (maxSteps > 1 ? maxSteps : len) - 1);
    return padL + (stepIdx / denom) * plotW;
  };
  const mapY = (val) => padT + (1 - (val - yFloor) / Math.max(1e-6, yCeil - yFloor)) * plotH;

  const ruinY = mapY(Number(ruinVal) || 0);
  const startY = mapY(Number(startVal) || 10);

  // Subtle horizontal gridlines
  const gridSvg = [0, 0.25, 0.5, 0.75, 1]
    .map((f) => {
      const gy = padT + f * plotH;
      return `<line x1="${padL}" y1="${gy.toFixed(1)}" x2="${(padL + plotW).toFixed(1)}" y2="${gy.toFixed(1)}" stroke="rgba(247, 243, 233, 0.06)" stroke-width="1" />`;
    })
    .join("");

  // Draw ruined paths first, then survivors on top for crisp readability
  const sortedPaths = [
    ...normPaths.filter((np) => np.ruined),
    ...normPaths.filter((np) => !np.ruined),
  ];

  const pathsSvg = sortedPaths
    .map((np) => {
      const pts = np.values.map((v, i) => [mapX(i, np.values.length), mapY(v)]);
      let totalLen = 0;
      for (let i = 1; i < pts.length; i += 1) {
        totalLen += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      }
      totalLen = Math.max(1, totalLen);
      const dashOffset = totalLen * (1 - dp);
      const dStr = pts
        .map(([px, py], idx) => `${idx === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`)
        .join(" ");

      const strokeCol = np.ruined ? "#F87171" : "#60A5FA";
      const strokeOp = np.ruined ? (normPaths.length > 12 ? 0.58 : 0.82) : 0.92;
      const strokeW = np.ruined ? (normPaths.length > 12 ? 2.2 : 3) : 3.2;
      const lastPt = pts[pts.length - 1];

      return `
        <g>
          <path
            d="${dStr}"
            fill="none"
            stroke="${strokeCol}"
            stroke-width="${strokeW}"
            stroke-opacity="${strokeOp}"
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-dasharray="${totalLen.toFixed(1)}"
            stroke-dashoffset="${dashOffset.toFixed(1)}"
          />
          ${
            dp > 0.96
              ? `<circle cx="${lastPt[0].toFixed(1)}" cy="${lastPt[1].toFixed(1)}" r="4.5" fill="${strokeCol}" stroke="#0B0F17" stroke-width="1.5" />`
              : ""
          }
        </g>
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
        padding:18px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.78);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        gap:8px;
      "
    >
      ${
        title
          ? `<div style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:#F7F3E9;text-align:center;line-height:1.2;">${richTextHTML(title)}</div>`
          : ""
      }
      <div style="position:relative;flex:1;">
        <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;">
          ${gridSvg}
          <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${(padT + plotH).toFixed(1)}" stroke="rgba(247, 243, 233, 0.32)" stroke-width="1.8" />
          <line
            x1="${padL}" y1="${startY.toFixed(1)}"
            x2="${(padL + plotW).toFixed(1)}" y2="${startY.toFixed(1)}"
            stroke="rgba(240, 190, 79, 0.42)"
            stroke-width="1.6"
            stroke-dasharray="6 6"
          />
          <text x="${(padL - 10).toFixed(1)}" y="${(startY + 6).toFixed(1)}" text-anchor="end" fill="#FDE68A" font-family="var(--font-sans)" font-size="18" font-weight="700">${esc(startVal)}</text>
          <line
            x1="${padL}" y1="${ruinY.toFixed(1)}"
            x2="${(padL + plotW).toFixed(1)}" y2="${ruinY.toFixed(1)}"
            stroke="#F87171"
            stroke-width="2.5"
            stroke-dasharray="10 7"
          />
          <text x="${(padL - 10).toFixed(1)}" y="${(ruinY + 6).toFixed(1)}" text-anchor="end" fill="#FCA5A5" font-family="var(--font-sans)" font-size="18" font-weight="800">${esc(ruinVal)}</text>
          ${pathsSvg}
        </svg>
        ${
          ruinStat
            ? `<div style="
                position:absolute;
                top:12px;
                right:16px;
                padding:9px 22px;
                border-radius:16px;
                background:rgba(248, 113, 113, 0.20);
                border:2px solid rgba(248, 113, 113, 0.78);
                box-shadow:0 10px 26px rgba(0, 0, 0, 0.4);
                font-family:var(--font-sans);
                font-size:24px;
                font-weight:800;
                color:#FCA5A5;
              ">${richTextHTML(ruinStat)}</div>`
            : ""
        }
      </div>
    </div>
  `;
}

const DIE_PIPS = {
  1: [[50, 50]],
  2: [[28, 28], [72, 72]],
  3: [[28, 28], [50, 50], [72, 72]],
  4: [[28, 28], [72, 28], [28, 72], [72, 72]],
  5: [[28, 28], [72, 28], [50, 50], [28, 72], [72, 72]],
  6: [[28, 24], [72, 24], [28, 50], [72, 50], [28, 76], [72, 76]],
};

/**
 * Archetype #8: Dice Complement / Birthday Paradox.
 * Crisp white rounded-square SVG pip dice (1..6), gold glow on matchIndices, optional top scoreboard,
 * sequential complement fractions directly under each die gated by revealFractionsPs (0..1 per die — hidden until spoken!),
 * and smooth morphToCount + morphP (0..1) re-centering for the animated outro twist.
 */
export function renderDiceRow({
  id = "dice-row",
  dice = [1, 2, 3, 4],
  fractions = [],
  revealFractionsPs = null,
  matchIndices = [],
  matchGlowP = 1,
  rollP = null,
  trialIndex = 0,
  scoreboard = null,
  leftBumpP = 0,
  rightBumpP = 0,
  morphToCount = null,
  morphP = 0,
  x = 64,
  y = 380,
  width = 952,
  height = 460,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const dieList = Array.isArray(dice) && dice.length > 0 ? dice : [1, 2, 3, 4];
  const N = dieList.length;
  const fracList = Array.isArray(fractions) ? fractions : [];
  const hasRevealPs = Array.isArray(revealFractionsPs);
  const matchSet = new Set(Array.isArray(matchIndices) ? matchIndices : []);
  const glowBase = easeOutCubic(clamp(Number(matchGlowP ?? 1), 0, 1));
  const hasRoll = typeof rollP === "number" && Number.isFinite(rollP);
  const rp = hasRoll ? clamp(rollP, 0, 1) : 1;
  const isRolling = hasRoll && rp > 0.001 && rp < 0.999;
  const trIdx = Number(trialIndex) || 0;

  const hasMorph =
    morphToCount !== null &&
    morphToCount !== undefined &&
    Number.isFinite(Number(morphToCount));
  const targetM = hasMorph ? clamp(Math.round(Number(morphToCount)), 1, N) : N;
  const mp = hasMorph ? easeInOutCubic(clamp(Number(morphP ?? 0), 0, 1)) : 0;

  const headerH = scoreboard ? 62 : 0;
  const svgW = Math.max(260, width - 36);
  const svgH = Math.max(200, height - 36 - headerH);

  const hasAnyFractions = fracList.length > 0;
  const dieSz = Math.max(88, Math.min(148, Math.floor((svgW - 64) / Math.max(N, 3) - 26)));
  const gap = Math.min(44, Math.max(22, (svgW - N * dieSz) / (N + 1)));

  const centerXForCount = (idx, count) => {
    const totalW = count * dieSz + (count - 1) * gap;
    const startX = (svgW - totalW) * 0.5;
    return startX + idx * (dieSz + gap) + dieSz * 0.5;
  };

  const dieCenterY = hasAnyFractions ? svgH * 0.40 : svgH * 0.50;
  const fracBaseY = dieCenterY + dieSz * 0.5 + 30;
  const safeId = String(id).replace(/[^a-zA-Z0-9_-]/g, "_");
  const pulse = 0.72 + 0.28 * Math.sin(t * 4.8);

  const defsSvg = `
    <linearGradient id="die-face-${safeId}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" />
      <stop offset="100%" stop-color="#E9E3D5" />
    </linearGradient>
    <filter id="die-shadow-${safeId}" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#000000" flood-opacity="0.45" />
    </filter>
  `;

  const diceSvg = dieList
    .map((rawVal, idx) => {
      const landedVal = clamp(Math.round(Number(rawVal) || 1), 1, 6);
      const isMatch = matchSet.has(idx);
      const glowFactor = isMatch ? glowBase : 0;
      const isDeparting = hasMorph && idx >= targetM;

      const x0 = centerXForCount(idx, N);
      const x1 = isDeparting ? x0 + 48 : centerXForCount(idx, targetM);
      const baseCx = hasMorph ? lerp(x0, x1, mp) : x0;
      const baseCy = isDeparting ? dieCenterY + lerp(0, 34, mp) : dieCenterY;
      const dieOp = isDeparting ? lerp(1, 0, clamp(mp * 1.45, 0, 1)) : 1;
      const baseScale = isDeparting ? lerp(1, 0.72, mp) : 1;

      if (dieOp <= 0.01) return "";

      // Deterministic physical shake + parabolic bounce + tumble rotation + pip cycling
      let shakeX = 0;
      let bounceY = 0;
      let rotDeg = 0;
      let rollScale = 1;
      let displayVal = landedVal;

      if (isRolling) {
        if (rp < 0.72) {
          const u = rp / 0.72;
          shakeX = Math.sin(u * Math.PI * 5.0 + idx * 1.35 + trIdx * 2.1) * (1 - u) * 18;
          bounceY = -4 * u * (1 - u) * (44 + (idx % 2) * 10) - Math.abs(Math.sin(u * Math.PI * 2.0 + idx * 0.7)) * (1 - u) * 8;
          rotDeg = Math.sin(u * Math.PI * 3.5 + idx * 1.1 + trIdx * 1.7) * (1 - u) * 26;
          rollScale = 1 + 0.08 * Math.sin(u * Math.PI);
          const cycleStep = Math.floor(u * 6.0);
          displayVal = ((landedVal - 1 + cycleStep * 2 + idx * 3 + trIdx * 5) % 6) + 1;
        } else {
          const s = (rp - 0.72) / 0.28;
          bounceY = -Math.sin(s * Math.PI) * (1 - s) * 8;
          rotDeg = Math.sin(s * Math.PI * 2.0 + idx * 0.8) * (1 - s) * 2.5;
          rollScale = 1 + Math.sin(s * Math.PI) * 0.03;
          displayVal = landedVal;
        }
      }

      const cx = baseCx + shakeX;
      const cy = baseCy + bounceY;
      const dieScale = baseScale * rollScale;

      const half = dieSz * 0.5;
      const rx = dieSz * 0.18;
      const pipR = dieSz * 0.088;
      const pips = (DIE_PIPS[displayVal] || DIE_PIPS[1])
        .map(([px, py]) => {
          const ux = -half + (px / 100) * dieSz;
          const uy = -half + (py / 100) * dieSz;
          return `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="${pipR.toFixed(1)}" fill="#0F172A" />`;
        })
        .join("");

      // Fraction under die (strictly gated by revealFractionsPs when provided)
      let fracSvg = "";
      const rawFrac = fracList[idx];
      if (rawFrac !== undefined && rawFrac !== null && String(rawFrac).trim() !== "") {
        const frP = hasRevealPs ? clamp(Number(revealFractionsPs[idx] ?? 0), 0, 1) : 1;
        if (frP > 0.01) {
          const frOp = easeOutCubic(clamp(frP * 1.4, 0, 1)) * dieOp;
          const frDy = lerp(14, 0, easeOutCubic(frP));
          const fStr = String(rawFrac).trim();
          const parts = fStr.split("/");
          if (parts.length === 2) {
            fracSvg = `
              <g opacity="${frOp.toFixed(3)}" transform="translate(${baseCx.toFixed(1)}, ${(fracBaseY + frDy).toFixed(1)})">
                <text x="0" y="0" text-anchor="middle" fill="#F0BE4F" font-family="var(--font-serif)" font-size="30" font-weight="800">${esc(parts[0].trim())}</text>
                <line x1="-22" y1="10" x2="22" y2="10" stroke="rgba(247, 243, 233, 0.72)" stroke-width="2.5" stroke-linecap="round" />
                <text x="0" y="38" text-anchor="middle" fill="#F7F3E9" font-family="var(--font-serif)" font-size="28" font-weight="700">${esc(parts[1].trim())}</text>
              </g>
            `;
          } else {
            fracSvg = `
              <g opacity="${frOp.toFixed(3)}" transform="translate(${baseCx.toFixed(1)}, ${(fracBaseY + 18 + frDy).toFixed(1)})">
                <text x="0" y="0" text-anchor="middle" fill="#F0BE4F" font-family="var(--font-serif)" font-size="30" font-weight="800">${esc(fStr)}</text>
              </g>
            `;
          }
        }
      }

      const transformStr =
        Math.abs(rotDeg) > 0.05
          ? `translate(${cx.toFixed(1)}, ${cy.toFixed(1)}) rotate(${rotDeg.toFixed(2)}) scale(${dieScale.toFixed(3)})`
          : `translate(${cx.toFixed(1)}, ${cy.toFixed(1)}) scale(${dieScale.toFixed(3)})`;

      return `
        <g>
          <g data-die-idx="${idx}" data-die-val="${displayVal}" data-match-glow="${glowFactor.toFixed(3)}" opacity="${dieOp.toFixed(3)}" transform="${transformStr}">
            ${
              glowFactor > 0.01
                ? `<rect
                    x="${(-half - 8).toFixed(1)}" y="${(-half - 8).toFixed(1)}"
                    width="${(dieSz + 16).toFixed(1)}" height="${(dieSz + 16).toFixed(1)}"
                    rx="${(rx + 6).toFixed(1)}"
                    fill="#F0BE4F"
                    fill-opacity="${(0.28 * pulse * glowFactor).toFixed(3)}"
                  />`
                : ""
            }
            <rect
              x="${(-half).toFixed(1)}" y="${(-half).toFixed(1)}"
              width="${dieSz.toFixed(1)}" height="${dieSz.toFixed(1)}"
              rx="${rx.toFixed(1)}"
              fill="url(#die-face-${safeId})"
              stroke="${glowFactor > 0.05 ? "#F0BE4F" : "rgba(15, 23, 42, 0.25)"}"
              stroke-width="${glowFactor > 0.05 ? (2 + 2.5 * glowFactor).toFixed(2) : "2"}"
              filter="url(#die-shadow-${safeId})"
            />
            ${pips}
          </g>
          ${fracSvg}
        </g>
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
        padding:18px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.76);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:space-between;
        gap:8px;
      "
    >
      ${renderScoreboardBar(scoreboard, { leftBumpP, rightBumpP })}
      <svg width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}" style="display:block;flex:1;">
        <defs>${defsSvg}</defs>
        ${diceSvg}
      </svg>
    </div>
  `;
}

function renderMiniCoinHtml(sideRaw, sizePx = 42, { flipP = null } = {}) {
  const s = String(sideRaw ?? "?").trim().toUpperCase();
  const isEmpty = s === "—" || s === "-" || s === "";
  const isTargetH = s === "H" || s === "HEADS";
  const isTargetT = s === "T" || s === "TAILS";
  const isHero = sizePx >= 96;
  const borderW = Math.max(2, Math.round(sizePx * 0.035));

  if (isEmpty) {
    const emptyFontSz = Math.round(sizePx * 0.38);
    return `
      <span data-mini-coin-face="EMPTY" style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        width:${sizePx}px;
        height:${sizePx}px;
        border-radius:50%;
        background:rgba(15, 23, 36, 0.35);
        border:${borderW}px dashed rgba(148, 163, 184, 0.34);
        color:rgba(148, 163, 184, 0.44);
        font-family:var(--font-serif);
        font-size:${emptyFontSz}px;
        font-weight:700;
        line-height:1;
        flex-shrink:0;
      ">—</span>
    `;
  }

  let showTarget = true;
  let scaleX = 1;
  let hopY = 0;
  if (typeof flipP === "number" && Number.isFinite(flipP) && (isTargetH || isTargetT)) {
    const fp = clamp(flipP, 0, 1);
    if (fp <= 0.001) {
      showTarget = false;
    } else if (fp < 0.999) {
      const eased = easeInOutCubic(fp);
      const cosVal = Math.abs(Math.cos(eased * Math.PI));
      scaleX = Math.max(0.08, cosVal);
      hopY = -4 * fp * (1 - fp) * (isHero ? 26 : 16);
      showTarget = eased >= 0.5;
    }
  }

  const isH = showTarget && isTargetH;
  const isT = showTarget && isTargetT;
  const bg = isH
    ? "radial-gradient(circle at 30% 25%, #FEF08A 0%, #F0BE4F 52%, #B47B1B 100%)"
    : isT
      ? "radial-gradient(circle at 30% 25%, #F1F5F9 0%, #94A3B8 55%, #475569 100%)"
      : "radial-gradient(circle at 32% 28%, #263449 0%, #111827 75%)";
  const border = isH ? "#FDE68A" : isT ? "#CBD5E1" : "rgba(240, 190, 79, 0.55)";
  const color = isH || isT ? "#0B0F17" : "#F0BE4F";
  const glyph = isH ? "H" : isT ? "T" : "?";
  const showSubLabel = sizePx >= 100 && (isH || isT);
  const fontSz = showSubLabel ? Math.round(sizePx * 0.42) : Math.round(sizePx * 0.5);
  const subFontSz = Math.max(11, Math.round(sizePx * 0.115));
  const innerRingShadow = isHero
    ? isH
      ? "inset 0 0 0 5px rgba(255, 250, 220, 0.36), inset 0 -6px 14px rgba(120, 74, 8, 0.35), 0 10px 26px rgba(0, 0, 0, 0.45)"
      : isT
        ? "inset 0 0 0 5px rgba(255, 255, 255, 0.34), inset 0 -6px 14px rgba(30, 41, 59, 0.42), 0 10px 26px rgba(0, 0, 0, 0.45)"
        : "inset 0 0 0 4px rgba(240, 190, 79, 0.22), 0 10px 26px rgba(0, 0, 0, 0.45)"
    : "0 4px 12px rgba(0, 0, 0, 0.34)";
  const tf =
    scaleX !== 1 || hopY !== 0
      ? `transform:translateY(${hopY.toFixed(1)}px) scaleX(${scaleX.toFixed(4)});`
      : "";
  return `
    <span data-mini-coin-face="${glyph}" style="
      display:inline-flex;
      flex-direction:column;
      align-items:center;
      justify-content:center;
      gap:${showSubLabel ? 2 : 0}px;
      width:${sizePx}px;
      height:${sizePx}px;
      border-radius:50%;
      background:${bg};
      border:${borderW}px solid ${border};
      color:${color};
      font-family:var(--font-serif);
      font-size:${fontSz}px;
      font-weight:800;
      line-height:1;
      flex-shrink:0;
      box-shadow:${innerRingShadow};
      ${tf}
    ">
      <span>${glyph}</span>
      ${
        showSubLabel
          ? `<span style="
              font-family:var(--font-sans);
              font-size:${subFontSz}px;
              font-weight:800;
              letter-spacing:0.10em;
              opacity:0.84;
              line-height:1;
            ">${isH ? "HEADS" : "TAILS"}</span>`
          : ""
      }
    </span>
  `;
}

/**
 * Archetype #9: Turn-Based First-Step Analysis.
 * Two-mode dynamic scaling:
 * - Hero mode (!hasRows): omits empty rows container, places bias pill top-right,
 *   and centers large hero coins (76..136px) with sequential flips, winner halo + "WIN!" pill,
 *   dimmed unplayed slots, and centered animated outcomeBanner.
 * - Breakdown mode (hasRows): compact header coins + recursive breakdown rows below.
 */
export function renderTurnSequence({
  id = "turn-sequence",
  slots = [],
  slotFlipPs = null,
  actionP = null,
  matchGlowP = 1,
  scoreboard = null,
  scoreLabel = "",
  outcomeBanner = null,
  sequentialFlips = true,
  leftBumpP = 0,
  rightBumpP = 0,
  rows = [],
  rowRevealPs = null,
  biasPct = 50,
  morphBiasPct = null,
  morphP = 0,
  x = 64,
  y = 380,
  width = 952,
  height = 480,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));

  const slotList =
    Array.isArray(slots) && slots.length > 0
      ? slots
      : [
          { turn: 1, player: "ME", state: "?" },
          { turn: 2, player: "YOU", state: "?" },
          { turn: 3, player: "ME →", state: "?" },
        ];
  const rowList = Array.isArray(rows) ? rows : [];
  const hasRows = rowList.length > 0;
  const hasRowReveal = Array.isArray(rowRevealPs);
  const hasSlotFlips = Array.isArray(slotFlipPs);
  const hasAction = typeof actionP === "number" && Number.isFinite(actionP);

  const hasBiasMorph =
    morphBiasPct !== null &&
    morphBiasPct !== undefined &&
    Number.isFinite(Number(morphBiasPct));
  const mp = hasBiasMorph ? easeInOutCubic(clamp(Number(morphP ?? 0), 0, 1)) : 0;
  const activePct = hasBiasMorph
    ? lerp(Number(biasPct) || 50, Number(morphBiasPct), mp)
    : Number(biasPct) || 50;
  const displayPct = Math.round(activePct);
  const biasGlow = hasBiasMorph && mp > 0.05 ? 0.32 + 0.24 * Math.sin(t * 4.5) : 0;

  const nSlots = Math.max(1, slotList.length);
  const coinSize = hasRows
    ? 66
    : clamp(
        Math.min(
          Math.floor((width - 96 - (nSlots - 1) * 56) / nSlots),
          Math.floor((height - (scoreboard ? 190 : 140)) * 0.60)
        ),
        76,
        136
      );
  const labelFontSize = hasRows ? 19 : 26;
  const arrowFontSize = hasRows ? 26 : 40;

  // Identify active (non-dim, non-empty) slots for sequential flip timing
  const activeSlotOrder = [];
  slotList.forEach((slot, idx) => {
    const obj = typeof slot === "object" && slot !== null ? slot : { state: "?" };
    const stStr = String(obj.state ?? obj.side ?? obj.face ?? obj.coin ?? "?").trim();
    const isEmpty = stStr === "—" || stStr === "-" || stStr === "";
    if (!obj.dim && !isEmpty) {
      activeSlotOrder.push(idx);
    }
  });
  const activeCount = Math.max(1, activeSlotOrder.length);

  const slotsHtml = slotList
    .map((slot, idx) => {
      const obj = typeof slot === "object" && slot !== null ? slot : { player: String(slot), state: "?" };
      const turnNum = obj.turn !== undefined ? obj.turn : idx + 1;
      const player = String(obj.player ?? obj.label ?? (idx % 2 === 0 ? "ME" : "YOU"));
      const state = obj.state ?? obj.side ?? obj.face ?? obj.coin ?? "?";
      const stStr = String(state).trim();
      const isEmpty = stStr === "—" || stStr === "-" || stStr === "";
      const isDim = Boolean(obj.dim);
      const isWinner = Boolean(obj.winner);
      const isMe = player.toUpperCase().includes("ME") || player.toUpperCase().includes("I ");
      const labelColor = isMe ? "#F0BE4F" : "#93C5FD";
      const suffix = obj.arrow ? " →" : "";

      let slotFp = null;
      if (isDim || isEmpty) {
        slotFp = null;
      } else if (hasSlotFlips) {
        slotFp = typeof slotFlipPs[idx] === "number" ? slotFlipPs[idx] : 1;
      } else if (hasAction) {
        if (sequentialFlips) {
          const orderPos = activeSlotOrder.indexOf(idx);
          const slice = 0.72 / activeCount;
          const slotStart = (orderPos >= 0 ? orderPos : idx) * slice;
          slotFp = clamp((actionP - slotStart) / Math.max(0.16, slice), 0, 1);
        } else {
          const maxDelay = slotList.length > 1 ? Math.min(0.24, (slotList.length - 1) * 0.08) : 0;
          const slotDelay = slotList.length > 1 ? (idx / (slotList.length - 1)) * maxDelay : 0;
          const slotDur = Math.max(0.25, 0.72 - maxDelay);
          slotFp = clamp((actionP - slotDelay) / slotDur, 0, 1);
        }
      }

      const winGlow = isWinner
        ? clamp(hasAction ? matchGlowP : (slotFp === null ? 1 : clamp((slotFp - 0.7) / 0.3, 0, 1)), 0, 1)
        : 0;
      const winPulse = winGlow > 0.02 ? 0.72 + 0.28 * Math.sin(t * 5.2) : 0;
      const arrowBetween =
        idx < slotList.length - 1
          ? `<span style="font-family:var(--font-sans);font-size:${arrowFontSize}px;font-weight:700;color:rgba(247, 243, 233, ${isDim ? "0.22" : "0.42"});line-height:1;">→</span>`
          : "";

      return `
        <div style="
          position:relative;
          display:flex;
          flex-direction:column;
          align-items:center;
          gap:${hasRows ? 8 : 12}px;
          opacity:${isDim ? "0.28" : "1"};
        ">
          <div style="
            font-family:var(--font-sans);
            font-size:${labelFontSize}px;
            font-weight:800;
            letter-spacing:0.04em;
            color:${labelColor};
            white-space:nowrap;
          "><span class="tabular-nums">${esc(turnNum)}</span> ${esc(player)}${suffix}</div>
          <div style="
            position:relative;
            display:inline-flex;
            align-items:center;
            justify-content:center;
            border-radius:50%;
            ${
              winGlow > 0.02
                ? `box-shadow:0 0 ${(32 * winGlow * winPulse).toFixed(1)}px rgba(52, 211, 153, ${(0.72 * winGlow).toFixed(2)}), 0 0 ${(18 * winGlow).toFixed(1)}px rgba(245, 196, 81, ${(0.55 * winGlow).toFixed(2)});`
                : ""
            }
          ">
            ${renderMiniCoinHtml(state, coinSize, { flipP: slotFp })}
            ${
              isWinner && winGlow > 0.05
                ? `<span style="
                    position:absolute;
                    bottom:-12px;
                    left:50%;
                    transform:translateX(-50%) scale(${lerp(0.7, 1, easeOutBack(winGlow, 1.5)).toFixed(3)});
                    opacity:${easeOutCubic(winGlow).toFixed(3)};
                    padding:3px 12px;
                    border-radius:999px;
                    background:linear-gradient(180deg, #34D399 0%, #10B981 100%);
                    border:2px solid #A7F3D0;
                    color:#052E1E;
                    font-family:var(--font-sans);
                    font-size:${hasRows ? 13 : 16}px;
                    font-weight:900;
                    letter-spacing:0.08em;
                    white-space:nowrap;
                    box-shadow:0 4px 14px rgba(16, 185, 129, 0.45);
                  ">WIN!</span>`
                : ""
            }
          </div>
        </div>
        ${arrowBetween}
      `;
    })
    .join("");

  const biasPillHtml = `
    <div style="
      display:inline-flex;
      align-items:center;
      gap:10px;
      padding:${hasRows ? "10px 20px" : "8px 18px"};
      border-radius:999px;
      background:${hasBiasMorph && mp > 0.05 ? "rgba(240, 190, 79, 0.22)" : "rgba(11, 15, 23, 0.84)"};
      border:1.5px solid ${hasBiasMorph && mp > 0.05 ? "#F0BE4F" : "rgba(240, 190, 79, 0.45)"};
      box-shadow:${biasGlow > 0 ? `0 0 24px rgba(240, 190, 79, ${biasGlow.toFixed(2)})` : "0 6px 16px rgba(0, 0, 0, 0.32)"};
      white-space:nowrap;
    ">
      ${renderMiniCoinHtml("H", hasRows ? 30 : 26)}
      <span class="tabular-nums" style="font-family:var(--font-sans);font-size:${hasRows ? 23 : 21}px;font-weight:800;color:#FDE68A;">${displayPct}% Heads</span>
    </div>
  `;

  let outcomeBannerHtml = "";
  if (outcomeBanner) {
    const bannerObj = typeof outcomeBanner === "string"
      ? { text: outcomeBanner, tone: "gold" }
      : outcomeBanner;
    const bannerText = bannerObj.text || "";
    if (bannerText) {
      const bP = hasAction ? clamp((actionP - 0.72) / 0.24, 0, 1) : 1;
      if (bP > 0.01) {
        const bPal = tonePalette(bannerObj.tone || "gold");
        const bOp = easeOutCubic(bP);
        const bScale = lerp(0.88, 1, easeOutBack(bP, 1.4));
        outcomeBannerHtml = `
          <div style="display:flex;justify-content:center;width:100%;">
            <div style="
              opacity:${bOp.toFixed(3)};
              transform:scale(${bScale.toFixed(4)});
              padding:10px 26px;
              border-radius:999px;
              background:${bPal.fill};
              border:2px solid ${bPal.border};
              box-shadow:0 8px 24px rgba(0, 0, 0, 0.36);
              font-family:var(--font-sans);
              font-size:25px;
              font-weight:800;
              color:${bPal.text};
              letter-spacing:0.02em;
              white-space:nowrap;
            ">${richTextHTML(bannerText)}</div>
          </div>
        `;
      }
    }
  }

  const rowsHtml = rowList
    .map((row, idx) => {
      const rawRp = hasRowReveal ? clamp(Number(rowRevealPs[idx] ?? 0), 0, 1) : 1;
      const rowOp = hasRowReveal ? easeOutCubic(clamp(rawRp * 1.4, 0, 1)) : 1;
      const rowDx = hasRowReveal ? lerp(-22, 0, easeOutCubic(rawRp)) : 0;
      const pal = tonePalette(row.tone || (idx === 0 ? "good" : idx === 1 ? "warn" : "alt"));

      const tokensHtml = Array.isArray(row.tokens) && row.tokens.length > 0
        ? `<div style="display:flex;align-items:center;gap:8px;min-width:110px;">${row.tokens
            .map((tk) => renderMiniCoinHtml(tk, 38))
            .join("")}</div>`
        : "";

      const outcomeText = row.outcome ?? row.label ?? "";
      const eqText = row.equation ?? row.value ?? "";

      return `
        <div style="
          opacity:${rowOp.toFixed(3)};
          transform:translateX(${rowDx.toFixed(1)}px);
          display:flex;
          align-items:center;
          justify-content:space-between;
          gap:18px;
          padding:12px 20px;
          border-radius:16px;
          background:${pal.fill};
          border:1.5px solid ${pal.border};
        ">
          <div style="display:flex;align-items:center;gap:14px;">
            ${tokensHtml}
            ${
              tokensHtml
                ? `<span style="font-family:var(--font-sans);font-size:24px;font-weight:700;color:rgba(247, 243, 233, 0.58);">→</span>`
                : ""
            }
            <span style="font-family:var(--font-serif);font-size:26px;font-weight:700;color:${pal.text};">${richTextHTML(outcomeText)}</span>
          </div>
          ${
            eqText
              ? `<span class="tabular-nums" style="
                  font-family:var(--font-sans);
                  font-size:26px;
                  font-weight:800;
                  color:#F7F3E9;
                  white-space:nowrap;
                ">${richTextHTML(eqText)}</span>`
              : ""
          }
        </div>
      `;
    })
    .join("");

  if (!hasRows) {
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
          padding:20px 26px;
          border-radius:22px;
          background:rgba(13, 19, 30, 0.78);
          border:1.5px solid rgba(240, 190, 79, 0.28);
          box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
          display:flex;
          flex-direction:column;
          justify-content:space-between;
          gap:14px;
        "
      >
        ${renderScoreboardBar(scoreboard, { leftBumpP, rightBumpP })}
        <div style="flex:1;order:2;display:flex;align-items:center;justify-content:center;gap:26px;padding:6px 0;">
          ${slotsHtml}
        </div>
        <div style="order:1;display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;">
          ${
            scoreLabel
              ? `<div style="font-family:var(--font-sans);font-size:22px;font-weight:700;color:rgba(247, 243, 233, 0.86);">${richTextHTML(scoreLabel)}</div>`
              : `<div></div>`
          }
          ${biasPillHtml}
        </div>
        ${outcomeBannerHtml ? `<div style="order:3;width:100%;">${outcomeBannerHtml}</div>` : ""}
      </div>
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
        padding:20px 24px;
        border-radius:22px;
        background:rgba(13, 19, 30, 0.78);
        border:1.5px solid rgba(240, 190, 79, 0.28);
        box-shadow:0 14px 36px rgba(0, 0, 0, 0.34);
        display:flex;
        flex-direction:column;
        justify-content:space-between;
        gap:16px;
      "
    >
      ${renderScoreboardBar(scoreboard, { leftBumpP, rightBumpP })}
      <div style="display:flex;align-items:center;justify-content:space-between;gap:18px;padding:4px 8px;">
        <div style="display:flex;align-items:center;gap:22px;">
          ${slotsHtml}
        </div>
        ${biasPillHtml}
      </div>
      <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px;">
        ${rowsHtml}
      </div>
      ${outcomeBannerHtml}
    </div>
  `;
}
