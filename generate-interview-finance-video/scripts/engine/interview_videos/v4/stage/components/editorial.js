/**
 * Interview Videos v4 — Editorial & Decision UI Primitives
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random().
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

function toneColor(tone) {
  switch (tone) {
    case "good":
      return "#38D39F";
    case "warn":
      return "#EF5B5B";
    case "gold":
      return "#F2B84B";
    case "alt":
      return "#60A5FA";
    case "muted":
      return "#94A3B8";
    default:
      return "var(--ink-primary, #FAF3E3)";
  }
}

function buttonGradient(tone) {
  if (tone === "good") {
    return {
      bg: "linear-gradient(180deg, rgba(44, 184, 134, 0.96) 0%, rgba(26, 138, 98, 0.96) 100%)",
      border: "rgba(110, 245, 195, 0.65)",
      shadow: "0 12px 32px rgba(40, 190, 135, 0.28), inset 0 1px 0 rgba(255,255,255,0.28)",
      text: "#FFFFFF",
    };
  }
  if (tone === "warn") {
    return {
      bg: "linear-gradient(180deg, rgba(232, 84, 84, 0.96) 0%, rgba(184, 48, 48, 0.96) 100%)",
      border: "rgba(255, 152, 152, 0.60)",
      shadow: "0 12px 32px rgba(232, 84, 84, 0.26), inset 0 1px 0 rgba(255,255,255,0.24)",
      text: "#FFFFFF",
    };
  }
  if (tone === "alt") {
    return {
      bg: "linear-gradient(180deg, rgba(59, 130, 246, 0.95) 0%, rgba(37, 99, 235, 0.95) 100%)",
      border: "rgba(147, 197, 253, 0.6)",
      shadow: "0 12px 30px rgba(59, 130, 246, 0.25), inset 0 1px 0 rgba(255,255,255,0.25)",
      text: "#FFFFFF",
    };
  }
  return {
    bg: "linear-gradient(180deg, rgba(242, 184, 75, 0.96) 0%, rgba(204, 144, 34, 0.96) 100%)",
    border: "rgba(255, 226, 153, 0.65)",
    shadow: "0 12px 30px rgba(242, 184, 75, 0.26), inset 0 1px 0 rgba(255,255,255,0.28)",
    text: "#1C1208",
  };
}

/**
 * Deterministic alternating option-box attention shake during the thinking pause.
 * Divides pause window into ~0.65s alternating slots; purely a function of pauseProgress.
 */
function optionPauseShake(
  index,
  optionCount,
  inPause,
  pauseProgress = 0,
  pauseSeconds = 3
) {
  if (!inPause || optionCount <= 0) {
    return { active: false, transform: "", glowAlpha: 0 };
  }
  const secs = Math.max(1, Number(pauseSeconds) || 3);
  const totalSlots = Math.max(optionCount * 2, Math.round(secs / 0.65));
  const rawSlot = clamp(pauseProgress, 0, 0.9999) * totalSlots;
  const slotIndex = Math.floor(rawSlot);
  const activeIndex = slotIndex % optionCount;
  if (index !== activeIndex) {
    return { active: false, transform: "", glowAlpha: 0 };
  }
  const localP = rawSlot - slotIndex;
  const damp = Math.sin(Math.PI * localP) * Math.exp(-localP * 0.65);
  const osc = Math.sin(localP * Math.PI * 4.5);
  const tx = clamp(5.0 * damp * 1.37 * osc, -5.0, 5.0);
  const rot = clamp(1.6 * damp * 1.37 * osc, -1.6, 1.6);
  const lift = Math.sin(Math.PI * localP);
  const scale = 1.0 + 0.035 * lift;
  const glowAlpha = clamp(0.42 + 0.38 * lift, 0, 0.85);
  return {
    active: true,
    transform: `translateX(${tx.toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${scale.toFixed(4)})`,
    glowAlpha,
  };
}

/**
 * Centered dark gold-bordered countdown pill with animated 48px SVG circular progress ring.
 */
