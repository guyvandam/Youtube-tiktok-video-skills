/**
 * Interview Videos v2 — Probability, 3D Flip Card & Outcome Matrix Components
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random(). Zero CDNs.
 * Strict 9:16 mobile safe zones: x = 64..930, y = 170..1490.
 */

import {
  clamp,
  easeInOutCubic,
  easeOutBack,
  easeOutCubic,
  formatNumber,
  lerp,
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

const DEFAULT_CARDS = [
  {
    title: "DOUBLE RED",
    subtitle: "Red / Red",
    front: "red",
    back: "red",
  },
  {
    title: "MIXED",
    subtitle: "Red / Blue",
    front: "red",
    back: "blue",
  },
  {
    title: "DOUBLE BLUE",
    subtitle: "Blue / Blue",
    front: "blue",
    back: "blue",
  },
];

const DEFAULT_SLOT_ROWS = [
  {
    label: "DOUBLE RED",
    sublabel: "4/4 Red",
    slots: [
      { front: "red", back: "red" },
      { front: "red", back: "red" },
      { front: "red", back: "red" },
      { front: "red", back: "red" },
    ],
  },
  {
    label: "MIXED",
    sublabel: "75% Red bias",
    accent: true,
    slots: [
      { front: "red", back: "blue" },
      { front: "red", back: "blue" },
      { front: "red", back: "blue" },
      { front: "blue", back: "red" },
    ],
  },
  {
    label: "DOUBLE BLUE",
    sublabel: "4/4 Blue",
    slots: [
      { front: "blue", back: "blue" },
      { front: "blue", back: "blue" },
      { front: "blue", back: "blue" },
      { front: "blue", back: "blue" },
    ],
  },
];

function isRedColor(c) {
  const s = String(c ?? "").toLowerCase();
  return s === "r" || s === "red" || s === "crimson" || s === "coral";
}

function cardFacePalette(color) {
  if (isRedColor(color)) {
    return {
      fillA: "#EF4444",
      fillB: "#991B1B",
      border: "#FCA5A5",
      badgeBg: "rgba(239, 68, 68, 0.24)",
      text: "#FEE2E2",
      code: "R",
      name: "RED",
    };
  }
  return {
    fillA: "#3B82F6",
    fillB: "#1E3A8A",
    border: "#93C5FD",
    badgeBg: "rgba(59, 130, 246, 0.24)",
    text: "#DBEAFE",
    code: "B",
    name: "BLUE",
  };
}

/**
 * Normalize a single card descriptor into { title, subtitle, front, back }.
 */
function normalizeCard(card, fallbackIdx) {
  const fb = DEFAULT_CARDS[fallbackIdx % DEFAULT_CARDS.length];
  if (typeof card === "string") {
    const up = card.toUpperCase();
    if (up === "RR") return DEFAULT_CARDS[0];
    if (up === "RB" || up === "BR") return DEFAULT_CARDS[1];
    if (up === "BB") return DEFAULT_CARDS[2];
    return { ...fb, title: card };
  }
  if (!card || typeof card !== "object") return fb;
  const front =
    card.front ||
    card.frontColor ||
    (Array.isArray(card.faces) ? card.faces[0] : fb.front);
  const back =
    card.back ||
    card.backColor ||
    (Array.isArray(card.faces) ? card.faces[1] : fb.back);
  return {
    title: card.title || card.label || fb.title,
    subtitle: card.subtitle || card.caption || fb.subtitle,
    front,
    back,
  };
}

/**
 * 3 tactile illustrated playing cards (Double Red, Mixed, Double Blue) with
 * diagonal split-face preview, ambient float, highlight lift, and optional
 * glowing "75% RED BIAS" badge over the Mixed card.
 */
export function renderCardFan({
  cards = DEFAULT_CARDS,
  y = 560,
  enterP = 1,
  highlightIndex = -1,
  biasLabel = "",
  t = 0,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);
  const list =
    Array.isArray(cards) && cards.length > 0
      ? cards.map((c, i) => normalizeCard(c, i))
      : DEFAULT_CARDS;

  const baseRotations = [-6.5, 0, 6.5];
  const baseOffsetsY = [18, 0, 18];

  const cardsHtml = list
    .map((card, idx) => {
      const cardP = clamp((p - idx * 0.1) / Math.max(0.25, 1 - idx * 0.1), 0, 1);
      const sp = spring(cardP, 6.2, 10.6);
      const op = easeOutCubic(clamp(cardP * 1.5, 0, 1));
      const isHighlighted = highlightIndex === idx;
      const isDimmed = highlightIndex >= 0 && !isHighlighted;
      const isMixed = isRedColor(card.front) !== isRedColor(card.back);

      const frontPal = cardFacePalette(card.front);
      const backPal = cardFacePalette(card.back);

      const floatY = Math.sin(t * 2.4 + idx * 1.35) * 5.0;
      const rot = lerp(0, baseRotations[idx] ?? 0, sp) * (isHighlighted ? 0.25 : 1);
      const ty =
        (baseOffsetsY[idx] ?? 0) +
        (1 - sp) * 65 +
        floatY +
        (isHighlighted ? -16 : 0);
      const sc = lerp(0.82, 1, sp) * (isHighlighted ? 1.06 : isDimmed ? 0.94 : 1);

      const uid = `cf_${idx}_${Math.round(y)}`;
      const rimColor = isHighlighted
        ? "#F5C451"
        : isMixed && biasLabel
          ? "rgba(245, 196, 81, 0.78)"
          : "rgba(247, 243, 233, 0.42)";
      const shadowGlow = isHighlighted
        ? "0 28px 56px rgba(0,0,0,0.62), 0 0 36px rgba(245, 196, 81, 0.36)"
        : "0 22px 46px rgba(0,0,0,0.52)";

      const showBias = Boolean(biasLabel) && (isMixed || idx === 1);
      const pulse = 0.5 + 0.5 * Math.sin(t * 4.8);
      const biasBadgeMarkup = showBias
        ? `
          <div
            class="font-mono"
            style="position:absolute;left:50%;top:-48px;transform:translateX(-50%);white-space:nowrap;padding:7px 14px;border-radius:999px;background:rgba(245,196,81,0.18);border:1.8px solid #F5C451;color:#F5C451;font-size:28px;font-weight:700;letter-spacing:0.06em;box-shadow:0 8px 24px rgba(0,0,0,0.55),0 0 ${(18 + pulse * 14).toFixed(1)}px rgba(245,196,81,0.42);"
          >
            ${esc(biasLabel)}
            <span style="position:absolute;left:50%;bottom:-7px;width:11px;height:11px;background:#1A1A1F;border-right:1.8px solid #F5C451;border-bottom:1.8px solid #F5C451;transform:translateX(-50%) rotate(45deg);"></span>
          </div>
        `
        : "";

      return `
        <div
          style="position:relative;flex:0 0 246px;display:flex;flex-direction:column;align-items:center;transform:translate3d(0,${ty.toFixed(2)}px,0) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)});opacity:${(op * (isDimmed ? 0.55 : 1)).toFixed(3)};z-index:${isHighlighted ? 5 : idx === 1 ? 3 : 2};"
        >
          ${biasBadgeMarkup}
          <div
            style="width:226px;height:302px;border-radius:22px;padding:10px;background:linear-gradient(160deg, #F8FAFC 0%, #E2E8F0 100%);border:2.5px solid ${rimColor};box-shadow:${shadowGlow};"
          >
            <svg width="202" height="278" viewBox="0 0 202 278" style="display:block;border-radius:14px;">
              <defs>
                <linearGradient id="${uid}_f" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="${frontPal.fillA}" />
                  <stop offset="100%" stop-color="${frontPal.fillB}" />
                </linearGradient>
                <linearGradient id="${uid}_b" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="${backPal.fillA}" />
                  <stop offset="100%" stop-color="${backPal.fillB}" />
                </linearGradient>
                <clipPath id="${uid}_clip">
                  <rect x="0" y="0" width="202" height="278" rx="14" />
                </clipPath>
              </defs>
              <g clip-path="url(#${uid}_clip)">
                <!-- Front side (upper-left triangle or full) -->
                <rect x="0" y="0" width="202" height="278" fill="url(#${uid}_f)" />
                ${
                  isMixed
                    ? `<polygon points="202,0 202,278 0,278" fill="url(#${uid}_b)" />
                       <line x1="202" y1="0" x2="0" y2="278" stroke="rgba(255,255,255,0.75)" stroke-width="3" />`
                    : ""
                }
                <!-- Inner subtle card frame -->
                <rect x="11" y="11" width="180" height="256" rx="10" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="1.6" />
                <!-- Top-left pip -->
                <text x="24" y="42" fill="#FFFFFF" font-family="var(--font-serif)" font-size="28" font-weight="700">${frontPal.code}</text>
                <polygon points="33,52 40,61 33,70 26,61" fill="rgba(255,255,255,0.88)" />
                <!-- Bottom-right pip -->
                <text x="178" y="256" text-anchor="end" fill="#FFFFFF" font-family="var(--font-serif)" font-size="28" font-weight="700">${backPal.code}</text>
                <polygon points="169,208 176,217 169,226 162,217" fill="rgba(255,255,255,0.88)" />
                <!-- Center crest -->
                <circle cx="101" cy="139" r="36" fill="rgba(10,14,20,0.34)" stroke="rgba(255,255,255,0.58)" stroke-width="2" />
                <polygon points="101,114 120,139 101,164 82,139" fill="rgba(255,255,255,0.92)" />
              </g>
            </svg>
          </div>
          <div
            style="margin-top:16px;padding:8px 16px;border-radius:14px;background:rgba(15,23,36,0.82);border:1.5px solid ${isHighlighted ? "rgba(245,196,81,0.70)" : "rgba(255,255,255,0.14)"};text-align:center;"
          >
            <div class="font-sans" style="font-size:24px;font-weight:700;letter-spacing:0.04em;color:var(--ink-primary);white-space:nowrap;">${esc(card.title)}</div>
            <div class="font-mono" style="margin-top:2px;font-size:32px;color:var(--ink-muted);white-space:nowrap;">${esc(card.subtitle)}</div>
          </div>
        </div>
      `;
    })
    .join("");

  return `
    <div
      class="pr-card-fan"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;display:flex;align-items:flex-start;justify-content:center;gap:28px;padding-top:34px;"
    >
      ${cardsHtml}
    </div>
  `;
}

/**
 * 3 rows (DOUBLE RED, MIXED, DOUBLE BLUE) x 4 columns = 12 equally likely slots.
 * Smoothly animates:
 *  (a) 4 numbered slots springing in per card (`revealSlotsP`)
 *  (b) filling front faces RRRR / RRRB / BBBB (`revealColorsP`)
 *  (c) crossing out & dimming the 5 Blue slots with animated diagonal coral strike (`filterBlueP`)
 *  (d) CSS 3D rotateY(180deg) flip of surviving 7 Red slots (`flipP`) revealing
 *      4 emerald-ringed RED backs vs. 3 coral-ringed BLUE backs!
 */
export function renderSlotMatrix({
  rows = DEFAULT_SLOT_ROWS,
  y = 510,
  enterP = 1,
  revealSlotsP = 1,
  revealColorsP = 0,
  filterBlueP = 0,
  flipP = 0,
  t = 0,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);
  const rowList =
    Array.isArray(rows) && rows.length > 0 ? rows : DEFAULT_SLOT_ROWS;

  const baseOp = easeOutCubic(clamp(p * 1.5, 0, 1));
  const baseTy = (1 - spring(p, 6.8, 10.5)) * 22;

  let redFrontTotal = 0;
  let redBackWins = 0;
  let blueBackLosses = 0;

  let redSlotCounter = 0;

  const rowsHtml = rowList
    .map((row, rIdx) => {
      const slots = Array.isArray(row.slots) ? row.slots : [];
      const rowLabel = row.label || row.title || `CARD ${rIdx + 1}`;
      const rowSub = row.sublabel || "";
      const isAccentRow = Boolean(row.accent) || /mixed/i.test(rowLabel);

      const slotsHtml = slots
        .map((slot, cIdx) => {
          const flatIdx = rIdx * 4 + cIdx;
          const frontIsRed = isRedColor(slot.front);
          const backIsRed = isRedColor(slot.back);
          if (frontIsRed) {
            redFrontTotal += 1;
            if (backIsRed) redBackWins += 1;
            else blueBackLosses += 1;
          }

          // (a) Staggered slot spring entrance
          const slotDelay = (flatIdx / 12) * 0.42;
          const sP = clamp(
            (clamp(revealSlotsP, 0, 1) - slotDelay) / (1 - slotDelay),
            0,
            1
          );
          const sSp = spring(sP, 6.5, 11.4);
          const sOp = easeOutCubic(clamp(sP * 1.6, 0, 1));

          // (b) Staggered face color fill
          const colDelay = (flatIdx / 12) * 0.35;
          const cP = clamp(
            (clamp(revealColorsP, 0, 1) - colDelay) / (1 - colDelay),
            0,
            1
          );
          const cEase = easeOutCubic(cP);

          // (c) Filter out Blue-front slots with animated diagonal coral strike
          const fDelay = (flatIdx / 12) * 0.25;
          const fP = !frontIsRed
            ? clamp(
                (clamp(filterBlueP, 0, 1) - fDelay) / (1 - fDelay),
                0,
                1
              )
            : 0;
          const fEase = easeOutCubic(fP);

          // (d) 3D rotateY(180deg) flip of the surviving 7 Red-front slots
          let flipAngle = 0;
          let flipDone = 0;
          if (frontIsRed) {
            const myRedIdx = redSlotCounter;
            redSlotCounter += 1;
            const flipDelay = (myRedIdx / 7) * 0.36;
            const myFlipP = clamp(
              (clamp(flipP, 0, 1) - flipDelay) / (1 - flipDelay),
              0,
              1
            );
            flipDone = easeInOutCubic(myFlipP);
            flipAngle = flipDone * 180;
          }

          const frontPal = cardFacePalette(slot.front);
          const backPal = cardFacePalette(slot.back);

          // Front face background blends from neutral slate slot -> colored card face
          const frontBg =
            cEase > 0.02
              ? frontIsRed
                ? `linear-gradient(145deg, rgba(239,68,68,${(0.22 + 0.72 * cEase).toFixed(3)}), rgba(153,27,27,${(0.28 + 0.68 * cEase).toFixed(3)}))`
                : `linear-gradient(145deg, rgba(59,130,246,${(0.22 + 0.72 * cEase).toFixed(3)}), rgba(30,58,138,${(0.28 + 0.68 * cEase).toFixed(3)}))`
              : "rgba(30, 41, 59, 0.72)";

          const frontBorder =
            cEase > 0.02
              ? frontIsRed
                ? `rgba(252,165,165,${(0.25 + 0.65 * cEase).toFixed(3)})`
                : `rgba(147,197,253,${(0.25 + 0.65 * cEase).toFixed(3)})`
              : "rgba(148, 163, 184, 0.35)";

          // Back face: emerald halo ring for winning RED back, coral halo ring for BLUE back
          const backHalo = backIsRed ? "#34D399" : "#F87171";
          const backGlow = backIsRed
            ? "0 0 24px rgba(52, 211, 153, 0.50), inset 0 0 0 2px rgba(52, 211, 153, 0.85)"
            : "0 0 22px rgba(248, 113, 113, 0.44), inset 0 0 0 2px rgba(248, 113, 113, 0.82)";
          const backBg = backIsRed
            ? "linear-gradient(145deg, #DC2626 0%, #7F1D1D 100%)"
            : "linear-gradient(145deg, #2563EB 0%, #1E3A8A 100%)";

          const slotScale =
            lerp(0.65, 1, sSp) * lerp(1, 0.91, fEase);
          const slotOpacity = sOp * lerp(1, 0.25, fEase);

          // Animated diagonal coral strike SVG across eliminated Blue slots
          const strikeLen = 190;
          const strikeOffset = strikeLen * (1 - fEase);
          const strikeOverlay =
            fEase > 0.01
              ? `
                <svg
                  viewBox="0 0 140 112"
                  style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:4;"
                >
                  <line
                    x1="14"
                    y1="98"
                    x2="126"
                    y2="14"
                    stroke="#F87171"
                    stroke-width="6.5"
                    stroke-linecap="round"
                    stroke-dasharray="${strikeLen}"
                    stroke-dashoffset="${strikeOffset.toFixed(2)}"
                  />
                </svg>
              `
              : "";

          const slotNum = cIdx + 1;
          const pulse = 0.5 + 0.5 * Math.sin(t * 4.5 + flatIdx * 0.6);

          return `
            <div
              class="flip-card-scene"
              style="flex:1 1 0;height:112px;transform:scale(${slotScale.toFixed(4)});opacity:${slotOpacity.toFixed(3)};position:relative;"
            >
              <div
                class="flip-card"
                style="transform:rotateY(${flipAngle.toFixed(2)}deg);"
              >
                <!-- FRONT FACE -->
                <div
                  class="flip-card-face flip-card-front"
                  style="border-radius:16px;background:${frontBg};border:2px solid ${frontBorder};box-shadow:0 10px 24px rgba(0,0,0,0.40);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;"
                >
                  <span class="font-mono" style="position:absolute;top:7px;left:10px;font-size:14px;font-weight:700;color:rgba(255,255,255,0.58);">#${slotNum}</span>
                  ${
                    cEase > 0.15
                      ? `<span class="font-serif" style="font-size:42px;font-weight:700;color:#FFFFFF;line-height:1;opacity:${cEase.toFixed(3)};text-shadow:0 3px 10px rgba(0,0,0,0.4);">${frontPal.code}</span>
                         <span class="font-sans" style="font-size:16px;font-weight:700;letter-spacing:0.10em;color:${frontPal.text};opacity:${cEase.toFixed(3)};">${frontPal.name}</span>`
                      : `<span class="font-mono tabular-nums" style="font-size:28px;font-weight:700;color:var(--ink-muted);">${slotNum}</span>`
                  }
                </div>

                <!-- BACK FACE (revealed on rotateY 180deg) -->
                <div
                  class="flip-card-face flip-card-back"
                  style="border-radius:16px;background:${backBg};border:3px solid ${backHalo};box-shadow:${backGlow};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;"
                >
                  <span class="font-mono" style="position:absolute;top:6px;right:8px;width:22px;height:22px;border-radius:50%;background:${backHalo};color:#05070B;font-size:14px;font-weight:700;display:flex;align-items:center;justify-content:center;opacity:${(0.85 + 0.15 * pulse).toFixed(3)};">${backIsRed ? "✓" : "×"}</span>
                  <span class="font-sans" style="font-size:13px;font-weight:700;letter-spacing:0.10em;color:rgba(255,255,255,0.78);text-transform:uppercase;">BACK</span>
                  <span class="font-serif" style="font-size:35px;font-weight:700;color:#FFFFFF;line-height:1;">${backPal.name}</span>
                </div>
              </div>
              ${strikeOverlay}
            </div>
          `;
        })
        .join("");

      return `
        <div
          style="display:flex;align-items:center;gap:16px;padding:12px 18px;border-radius:20px;background:rgba(15,23,36,0.70);border:1.5px solid ${isAccentRow ? "rgba(245,196,81,0.46)" : "rgba(255,255,255,0.11)"};box-shadow:0 12px 30px rgba(0,0,0,0.34);"
        >
          <div style="flex:0 0 205px;min-width:0;">
            <div class="font-sans" style="font-size:30px;font-weight:700;letter-spacing:0.05em;color:${isAccentRow ? "var(--accent-primary)" : "var(--ink-primary)"};line-height:1.15;">${esc(rowLabel)}</div>
            ${
              rowSub
                ? `<div class="font-mono" style="margin-top:4px;font-size:26px;color:${isAccentRow ? "#F5C451" : "var(--ink-muted)"};">${esc(rowSub)}</div>`
                : ""
            }
          </div>
          <div style="flex:1;display:flex;align-items:center;gap:12px;">
            ${slotsHtml}
          </div>
        </div>
      `;
    })
    .join("");

  // Dynamic live stage tally pill below the 3x4 matrix
  let tallyHtml = "";
  if (flipP > 0.35) {
    tallyHtml = `
      <span class="c-good">${redBackWins} Red backs</span>
      <span class="c-muted"> · </span>
      <span class="c-warn">${blueBackLosses} Blue backs</span>
      <span class="c-muted"> → </span>
      <span class="c-gold">${redBackWins}/${redFrontTotal}</span>
    `;
  } else if (filterBlueP > 0.35) {
    tallyHtml = `
      <span class="c-gold">${redFrontTotal} Red faces survive</span>
      <span class="c-muted"> · 5 Blue faces eliminated</span>
    `;
  } else if (revealColorsP > 0.35) {
    tallyHtml = `
      <span class="c-gold">12 equally likely outcomes</span>
      <span class="c-muted"> · RRRR · RRRB · BBBB</span>
    `;
  } else {
    tallyHtml = `<span class="c-muted">3 cards × 4 equal slots = </span><span class="c-gold">12 outcomes</span>`;
  }

  return `
    <div
      class="pr-slot-matrix"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;display:flex;flex-direction:column;gap:14px;transform:translate3d(0,${baseTy.toFixed(2)}px,0);opacity:${baseOp.toFixed(3)};"
    >
      ${rowsHtml}
      <div
        class="font-mono tabular-nums"
        style="align-self:center;margin-top:4px;padding:10px 22px;border-radius:999px;background:rgba(10,14,22,0.82);border:1.5px solid rgba(245,196,81,0.38);font-size:30px;font-weight:700;letter-spacing:0.02em;box-shadow:0 10px 28px rgba(0,0,0,0.40);"
      >
        ${tallyHtml}
      </div>
    </div>
  `;
}

/**
 * Animated horizontal comparison bars:
 * `FAIR DEALER · 4/6 = 2/3 (66.7%)` vs `BIASED DEALER · 4/7 (57.1%)`
 * with live animated counters and clear visual drop callout.
 */
export function renderComparisonBars({
  fairPct = 66.7,
  biasedPct = 57.1,
  y = 540,
  enterP = 1,
  t = 0,
  x = SAFE_X_MIN,
  width = SAFE_WIDTH,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const safeLeft = Math.max(SAFE_X_MIN, x);
  const safeW = Math.min(width, SAFE_X_MAX - safeLeft);

  const sp = spring(p, 6.6, 10.8);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const ty = (1 - sp) * 26;

  const fairBarP = easeOutCubic(clamp(p / 0.72, 0, 1));
  const biasedBarP = easeOutCubic(clamp((p - 0.14) / 0.78, 0, 1));
  const dropP = easeOutBack(clamp((p - 0.35) / 0.65, 0, 1), 1.35);

  const curFair = fairPct * fairBarP;
  const curBiased = biasedPct * biasedBarP;
  const diffPts = fairPct - biasedPct;
  const pulse = 0.5 + 0.5 * Math.sin(t * 4.4);

  return `
    <div
      class="glass-box glass-box--gold pr-comparison-bars"
      style="position:absolute;left:${safeLeft}px;top:${y}px;width:${safeW}px;padding:28px 30px;border-radius:24px;border-color:rgba(245,196,81,0.42);transform:translate3d(0,${ty.toFixed(2)}px,0);opacity:${op.toFixed(3)};display:flex;flex-direction:column;gap:24px;"
    >
      <!-- Fair Dealer Row -->
      <div>
        <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:10px;">
          <div class="font-sans" style="font-size:34px;font-weight:700;letter-spacing:0.05em;color:#93C5FD;">
            FAIR DEALER <span style="color:var(--ink-muted);font-weight:400;">·</span> <span class="font-mono" style="color:var(--ink-primary);">4/6 = 2/3</span>
          </div>
          <div class="font-mono tabular-nums" style="font-size:40px;font-weight:700;color:#60A5FA;">${formatNumber(curFair, 1)}%</div>
        </div>
        <div style="width:100%;height:38px;border-radius:999px;background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.10);overflow:hidden;position:relative;">
          <div style="width:${clamp(curFair, 0, 100).toFixed(2)}%;height:100%;border-radius:999px;background:linear-gradient(90deg, #2563EB 0%, #60A5FA 100%);box-shadow:0 0 22px rgba(96,165,250,0.45);"></div>
        </div>
      </div>

      <!-- Biased Dealer Row -->
      <div>
        <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:10px;">
          <div class="font-sans" style="font-size:34px;font-weight:700;letter-spacing:0.05em;color:#34D399;">
            BIASED DEALER <span style="color:var(--ink-muted);font-weight:400;">·</span> <span class="font-mono" style="color:#F5C451;">4/7</span>
          </div>
          <div class="font-mono tabular-nums" style="font-size:44px;font-weight:700;color:#34D399;text-shadow:0 0 18px rgba(52,211,153,0.45);">${formatNumber(curBiased, 1)}%</div>
        </div>
        <div style="width:100%;height:38px;border-radius:999px;background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.10);overflow:hidden;position:relative;">
          <div style="width:${clamp(curBiased, 0, 100).toFixed(2)}%;height:100%;border-radius:999px;background:linear-gradient(90deg, #059669 0%, #34D399 70%, #F5C451 100%);box-shadow:0 0 ${(20 + pulse * 14).toFixed(1)}px rgba(52,211,153,0.52);"></div>
          <!-- Reference marker at fairPct showing exact gap -->
          <div style="position:absolute;left:${clamp(fairPct, 0, 100).toFixed(2)}%;top:0;bottom:0;width:3px;background:rgba(96,165,250,0.85);"></div>
        </div>
      </div>

      <!-- Visual Drop Callout -->
      <div
        style="display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 20px;border-radius:16px;background:rgba(248,113,113,0.12);border:1.5px solid rgba(248,113,113,0.52);transform:scale(${lerp(0.92, 1, dropP).toFixed(4)});opacity:${clamp(dropP, 0, 1).toFixed(3)};"
      >
        <div class="font-sans" style="font-size:24px;font-weight:700;color:var(--ink-primary);">
          Extra Mixed Red reveals dilute Double-Red odds
        </div>
        <div class="font-mono tabular-nums" style="padding:6px 14px;border-radius:999px;background:rgba(248,113,113,0.22);border:1.5px solid #F87171;color:#FCA5A5;font-size:25px;font-weight:700;white-space:nowrap;">
          ↓ −${formatNumber(Math.abs(diffPts), 1)} pts
        </div>
      </div>
    </div>
  `;
}
