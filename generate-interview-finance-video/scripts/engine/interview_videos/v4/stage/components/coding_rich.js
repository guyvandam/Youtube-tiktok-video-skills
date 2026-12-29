/**
 * Interview Videos v4.3 — Rich LeetCode / DSA Animation Primitives (@algomindapp-grade)
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random().
 * OLED #000000 aesthetic with warm gold, sky blue, crimson alarm, and crisp vector iconography.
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

function tonePalette(tone) {
  switch (tone) {
    case "good":
    case "teal":
      return { fg: "#34D399", border: "rgba(52, 211, 153, 0.55)", bg: "rgba(52, 211, 153, 0.14)" };
    case "warn":
    case "red":
    case "crimson":
      return { fg: "#EF5B5B", border: "rgba(239, 91, 91, 0.58)", bg: "rgba(239, 91, 91, 0.15)" };
    case "gold":
      return { fg: "#F2B84B", border: "rgba(242, 184, 75, 0.58)", bg: "rgba(242, 184, 75, 0.14)" };
    case "blue":
    case "alt":
      return { fg: "#60A5FA", border: "rgba(96, 165, 250, 0.55)", bg: "rgba(96, 165, 250, 0.14)" };
    default:
      return { fg: "#94A3B8", border: "rgba(148, 163, 184, 0.38)", bg: "rgba(148, 163, 184, 0.12)" };
  }
}

const PY_KEYWORDS = new Set([
  "def", "return", "for", "in", "if", "else", "elif", "while", "and", "or",
  "not", "range", "len", "int", "bin", "sum", "max", "min", "True", "False",
  "None", "pass", "break", "continue", "enumerate", "zip",
]);

function highlightPythonLine(rawLine) {
  const line = String(rawLine ?? "");
  const hashPos = line.indexOf("#");
  const codePart = hashPos >= 0 ? line.slice(0, hashPos) : line;
  const commentPart = hashPos >= 0 ? line.slice(hashPos) : "";

  // Preserve string literals before keyword/number highlighting
  const stringTokens = [];
  let tokenIdx = 0;
  const maskedCode = codePart.replace(/("[^"]*"|'[^']*')/g, (m) => {
    const marker = `\u0001STR${tokenIdx}\u0002`;
    tokenIdx += 1;
    stringTokens.push([marker, `<span style="color:#34D399;">${esc(m)}</span>`]);
    return marker;
  });

  let html = esc(maskedCode).replace(
    /\b([A-Za-z_][A-Za-z0-9_]*|\d+)\b/g,
    (m) => {
      if (PY_KEYWORDS.has(m)) {
        return `<span style="color:#38BDF8;font-weight:700;">${m}</span>`;
      }
      if (/^\d+$/.test(m)) {
        return `<span style="color:#F2B84B;">${m}</span>`;
      }
      return m;
    }
  );

  for (const [marker, replacement] of stringTokens) {
    html = html.split(esc(marker)).join(replacement);
  }

  if (commentPart) {
    html += `<span style="color:#64748B;font-style:italic;">${esc(commentPart)}</span>`;
  }
  return html;
}

/**
 * 1. Compact Python code card with optional right-aligned TIME / SPACE pills
 *    (rendered ONLY when showComplexity === true to preserve spoiler-free reveals).
 */
export function renderCompactCodeCard({
  id = "compact-code",
  label = "",
  lines = [],
  activeLines = [],
  showComplexity = false,
  pillsEnterP = 1,
  timeText = "",
  spaceText = "",
  y = 205,
  x = 64,
  width = 952,
  height = null,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const dy = lerp(14, 0, easeOutCubic(p));
  const glowPulse = 0.55 + 0.45 * Math.sin(t * 5.2);

  const codeLines = Array.isArray(lines) ? lines : [];
  const activeArr = Array.isArray(activeLines) ? activeLines : [];
  const activeSet = new Set(activeArr);
  const zeroBased = activeSet.has(0);

  const count = Math.max(1, codeLines.length);
  const fontSize = count <= 5 ? 24 : count <= 8 ? 22 : 20;
  const lineH = count <= 5 ? 40 : count <= 8 ? 33 : 29;
  const headerH = 44;
  const bodyPadY = 12;
  const computedHeight = Math.min(342, headerH + bodyPadY * 2 + count * lineH);
  const cardH = typeof height === "number" ? height : computedHeight;

  const pillsOp = easeOutCubic(clamp(pillsEnterP, 0, 1));
  const pillsScale = lerp(0.92, 1, easeOutBack(clamp(pillsEnterP, 0, 1)));

  const linesHtml = codeLines
    .map((ln, idx) => {
      const lineNo = idx + 1;
      const isAct = zeroBased ? activeSet.has(idx) : activeSet.has(lineNo);
      const actBg = isAct
        ? `rgba(56, 189, 248, ${(0.12 + 0.06 * glowPulse).toFixed(3)})`
        : "transparent";
      const actShadow = isAct
        ? `inset 6px 0 18px rgba(56, 189, 248, ${(0.22 + 0.16 * glowPulse).toFixed(3)})`
        : "none";
      return `
        <div style="
          display:flex;
          align-items:center;
          gap:14px;
          padding:0 18px 0 12px;
          height:${lineH}px;
          background:${actBg};
          border-left:${isAct ? "4px solid #38BDF8" : "4px solid transparent"};
          box-shadow:${actShadow};
          font-family:var(--font-mono);
          font-size:${fontSize}px;
          line-height:1;
          white-space:pre;
        ">
          <span class="tabular-nums" style="
            width:24px;
            text-align:right;
            color:${isAct ? "#38BDF8" : "#475569"};
            font-size:${Math.max(14, fontSize - 4)}px;
            user-select:none;
          ">${lineNo}</span>
          <span style="color:#E2E8F0;">${highlightPythonLine(ln)}</span>
        </div>
      `;
    })
    .join("");

  const pillsHtml =
    showComplexity === true && (timeText || spaceText)
      ? `<div style="
          display:inline-flex;
          align-items:center;
          gap:10px;
          opacity:${pillsOp.toFixed(3)};
          transform:scale(${pillsScale.toFixed(3)});
          transform-origin:right center;
        ">
          ${
            timeText
              ? `<span class="tabular-nums" style="
                  display:inline-flex;
                  align-items:center;
                  gap:6px;
                  padding:4px 12px;
                  border-radius:999px;
                  background:rgba(56, 189, 248, 0.14);
                  border:1.5px solid rgba(56, 189, 248, 0.58);
                  font-family:var(--font-mono);
                  font-size:17px;
                  font-weight:700;
                  color:#38BDF8;
                "><span style="color:#94A3B8;font-size:13px;letter-spacing:0.08em;">TIME</span><span>${esc(String(timeText).replace(/^TIME\s+/i, ""))}</span></span>`
              : ""
          }
          ${
            spaceText
              ? `<span class="tabular-nums" style="
                  display:inline-flex;
                  align-items:center;
                  gap:6px;
                  padding:4px 12px;
                  border-radius:999px;
                  background:rgba(52, 211, 153, 0.14);
                  border:1.5px solid rgba(52, 211, 153, 0.58);
                  font-family:var(--font-mono);
                  font-size:17px;
                  font-weight:700;
                  color:#34D399;
                "><span style="color:#94A3B8;font-size:13px;letter-spacing:0.08em;">SPACE</span><span>${esc(String(spaceText).replace(/^SPACE\s+/i, ""))}</span></span>`
              : ""
          }
        </div>`
      : "";

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        height:${cardH}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        border-radius:18px;
        background:#0B121B;
        border:1px solid rgba(148, 163, 184, 0.22);
        box-shadow:0 16px 40px rgba(0, 0, 0, 0.65);
        display:flex;
        flex-direction:column;
        overflow:hidden;
      "
    >
      <div style="
        height:${headerH}px;
        padding:0 16px;
        background:rgba(15, 23, 42, 0.88);
        border-bottom:1px solid rgba(148, 163, 184, 0.14);
        display:flex;
        align-items:center;
        justify-content:space-between;
        gap:12px;
        flex-shrink:0;
      ">
        <div style="
          font-family:var(--font-mono);
          font-size:18px;
          font-weight:600;
          letter-spacing:0.03em;
          color:#94A3B8;
          white-space:nowrap;
          overflow:hidden;
          text-overflow:ellipsis;
        ">${esc(label)}</div>
        ${pillsHtml}
      </div>
      <div style="
        flex:1;
        padding:${bodyPadY}px 0;
        display:flex;
        flex-direction:column;
        justify-content:center;
      ">
        ${linesHtml}
      </div>
    </div>
  `;
}

/**
 * Render charming minimalist burglar vector character sliding along the street baseline.
 */
function renderBurglarActor(cx, baseY, t) {
  const bob = Math.abs(Math.sin(t * 9)) * -4.2;
  const stride = Math.sin(t * 9) * 5.2;
  const sackTilt = Math.sin(t * 9) * 3.5;

  return `
    <g transform="translate(${cx.toFixed(1)}, ${(baseY + bob).toFixed(1)})">
      <!-- Subtle ground shadow -->
      <ellipse cx="0" cy="${(56 - bob).toFixed(1)}" rx="22" ry="5.5" fill="rgba(148, 163, 184, 0.18)" />

      <!-- Loot sack slung over back -->
      <g transform="translate(-17, 22) rotate(${(-14 + sackTilt).toFixed(1)})">
        <ellipse cx="-6" cy="8" rx="14.5" ry="16" fill="#C98A2E" stroke="#F2B84B" stroke-width="1.8" />
        <path d="M-9 -6 L-2 -11 L3 -5 Z" fill="#B47620" stroke="#F2B84B" stroke-width="1.4" />
        <line x1="-11" y1="-4" x2="1" y2="-4" stroke="#FDE68A" stroke-width="2" stroke-linecap="round" />
        <text x="-6" y="13" text-anchor="middle" fill="#FEF08A" font-family="var(--font-sans)" font-size="13" font-weight="800">$</text>
      </g>

      <!-- Animated walking legs -->
      <line x1="-5" y1="37" x2="${(-9 - stride).toFixed(1)}" y2="54" stroke="#CBD5E1" stroke-width="4.2" stroke-linecap="round" />
      <line x1="5" y1="37" x2="${(9 + stride).toFixed(1)}" y2="54" stroke="#CBD5E1" stroke-width="4.2" stroke-linecap="round" />

      <!-- Torso (dark turtleneck sweater with subtle stripe + rim) -->
      <rect x="-12" y="16" width="24" height="24" rx="8" fill="#1E293B" stroke="#94A3B8" stroke-width="1.6" />
      <line x1="-10" y1="24" x2="10" y2="24" stroke="rgba(226, 232, 240, 0.25)" stroke-width="2" />
      <line x1="-10" y1="31" x2="10" y2="31" stroke="rgba(226, 232, 240, 0.25)" stroke-width="2" />

      <!-- Arm holding sack strap -->
      <path d="M-9 21 Q-16 20 -17 15" fill="none" stroke="#CBD5E1" stroke-width="3.6" stroke-linecap="round" />
      <path d="M10 22 Q16 28 13 34" fill="none" stroke="#CBD5E1" stroke-width="3.6" stroke-linecap="round" />

      <!-- Head -->
      <circle cx="0" cy="4" r="13.5" fill="#F1F5F9" stroke="#CBD5E1" stroke-width="1.2" />

      <!-- Knit beanie -->
      <path d="M-13.5 1 C-13.5 -10 13.5 -10 13.5 1 Z" fill="#0F172A" stroke="#64748B" stroke-width="1.4" />
      <rect x="-14.5" y="-2" width="29" height="4.2" rx="2.1" fill="#1E293B" stroke="#64748B" stroke-width="1" />

      <!-- Classic bandit eye-mask + bright eyes -->
      <rect x="-12.5" y="1.5" width="25" height="6.8" rx="3.4" fill="#020617" />
      <circle cx="-4.8" cy="4.9" r="1.8" fill="#FFFFFF" />
      <circle cx="4.8" cy="4.9" r="1.8" fill="#FFFFFF" />
    </g>
  `;
}

