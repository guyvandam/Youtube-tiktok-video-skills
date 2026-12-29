/**
 * Interview Videos v2 — Translucent Glass Scenario & P&L Table
 * Styled after @finance_.101's warm glass trade table (`you | today | at $70 | at $130`).
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random(). Zero CDNs.
 */

import {
  clamp,
  easeOutBack,
  easeOutCubic,
  formatSignedMoney,
  lerp,
  richTextHTML,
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

/**
 * Format a numeric/string cell and infer semantic color tone.
 */
function resolveCell(rawVal, isTotal = false) {
  let text;
  let tone = "neutral";

  if (typeof rawVal === "number") {
    text = formatSignedMoney(rawVal);
    if (rawVal > 1e-9) tone = "good";
    else if (rawVal < -1e-9) tone = "warn";
    else tone = "zero";
  } else {
    text = String(rawVal ?? "");
    const trimmed = text.trim();
    if (/^\+/.test(trimmed)) tone = "good";
    else if (/^[-−]/.test(trimmed)) tone = "warn";
    else if (/^\$?0(\.0+)?$/.test(trimmed)) tone = "zero";
  }

  let color = "var(--ink-primary)";
  let textShadow = "none";
  if (tone === "good") {
    color = "var(--accent-good)";
    textShadow = isTotal
      ? "0 0 20px rgba(52, 211, 153, 0.55)"
      : "0 0 14px rgba(52, 211, 153, 0.25)";
  } else if (tone === "warn") {
    color = "var(--accent-warn)";
    textShadow = "0 0 14px rgba(248, 113, 113, 0.22)";
  } else if (tone === "zero") {
    color = isTotal ? "#ECFDF5" : "var(--ink-muted)";
  }

  return { text, tone, color, textShadow };
}

function normalizeRow(row) {
  if (Array.isArray(row)) {
    return {
      label: String(row[0] ?? ""),
      cells: row.slice(1),
      badge: "",
    };
  }
  if (row && typeof row === "object") {
    return {
      label: String(row.label ?? row.action ?? ""),
      cells: Array.isArray(row.cells) ? row.cells : [],
      badge: row.badge ? String(row.badge) : "",
    };
  }
  return { label: "", cells: [], badge: "" };
}

/**
 * Translucent dark glass P&L trade table with staggered spring row reveals,
 * color-coded signed numbers (`tabular-nums`), and an animated glowing emerald total row.
 */
export function renderGlassTradeTable({
  title = "the trade",
  columns = ["you", "today", "at $70", "at $130"],
  rows = [],
  totalRow = null,
  x = 96,
  y = 490,
  width = 888,
  enterP = 1,
  revealRows = 4,
  showTotalP = 0,
  t = 0,
} = {}) {
  const p = clamp(enterP, 0, 1);
  if (p <= 0.001) return "";

  const sp = spring(p, 6.8, 10.6);
  const op = easeOutCubic(clamp(p * 1.5, 0, 1));
  const ty = (1 - sp) * 28;
  const sc = lerp(0.95, 1, sp);

  const colList =
    Array.isArray(columns) && columns.length > 0
      ? columns
      : ["you", "today", "at $70", "at $130"];
  const numValueCols = Math.max(1, colList.length - 1);
  const gridCols = `1.55fr ${Array(numValueCols).fill("1fr").join(" ")}`;

  const headerHtml = colList
    .map((col, idx) => {
      const align = idx === 0 ? "left" : "right";
      const isHighlightCol = idx === 1;
      return `<div class="font-sans" style="text-align:${align};font-size:28px;font-weight:700;letter-spacing:0.06em;text-transform:lowercase;color:${isHighlightCol ? "var(--accent-primary)" : "var(--ink-muted)"};">${esc(col)}</div>`;
    })
    .join("");

  const rowsHtml = (rows || [])
    .map((rawRow, idx) => {
      const rowP = clamp(revealRows - idx, 0, 1);
      const rSp = spring(rowP, 6.8, 11.4);
      const rOp = easeOutCubic(clamp(rowP * 1.6, 0, 1));
      const rTy = (1 - rSp) * 18;
      const { label, cells } = normalizeRow(rawRow);

      const valueCellsHtml = cells
        .slice(0, numValueCols)
        .map((cellVal) => {
          const { text, color, textShadow } = resolveCell(cellVal, false);
          return `<div class="font-mono tabular-nums" style="text-align:right;font-size:40px;font-weight:700;color:${color};text-shadow:${textShadow};">${esc(text)}</div>`;
        })
        .join("");

      return `
        <div
          style="display:grid;grid-template-columns:${gridCols};align-items:center;gap:12px;padding:18px 26px;border-top:1px solid rgba(255,255,255,0.08);background:${idx % 2 === 1 ? "rgba(255,255,255,0.025)" : "transparent"};transform:translate3d(0,${rTy.toFixed(2)}px,0);opacity:${rOp.toFixed(3)};"
        >
          <div class="font-serif" style="font-size:32px;font-weight:700;color:var(--ink-primary);line-height:1.15;">${richTextHTML(label)}</div>
          ${valueCellsHtml}
        </div>
      `;
    })
    .join("");

  let totalHtml = "";
  const tp = clamp(showTotalP, 0, 1);
  if (totalRow && tp > 0.001) {
    const tSp = easeOutBack(tp, 1.35);
    const tOp = easeOutCubic(clamp(tp * 1.5, 0, 1));
    const tTy = (1 - tSp) * 16;
    const pulse = 0.5 + 0.5 * Math.sin(t * 4.6);
    const glowPx = 22 + pulse * 16;
    const { label, cells, badge } = normalizeRow(totalRow);

    const totalCellsHtml = cells
      .slice(0, numValueCols)
      .map((cellVal) => {
        const { text, color, textShadow } = resolveCell(cellVal, true);
        return `<div class="font-mono tabular-nums" style="text-align:right;font-size:44px;font-weight:700;color:${color};text-shadow:${textShadow};">${esc(text)}</div>`;
      })
      .join("");

    const badgeMarkup = badge
      ? `<span class="font-mono" style="margin-left:10px;padding:4px 10px;border-radius:999px;font-size:14px;font-weight:700;letter-spacing:0.06em;color:#052E16;background:#34D399;vertical-align:middle;">${esc(badge)}</span>`
      : "";

    totalHtml = `
      <div
        style="margin:8px 14px 14px 14px;padding:18px 20px;border-radius:16px;display:grid;grid-template-columns:${gridCols};align-items:center;gap:12px;background:linear-gradient(90deg, rgba(52,211,153,0.18), rgba(52,211,153,0.11));border:2px solid rgba(52,211,153,${(0.72 + pulse * 0.24).toFixed(3)});box-shadow:0 12px 30px rgba(0,0,0,0.42),0 0 ${glowPx.toFixed(1)}px rgba(52,211,153,0.34);transform:translate3d(0,${tTy.toFixed(2)}px,0) scale(${lerp(0.95, 1, tSp).toFixed(4)});opacity:${tOp.toFixed(3)};"
      >
        <div class="font-serif" style="font-size:34px;font-weight:700;color:#ECFDF5;display:flex;align-items:center;flex-wrap:wrap;">
          <span>${richTextHTML(label)}</span>${badgeMarkup}
        </div>
        ${totalCellsHtml}
      </div>
    `;
  }

  const titleMarkup = title
    ? `
      <div style="display:flex;align-items:center;justify-content:space-between;padding:18px 26px 10px 26px;">
        <div class="font-serif" style="font-size:35px;font-weight:700;color:var(--accent-primary);letter-spacing:0.01em;">${richTextHTML(title)}</div>
        <div class="font-mono" style="font-size:26px;letter-spacing:0.08em;text-transform:uppercase;color:var(--ink-muted);">P&amp;L PAYOFF</div>
      </div>
    `
    : "";

  return `
    <div
      class="glass-box glass-box--gold tb-glass-trade-table"
      style="position:absolute;left:${x}px;top:${y}px;width:${width}px;border-radius:24px;overflow:hidden;border-color:rgba(242,184,75,0.42);box-shadow:0 24px 60px rgba(0,0,0,0.52),inset 0 1px 0 rgba(255,255,255,0.12),0 0 28px rgba(242,184,75,0.14);transform:translate3d(0,${ty.toFixed(2)}px,0) scale(${sc.toFixed(4)});opacity:${op.toFixed(3)};"
    >
      ${titleMarkup}
      <div style="display:grid;grid-template-columns:${gridCols};align-items:center;gap:12px;padding:12px 26px 14px 26px;background:rgba(255,255,255,0.035);border-top:1px solid rgba(255,255,255,0.07);">
        ${headerHtml}
      </div>
      ${rowsHtml}
      ${totalHtml}
    </div>
  `;
}