function renderCountdownPill({
  pauseProgress = 0,
  pauseText = "Pause & give it a try",
  pauseSeconds = 3,
} = {}) {
  const prog = clamp(pauseProgress, 0, 1);
  const secs = Math.max(1, pauseSeconds);
  const remaining = Math.max(1, Math.ceil((1 - clamp(prog, 0, 0.999)) * secs));
  const r = 20;
  const circ = 2 * Math.PI * r;
  const dashOffset = circ * prog;

  return `
    <div style="
      display:flex;
      justify-content:center;
      width:100%;
      margin-top:22px;
    ">
      <div style="
        display:inline-flex;
        align-items:center;
        gap:16px;
        padding:12px 26px;
        border-radius:999px;
        background:rgba(12, 16, 26, 0.92);
        border:2px solid rgba(242, 184, 75, 0.72);
        box-shadow:0 12px 32px rgba(0, 0, 0, 0.48), 0 0 26px rgba(242, 184, 75, 0.24);
      ">
        <span style="
          position:relative;
          width:48px;
          height:48px;
          flex:0 0 48px;
          display:inline-flex;
          align-items:center;
          justify-content:center;
        ">
          <svg width="48" height="48" viewBox="0 0 48 48" style="display:block;transform:rotate(-90deg);">
            <circle
              cx="24" cy="24" r="${r}"
              fill="rgba(242, 184, 75, 0.12)"
              stroke="rgba(242, 184, 75, 0.24)"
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
            />
          </svg>
          <span class="tabular-nums" style="
            position:absolute;
            inset:0;
            display:flex;
            align-items:center;
            justify-content:center;
            color:#F2B84B;
            font-family:var(--font-sans);
            font-size:26px;
            font-weight:700;
            line-height:1;
          ">${remaining}</span>
        </span>
        <span style="
          font-family:var(--font-sans);
          font-size:25px;
          font-weight:700;
          color:#FAF3E3;
          letter-spacing:0.01em;
          white-space:nowrap;
        ">${esc(pauseText)}</span>
      </div>
    </div>
  `;
}

/**
 * Centered 3-tier editorial serif Finance hook header:
 * Gold uppercase kicker -> medium cream setup line -> large bold white question.
 */