/**
 * 2. Iconic OLED vector street simulation (houses/boxes/nodes), DP memory-slot pills,
 *    dual glowing curved Bezier jump arcs, crimson alarm ripples, and animated sliding actor.
 */
export function renderIconStreetSim({
  id = "icon-street",
  items = [],
  iconType = "house",
  actorIdx = 0,
  actorKind = "burglar",
  alarmPair = null,
  alarmP = 0,
  alarmLabel = "",
  dpSlots = null,
  dpFilledCount = 0,
  activeIdx = -1,
  showArcs = false,
  arcP = 1,
  selectedIndices = [],
  trapIndices = [],
  dimmedIndices = [],
  circularP = 0,
  y = 565,
  x = 54,
  width = 972,
  height = 430,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const dy = lerp(12, 0, easeOutCubic(p));

  const list = Array.isArray(items) ? items : [];
  const n = Math.max(1, list.length);
  const padX = 24;
  const usableW = Math.max(120, width - padX * 2);
  const slotW = usableW / n;
  const cx = (idx) => padX + (idx + 0.5) * slotW;

  const isCircular = typeof circularP === "number" && circularP > 0.01;
  const cp = isCircular ? easeOutCubic(clamp(circularP, 0, 1)) : 0;
  const ringCenterX = width / 2;
  const ringCenterY = height * 0.52;
  const ringRx = 290;
  const ringRy = 130;
  const ringStartAngle = -Math.PI * 0.75; // top-left, progressing clockwise

  const selectedSet = new Set(selectedIndices || []);
  const trapSet = new Set(trapIndices || []);
  const dimmedSet = new Set(dimmedIndices || []);
  const alarmActive =
    Array.isArray(alarmPair) && alarmPair.length >= 2 && typeof alarmP === "number" && alarmP > 0.01;
  const alarmSet = new Set(alarmActive ? alarmPair : []);
  const apAlarm = alarmActive ? clamp(alarmP, 0, 1) : 0;

  const hasDp = Array.isArray(dpSlots) && dpSlots.length > 0;
  const filledCount = hasDp ? Math.floor(clamp(dpFilledCount, 0, dpSlots.length)) : 0;
  const curActiveIdx = typeof activeIdx === "number" && activeIdx >= 0 ? Math.round(activeIdx) : -1;

  // Vertical anchors inside 972x430 viewBox
  const dpPillY = 104;
  const dpPillH = 40;
  const roofPeakY = 166;
  const eaveY = 204;
  const streetY = 294;
  const indexLabelY = 324;
  const actorBaseY = 350;
  const houseRefCy = (roofPeakY + streetY) / 2;

  const posOf = (idx) => {
    const sx = cx(idx);
    if (!isCircular) return { x: sx, y: houseRefCy, scale: 1 };
    const angle = ringStartAngle + (idx / n) * Math.PI * 2;
    const rxPos = ringCenterX + ringRx * Math.cos(angle);
    const ryPos = ringCenterY + ringRy * Math.sin(angle);
    return {
      x: lerp(sx, rxPos, cp),
      y: lerp(houseRefCy, ryPos, cp),
      scale: lerp(1, 0.76, cp),
    };
  };

  const hw = Math.min(96, slotW * 0.80);
  const halfW = hw / 2;

  const svgParts = [];

  // Shared SVG defs for subtle glow filters + arrowheads
  svgParts.push(`
    <defs>
      <filter id="${esc(id)}-gold-glow" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="0" stdDeviation="4.5" flood-color="#F2B84B" flood-opacity="0.72" />
      </filter>
      <filter id="${esc(id)}-blue-glow" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="0" stdDeviation="4" flood-color="#60A5FA" flood-opacity="0.68" />
      </filter>
      <filter id="${esc(id)}-red-glow" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#EF5B5B" flood-opacity="0.78" />
      </filter>
      <filter id="${esc(id)}-white-glow" x="-30%" y="-30%" width="160%" height="160%">
        <feDropShadow dx="0" dy="0" stdDeviation="4.5" flood-color="#FFFFFF" flood-opacity="0.62" />
      </filter>
    </defs>
  `);

  // 1. Dual Glowing Curved Bezier Jump Arcs (when showArcs && curActiveIdx >= 2)
  if (showArcs && curActiveIdx >= 2 && curActiveIdx < n) {
    const ap = easeOutCubic(clamp(arcP, 0, 1));
    const anchorY = hasDp ? dpPillY - 2 : roofPeakY - 8;
    const xDest = cx(curActiveIdx);
    const xPrev2 = cx(curActiveIdx - 2);
    const xPrev1 = cx(curActiveIdx - 1);

    // Gold high jump arc from activeIdx - 2 over activeIdx - 1 into activeIdx
    const midX2 = (xPrev2 + xDest) / 2;
    const ctrlY2 = Math.max(8, anchorY - 128);
    const dist2 = Math.hypot(xDest - xPrev2, 92) * 1.25;
    const dashOff2 = dist2 * (1 - ap);

    // Sky-blue gentle arc from activeIdx - 1 into activeIdx
    const midX1 = (xPrev1 + xDest) / 2;
    const ctrlY1 = Math.max(26, anchorY - 68);
    const dist1 = Math.hypot(xDest - xPrev1, 56) * 1.22;
    const dashOff1 = dist1 * (1 - ap);

    const arrowOp = clamp((ap - 0.65) / 0.35, 0, 1);

    svgParts.push(`
      <g>
        <!-- Gold prev2 jump arc -->
        <path
          d="M ${xPrev2.toFixed(1)} ${anchorY.toFixed(1)} Q ${midX2.toFixed(1)} ${ctrlY2.toFixed(1)} ${(xDest - 5).toFixed(1)} ${(anchorY - 4).toFixed(1)}"
          fill="none"
          stroke="#F2B84B"
          stroke-width="3.6"
          stroke-linecap="round"
          stroke-dasharray="${dist2.toFixed(1)}"
          stroke-dashoffset="${dashOff2.toFixed(1)}"
          filter="url(#${esc(id)}-gold-glow)"
        />
        <polygon
          points="${(xDest - 5).toFixed(1)},${(anchorY - 2).toFixed(1)} ${(xDest - 15).toFixed(1)},${(anchorY - 12).toFixed(1)} ${(xDest - 3).toFixed(1)},${(anchorY - 15).toFixed(1)}"
          fill="#F2B84B"
          opacity="${arrowOp.toFixed(3)}"
        />

        <!-- Sky-blue prev1 jump arc -->
        <path
          d="M ${xPrev1.toFixed(1)} ${anchorY.toFixed(1)} Q ${midX1.toFixed(1)} ${ctrlY1.toFixed(1)} ${(xDest + 4).toFixed(1)} ${(anchorY - 4).toFixed(1)}"
          fill="none"
          stroke="#60A5FA"
          stroke-width="3.2"
          stroke-linecap="round"
          stroke-dasharray="${dist1.toFixed(1)}"
          stroke-dashoffset="${dashOff1.toFixed(1)}"
          filter="url(#${esc(id)}-blue-glow)"
        />
        <polygon
          points="${(xDest + 4).toFixed(1)},${(anchorY - 2).toFixed(1)} ${(xDest - 5).toFixed(1)},${(anchorY - 12).toFixed(1)} ${(xDest + 7).toFixed(1)},${(anchorY - 14).toFixed(1)}"
          fill="#60A5FA"
          opacity="${arrowOp.toFixed(3)}"
        />
      </g>
    `);
  }

  // 2. DP Memory-Slot Pills directly above rooftops
  if (hasDp) {
    const pillW = Math.min(82, slotW * 0.72);
    for (let i = 0; i < n; i += 1) {
      const px = cx(i) - pillW / 2;
      const isFilled = i < filledCount;
      const isNewest = isFilled && (i === filledCount - 1 || i === curActiveIdx);
      const isPrev2Source = showArcs && curActiveIdx >= 2 && i === curActiveIdx - 2;
      const isPrev1Source = showArcs && curActiveIdx >= 2 && i === curActiveIdx - 1;

      const fill = isNewest
        ? "rgba(242, 184, 75, 0.20)"
        : isPrev2Source
          ? "rgba(242, 184, 75, 0.14)"
          : isPrev1Source
            ? "rgba(96, 165, 250, 0.14)"
            : isFilled
              ? "#0E1624"
              : "#070B12";
      const stroke = isNewest || isPrev2Source
        ? "#F2B84B"
        : isPrev1Source
          ? "#60A5FA"
          : isFilled
            ? "rgba(148, 163, 184, 0.45)"
            : "rgba(148, 163, 184, 0.18)";
      const textFill = isNewest
        ? "#FDE68A"
        : isPrev2Source
          ? "#F2B84B"
          : isPrev1Source
            ? "#93C5FD"
            : "#F8FAFC";
      const filterAttr = isNewest
        ? `filter="url(#${esc(id)}-gold-glow)"`
        : isPrev1Source
          ? `filter="url(#${esc(id)}-blue-glow)"`
          : "";

      svgParts.push(`
        <g>
          <rect
            x="${px.toFixed(1)}"
            y="${dpPillY}"
            width="${pillW.toFixed(1)}"
            height="${dpPillH}"
            rx="12"
            fill="${fill}"
            stroke="${stroke}"
            stroke-width="${isNewest || isPrev2Source || isPrev1Source ? 2.2 : 1.4}"
            ${filterAttr}
          />
          <text
            x="${cx(i).toFixed(1)}"
            y="${dpPillY + 27}"
            text-anchor="middle"
            fill="${isFilled ? textFill : "rgba(148, 163, 184, 0.25)"}"
            font-family="var(--font-mono)"
            font-size="${isFilled ? 22 : 18}"
            font-weight="700"
          >${isFilled ? esc(dpSlots[i]) : "·"}</text>
        </g>
      `);
    }
  }

  // 3. Expanding Concentric Crimson Alarm Ripple Rings + Coral Label (when alarmPair active)
  if (alarmActive) {
    const aIdx = clamp(Math.round(alarmPair[0]), 0, n - 1);
    const bIdx = clamp(Math.round(alarmPair[1]), 0, n - 1);
    const pulsePhase = (t * 1.4) % 1;
    const ripple1 = easeOutCubic(clamp(apAlarm, 0, 1));
    const ripple2 = easeOutCubic(clamp(apAlarm * 0.85 + 0.15 * pulsePhase, 0, 1));

    for (const hIdx of [aIdx, bIdx]) {
      const rx = cx(hIdx);
      const ry = roofPeakY - 4;
      const r1 = lerp(12, 42, ripple1);
      const r2 = lerp(24, 66, ripple2);
      const op1 = lerp(0.95, 0.35, ripple1) * apAlarm;
      const op2 = lerp(0.70, 0.14, ripple2) * apAlarm;

      svgParts.push(`
        <g>
          <circle cx="${rx.toFixed(1)}" cy="${ry.toFixed(1)}" r="${r2.toFixed(1)}"
            fill="none" stroke="#EF5B5B" stroke-width="2.2" opacity="${op2.toFixed(3)}" />
          <circle cx="${rx.toFixed(1)}" cy="${ry.toFixed(1)}" r="${r1.toFixed(1)}"
            fill="rgba(239, 91, 91, 0.08)" stroke="#EF5B5B" stroke-width="2.8" opacity="${op1.toFixed(3)}"
            filter="url(#${esc(id)}-red-glow)" />
        </g>
      `);
    }

    const midAlarmX = (cx(aIdx) + cx(bIdx)) / 2;
    const itemA = list[aIdx] || {};
    const itemB = list[bIdx] || {};
    const computedAlarmText =
      alarmLabel ||
      `${itemA.value ?? itemA.label ?? aIdx + 1} + ${itemB.value ?? itemB.label ?? bIdx + 1}: alarm`;
    const pillW = Math.max(185, computedAlarmText.length * 13 + 32);
    const pillX = clamp(midAlarmX - pillW / 2, 16, width - pillW - 16);

    svgParts.push(`
      <g opacity="${easeOutCubic(apAlarm).toFixed(3)}">
        <rect
          x="${pillX.toFixed(1)}"
          y="46"
          width="${pillW.toFixed(1)}"
          height="42"
          rx="21"
          fill="rgba(35, 11, 16, 0.94)"
          stroke="#EF5B5B"
          stroke-width="2"
          filter="url(#${esc(id)}-red-glow)"
        />
        <text
          x="${(pillX + pillW / 2).toFixed(1)}"
          y="74"
          text-anchor="middle"
          fill="#FCA5A5"
          font-family="var(--font-sans)"
          font-size="22"
          font-weight="700"
          letter-spacing="0.02em"
        >${esc(computedAlarmText)}</text>
      </g>
    `);
  }

  // 4. Street Horizon Bar (fades out into circular dashed road when circularP > 0.01)
  if (!isCircular) {
    svgParts.push(`
      <g>
        <rect x="14" y="${streetY}" width="${width - 28}" height="8" rx="4" fill="#141C28" />
        <line x1="28" y1="${streetY + 4}" x2="${width - 28}" y2="${streetY + 4}"
          stroke="rgba(148, 163, 184, 0.24)" stroke-width="1.5" stroke-dasharray="14 14" />
      </g>
    `);
  } else {
    const streetOp = clamp(1 - cp * 1.4, 0, 1);
    if (streetOp > 0.01) {
      svgParts.push(`
        <g opacity="${streetOp.toFixed(3)}">
          <rect x="14" y="${streetY}" width="${width - 28}" height="8" rx="4" fill="#141C28" />
          <line x1="28" y1="${streetY + 4}" x2="${width - 28}" y2="${streetY + 4}"
            stroke="rgba(148, 163, 184, 0.24)" stroke-width="1.5" stroke-dasharray="14 14" />
        </g>
      `);
    }
    svgParts.push(`
      <g opacity="${cp.toFixed(3)}">
        <ellipse
          cx="${ringCenterX.toFixed(1)}" cy="${ringCenterY.toFixed(1)}"
          rx="${ringRx}" ry="${ringRy}"
          fill="none"
          stroke="#141C28"
          stroke-width="10"
        />
        <ellipse
          cx="${ringCenterX.toFixed(1)}" cy="${ringCenterY.toFixed(1)}"
          rx="${ringRx}" ry="${ringRy}"
          fill="none"
          stroke="rgba(148, 163, 184, 0.28)"
          stroke-width="1.8"
          stroke-dasharray="12 12"
        />
      </g>
    `);

    // Pulsing crimson dashed #1 <-> #N ALARM arc + concentric ripples connecting house 0 and house n-1
    if (n >= 2) {
      const p0 = posOf(0);
      const pLast = posOf(n - 1);
      const midX = (p0.x + pLast.x) / 2;
      const midY = (p0.y + pLast.y) / 2;
      const vx = midX - ringCenterX;
      const vy = midY - ringCenterY;
      const vLen = Math.hypot(vx, vy) || 1;
      const ctrlX = midX + (vx / vLen) * 76 * cp;
      const ctrlY = midY + (vy / vLen) * 76 * cp;
      const ringAlarmPulse = 0.65 + 0.35 * Math.sin(t * 9.5);
      const dashFlow = -(t * 36) % 34;
      const ringRipplePhase = (t * 1.35) % 1;
      const rr1 = lerp(18, 44, easeOutCubic(ringRipplePhase));
      const rr2 = lerp(28, 66, easeOutCubic((ringRipplePhase + 0.45) % 1));
      const rop1 = lerp(0.85, 0.12, ringRipplePhase) * cp;
      const rop2 = lerp(0.68, 0.08, (ringRipplePhase + 0.45) % 1) * cp;

      const idxFirst = list[0]?.index != null ? list[0].index : 1;
      const idxLast = list[n - 1]?.index != null ? list[n - 1].index : n;
      const ringAlarmText = alarmLabel || `#${idxFirst} ↔ #${idxLast} ALARM`;
      const ringPillW = Math.max(210, ringAlarmText.length * 13.5 + 34);

      svgParts.push(`
        <g opacity="${cp.toFixed(3)}">
          <!-- Concentric red alarm ripples on house 0 and house n-1 -->
          <circle cx="${p0.x.toFixed(1)}" cy="${p0.y.toFixed(1)}" r="${rr2.toFixed(1)}"
            fill="none" stroke="#EF5B5B" stroke-width="2" opacity="${rop2.toFixed(3)}" />
          <circle cx="${p0.x.toFixed(1)}" cy="${p0.y.toFixed(1)}" r="${rr1.toFixed(1)}"
            fill="rgba(239, 91, 91, 0.08)" stroke="#EF5B5B" stroke-width="2.6" opacity="${rop1.toFixed(3)}"
            filter="url(#${esc(id)}-red-glow)" />
          <circle cx="${pLast.x.toFixed(1)}" cy="${pLast.y.toFixed(1)}" r="${rr2.toFixed(1)}"
            fill="none" stroke="#EF5B5B" stroke-width="2" opacity="${rop2.toFixed(3)}" />
          <circle cx="${pLast.x.toFixed(1)}" cy="${pLast.y.toFixed(1)}" r="${rr1.toFixed(1)}"
            fill="rgba(239, 91, 91, 0.08)" stroke="#EF5B5B" stroke-width="2.6" opacity="${rop1.toFixed(3)}"
            filter="url(#${esc(id)}-red-glow)" />

          <!-- Pulsing crimson dashed arc bridging house 0 and house n-1 -->
          <path
            d="M ${p0.x.toFixed(1)} ${p0.y.toFixed(1)} Q ${ctrlX.toFixed(1)} ${ctrlY.toFixed(1)} ${pLast.x.toFixed(1)} ${pLast.y.toFixed(1)}"
            fill="none"
            stroke="#EF5B5B"
            stroke-width="4"
            stroke-linecap="round"
            stroke-dasharray="10 7"
            stroke-dashoffset="${dashFlow.toFixed(1)}"
            opacity="${ringAlarmPulse.toFixed(3)}"
            filter="url(#${esc(id)}-red-glow)"
          />

          <!-- Center ring #1 <-> #8 ALARM badge -->
          <rect
            x="${(ringCenterX - ringPillW / 2).toFixed(1)}"
            y="${(ringCenterY - 22).toFixed(1)}"
            width="${ringPillW.toFixed(1)}"
            height="44"
            rx="22"
            fill="rgba(35, 11, 16, 0.94)"
            stroke="#EF5B5B"
            stroke-width="2.2"
            filter="url(#${esc(id)}-red-glow)"
          />
          <text
            x="${ringCenterX.toFixed(1)}"
            y="${(ringCenterY + 7).toFixed(1)}"
            text-anchor="middle"
            fill="#FCA5A5"
            font-family="var(--font-mono)"
            font-size="21"
            font-weight="800"
            letter-spacing="0.04em"
          >${esc(ringAlarmText)}</text>
        </g>
      `);
    }
  }

  // 5. Houses / Boxes / Nodes
  const alarmFlash = 0.55 + 0.45 * Math.sin(t * 14);
  for (let i = 0; i < n; i += 1) {
    const item = list[i] || {};
    const labelStr = item.label != null ? String(item.label) : `$${item.value ?? 0}k`;
    const idxNum = item.index != null ? item.index : i + 1;
    const xCenter = cx(i);
    const leftX = xCenter - halfW;
    const rightX = xCenter + halfW;
    const pos = posOf(i);
    const houseTransform = isCircular
      ? `transform="translate(${pos.x.toFixed(1)}, ${pos.y.toFixed(1)}) scale(${pos.scale.toFixed(3)}) translate(${(-xCenter).toFixed(1)}, ${(-houseRefCy).toFixed(1)})"`
      : "";

    const isCircularEndpointAlarm = isCircular && cp > 0.35 && n >= 2 && (i === 0 || i === n - 1);
    const isAlarm = alarmSet.has(i) || isCircularEndpointAlarm;
    const isTrap = trapSet.has(i);
    const isSelected = selectedSet.has(i);
    const isDimmed = dimmedSet.has(i) && !isSelected && !isTrap && !isAlarm;
    const isCurrent = i === curActiveIdx && !isAlarm && !isSelected && !isTrap;

    const bodyFill = isAlarm
      ? "rgba(239, 91, 91, 0.26)"
      : isSelected
        ? "rgba(242, 184, 75, 0.16)"
        : isDimmed
          ? "#080C14"
          : "#101724";
    const roofFill = isAlarm
      ? "rgba(239, 91, 91, 0.40)"
      : isSelected
        ? "rgba(242, 184, 75, 0.26)"
        : isDimmed
          ? "#0B111C"
          : "#1B2638";

    const outlineStroke = isAlarm
      ? "#EF5B5B"
      : isTrap
        ? "#FFFFFF"
        : isSelected
          ? "#F2B84B"
          : isCurrent
            ? "#60A5FA"
            : isDimmed
              ? "rgba(148, 163, 184, 0.18)"
              : "rgba(148, 163, 184, 0.36)";
    const outlineW = isAlarm ? 3.5 : isTrap ? 3.5 : isSelected ? 3.2 : isCurrent ? 2.4 : 1.6;
    const glowFilter = isAlarm
      ? `filter="url(#${esc(id)}-red-glow)"`
      : isTrap
        ? `filter="url(#${esc(id)}-white-glow)"`
        : isSelected
          ? `filter="url(#${esc(id)}-gold-glow)"`
          : isCurrent
            ? `filter="url(#${esc(id)}-blue-glow)"`
            : "";

    const windowFill = isAlarm
      ? `rgba(254, 202, 202, ${(0.55 + 0.45 * alarmFlash).toFixed(2)})`
      : isDimmed
        ? "#1E293B"
        : isSelected
          ? "#FDE047"
          : "#FBBF24";
    const windowOp = isDimmed ? 0.38 : 0.94;
    const labelFill = isAlarm
      ? "#FECACA"
      : isTrap
        ? "#FFFFFF"
        : isSelected
          ? "#FDE68A"
          : isDimmed
            ? "#475569"
            : "#FFFFFF";
    const idxFill = isAlarm
      ? "#EF5B5B"
      : isTrap
        ? "#FFFFFF"
        : isSelected
          ? "#F2B84B"
          : isCurrent
            ? "#60A5FA"
            : "#64748B";

    if (iconType === "box" || iconType === "node") {
      const boxY = eaveY - 8;
      const boxH = streetY - boxY;
      const rx = iconType === "node" ? Math.min(halfW, boxH / 2) : 14;
      svgParts.push(`
        <g ${houseTransform}>
          <g opacity="${isDimmed ? "0.52" : "1"}" ${glowFilter}>
            <rect
              x="${leftX.toFixed(1)}" y="${boxY}" width="${hw.toFixed(1)}" height="${boxH}"
              rx="${rx.toFixed(1)}"
              fill="${bodyFill}" stroke="${outlineStroke}" stroke-width="${outlineW}"
            />
            <text
              x="${xCenter.toFixed(1)}" y="${(boxY + boxH / 2 + 9).toFixed(1)}"
              text-anchor="middle" fill="${labelFill}"
              font-family="var(--font-sans)" font-size="25" font-weight="800"
            >${esc(labelStr)}</text>
          </g>
          <text
            x="${xCenter.toFixed(1)}" y="${indexLabelY}"
            text-anchor="middle" fill="${idxFill}"
            font-family="var(--font-mono)" font-size="18" font-weight="700"
          >${esc(idxNum)}</text>
        </g>
      `);
    } else {
      // Peaked house silhouette: chimney + roof + wall body + glowing windows + bold value label
      const roofOver = 6;
      const wallH = streetY - eaveY;
      const winW = Math.min(18, hw * 0.21);
      const winH = 16;
      const winY = eaveY + 13;
      const winGap = Math.max(8, hw * 0.14);

      const houseOutlinePath = `M ${xCenter.toFixed(1)} ${roofPeakY} L ${(rightX + roofOver).toFixed(1)} ${eaveY} L ${rightX.toFixed(1)} ${eaveY} L ${rightX.toFixed(1)} ${streetY} L ${leftX.toFixed(1)} ${streetY} L ${leftX.toFixed(1)} ${eaveY} L ${(leftX - roofOver).toFixed(1)} ${eaveY} Z`;

      svgParts.push(`
        <g ${houseTransform}>
          <g opacity="${isDimmed ? "0.55" : "1"}" ${glowFilter}>
            <!-- Chimney -->
            <rect
              x="${(xCenter + halfW * 0.36).toFixed(1)}"
              y="${(roofPeakY + 8).toFixed(1)}"
              width="11" height="22" rx="2"
              fill="${roofFill}" stroke="${outlineStroke}" stroke-width="1.2"
            />
            <!-- Wall body -->
            <rect
              x="${leftX.toFixed(1)}" y="${eaveY}"
              width="${hw.toFixed(1)}" height="${wallH}"
              fill="${bodyFill}"
            />
            <!-- Peaked roof fill -->
            <polygon
              points="${xCenter.toFixed(1)},${roofPeakY} ${(rightX + roofOver).toFixed(1)},${eaveY} ${(leftX - roofOver).toFixed(1)},${eaveY}"
              fill="${roofFill}"
            />
            <!-- Crisp unified outer silhouette stroke -->
            <path
              d="${houseOutlinePath}"
              fill="none"
              stroke="${outlineStroke}"
              stroke-width="${outlineW}"
              stroke-linejoin="round"
            />
            <!-- Glowing warm yellow window panes -->
            <rect
              x="${(xCenter - winGap / 2 - winW).toFixed(1)}" y="${winY}"
              width="${winW.toFixed(1)}" height="${winH}" rx="2.5"
              fill="${windowFill}" fill-opacity="${windowOp.toFixed(2)}"
            />
            <rect
              x="${(xCenter + winGap / 2).toFixed(1)}" y="${winY}"
              width="${winW.toFixed(1)}" height="${winH}" rx="2.5"
              fill="${windowFill}" fill-opacity="${windowOp.toFixed(2)}"
            />
            <!-- House value label inside wall -->
            <text
              x="${xCenter.toFixed(1)}" y="${streetY - 20}"
              text-anchor="middle"
              fill="${labelFill}"
              font-family="var(--font-sans)"
              font-size="25"
              font-weight="800"
              letter-spacing="-0.02em"
            >${esc(labelStr)}</text>
          </g>
          <!-- Index number below street baseline -->
          <text
            x="${xCenter.toFixed(1)}" y="${indexLabelY}"
            text-anchor="middle"
            fill="${idxFill}"
            font-family="var(--font-mono)"
            font-size="18"
            font-weight="700"
          >${esc(idxNum)}</text>
        </g>
      `);
    }
  }

  // 6. Animated Sliding Actor (burglar) right below the street baseline (fades out during ring morph)
  if (actorKind === "burglar" && typeof actorIdx === "number" && actorIdx >= -0.4) {
    const actorOp = isCircular ? clamp(1 - cp * 1.6, 0, 1) : 1;
    if (actorOp > 0.01) {
      const clampedIdx = clamp(actorIdx, 0, n - 1);
      const actorX = cx(clampedIdx);
      svgParts.push(
        isCircular
          ? `<g opacity="${actorOp.toFixed(3)}">${renderBurglarActor(actorX, actorBaseY, t)}</g>`
          : renderBurglarActor(actorX, actorBaseY, t)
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
        transform:translateY(${dy.toFixed(1)}px);
        overflow:visible;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;overflow:visible;">
        ${svgParts.join("")}
      </svg>
    </div>
  `;
}

function formatEquationHtml(equationTokens, equationResult) {
  let exprHtml = "";
  if (typeof equationTokens === "string") {
    exprHtml = richTextHTML(equationTokens);
  } else if (Array.isArray(equationTokens) && equationTokens.length > 0) {
    const hasExplicitOps = equationTokens.some(
      (tok) => typeof tok === "string" && /^(\+|-|×|÷|=)$/.test(tok.trim())
    );
    if (hasExplicitOps) {
      exprHtml = equationTokens
        .map((tok) => {
          const s = String(tok).trim();
          if (/^(\+|-|×|÷|=)$/.test(s)) {
            return `<span style="color:#94A3B8;margin:0 6px;">${esc(s)}</span>`;
          }
          return `<span style="color:#F2B84B;font-weight:700;">${esc(s)}</span>`;
        })
        .join("");
    } else {
      exprHtml = equationTokens
        .map((tok) => `<span style="color:#F2B84B;font-weight:700;">${esc(tok)}</span>`)
        .join(`<span style="color:#94A3B8;margin:0 8px;">+</span>`);
    }
  }

  const hasResult =
    equationResult !== "" && equationResult !== null && equationResult !== undefined;
  if (hasResult) {
    exprHtml += `<span style="color:#94A3B8;margin:0 10px;">=</span><span style="color:#FFFFFF;font-weight:700;">${esc(equationResult)}</span>`;
  }
  return exprHtml;
}

function renderComplexityCardRowHtml({
  timeText = "",
  spaceText = "",
  timeSubtitle = "",
  spaceSubtitle = "",
  timeRevealP = 1,
  spaceRevealP = 1,
  large = false,
  t = 0,
} = {}) {
  const hasTime = Boolean(timeText);
  const hasSpace = Boolean(spaceText);
  if (!hasTime && !hasSpace) return "";

  const tp = clamp(timeRevealP, 0, 1);
  const sp = clamp(spaceRevealP, 0, 1);
  const tOp = tp <= 0.01 ? 0 : easeOutCubic(clamp(tp * 1.4, 0, 1));
  const sOp = sp <= 0.01 ? 0 : easeOutCubic(clamp(sp * 1.4, 0, 1));
  const tScale = lerp(0.84, 1, easeOutBack(tp, 1.45));
  const sScale = lerp(0.84, 1, easeOutBack(sp, 1.45));
  const tDy = lerp(18, 0, easeOutCubic(tp));
  const sDy = lerp(18, 0, easeOutCubic(sp));
  const glowA = 0.24 + 0.14 * Math.sin(t * 4.2);
  const glowB = 0.24 + 0.14 * Math.sin(t * 4.2 + 1.4);

  const valFontSize = large ? 46 : 36;
  const lblFontSize = large ? 17 : 15;
  const subFontSize = large ? 20 : 17;
  const padY = large ? 22 : 12;
  const padX = large ? 28 : 22;

  const cleanTime = String(timeText).replace(/^TIME\s+/i, "");
  const cleanSpace = String(spaceText).replace(/^SPACE\s+/i, "");

  return `
    <div style="
      display:flex;
      align-items:stretch;
      justify-content:center;
      gap:${large ? 24 : 20}px;
      width:100%;
      margin-top:${large ? 0 : 10}px;
    ">
      ${
        hasTime
          ? `<div data-complexity-card="time" style="
              flex:1 1 0;
              max-width:${large ? 430 : 390}px;
              padding:${padY}px ${padX}px;
              border-radius:${large ? 22 : 18}px;
              background:linear-gradient(155deg, rgba(14, 34, 52, 0.94) 0%, rgba(8, 17, 29, 0.96) 100%);
              border:2px solid rgba(56, 189, 248, 0.68);
              box-shadow:0 12px 30px rgba(0, 0, 0, 0.45), 0 0 28px rgba(56, 189, 248, ${glowA.toFixed(3)}), inset 0 1px 0 rgba(186, 230, 253, 0.22);
              opacity:${tOp.toFixed(3)};
              ${tp <= 0.01 ? "visibility:hidden;" : ""}
              transform:translateY(${tDy.toFixed(1)}px) scale(${tScale.toFixed(4)});
              display:flex;
              flex-direction:column;
              align-items:center;
              justify-content:center;
              gap:${large ? 6 : 3}px;
            ">
              <div style="
                font-family:var(--font-sans);
                font-size:${lblFontSize}px;
                font-weight:800;
                letter-spacing:0.16em;
                text-transform:uppercase;
                color:#7DD3FC;
              ">TIME COMPLEXITY</div>
              <div class="tabular-nums" style="
                font-family:var(--font-mono);
                font-size:${valFontSize}px;
                font-weight:800;
                line-height:1.05;
                color:#E0F2FE;
                text-shadow:0 0 20px rgba(56, 189, 248, 0.48);
              ">${esc(cleanTime)}</div>
              ${
                timeSubtitle
                  ? `<div style="
                      font-family:var(--font-serif);
                      font-size:${subFontSize}px;
                      color:rgba(186, 230, 253, 0.80);
                      line-height:1.15;
                    ">${richTextHTML(timeSubtitle)}</div>`
                  : ""
              }
            </div>`
          : ""
      }
      ${
        hasSpace
          ? `<div data-complexity-card="space" style="
              flex:1 1 0;
              max-width:${large ? 430 : 390}px;
              padding:${padY}px ${padX}px;
              border-radius:${large ? 22 : 18}px;
              background:linear-gradient(155deg, rgba(10, 42, 34, 0.94) 0%, rgba(7, 20, 18, 0.96) 100%);
              border:2px solid rgba(52, 211, 153, 0.68);
              box-shadow:0 12px 30px rgba(0, 0, 0, 0.45), 0 0 28px rgba(52, 211, 153, ${glowB.toFixed(3)}), inset 0 1px 0 rgba(167, 243, 208, 0.22);
              opacity:${sOp.toFixed(3)};
              ${sp <= 0.01 ? "visibility:hidden;" : ""}
              transform:translateY(${sDy.toFixed(1)}px) scale(${sScale.toFixed(4)});
              display:flex;
              flex-direction:column;
              align-items:center;
              justify-content:center;
              gap:${large ? 6 : 3}px;
            ">
              <div style="
                font-family:var(--font-sans);
                font-size:${lblFontSize}px;
                font-weight:800;
                letter-spacing:0.16em;
                text-transform:uppercase;
                color:#6EE7B7;
              ">SPACE COMPLEXITY</div>
              <div class="tabular-nums" style="
                font-family:var(--font-mono);
                font-size:${valFontSize}px;
                font-weight:800;
                line-height:1.05;
                color:#D1FAE5;
                text-shadow:0 0 20px rgba(52, 211, 153, 0.48);
              ">${esc(cleanSpace)}</div>
              ${
                spaceSubtitle
                  ? `<div style="
                      font-family:var(--font-serif);
                      font-size:${subFontSize}px;
                      color:rgba(167, 243, 208, 0.80);
                      line-height:1.15;
                    ">${richTextHTML(spaceSubtitle)}</div>`
                  : ""
              }
            </div>`
          : ""
      }
    </div>
  `;
}

/**
 * Dedicated prominent animated Time & Space Complexity glass cards primitive.
 */
export function renderComplexityCards({
  id = "complexity-cards",
  title = "",
  timeText = "",
  spaceText = "",
  timeSubtitle = "",
  spaceSubtitle = "",
  timeRevealP = 1,
  spaceRevealP = 1,
  y = 1005,
  x = 64,
  width = 952,
  height = 265,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const tp = timeText ? clamp(timeRevealP, 0, 1) : 0;
  const sp = spaceText ? clamp(spaceRevealP, 0, 1) : 0;
  const hideOuter = p <= 0.01 || (tp <= 0.01 && sp <= 0.01);
  const op = hideOuter ? 0 : easeOutCubic(clamp(p * 1.5, 0, 1));
  const dy = lerp(14, 0, easeOutCubic(p));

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
        ${hideOuter ? "visibility:hidden;" : ""}
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        text-align:center;
        gap:12px;
      "
    >
      ${
        title
          ? `<div style="
              font-family:var(--font-sans);
              font-size:20px;
              font-weight:800;
              letter-spacing:0.14em;
              text-transform:uppercase;
              color:rgba(242, 184, 75, 0.88);
            ">${richTextHTML(title)}</div>`
          : ""
      }
      ${renderComplexityCardRowHtml({
        timeText,
        spaceText,
        timeSubtitle,
        spaceSubtitle,
        timeRevealP,
        spaceRevealP,
        large: true,
        t,
      })}
    </div>
  `;
}

/**
 * 3. Live Equation / Branch / Counter / Complexity Hero Readout with optional "$21k to beat" anchor,
 *    prominent animated Time & Space complexity glass cards, and centered 48px SVG radial countdown ring.
 */
export function renderLiveEquationReadout({
  id = "live-equation",
  mode = "counter",
  equationTokens = [],
  equationResult = "",
  leftBranch = "",
  rightBranch = "",
  heroValue = "",
  heroUnit = "",
  beatAnchor = "",
  timeText = "",
  spaceText = "",
  timeRevealP = 1,
  spaceRevealP = 1,
  timeSubtitle = "",
  spaceSubtitle = "",
  stampText = "",
  stampP = 0,
  inPause = false,
  pauseProgress = 0,
  pauseSeconds = 3,
  y = 1025,
  x = 64,
  width = 952,
  height = 265,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const dy = lerp(12, 0, easeOutCubic(p));
  const heroPop = lerp(0.92, 1, easeOutBack(p, 1.3));
  const branchGlow = 0.22 + 0.14 * Math.sin(t * 4.8);
  const hasComplexityCards = Boolean(timeText || spaceText);
  const isComplexityMode = mode === "complexity";

  const heroDisplay =
    typeof heroValue === "number"
      ? Math.round(heroValue).toLocaleString("en-US")
      : richTextHTML(String(heroValue ?? ""));

  let topRowHtml = "";
  if (mode === "equation") {
    const eqHtml = formatEquationHtml(equationTokens, equationResult);
    if (eqHtml) {
      topRowHtml = `
        <div class="tabular-nums" style="
          font-family:var(--font-serif);
          font-size:34px;
          font-weight:400;
          line-height:1.15;
          letter-spacing:0.01em;
          margin-bottom:4px;
        ">${eqHtml}</div>
      `;
    }
  } else if (mode === "branch") {
    topRowHtml = `
      <div class="tabular-nums" style="
        display:flex;
        align-items:center;
        justify-content:center;
        gap:18px;
        margin-bottom:6px;
      ">
        ${
          leftBranch
            ? `<span style="
                padding:7px 20px;
                border-radius:999px;
                background:rgba(96, 165, 250, 0.14);
                border:1.5px solid rgba(96, 165, 250, 0.52);
                box-shadow:0 0 20px rgba(96, 165, 250, ${branchGlow.toFixed(3)});
                font-family:var(--font-serif);
                font-size:27px;
                font-weight:700;
                color:#60A5FA;
              ">${richTextHTML(leftBranch)}</span>`
            : ""
        }
        ${
          leftBranch && rightBranch
            ? `<span style="font-family:var(--font-serif);font-size:22px;font-style:italic;color:#64748B;">vs</span>`
            : ""
        }
        ${
          rightBranch
            ? `<span style="
                padding:7px 20px;
                border-radius:999px;
                background:rgba(242, 184, 75, 0.15);
                border:1.5px solid rgba(242, 184, 75, 0.58);
                box-shadow:0 0 20px rgba(242, 184, 75, ${branchGlow.toFixed(3)});
                font-family:var(--font-serif);
                font-size:27px;
                font-weight:700;
                color:#F2B84B;
              ">${richTextHTML(rightBranch)}</span>`
            : ""
        }
      </div>
    `;
  }

  let pauseHtml = "";
  if (mode === "counter" && inPause) {
    const pp = clamp(pauseProgress, 0, 1);
    const secs = Math.max(1, Number(pauseSeconds) || 3);
    const remaining = Math.max(1, Math.ceil((1 - pp) * secs));
    const r = 20;
    const circ = 2 * Math.PI * r;
    const dashOffset = circ * pp;
    const pulse = 0.72 + 0.28 * Math.sin(t * 5.2);

    pauseHtml = `
      <div style="
        margin-top:8px;
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        gap:6px;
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
              fill="rgba(242, 184, 75, 0.10)"
              stroke="rgba(148, 163, 184, 0.26)"
              stroke-width="4"
            />
            <circle
              cx="24" cy="24" r="${r}"
              fill="none"
              stroke="#F2B84B"
              stroke-width="4"
              stroke-linecap="round"
              stroke-dasharray="${circ.toFixed(2)}"
              stroke-dashoffset="${dashOffset.toFixed(2)}"
              style="filter:drop-shadow(0 0 7px rgba(242, 184, 75, ${(pulse * 0.65).toFixed(2)}));"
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
          font-size:21px;
          font-weight:400;
          letter-spacing:0.04em;
          color:rgba(242, 184, 75, 0.92);
        ">Pause &amp; think</div>
      </div>
    `;
  }

  const heroFontSize = hasComplexityCards ? 68 : mode === "counter" ? 92 : 88;
  const complexityCardsHtml = hasComplexityCards
    ? renderComplexityCardRowHtml({
        timeText,
        spaceText,
        timeSubtitle,
        spaceSubtitle,
        timeRevealP,
        spaceRevealP,
        large: isComplexityMode,
        t,
      })
    : "";

  let stampHtml = "";
  if (stampText && typeof stampP === "number" && stampP > 0.02) {
    const sp = clamp(stampP, 0, 1);
    const stampOp = easeOutCubic(clamp(sp * 2.2, 0, 1));
    const slamScale = lerp(1.85, 1.0, easeOutBack(sp));
    stampHtml = `
      <div style="
        position:absolute;
        right:22px;
        top:48%;
        opacity:${stampOp.toFixed(3)};
        transform:translateY(-50%) rotate(-8deg) scale(${slamScale.toFixed(3)});
        transform-origin:center center;
        padding:8px 18px;
        border-radius:10px;
        border:3.5px solid #EF5B5B;
        outline:1.5px solid rgba(239, 91, 91, 0.52);
        outline-offset:3px;
        background:rgba(28, 6, 10, 0.92);
        box-shadow:0 0 26px rgba(239, 91, 91, 0.48), inset 0 0 12px rgba(239, 91, 91, 0.22);
        font-family:var(--font-mono);
        font-size:24px;
        font-weight:900;
        letter-spacing:0.10em;
        text-transform:uppercase;
        color:#FCA5A5;
        white-space:nowrap;
        pointer-events:none;
      ">${esc(stampText)}</div>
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
              font-size:26px;
              font-weight:400;
              color:rgba(148, 163, 184, 0.78);
              letter-spacing:0.01em;
              margin-bottom:2px;
            ">${richTextHTML(beatAnchor)}</div>`
          : ""
      }
      ${topRowHtml}
      ${
        !isComplexityMode && heroDisplay !== ""
          ? `<div class="tabular-nums" style="
              font-family:var(--font-serif);
              font-size:${heroFontSize}px;
              font-weight:700;
              line-height:0.98;
              color:#FFFFFF;
              letter-spacing:-0.02em;
              transform:scale(${heroPop.toFixed(4)});
            ">${heroDisplay}</div>`
          : ""
      }
      ${
        !isComplexityMode && heroUnit
          ? `<div style="
              font-family:var(--font-serif);
              font-size:${hasComplexityCards ? 22 : 26}px;
              font-weight:400;
              line-height:1.15;
              color:rgba(148, 163, 184, 0.86);
              margin-top:2px;
            ">${richTextHTML(heroUnit)}</div>`
          : ""
      }
      ${complexityCardsHtml}
      ${pauseHtml}
      ${stampHtml}
    </div>
  `;
}

/**
 * 4. Animated horizontal strategy comparison bars for multi-strategy payoff.
 */
export function renderStrategyComparisonBars({
  id = "strategy-bars",
  title = "",
  bars = [],
  y = 220,
  x = 64,
  width = 952,
  height = null,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const dy = lerp(14, 0, easeOutCubic(p));
  const barAnim = easeOutCubic(clamp(p, 0, 1));

  const items = Array.isArray(bars) ? bars : [];
  const maxVal = Math.max(
    1,
    ...items.map((b) => Number(b && (b.maxValue != null ? b.maxValue : b.value)) || 0)
  );

  const rowH = 56;
  const headerH = title ? 44 : 16;
  const cardH = typeof height === "number" ? height : headerH + 24 + Math.max(1, items.length) * rowH;

  const rowsHtml = items
    .map((b) => {
      const val = Math.max(0, Number(b && b.value) || 0);
      const pct = clamp((val / maxVal) * 100 * barAnim, 2, 100);
      const pal = tonePalette((b && b.tone) || (b && b.highlight ? "gold" : "blue"));
      const valText =
        b && b.valueText != null ? String(b.valueText) : val.toLocaleString("en-US");

      return `
        <div style="
          height:${rowH}px;
          display:flex;
          flex-direction:column;
          justify-content:center;
          gap:6px;
        ">
          <div style="
            display:flex;
            align-items:baseline;
            justify-content:space-between;
            gap:12px;
          ">
            <span style="
              font-family:var(--font-sans);
              font-size:21px;
              font-weight:${b && b.highlight ? 700 : 600};
              color:${b && b.highlight ? "#FFFFFF" : "#CBD5E1"};
            ">${richTextHTML((b && b.label) || "")}</span>
            <span class="tabular-nums" style="
              font-family:var(--font-mono);
              font-size:22px;
              font-weight:700;
              color:${pal.fg};
            ">${esc(valText)}</span>
          </div>
          <div style="
            width:100%;
            height:12px;
            border-radius:999px;
            background:rgba(30, 41, 59, 0.85);
            overflow:hidden;
          ">
            <div style="
              width:${pct.toFixed(2)}%;
              height:100%;
              border-radius:999px;
              background:${pal.fg};
              box-shadow:0 0 12px ${pal.border};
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
        height:${cardH}px;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        border-radius:18px;
        background:#0B121B;
        border:1px solid rgba(148, 163, 184, 0.22);
        box-shadow:0 16px 40px rgba(0, 0, 0, 0.62);
        padding:16px 24px;
        display:flex;
        flex-direction:column;
        justify-content:center;
        gap:8px;
      "
    >
      ${
        title
          ? `<div style="
              font-family:var(--font-mono);
              font-size:18px;
              font-weight:700;
              letter-spacing:0.06em;
              text-transform:uppercase;
              color:#94A3B8;
              margin-bottom:2px;
            ">${richTextHTML(title)}</div>`
          : ""
      }
      ${rowsHtml}
    </div>
  `;
}

function findCoinCombinations(coins, target, maxResults = 5) {
  const sorted = [
    ...new Set(
      (Array.isArray(coins) ? coins : [])
        .map(Number)
        .filter((c) => Number.isFinite(c) && c > 0)
    ),
  ].sort((a, b) => b - a);
  const goal = Math.max(0, Math.round(Number(target) || 0));
  const results = [];

  function dfs(idx, rem, path) {
    if (results.length >= maxResults) return;
    if (rem === 0) {
      results.push([...path]);
      return;
    }
    if (idx >= sorted.length) return;
    const coin = sorted[idx];
    if (coin <= rem) {
      path.push(coin);
      dfs(idx, rem - coin, path);
      path.pop();
    }
    dfs(idx + 1, rem, path);
  }

  dfs(0, goal, []);
  results.sort((a, b) => a.length - b.length);
  return results;
}

function formatCoinCombo(combo) {
  if (!Array.isArray(combo) || combo.length === 0) return "";
  const allSame = combo.every((v) => v === combo[0]);
  if (allSame && combo.length >= 4) {
    return `${combo[0]}×${combo.length}`;
  }
  return combo.join("+");
}

/**
 * 5. @algomindapp-grade pure-SVG OLED visualizer for Coin Change (LeetCode #322)
 *    and general 1D DP / Greedy-vs-DP problems.
 *    Supports:
 *      - Top row glowing metallic gold coin icons (activeCoins halo)
 *      - Greedy coin stack + tilted crimson GREEDY FAILS rubber-stamp
 *      - Sleek 1D DP table + colored curved Bezier jump arcs with winning-min highlight
 *      - Animated Coin Change II outro branching distinct combinations + pulsing ? WAYS badge
 */
export function renderCoinDpSim({
  id = "coin-dp-sim",
  coins = [1, 3, 4],
  target = 6,
  activeCoins = [],
  dpSlots = [],
  dpFilledCount = 0,
  activeAmount = -1,
  showArcs = false,
  arcP = 1,
  greedyPath = [],
  showGreedyFail = false,
  stampP = 0,
  bonusWaysMode = false,
  bonusP = 0,
  x = 54,
  y = 545,
  width = 972,
  height = 455,
  enterP = 1,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const dy = lerp(12, 0, easeOutCubic(p));

  const coinList = Array.isArray(coins) && coins.length > 0 ? coins : [1, 3, 4];
  const activeCoinSet = new Set(Array.isArray(activeCoins) ? activeCoins : []);
  const greedyArr = Array.isArray(greedyPath) ? greedyPath : [];
  const dpArr = Array.isArray(dpSlots) ? dpSlots : [];
  const hasDp = dpArr.length > 0;
  const filledCount = hasDp ? Math.floor(clamp(dpFilledCount, 0, dpArr.length)) : 0;
  const curAmt = typeof activeAmount === "number" && activeAmount >= 0 ? Math.round(activeAmount) : -1;
  const inBonus = Boolean(bonusWaysMode) && typeof bonusP === "number" && bonusP > 0.01;
  const bp = inBonus ? clamp(bonusP, 0, 1) : 0;

  const svgParts = [];

  // Shared SVG defs: metallic gold gradients + OLED glow filters
  svgParts.push(`
    <defs>
      <radialGradient id="${esc(id)}-coin-grad" cx="35%" cy="30%" r="70%">
        <stop offset="0%" stop-color="#4A3510" />
        <stop offset="55%" stop-color="#241907" />
        <stop offset="100%" stop-color="#120C03" />
      </radialGradient>
      <radialGradient id="${esc(id)}-coin-active" cx="35%" cy="30%" r="70%">
        <stop offset="0%" stop-color="#785314" />
        <stop offset="58%" stop-color="#3B2708" />
        <stop offset="100%" stop-color="#1C1204" />
      </radialGradient>
      <filter id="${esc(id)}-gold-glow" x="-35%" y="-35%" width="170%" height="170%">
        <feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#F2B84B" flood-opacity="0.78" />
      </filter>
      <filter id="${esc(id)}-emerald-glow" x="-35%" y="-35%" width="170%" height="170%">
        <feDropShadow dx="0" dy="0" stdDeviation="5" flood-color="#34D399" flood-opacity="0.80" />
      </filter>
      <filter id="${esc(id)}-blue-glow" x="-35%" y="-35%" width="170%" height="170%">
        <feDropShadow dx="0" dy="0" stdDeviation="4" flood-color="#60A5FA" flood-opacity="0.68" />
      </filter>
      <filter id="${esc(id)}-red-glow" x="-35%" y="-35%" width="170%" height="170%">
        <feDropShadow dx="0" dy="0" stdDeviation="5.5" flood-color="#EF5B5B" flood-opacity="0.82" />
      </filter>
    </defs>
  `);

  // Helper to draw a metallic gold circular coin
  const drawCoin = (cxPos, cyPos, radius, val, isActive, extraOpacity = 1) => {
    const pulseHalo = isActive ? 0.55 + 0.45 * Math.sin(t * 7.5) : 0;
    const haloR = radius + 7 + 2.8 * Math.sin(t * 7.5);
    const fontSize = Math.round(radius * 0.92);
    return `
      <g opacity="${extraOpacity.toFixed(3)}">
        ${
          isActive
            ? `<circle cx="${cxPos.toFixed(1)}" cy="${cyPos.toFixed(1)}" r="${haloR.toFixed(1)}"
                fill="none" stroke="#F2B84B" stroke-width="2.4" opacity="${(0.55 * pulseHalo).toFixed(3)}"
                filter="url(#${esc(id)}-gold-glow)" />`
            : ""
        }
        <circle
          cx="${cxPos.toFixed(1)}" cy="${cyPos.toFixed(1)}" r="${radius.toFixed(1)}"
          fill="url(#${esc(id)}-${isActive ? "coin-active" : "coin-grad"})"
          stroke="${isActive ? "#FDE68A" : "#F2B84B"}"
          stroke-width="${isActive ? 3.2 : 2.2}"
          ${isActive ? `filter="url(#${esc(id)}-gold-glow)"` : ""}
        />
        <circle
          cx="${cxPos.toFixed(1)}" cy="${cyPos.toFixed(1)}" r="${(radius - 5.5).toFixed(1)}"
          fill="none"
          stroke="${isActive ? "rgba(253, 230, 138, 0.55)" : "rgba(242, 184, 75, 0.34)"}"
          stroke-width="1.2"
          stroke-dasharray="4 3"
        />
        <text
          x="${cxPos.toFixed(1)}" y="${(cyPos + fontSize * 0.35).toFixed(1)}"
          text-anchor="middle"
          fill="${isActive ? "#FEF08A" : "#FDE68A"}"
          font-family="var(--font-mono)"
          font-size="${fontSize}"
          font-weight="800"
        >${esc(val)}</text>
      </g>
    `;
  };

  // 1. TOP ROW: Glowing gold circular coin icons + Target pill
  const topY = 52;
  const coinR = 30;
  const coinGap = 86;
  const totalCoinsW = (coinList.length - 1) * coinGap;
  const coinsStartX = width * 0.42 - totalCoinsW / 2;

  svgParts.push(`
    <text
      x="${(coinsStartX - 74).toFixed(1)}" y="${(topY + 6).toFixed(1)}"
      text-anchor="end"
      fill="#64748B"
      font-family="var(--font-mono)"
      font-size="16"
      font-weight="700"
      letter-spacing="0.10em"
    >COINS</text>
  `);

  for (let i = 0; i < coinList.length; i += 1) {
    const cVal = coinList[i];
    const cxPos = coinsStartX + i * coinGap;
    svgParts.push(drawCoin(cxPos, topY, coinR, cVal, activeCoinSet.has(cVal)));
  }

  // Target badge on the right side of the top row
  const targetPillX = Math.max(coinsStartX + totalCoinsW + 68, width - 238);
  svgParts.push(`
    <g>
      <rect
        x="${targetPillX.toFixed(1)}" y="${(topY - 22).toFixed(1)}"
        width="178" height="44" rx="22"
        fill="rgba(15, 23, 42, 0.88)"
        stroke="rgba(242, 184, 75, 0.48)"
        stroke-width="1.8"
      />
      <text
        x="${(targetPillX + 89).toFixed(1)}" y="${(topY + 7).toFixed(1)}"
        text-anchor="middle"
        fill="#E2E8F0"
        font-family="var(--font-mono)"
        font-size="19"
        font-weight="700"
        letter-spacing="0.04em"
      ><tspan fill="#94A3B8" font-size="15">TARGET </tspan><tspan fill="#FDE68A">${esc(target)}</tspan></text>
    </g>
  `);

  // Subtle horizontal divider below top row
  svgParts.push(`
    <line x1="36" y1="102" x2="${width - 36}" y2="102"
      stroke="rgba(148, 163, 184, 0.14)" stroke-width="1.2" />
  `);

  // 2. MAIN STAGE: Bonus Ways Outro | DP Table + Jump Arcs | Greedy Stack
  if (inBonus) {
    // ANIMATED OUTRO: Distinct combinations branching into target + pulsing ? WAYS badge
    const combos = findCoinCombinations(coinList, target, 4);
    const displayCombos =
      combos.length > 0
        ? combos.map(formatCoinCombo)
        : ["3+3", "4+1+1", "3+1+1+1", "1×6"];
    const rowCount = displayCombos.length;
    const startY = 148;
    const endY = height - 48;
    const rowStep = rowCount > 1 ? (endY - startY) / (rowCount - 1) : 0;

    const pillX = 76;
    const pillW = 286;
    const pillH = 52;
    const targetNodeX = width - 216;
    const targetNodeY = (startY + endY) / 2;

    for (let i = 0; i < rowCount; i += 1) {
      const localP = easeOutCubic(clamp((bp - i * 0.14) / 0.45, 0, 1));
      if (localP <= 0.01) continue;
      const rowY = startY + i * rowStep;
      const x1 = pillX + pillW;
      const y1 = rowY;
      const x2 = targetNodeX - 54;
      const y2 = targetNodeY;
      const c1x = lerp(x1, x2, 0.45);
      const c2x = lerp(x1, x2, 0.62);
      const branchLen = Math.hypot(x2 - x1, y2 - y1) * 1.25;
      const branchOff = branchLen * (1 - localP);
      const isOptimal = i === 0;
      const strokeCol = isOptimal ? "#34D399" : "#F2B84B";

      svgParts.push(`
        <g opacity="${localP.toFixed(3)}">
          <!-- Branching Bezier into target node -->
          <path
            d="M ${x1.toFixed(1)} ${y1.toFixed(1)} C ${c1x.toFixed(1)} ${y1.toFixed(1)}, ${c2x.toFixed(1)} ${y2.toFixed(1)}, ${x2.toFixed(1)} ${y2.toFixed(1)}"
            fill="none"
            stroke="${strokeCol}"
            stroke-width="${isOptimal ? 3.2 : 2.4}"
            stroke-linecap="round"
            stroke-dasharray="${branchLen.toFixed(1)}"
            stroke-dashoffset="${branchOff.toFixed(1)}"
            opacity="${isOptimal ? "0.95" : "0.72"}"
          />
          <!-- Combination pill -->
          <rect
            x="${pillX}" y="${(rowY - pillH / 2).toFixed(1)}"
            width="${pillW}" height="${pillH}" rx="14"
            fill="${isOptimal ? "rgba(52, 211, 153, 0.14)" : "rgba(242, 184, 75, 0.11)"}"
            stroke="${isOptimal ? "#34D399" : "rgba(242, 184, 75, 0.52)"}"
            stroke-width="${isOptimal ? 2.2 : 1.6}"
          />
          <text
            x="${(pillX + pillW / 2).toFixed(1)}" y="${(rowY + 8).toFixed(1)}"
            text-anchor="middle"
            fill="${isOptimal ? "#A7F3D0" : "#FDE68A"}"
            font-family="var(--font-mono)"
            font-size="25"
            font-weight="800"
            letter-spacing="0.03em"
          >${esc(displayCombos[i])}</text>
        </g>
      `);
    }

    // Target node + pulsing gold "? WAYS" badge
    const badgeP = easeOutBack(clamp((bp - 0.35) / 0.55, 0, 1));
    const badgeOp = easeOutCubic(clamp((bp - 0.25) / 0.4, 0, 1));
    const pulse = 0.72 + 0.28 * Math.sin(t * 6.4);
    const pulseRingR = 54 + 6 * Math.sin(t * 5.2);

    svgParts.push(`
      <g opacity="${badgeOp.toFixed(3)}">
        <circle
          cx="${targetNodeX.toFixed(1)}" cy="${targetNodeY.toFixed(1)}" r="${pulseRingR.toFixed(1)}"
          fill="none" stroke="#F2B84B" stroke-width="2.2" opacity="${(0.45 * pulse).toFixed(3)}"
        />
        <circle
          cx="${targetNodeX.toFixed(1)}" cy="${targetNodeY.toFixed(1)}" r="48"
          fill="#151006" stroke="#F2B84B" stroke-width="3.2"
          filter="url(#${esc(id)}-gold-glow)"
        />
        <text
          x="${targetNodeX.toFixed(1)}" y="${(targetNodeY + 13).toFixed(1)}"
          text-anchor="middle"
          fill="#FEF08A"
          font-family="var(--font-mono)"
          font-size="38"
          font-weight="900"
        >${esc(target)}</text>

        <!-- Pulsing gold ? WAYS badge -->
        <g transform="translate(${targetNodeX.toFixed(1)}, ${(targetNodeY - 82).toFixed(1)}) scale(${clamp(badgeP, 0.6, 1.15).toFixed(3)})">
          <rect
            x="-86" y="-23" width="172" height="46" rx="23"
            fill="rgba(36, 25, 7, 0.96)"
            stroke="#F2B84B"
            stroke-width="2.6"
            filter="url(#${esc(id)}-gold-glow)"
          />
          <text
            x="0" y="8"
            text-anchor="middle"
            fill="#FDE68A"
            font-family="var(--font-mono)"
            font-size="23"
            font-weight="900"
            letter-spacing="0.06em"
            opacity="${pulse.toFixed(3)}"
          >? WAYS</text>
        </g>
      </g>
    `);
  } else if (hasDp) {
    // DP TABLE + COLORED CURVED BEZIER JUMP ARCS MODE
    const cellCount = dpArr.length;
    const padX = 46;
    const trackW = width - padX * 2;
    const gap = 14;
    const cellW = Math.min(106, (trackW - gap * (cellCount - 1)) / cellCount);
    const totalRowW = cellCount * cellW + (cellCount - 1) * gap;
    const startX = (width - totalRowW) / 2;
    const cellX = (idx) => startX + idx * (cellW + gap) + cellW / 2;
    const cellTopY = 266;
    const cellH = 78;

    // Pre-compute candidate jump arcs for activeAmount so we know the winning source cell
    const validJumps = [];
    let bestJump = null;
    if (showArcs && curAmt >= 1 && curAmt < cellCount) {
      const arcPalette = ["#60A5FA", "#A78BFA", "#F2B84B", "#38BDF8"];
      for (let ci = 0; ci < coinList.length; ci += 1) {
        const cVal = Number(coinList[ci]);
        const prevIdx = curAmt - cVal;
        if (Number.isFinite(cVal) && cVal > 0 && prevIdx >= 0 && prevIdx < cellCount) {
          const prevVal = Number(dpArr[prevIdx]);
          const candCost = Number.isFinite(prevVal) ? prevVal + 1 : Infinity;
          const jumpObj = {
            coin: cVal,
            from: prevIdx,
            to: curAmt,
            prevVal,
            candCost,
            baseColor: arcPalette[ci % arcPalette.length],
          };
          validJumps.push(jumpObj);
          if (!bestJump || candCost < bestJump.candCost) {
            bestJump = jumpObj;
          }
        }
      }
    }

    // Draw colored curved Bezier jump arcs above DP cells
    if (validJumps.length > 0) {
      const ap = easeOutCubic(clamp(arcP, 0, 1));
      const arrowOp = clamp((ap - 0.6) / 0.4, 0, 1);
      const xDest = cellX(curAmt);

      // Draw non-winning arcs first, winning arc on top
      const orderedJumps = [...validJumps].sort((a, b) =>
        a === bestJump ? 1 : b === bestJump ? -1 : b.coin - a.coin
      );

      for (const j of orderedJumps) {
        const isWinner = j === bestJump;
        const xFrom = cellX(j.from);
        const midX = (xFrom + xDest) / 2;
        const spanRatio = clamp((curAmt - j.from) / Math.max(1, cellCount - 1), 0.15, 1);
        const arcLift = lerp(64, 152, spanRatio);
        const ctrlY = Math.max(114, cellTopY - arcLift);
        const pathLen = Math.hypot(xDest - xFrom, arcLift * 0.9) * 1.25;
        const dashOff = pathLen * (1 - ap);
        const strokeCol = isWinner ? "#34D399" : j.baseColor;
        const arcOp = isWinner ? 1 : 0.62;

        // Label position at quadratic Bezier midpoint (t=0.5): 0.25*P0 + 0.5*P1 + 0.25*P2
        const peakY = 0.25 * cellTopY + 0.5 * ctrlY + 0.25 * cellTopY;

        svgParts.push(`
          <g opacity="${arcOp.toFixed(3)}">
            <path
              d="M ${xFrom.toFixed(1)} ${(cellTopY - 4).toFixed(1)} Q ${midX.toFixed(1)} ${ctrlY.toFixed(1)} ${xDest.toFixed(1)} ${(cellTopY - 6).toFixed(1)}"
              fill="none"
              stroke="${strokeCol}"
              stroke-width="${isWinner ? 3.8 : 2.5}"
              stroke-linecap="round"
              stroke-dasharray="${pathLen.toFixed(1)}"
              stroke-dashoffset="${dashOff.toFixed(1)}"
              ${isWinner ? `filter="url(#${esc(id)}-emerald-glow)"` : ""}
            />
            <polygon
              points="${xDest.toFixed(1)},${(cellTopY - 4).toFixed(1)} ${(xDest - 9).toFixed(1)},${(cellTopY - 16).toFixed(1)} ${(xDest + 4).toFixed(1)},${(cellTopY - 17).toFixed(1)}"
              fill="${strokeCol}"
              opacity="${arrowOp.toFixed(3)}"
            />
            <g opacity="${arrowOp.toFixed(3)}">
              <rect
                x="${(midX - 24).toFixed(1)}" y="${(peakY - 15).toFixed(1)}"
                width="48" height="24" rx="12"
                fill="${isWinner ? "rgba(6, 36, 26, 0.96)" : "rgba(11, 18, 27, 0.92)"}"
                stroke="${strokeCol}"
                stroke-width="${isWinner ? 1.8 : 1.2}"
              />
              <text
                x="${midX.toFixed(1)}" y="${(peakY + 2).toFixed(1)}"
                text-anchor="middle"
                fill="${isWinner ? "#A7F3D0" : strokeCol}"
                font-family="var(--font-mono)"
                font-size="14"
                font-weight="800"
              >+${esc(j.coin)}</text>
            </g>
          </g>
        `);
      }
    }

    // Horizontal DP track connector line
    svgParts.push(`
      <line
        x1="${(startX + cellW / 2).toFixed(1)}" y1="${(cellTopY + cellH / 2).toFixed(1)}"
        x2="${(startX + totalRowW - cellW / 2).toFixed(1)}" y2="${(cellTopY + cellH / 2).toFixed(1)}"
        stroke="rgba(148, 163, 184, 0.16)" stroke-width="3"
      />
    `);

    // Draw sleek rounded DP cells (0 .. cellCount - 1)
    for (let i = 0; i < cellCount; i += 1) {
      const cxPos = cellX(i);
      const leftX = cxPos - cellW / 2;
      const isFilled = i < filledCount;
      const isAct = i === curAmt;
      const isWinSource = Boolean(bestJump && i === bestJump.from);
      const isBaseZero = i === 0 && isFilled;

      const fill = isAct
        ? "rgba(52, 211, 153, 0.20)"
        : isWinSource
          ? "rgba(242, 184, 75, 0.18)"
          : isBaseZero
            ? "rgba(56, 189, 248, 0.12)"
            : isFilled
              ? "#0E1624"
              : "#070B12";
      const stroke = isAct
        ? "#34D399"
        : isWinSource
          ? "#F2B84B"
          : isBaseZero
            ? "rgba(56, 189, 248, 0.58)"
            : isFilled
              ? "rgba(148, 163, 184, 0.45)"
              : "rgba(148, 163, 184, 0.18)";
      const textCol = isAct
        ? "#A7F3D0"
        : isWinSource
          ? "#FDE68A"
          : isBaseZero
            ? "#7DD3FC"
            : isFilled
              ? "#F8FAFC"
              : "rgba(148, 163, 184, 0.28)";
      const glow = isAct
        ? `filter="url(#${esc(id)}-emerald-glow)"`
        : isWinSource
          ? `filter="url(#${esc(id)}-gold-glow)"`
          : "";

      svgParts.push(`
        <g>
          <rect
            x="${leftX.toFixed(1)}" y="${cellTopY}"
            width="${cellW.toFixed(1)}" height="${cellH}"
            rx="16"
            fill="${fill}"
            stroke="${stroke}"
            stroke-width="${isAct || isWinSource ? 2.8 : 1.6}"
            ${glow}
          />
          <text
            x="${cxPos.toFixed(1)}" y="${(cellTopY + cellH / 2 + 11).toFixed(1)}"
            text-anchor="middle"
            fill="${textCol}"
            font-family="var(--font-mono)"
            font-size="${isFilled ? 30 : 24}"
            font-weight="800"
          >${isFilled ? esc(dpArr[i]) : "·"}</text>
          <text
            x="${cxPos.toFixed(1)}" y="${(cellTopY + cellH + 28).toFixed(1)}"
            text-anchor="middle"
            fill="${isAct ? "#34D399" : isWinSource ? "#F2B84B" : "#64748B"}"
            font-family="var(--font-mono)"
            font-size="18"
            font-weight="700"
          >${i}</text>
        </g>
      `);
    }

    // Bottom callout pill for winning minimum jump (or compact greedy comparison if passed)
    if (bestJump && Number.isFinite(bestJump.candCost)) {
      const calloutText = `${bestJump.from} → ${bestJump.to}  (+1 coin = ${bestJump.candCost})`;
      const pillW = Math.max(320, calloutText.length * 13.5 + 36);
      svgParts.push(`
        <g opacity="${easeOutCubic(clamp(arcP, 0, 1)).toFixed(3)}">
          <rect
            x="${(width / 2 - pillW / 2).toFixed(1)}" y="394"
            width="${pillW.toFixed(1)}" height="44" rx="22"
            fill="rgba(6, 36, 26, 0.92)"
            stroke="#34D399"
            stroke-width="2"
            filter="url(#${esc(id)}-emerald-glow)"
          />
          <text
            x="${(width / 2).toFixed(1)}" y="423"
            text-anchor="middle"
            fill="#A7F3D0"
            font-family="var(--font-mono)"
            font-size="21"
            font-weight="800"
          >${esc(calloutText)}</text>
        </g>
      `);
    } else if (greedyArr.length > 0) {
      const gSum = greedyArr.reduce((acc, v) => acc + (Number(v) || 0), 0);
      const gLabel = `Greedy: ${greedyArr.join(" + ")} = ${gSum} (${greedyArr.length} coins)`;
      const pillW = Math.max(340, gLabel.length * 12 + 32);
      svgParts.push(`
        <g>
          <rect
            x="${(width / 2 - pillW / 2).toFixed(1)}" y="394"
            width="${pillW.toFixed(1)}" height="42" rx="21"
            fill="rgba(35, 11, 16, 0.86)"
            stroke="rgba(239, 91, 91, 0.55)"
            stroke-width="1.6"
          />
          <text
            x="${(width / 2).toFixed(1)}" y="421"
            text-anchor="middle"
            fill="#FCA5A5"
            font-family="var(--font-mono)"
            font-size="18"
            font-weight="700"
          >${esc(gLabel)}</text>
        </g>
      `);
    }
  } else if (greedyArr.length > 0) {
    // GREEDY COIN STACK MODE (e.g., [4, 1, 1] -> 4 + 1 + 1 = 6 · 3 coins + GREEDY FAILS stamp)
    const gCount = greedyArr.length;
    const gSum = greedyArr.reduce((acc, v) => acc + (Number(v) || 0), 0);
    const stackY = 236;
    const stackCoinR = 44;
    const stepX = Math.min(148, (width - 280) / Math.max(1, gCount));
    const totalW = (gCount - 1) * stepX + 185;
    const startX = (width - totalW) / 2 + stackCoinR;

    svgParts.push(`
      <text
        x="${(width / 2).toFixed(1)}" y="148"
        text-anchor="middle"
        fill="#94A3B8"
        font-family="var(--font-mono)"
        font-size="18"
        font-weight="700"
        letter-spacing="0.08em"
      >GREEDY CHOICE: LARGEST COIN FIRST</text>
    `);

    for (let i = 0; i < gCount; i += 1) {
      const cxPos = startX + i * stepX;
      svgParts.push(drawCoin(cxPos, stackY, stackCoinR, greedyArr[i], true));
      if (i < gCount - 1) {
        svgParts.push(`
          <text
            x="${(cxPos + stepX / 2).toFixed(1)}" y="${(stackY + 10).toFixed(1)}"
            text-anchor="middle"
            fill="#64748B"
            font-family="var(--font-mono)"
            font-size="32"
            font-weight="800"
          >+</text>
        `);
      }
    }

    // "= target" result box to the right of the coin stack
    const eqX = startX + (gCount - 1) * stepX + 82;
    const resX = eqX + 68;
    const failBorder = showGreedyFail && stampP > 0.02 ? "#EF5B5B" : "#F2B84B";
    svgParts.push(`
      <text
        x="${eqX.toFixed(1)}" y="${(stackY + 10).toFixed(1)}"
        text-anchor="middle"
        fill="#94A3B8"
        font-family="var(--font-mono)"
        font-size="32"
        font-weight="800"
      >=</text>
      <rect
        x="${(resX - 44).toFixed(1)}" y="${(stackY - 44).toFixed(1)}"
        width="88" height="88" rx="20"
        fill="${showGreedyFail && stampP > 0.02 ? "rgba(239, 91, 91, 0.16)" : "rgba(242, 184, 75, 0.14)"}"
        stroke="${failBorder}"
        stroke-width="2.6"
      />
      <text
        x="${resX.toFixed(1)}" y="${(stackY + 13).toFixed(1)}"
        text-anchor="middle"
        fill="#FFFFFF"
        font-family="var(--font-mono)"
        font-size="38"
        font-weight="900"
      >${esc(gSum)}</text>
    `);

    // Equation summary caption below stack
    const summaryStr = `${greedyArr.join(" + ")} = ${gSum} · ${gCount} ${gCount === 1 ? "coin" : "coins"}`;
    svgParts.push(`
      <text
        x="${(width / 2).toFixed(1)}" y="346"
        text-anchor="middle"
        fill="#CBD5E1"
        font-family="var(--font-mono)"
        font-size="25"
        font-weight="700"
      >${esc(summaryStr)}</text>
    `);

    // Tilted crimson GREEDY FAILS rubber-stamp
    if (showGreedyFail && typeof stampP === "number" && stampP > 0.02) {
      const sp = clamp(stampP, 0, 1);
      const sOp = easeOutCubic(clamp(sp * 2.2, 0, 1));
      const sScale = lerp(1.85, 1.0, easeOutBack(sp));
      const stampCx = width / 2;
      const stampCy = 398;
      svgParts.push(`
        <g
          opacity="${sOp.toFixed(3)}"
          transform="translate(${stampCx.toFixed(1)}, ${stampCy.toFixed(1)}) rotate(-8) scale(${sScale.toFixed(3)})"
        >
          <rect
            x="-148" y="-30" width="296" height="60" rx="12"
            fill="rgba(28, 6, 10, 0.94)"
            stroke="#EF5B5B"
            stroke-width="4"
            filter="url(#${esc(id)}-red-glow)"
          />
          <rect
            x="-141" y="-23" width="282" height="46" rx="8"
            fill="none"
            stroke="rgba(239, 91, 91, 0.55)"
            stroke-width="1.5"
          />
          <text
            x="0" y="10"
            text-anchor="middle"
            fill="#FCA5A5"
            font-family="var(--font-mono)"
            font-size="28"
            font-weight="900"
            letter-spacing="0.12em"
          >GREEDY FAILS</text>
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
        transform:translateY(${dy.toFixed(1)}px);
        overflow:visible;
      "
    >
      <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" style="display:block;overflow:visible;">
        ${svgParts.join("")}
      </svg>
    </div>
  `;
}