export function renderFinanceHookHeader({
  id = "finance-hook",
  kicker = "CLASSIC INTERVIEW QUESTION",
  setupLine = "",
  questionLine = "",
  setupRevealP = 1,
  questionRevealP = 1,
  y = 192,
  x = 60,
  width = 960,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(22, 0, easeOutCubic(p));
  const sp = clamp(setupRevealP, 0, 1);
  const setupOp = sp <= 0.01 ? 0 : easeOutCubic(sp);
  const setupDy = lerp(14, 0, easeOutCubic(sp));
  const qp = clamp(questionRevealP, 0, 1);
  const questionOp = qp <= 0.01 ? 0 : easeOutCubic(qp);
  const questionDy = lerp(18, 0, easeOutCubic(qp));

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        text-align:center;
        opacity:${op.toFixed(3)};
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        align-items:center;
        gap:8px;
      "
    >
      ${
        kicker
          ? `<div style="
              font-family:var(--font-sans);
              font-size:28px;
              font-weight:700;
              letter-spacing:0.18em;
              text-transform:uppercase;
              color:var(--accent-primary, #F2B84B);
              text-shadow:0 2px 14px rgba(242, 184, 75, 0.28);
            ">${richTextHTML(kicker)}</div>`
          : ""
      }
      ${
        setupLine
          ? `<div style="
              font-family:var(--font-serif);
              font-size:44px;
              font-weight:400;
              line-height:1.18;
              color:rgba(250, 243, 227, 0.92);
              letter-spacing:-0.01em;
              opacity:${setupOp.toFixed(3)};
              transform:translateY(${setupDy.toFixed(1)}px);
              ${sp <= 0.01 ? "visibility:hidden;" : ""}
            ">${richTextHTML(setupLine)}</div>`
          : ""
      }
      ${
        questionLine
          ? `<div style="
              font-family:var(--font-serif);
              font-size:74px;
              font-weight:700;
              line-height:1.06;
              color:#FFFFFF;
              letter-spacing:-0.02em;
              text-shadow:0 4px 24px rgba(0, 0, 0, 0.42);
              opacity:${questionOp.toFixed(3)};
              transform:translateY(${questionDy.toFixed(1)}px);
              ${qp <= 0.01 ? "visibility:hidden;" : ""}
            ">${richTextHTML(questionLine)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Centered @finance_.101-style concept title (e.g., "the CAPM", "Put-Call Parity").
 */
export function renderConceptHeader({
  id = "concept-header",
  prefix = "",
  keyword = "",
  subtitle = "",
  y = 200,
  x = 60,
  width = 960,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.45, 0, 1));
  const scale = lerp(0.94, 1, easeOutBack(p, 1.2));

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        text-align:center;
        opacity:${op.toFixed(3)};
        transform:scale(${scale.toFixed(4)});
        transform-origin:center center;
        display:flex;
        flex-direction:column;
        align-items:center;
        gap:10px;
      "
    >
      <div style="
        font-family:var(--font-serif);
        font-size:70px;
        line-height:1.08;
        letter-spacing:-0.02em;
        color:#FAF3E3;
        text-shadow:0 6px 28px rgba(0, 0, 0, 0.45);
      ">
        ${
          prefix
            ? `<span style="font-weight:400;opacity:0.86;margin-right:14px;">${richTextHTML(prefix)}</span>`
            : ""
        }<span style="font-weight:700;color:var(--accent-primary, #F2B84B);text-shadow:0 0 28px rgba(242,184,75,0.34);">${richTextHTML(keyword)}</span>
      </div>
      ${
        subtitle
          ? `<div style="
              font-family:var(--font-serif);
              font-size:30px;
              font-weight:400;
              color:rgba(250, 243, 227, 0.78);
              max-width:900px;
              line-height:1.24;
            ">${richTextHTML(subtitle)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Big centered serif "Quant interview" + bold warm gold rounded pill "#01"
 * matching @quant_101 series branding.
 */
export function renderQuantSeriesHeader({
  id = "quant-header",
  label = "Quant interview",
  number = "#01",
  subtitle = "",
  subtitleRevealP = 1,
  y = 196,
  x = 60,
  width = 960,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(18, 0, easeOutCubic(p));
  const pillScale = lerp(0.84, 1, easeOutBack(clamp((p - 0.08) / 0.92, 0, 1), 1.5));
  const sp = clamp(subtitleRevealP, 0, 1);
  const subOp = sp <= 0.01 ? 0 : easeOutCubic(sp);
  const subDy = lerp(14, 0, easeOutCubic(sp));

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
        gap:12px;
      "
    >
      <div style="
        display:inline-flex;
        align-items:center;
        justify-content:center;
        gap:20px;
      ">
        <span style="
          font-family:var(--font-serif);
          font-size:64px;
          font-weight:700;
          letter-spacing:-0.02em;
          color:#F7F3E9;
          line-height:1.05;
          text-shadow:0 4px 24px rgba(0, 0, 0, 0.45);
        ">${richTextHTML(label)}</span>
        ${
          number
            ? `<span class="tabular-nums" style="
                display:inline-flex;
                align-items:center;
                justify-content:center;
                padding:10px 26px;
                border-radius:20px;
                background:linear-gradient(180deg, #F8CD62 0%, #E5A932 100%);
                color:#111622;
                font-family:var(--font-sans);
                font-size:48px;
                font-weight:700;
                line-height:1;
                box-shadow:0 8px 26px rgba(245, 196, 81, 0.34), inset 0 1px 0 rgba(255,255,255,0.45);
                transform:scale(${pillScale.toFixed(4)});
              ">${esc(number)}</span>`
            : ""
        }
      </div>
      ${
        subtitle
          ? `<div style="
              font-family:var(--font-serif);
              font-size:32px;
              font-weight:400;
              color:rgba(247, 243, 233, 0.86);
              text-align:center;
              line-height:1.22;
              max-width:920px;
              opacity:${subOp.toFixed(3)};
              transform:translateY(${subDy.toFixed(1)}px);
              ${sp <= 0.01 ? "visibility:hidden;" : ""}
            ">${richTextHTML(subtitle)}</div>`
          : ""
      }
    </div>
  `;
}

/**
 * Side-by-side rounded emerald BUY and coral-red DON'T BUY buttons
 * with circular gold "?" badge, optional "(3) Pause & give it a try" countdown pill,
 * and dramatic tilted red rubber-stamp FAILED that slams onto failedSide.
 */
export function renderBinaryDecision({
  id = "binary-decision",
  leftLabel = "BUY",
  rightLabel = "DON'T BUY",
  leftTone = "good",
  rightTone = "warn",
  y = 970,
  x = 400,
  width = 610,
  enterP = 1,
  optionsRevealP = 1,
  itemRevealPs = null,
  inPause = false,
  pauseProgress = 0,
  pauseText = "Pause & give it a try",
  pauseSeconds = 3,
  failedSide = null,
  stampText = "FAILED",
  stampP = 0,
  winnerSide = null,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const hasItemRev = Array.isArray(itemRevealPs);
  const optP = clamp(optionsRevealP, 0, 1);
  const leftP = hasItemRev ? clamp(Number(itemRevealPs[0] ?? 0), 0, 1) : optP;
  const rightP = hasItemRev ? clamp(Number(itemRevealPs[1] ?? 0), 0, 1) : optP;
  const hideOuter = p <= 0.01 || (leftP <= 0.01 && rightP <= 0.01);

  const op = hideOuter ? 0 : easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(24, 0, easeOutCubic(p));
  const leftStyle = buttonGradient(leftTone);
  const rightStyle = buttonGradient(rightTone);

  const leftOp = leftP <= 0.01 ? 0 : easeOutCubic(clamp(leftP * 1.35, 0, 1));
  const rightOp = rightP <= 0.01 ? 0 : easeOutCubic(clamp(rightP * 1.35, 0, 1));
  const leftPopScale = lerp(0.84, 1, easeOutBack(leftP, 1.4));
  const rightPopScale = lerp(0.84, 1, easeOutBack(rightP, 1.4));
  const badgeOp = easeOutCubic(Math.max(leftP, rightP));

  const leftFailed = failedSide === "left" && stampP > 0.01;
  const rightFailed = failedSide === "right" && stampP > 0.01;
  const leftWinner = winnerSide === "left";
  const rightWinner = winnerSide === "right";
  const allowShake =
    Boolean(inPause) && !leftFailed && !rightFailed && !leftWinner && !rightWinner;
  const leftShake = optionPauseShake(0, 2, allowShake, pauseProgress, pauseSeconds);
  const rightShake = optionPauseShake(1, 2, allowShake, pauseProgress, pauseSeconds);

  const leftTransform = leftShake.active
    ? `${leftShake.transform} scale(${leftPopScale.toFixed(4)})`
    : leftP < 0.999
      ? `scale(${leftPopScale.toFixed(4)})`
      : "none";
  const rightTransform = rightShake.active
    ? `${rightShake.transform} scale(${rightPopScale.toFixed(4)})`
    : rightP < 0.999
      ? `scale(${rightPopScale.toFixed(4)})`
      : "none";

  const sp = clamp(stampP, 0, 1);
  const stampScale = lerp(2.25, 1.0, easeOutBack(sp, 1.7));
  const stampOp = easeOutCubic(clamp(sp * 3.2, 0, 1));

  const renderStamp = () => `
    <div style="
      position:absolute;
      left:50%;
      top:50%;
      transform:translate(-50%, -50%) rotate(-13deg) scale(${stampScale.toFixed(4)});
      opacity:${stampOp.toFixed(3)};
      padding:8px 20px;
      border:5px solid #FF4D4D;
      border-radius:10px;
      background:rgba(28, 6, 6, 0.86);
      color:#FF5C5C;
      font-family:var(--font-sans);
      font-size:34px;
      font-weight:700;
      letter-spacing:0.14em;
      text-transform:uppercase;
      white-space:nowrap;
      box-shadow:0 8px 28px rgba(0, 0, 0, 0.55), 0 0 24px rgba(255, 77, 77, 0.36);
      pointer-events:none;
      z-index:5;
    ">${esc(stampText)}</div>
  `;

  return `
    <div
      data-box="${esc(id)}"
      style="
        position:absolute;
        left:${x}px;
        top:${y}px;
        width:${width}px;
        opacity:${op.toFixed(3)};
        ${hideOuter ? "visibility:hidden;" : ""}
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
        align-items:center;
      "
    >
      <div style="
        position:relative;
        width:100%;
        display:grid;
        grid-template-columns:1fr 1fr;
        gap:24px;
        align-items:stretch;
      ">
        <!-- Left Button -->
        <div
          data-pause-shake="${leftShake.active ? "active" : "idle"}"
          style="
          position:relative;
          z-index:${leftShake.active ? 2 : 1};
          min-height:112px;
          border-radius:22px;
          background:${leftStyle.bg};
          border:${
            leftWinner
              ? "3px solid #FFF2B2"
              : leftShake.active
                ? "3px solid #FFE28A"
                : `2px solid ${leftStyle.border}`
          };
          box-shadow:${
            leftWinner
              ? "0 0 36px rgba(56, 211, 159, 0.55), 0 12px 32px rgba(0,0,0,0.4)"
              : leftShake.active
                ? `0 0 32px rgba(242, 184, 75, ${leftShake.glowAlpha.toFixed(2)}), ${leftStyle.shadow}`
                : leftStyle.shadow
          };
          opacity:${leftOp.toFixed(3)};
          ${leftP <= 0.01 ? "visibility:hidden;" : ""}
          transform:${leftTransform};
          transform-origin:center center;
          display:flex;
          align-items:center;
          justify-content:center;
          padding:16px 20px;
          filter:${leftFailed ? "saturate(0.45) brightness(0.68)" : rightWinner ? "brightness(0.62)" : "none"};
        ">
          <span style="
            font-family:var(--font-sans);
            font-size:32px;
            font-weight:700;
            letter-spacing:0.04em;
            color:${leftStyle.text};
            text-align:center;
            line-height:1.12;
          ">${richTextHTML(leftLabel)}</span>
          ${leftFailed ? renderStamp() : ""}
        </div>

        <!-- Right Button -->
        <div
          data-pause-shake="${rightShake.active ? "active" : "idle"}"
          style="
          position:relative;
          z-index:${rightShake.active ? 2 : 1};
          min-height:112px;
          border-radius:22px;
          background:${rightStyle.bg};
          border:${
            rightWinner
              ? "3px solid #FFF2B2"
              : rightShake.active
                ? "3px solid #FFE28A"
                : `2px solid ${rightStyle.border}`
          };
          box-shadow:${
            rightWinner
              ? "0 0 36px rgba(242, 184, 75, 0.48), 0 12px 32px rgba(0,0,0,0.4)"
              : rightShake.active
                ? `0 0 32px rgba(242, 184, 75, ${rightShake.glowAlpha.toFixed(2)}), ${rightStyle.shadow}`
                : rightStyle.shadow
          };
          opacity:${rightOp.toFixed(3)};
          ${rightP <= 0.01 ? "visibility:hidden;" : ""}
          transform:${rightTransform};
          transform-origin:center center;
          display:flex;
          align-items:center;
          justify-content:center;
          padding:16px 20px;
          filter:${rightFailed ? "saturate(0.45) brightness(0.68)" : leftWinner ? "brightness(0.62)" : "none"};
        ">
          <span style="
            font-family:var(--font-sans);
            font-size:32px;
            font-weight:700;
            letter-spacing:0.04em;
            color:${rightStyle.text};
            text-align:center;
            line-height:1.12;
          ">${richTextHTML(rightLabel)}</span>
          ${rightFailed ? renderStamp() : ""}
        </div>

        <!-- Center Circular Gold "?" Badge -->
        <div style="
          position:absolute;
          left:50%;
          top:50%;
          transform:translate(-50%, -50%);
          opacity:${badgeOp.toFixed(3)};
          width:62px;
          height:62px;
          border-radius:50%;
          background:radial-gradient(circle at 35% 30%, #FFE082 0%, #E8A832 100%);
          border:4px solid #1E130D;
          box-shadow:0 6px 20px rgba(0, 0, 0, 0.52), 0 0 22px rgba(242, 184, 75, 0.45);
          display:flex;
          align-items:center;
          justify-content:center;
          font-family:var(--font-serif);
          font-size:34px;
          font-weight:700;
          color:#1A1008;
          z-index:4;
        ">?</div>
      </div>

      ${
        inPause
          ? renderCountdownPill({ pauseProgress, pauseText, pauseSeconds })
          : ""
      }
    </div>
  `;
}

/**
 * Clean serif lower-right callout beside the host (x=405..1010, y=950..1350).
 * Supports optional gold-bordered formulaBox + stacked color-coded serif lines.
 */
export function renderHostCallout({
  id = "host-callout",
  lines = [],
  formulaBox = "",
  badge = "",
  itemRevealPs = null,
  y = 965,
  x = 405,
  width = 605,
  enterP = 1,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const op = easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));
  const hasRevealPs = Array.isArray(itemRevealPs);

  const renderedLines = (Array.isArray(lines) ? lines : [])
    .map((item, idx) => {
      const obj = typeof item === "string" ? { text: item } : item || {};
      let lineP;
      let hidden = false;
      if (hasRevealPs) {
        lineP = clamp(Number(itemRevealPs[idx] ?? 0), 0, 1);
        hidden = lineP <= 0.01;
      } else {
        lineP = clamp((p - idx * 0.1) / 0.55, 0, 1);
      }
      const lineOp = hidden
        ? 0
        : obj.dim
          ? 0.42 * easeOutCubic(lineP)
          : easeOutCubic(lineP);
      const lineDy = lerp(12, 0, easeOutCubic(lineP));
      const size = obj.size || (idx === 0 ? 36 : 34);
      const color = obj.tone ? toneColor(obj.tone) : "var(--ink-primary, #FAF3E3)";
      const weight = obj.bold ? 700 : 400;
      const padLeft = obj.indent ? `${obj.indent}px` : "0";
      return `
        <div style="
          font-family:var(--font-serif);
          font-size:${size}px;
          font-weight:${weight};
          line-height:1.28;
          color:${color};
          opacity:${lineOp.toFixed(3)};
          transform:translateY(${lineDy.toFixed(1)}px);
          ${hidden ? "visibility:hidden;" : ""}
          padding-left:${padLeft};
          text-shadow:0 2px 14px rgba(0, 0, 0, 0.35);
        ">${richTextHTML(obj.text || "")}</div>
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
        align-items:flex-start;
        gap:12px;
      "
    >
      ${
        badge
          ? `<div style="
              display:inline-block;
              padding:6px 16px;
              border-radius:999px;
              background:rgba(242, 184, 75, 0.14);
              border:1.5px solid rgba(242, 184, 75, 0.52);
              font-family:var(--font-sans);
              font-size:19px;
              font-weight:700;
              letter-spacing:0.12em;
              text-transform:uppercase;
              color:var(--accent-primary, #F2B84B);
            ">${richTextHTML(badge)}</div>`
          : ""
      }
      ${
        formulaBox
          ? `<div class="tabular-nums" style="
              width:100%;
              padding:16px 22px;
              border-radius:18px;
              background:rgba(14, 10, 8, 0.84);
              border:1.5px solid rgba(242, 184, 75, 0.55);
              box-shadow:0 10px 28px rgba(0, 0, 0, 0.36);
              font-family:var(--font-serif);
              font-size:32px;
              font-weight:700;
              color:#FAF3E3;
              line-height:1.25;
            ">${richTextHTML(formulaBox)}</div>`
          : ""
      }
      <div style="
        display:flex;
        flex-direction:column;
        gap:8px;
        width:100%;
      ">${renderedLines}</div>
    </div>
  `;
}

/**
 * Compact choice pill bar for Quant/Finance 2-3 option puzzles
 * sitting cleanly in the lower-right beside the host or below diagram.
 */
export function renderChoicePills({
  id = "choice-pills",
  prompt = "",
  options = [],
  y = 970,
  x = 405,
  width = 605,
  enterP = 1,
  promptRevealP = 1,
  optionsRevealP = 1,
  itemRevealPs = null,
  inPause = false,
  pauseProgress = 0,
  pauseText = "Pause & give it a try",
  pauseSeconds = 3,
  correctIndex = -1,
  showAnswer = false,
} = {}) {
  const p = clamp(enterP, 0, 1);
  const list = Array.isArray(options) ? options : [];
  const hasItemRev = Array.isArray(itemRevealPs);
  const prP = clamp(promptRevealP, 0, 1);
  const optP = clamp(optionsRevealP, 0, 1);
  const pillPs = list.map((_, idx) =>
    hasItemRev ? clamp(Number(itemRevealPs[idx] ?? 0), 0, 1) : optP
  );
  const anyPillVisible = pillPs.some((v) => v > 0.01);
  const hideOuter = p <= 0.01 || ((!prompt || prP <= 0.01) && !anyPillVisible);

  const op = hideOuter ? 0 : easeOutCubic(clamp(p * 1.4, 0, 1));
  const dy = lerp(20, 0, easeOutCubic(p));
  const promptOp = prP <= 0.01 ? 0 : easeOutCubic(prP);
  const promptDy = lerp(12, 0, easeOutCubic(prP));

  const pillsHtml = list
    .map((opt, idx) => {
      const obj = typeof opt === "string" ? { label: opt } : opt || {};
      const rp = pillPs[idx];
      const pillOp = rp <= 0.01 ? 0 : easeOutCubic(clamp(rp * 1.35, 0, 1));
      const popScale = lerp(0.84, 1, easeOutBack(rp, 1.4));
      const isCorrect = showAnswer && idx === correctIndex;
      const isWrong = showAnswer && correctIndex >= 0 && idx !== correctIndex;
      const shake = optionPauseShake(
        idx,
        list.length,
        Boolean(inPause) && !showAnswer && rp > 0.5,
        pauseProgress,
        pauseSeconds
      );
      const pillTransform = shake.active
        ? `${shake.transform} scale(${popScale.toFixed(4)})`
        : rp < 0.999
          ? `scale(${popScale.toFixed(4)})`
          : "none";
      const bg = isCorrect
        ? "linear-gradient(180deg, rgba(52, 211, 153, 0.28) 0%, rgba(16, 128, 88, 0.36) 100%)"
        : shake.active
          ? "linear-gradient(180deg, rgba(28, 38, 58, 0.94) 0%, rgba(18, 25, 40, 0.94) 100%)"
          : "rgba(15, 23, 36, 0.84)";
      const border = isCorrect
        ? "2px solid #34D399"
        : isWrong
          ? "1.5px solid rgba(148, 163, 184, 0.22)"
          : shake.active
            ? "2.5px solid #FFE28A"
            : "1.5px solid rgba(245, 196, 81, 0.42)";
      const textColor = isCorrect
        ? "#6EE7B7"
        : isWrong
          ? "rgba(247, 243, 233, 0.42)"
          : shake.active
            ? "#FFF7DF"
            : "#F7F3E9";
      const boxShadow = isCorrect
        ? "0 0 26px rgba(52, 211, 153, 0.28)"
        : shake.active
          ? `0 0 28px rgba(242, 184, 75, ${shake.glowAlpha.toFixed(2)}), 0 10px 24px rgba(0, 0, 0, 0.38)`
          : "0 8px 20px rgba(0, 0, 0, 0.32)";

      return `
        <div
          data-pause-shake="${shake.active ? "active" : "idle"}"
          style="
          position:relative;
          z-index:${shake.active ? 2 : 1};
          flex:1 1 0;
          min-width:140px;
          padding:16px 18px;
          border-radius:18px;
          background:${bg};
          border:${border};
          box-shadow:${boxShadow};
          opacity:${pillOp.toFixed(3)};
          ${rp <= 0.01 ? "visibility:hidden;" : ""}
          transform:${pillTransform};
          transform-origin:center center;
          text-align:center;
          font-family:var(--font-sans);
          font-size:28px;
          font-weight:700;
          color:${textColor};
          line-height:1.15;
        ">
          ${obj.tag ? `<div style="font-size:17px;letter-spacing:0.12em;text-transform:uppercase;color:var(--accent-primary,#F5C451);margin-bottom:4px;">${esc(obj.tag)}</div>` : ""}
          <div class="tabular-nums">${richTextHTML(obj.label || "")}${isCorrect ? " ✓" : ""}</div>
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
        ${hideOuter ? "visibility:hidden;" : ""}
        transform:translateY(${dy.toFixed(1)}px);
        display:flex;
        flex-direction:column;
      "
    >
      ${
        prompt
          ? `<div style="
              font-family:var(--font-serif);
              font-size:30px;
              font-weight:700;
              color:#F7F3E9;
              line-height:1.22;
              margin-bottom:14px;
              opacity:${promptOp.toFixed(3)};
              transform:translateY(${promptDy.toFixed(1)}px);
              ${prP <= 0.01 ? "visibility:hidden;" : ""}
            ">${richTextHTML(prompt)}</div>`
          : ""
      }
      <div style="
        display:flex;
        flex-direction:row;
        gap:14px;
        width:100%;
      ">${pillsHtml}</div>
      ${
        inPause
          ? renderCountdownPill({ pauseProgress, pauseText, pauseSeconds })
          : ""
      }
    </div>
  `;
}
