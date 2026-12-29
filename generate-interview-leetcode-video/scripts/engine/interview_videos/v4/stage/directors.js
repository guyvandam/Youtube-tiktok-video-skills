/**
 * Interview Videos v4 — Composable Data-Driven Track Directors
 * Pure deterministic ES Module. Zero Date.now(). Zero Math.random().
 * Dispatches any Finance, Quant, or Coding episode via manifest.payload & cue.stage_state.blocks.
 */

import {
  clamp,
  cueAt,
  easeInOutCubic,
  easeOutCubic,
  lerp,
  progressIn,
  subBeatProgress,
} from "./core.js";

import {
  renderBinaryDecision,
  renderChoicePills,
  renderConceptHeader,
  renderFinanceHookHeader,
  renderHostCallout,
  renderQuantSeriesHeader,
} from "./components/editorial.js";

import {
  renderBarBreakdown,
  renderCapitalStack,
  renderCompactMetricTable,
  renderCurveChart,
  renderFormulaPillBreakdown,
  renderGlowLineChart,
  renderPayoffChart,
  renderPriceCards,
  renderScatterRegression,
  renderSMLChart,
  renderWaterfallBridge,
} from "./components/finance_viz.js";

import {
  renderBankrollPaths,
  renderCardFan,
  renderCardPair,
  renderCoinGrid,
  renderComparisonBars,
  renderDeckGrid,
  renderDiceRow,
  renderDistributionBars,
  renderGridToggle,
  renderIsometricCube,
  renderNumberLineThreshold,
  renderProbTree,
  renderSlotMatrix,
  renderTurnSequence,
} from "./components/quant_viz.js";

import {
  renderAlgoHeader,
  renderAlgoHeroCounter,
  renderArrayBarsSim,
  renderMatrixGridSim,
  renderMysteryCodePanel,
  renderSyncedPhraseCaption,
} from "./components/coding_viz.js";

import {
  renderCoinDpSim,
  renderCompactCodeCard,
  renderComplexityCards,
  renderIconStreetSim,
  renderLiveEquationReadout,
  renderStrategyComparisonBars,
} from "./components/coding_rich.js";

const PRIMITIVE_RENDERERS = {
  // Editorial
  finance_hook: renderFinanceHookHeader,
  concept_header: renderConceptHeader,
  quant_header: renderQuantSeriesHeader,
  binary_decision: renderBinaryDecision,
  host_callout: renderHostCallout,
  choice_pills: renderChoicePills,

  // Finance
  glow_line_chart: renderGlowLineChart,
  sml_chart: renderSMLChart,
  formula_pills: renderFormulaPillBreakdown,
  scatter_regression: renderScatterRegression,
  bar_breakdown: renderBarBreakdown,
  compact_table: renderCompactMetricTable,
  waterfall_bridge: renderWaterfallBridge,
  curve_chart: renderCurveChart,
  capital_stack: renderCapitalStack,
  price_cards: renderPriceCards,
  payoff_chart: renderPayoffChart,

  // Quant
  number_line: renderNumberLineThreshold,
  card_pair: renderCardPair,
  card_fan: renderCardFan,
  slot_matrix: renderSlotMatrix,
  grid_toggle: renderGridToggle,
  comparison_bars: renderComparisonBars,
  prob_tree: renderProbTree,
  isometric_cube: renderIsometricCube,
  coin_grid: renderCoinGrid,
  distribution_bars: renderDistributionBars,
  deck_grid: renderDeckGrid,
  bankroll_paths: renderBankrollPaths,
  dice_row: renderDiceRow,
  turn_sequence: renderTurnSequence,

  // Coding
  algo_header: renderAlgoHeader,
  algo_hero_counter: renderAlgoHeroCounter,
  matrix_grid: renderMatrixGridSim,
  array_bars: renderArrayBarsSim,
  synced_caption: renderSyncedPhraseCaption,
  mystery_code: renderMysteryCodePanel,

  // Coding Rich (@algomindapp-grade)
  compact_code: renderCompactCodeCard,
  complexity_cards: renderComplexityCards,
  icon_street: renderIconStreetSim,
  live_equation: renderLiveEquationReadout,
  strategy_bars: renderStrategyComparisonBars,
  coin_dp_sim: renderCoinDpSim,
};

function beatOrTimeProgress(cue, localT, beatKey, fallbackOffset, dur, isCover) {
  if (isCover) return 1;
  if (typeof beatKey === "number") {
    return progressIn(localT, beatKey, dur);
  }
  if (typeof beatKey === "string" && beatKey.length > 0) {
    return subBeatProgress(cue, beatKey, localT, dur, fallbackOffset);
  }
  return progressIn(localT, fallbackOffset, dur);
}

function resolveBeatStartTime(cue, beatKey, fallbackOffset = 0) {
  if (typeof beatKey === "number" && Number.isFinite(beatKey)) {
    return beatKey;
  }
  if (
    typeof beatKey === "string" &&
    beatKey.length > 0 &&
    cue &&
    cue.sub_beats &&
    typeof cue.sub_beats[beatKey] === "number" &&
    Number.isFinite(cue.sub_beats[beatKey])
  ) {
    return cue.sub_beats[beatKey];
  }
  return fallbackOffset;
}

/**
 * Resolve any generic { from, to, beat, start, dur } animated property,
 * plus first-class primitive animation fields (drawP, stampP, threshold, etc.).
 */
function resolveBlockProps(block, ctx) {
  const { cue, localT, progress, inPause, pauseProgress, t, isCover, prevBlockIds } = ctx;
  const raw = { ...(block.props || block) };
  delete raw.type;
  delete raw.props;

  const id = block.id || raw.id || block.type || "block";
  raw.id = id;
  raw.t = isCover ? 0 : t;

  // Generic animated value objects: { from, to, beat, start, dur, linear?, round? }
  for (const [k, v] of Object.entries(raw)) {
    if (
      v &&
      typeof v === "object" &&
      !Array.isArray(v) &&
      typeof v.from === "number" &&
      typeof v.to === "number"
    ) {
      const p = isCover
        ? 1
        : beatOrTimeProgress(
            cue,
            localT,
            v.beat,
            typeof v.start === "number" ? v.start : 0,
            typeof v.dur === "number" ? v.dur : 0.65,
            false
          );
      const eased = v.linear ? p : easeInOutCubic(p);
      const val = lerp(v.from, v.to, eased);
      raw[k] = v.round ? Math.round(val) : val;
    }
  }

  // Ensure integer-rounded counter value on algo_hero_counter & live_equation when animated numerically
  if (block.type === "algo_hero_counter" && typeof raw.value === "number") {
    raw.value = Math.round(raw.value);
  }
  if (block.type === "live_equation" && typeof raw.heroValue === "number") {
    raw.heroValue = Math.round(raw.heroValue);
  }

  // Smooth entry progress (skip re-animating persistent blocks already visible in previous cue)
  const isPersistent = Boolean(raw.persist || (prevBlockIds && prevBlockIds.has(id)));
  if (typeof raw.enterP !== "number") {
    if (isCover || isPersistent) {
      raw.enterP = 1;
    } else {
      const enterStart = typeof raw.enterAt === "number" ? raw.enterAt : 0;
      const enterDur = typeof raw.enterDur === "number" ? raw.enterDur : 0.42;
      raw.enterP = raw.enterBeat
        ? beatOrTimeProgress(cue, localT, raw.enterBeat, enterStart, enterDur, false)
        : progressIn(localT, enterStart, enterDur);
    }
  }

  // Pause state injection for decision / choice / algo hero counter blocks
  if (block.type === "binary_decision" || block.type === "choice_pills") {
    if (raw.inPause === undefined) raw.inPause = isCover ? false : inPause;
    if (raw.pauseProgress === undefined) raw.pauseProgress = isCover ? 0 : pauseProgress;
  }
  if (block.type === "algo_hero_counter" || block.type === "live_equation") {
    const hasLongPause = Boolean(cue && Number(cue.pause_duration) >= 1.0);
    if (raw.inPause === undefined) {
      raw.inPause = isCover ? false : (hasLongPause || Boolean(raw.enablePauseRing)) && inPause;
    }
    if (raw.pauseProgress === undefined) raw.pauseProgress = isCover ? 0 : pauseProgress;
    if (raw.pauseSeconds === undefined && cue && typeof cue.pause_duration === "number") {
      raw.pauseSeconds = Math.max(1, Math.round(cue.pause_duration));
    }
  }

  // Optional beat-timed complexity pills reveal on algo_header / compact_code (spoiler-free!)
  if ((block.type === "algo_header" || block.type === "compact_code") && (raw.pillsBeat || typeof raw.pillsAt === "number")) {
    const pp = beatOrTimeProgress(
      cue,
      localT,
      raw.pillsBeat,
      typeof raw.pillsAt === "number" ? raw.pillsAt : 0.0,
      typeof raw.pillsDur === "number" ? raw.pillsDur : 0.35,
      isCover
    );
    if (block.type === "algo_header") {
      raw.showPills = isCover ? Boolean(raw.showPills) : pp > 0.02;
    } else {
      raw.showComplexity = isCover ? Boolean(raw.showComplexity) : pp > 0.02;
    }
    raw.pillsEnterP = isCover ? 1 : pp;
  }

  // Animated drawP (line charts, SML, scatter)
  if (raw.drawP === undefined && (raw.drawBeat || raw.animateDraw || typeof raw.drawStart === "number")) {
    raw.drawP = beatOrTimeProgress(
      cue,
      localT,
      raw.drawBeat,
      typeof raw.drawStart === "number" ? raw.drawStart : 0.08,
      typeof raw.drawDur === "number" ? raw.drawDur : 1.1,
      isCover
    );
  }

  // Animated stampP (FAILED / RISK? rubber stamp)
  if (raw.stampP === undefined && (raw.stampBeat || typeof raw.stampAt === "number")) {
    raw.stampP = beatOrTimeProgress(
      cue,
      localT,
      raw.stampBeat,
      typeof raw.stampAt === "number" ? raw.stampAt : 0.25,
      typeof raw.stampDur === "number" ? raw.stampDur : 0.36,
      isCover
    );
  }

  // Animated revealAlphaP (SML alpha pill)
  if (raw.revealAlphaP === undefined && (raw.alphaBeat || typeof raw.alphaAt === "number")) {
    raw.revealAlphaP = beatOrTimeProgress(
      cue,
      localT,
      raw.alphaBeat,
      typeof raw.alphaAt === "number" ? raw.alphaAt : 0.4,
      typeof raw.alphaDur === "number" ? raw.alphaDur : 0.45,
      isCover
    );
  }

  // Smooth per-item beat reveals -> itemRevealPs + fixed revealCount (zero off-by-one bug)
  const beatArr = Array.isArray(raw.revealBeats)
    ? raw.revealBeats
    : Array.isArray(raw.seriesBeats)
      ? raw.seriesBeats
      : null;
  if (beatArr) {
    const arrRef =
      raw.rows ||
      raw.steps ||
      raw.series ||
      raw.bars ||
      raw.columns ||
      raw.cards ||
      raw.items ||
      raw.lines ||
      raw.options ||
      raw.fractions ||
      raw.labels ||
      [];
    const minItems = block.type === "binary_decision" ? 2 : 0;
    const totalItems = Math.max(minItems, Array.isArray(arrRef) ? arrRef.length : 0, beatArr.length);
    const revDur = typeof raw.revealDur === "number" ? raw.revealDur : 0.45;
    const baseOffset = typeof raw.initialRevealCount === "number" ? raw.initialRevealCount : 0;

    if (isCover) {
      raw.revealCount = totalItems;
      raw.itemRevealPs = Array.from({ length: totalItems }, () => 1);
    } else {
      const ps = [];
      let count = baseOffset;
      for (let i = 0; i < totalItems; i += 1) {
        if (i < baseOffset) {
          ps.push(1);
          continue;
        }
        const bIdx = baseOffset > 0 && beatArr.length < totalItems ? i - baseOffset : i;
        const beatSpec = bIdx >= 0 && bIdx < beatArr.length ? beatArr[bIdx] : undefined;
        if (beatSpec === null) {
          ps.push(1);
          count = Math.max(count, i + 1);
        } else if (beatSpec === undefined) {
          ps.push(0);
        } else {
          const bp = beatOrTimeProgress(cue, localT, beatSpec, i * 0.65, revDur, false);
          ps.push(easeOutCubic(bp));
          if (bp > 0.05) count = Math.max(count, i + 1);
        }
      }
      raw.itemRevealPs = ps;
      raw.revealCount = count;
    }

    if (block.type === "glow_line_chart" && raw.seriesDrawPs === undefined) {
      raw.seriesDrawPs = raw.itemRevealPs;
    }
    if (block.type === "dice_row" && raw.revealFractionsPs === undefined) {
      raw.revealFractionsPs = raw.itemRevealPs;
    }
    if (block.type === "turn_sequence" && raw.rowRevealPs === undefined) {
      raw.rowRevealPs = raw.itemRevealPs;
    }
  }

  // Top-level morphBeat -> morphP (dice_row, turn_sequence, etc.)
  if (raw.morphP === undefined && (raw.morphBeat || typeof raw.morphAt === "number")) {
    raw.morphP = beatOrTimeProgress(
      cue,
      localT,
      raw.morphBeat,
      typeof raw.morphAt === "number" ? raw.morphAt : 0.2,
      typeof raw.morphDur === "number" ? raw.morphDur : 0.85,
      isCover
    );
  }

  // Per-item morphBeat -> _morphP for native live chart morphing
  for (const listKey of ["steps", "bars", "series", "columns", "cards"]) {
    if (Array.isArray(raw[listKey])) {
      raw[listKey] = raw[listKey].map((entry) => {
        if (!entry || typeof entry !== "object") return entry;
        let next = entry;
        if (entry.morphBeat !== undefined || typeof entry.morphAt === "number") {
          const mp = beatOrTimeProgress(
            cue,
            localT,
            entry.morphBeat,
            typeof entry.morphAt === "number" ? entry.morphAt : 0.2,
            typeof entry.morphDur === "number" ? entry.morphDur : 0.75,
            isCover
          );
          next = { ...next, _morphP: mp };
        }
        if (listKey === "columns" && Array.isArray(entry.items)) {
          const mappedItems = entry.items.map((it) => {
            if (!it || typeof it !== "object") return it;
            let nxtIt = it;
            if (it.revealBeat !== undefined || typeof it.revealAt === "number") {
              const rp = beatOrTimeProgress(
                cue,
                localT,
                it.revealBeat,
                typeof it.revealAt === "number" ? it.revealAt : 0.1,
                typeof it.revealDur === "number" ? it.revealDur : 0.42,
                isCover
              );
              nxtIt = { ...nxtIt, _revealP: easeOutCubic(rp) };
            }
            if (it.morphBeat !== undefined || typeof it.morphAt === "number") {
              const mp = beatOrTimeProgress(
                cue,
                localT,
                it.morphBeat,
                typeof it.morphAt === "number" ? it.morphAt : 0.2,
                typeof it.morphDur === "number" ? it.morphDur : 0.75,
                isCover
              );
              nxtIt = { ...nxtIt, _morphP: mp };
            }
            return nxtIt;
          });
          next = { ...next, items: mappedItems };
        }
        return next;
      });
    }
  }

  // finance_hook setupBeat / questionBeat -> setupRevealP / questionRevealP
  if (block.type === "finance_hook") {
    if (raw.setupRevealP === undefined && (raw.setupBeat || typeof raw.setupAt === "number")) {
      raw.setupRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.setupBeat,
        typeof raw.setupAt === "number" ? raw.setupAt : 0.0,
        typeof raw.setupDur === "number" ? raw.setupDur : 0.4,
        isCover
      );
    }
    if (raw.questionRevealP === undefined && (raw.questionBeat || typeof raw.questionAt === "number")) {
      raw.questionRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.questionBeat,
        typeof raw.questionAt === "number" ? raw.questionAt : 0.0,
        typeof raw.questionDur === "number" ? raw.questionDur : 0.4,
        isCover
      );
    }
  }

  // quant_header subtitleBeat -> subtitleRevealP
  if (block.type === "quant_header") {
    if (raw.subtitleRevealP === undefined && (raw.subtitleBeat || typeof raw.subtitleAt === "number")) {
      raw.subtitleRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.subtitleBeat,
        typeof raw.subtitleAt === "number" ? raw.subtitleAt : 0.0,
        typeof raw.subtitleDur === "number" ? raw.subtitleDur : 0.4,
        isCover
      );
    }
  }

  // choice_pills & binary_decision promptBeat / optionsBeat -> promptRevealP / optionsRevealP
  if (block.type === "choice_pills" || block.type === "binary_decision") {
    if (raw.promptRevealP === undefined && (raw.promptBeat || typeof raw.promptAt === "number")) {
      raw.promptRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.promptBeat,
        typeof raw.promptAt === "number" ? raw.promptAt : 0.0,
        typeof raw.promptDur === "number" ? raw.promptDur : 0.4,
        isCover
      );
    }
    if (raw.optionsRevealP === undefined && (raw.optionsBeat || typeof raw.optionsAt === "number")) {
      raw.optionsRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.optionsBeat,
        typeof raw.optionsAt === "number" ? raw.optionsAt : 0.0,
        typeof raw.optionsDur === "number" ? raw.optionsDur : 0.4,
        isCover
      );
    }
  }

  // live_equation & complexity_cards timeBeat / spaceBeat -> timeRevealP / spaceRevealP
  if (block.type === "live_equation" || block.type === "complexity_cards") {
    if (raw.timeRevealP === undefined && (raw.timeBeat || typeof raw.timeAt === "number")) {
      raw.timeRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.timeBeat,
        typeof raw.timeAt === "number" ? raw.timeAt : 0.0,
        typeof raw.timeDur === "number" ? raw.timeDur : 0.45,
        isCover
      );
    }
    if (raw.spaceRevealP === undefined && (raw.spaceBeat || typeof raw.spaceAt === "number")) {
      raw.spaceRevealP = beatOrTimeProgress(
        cue,
        localT,
        raw.spaceBeat,
        typeof raw.spaceAt === "number" ? raw.spaceAt : 0.0,
        typeof raw.spaceDur === "number" ? raw.spaceDur : 0.45,
        isCover
      );
    }
  }

  // capital_stack activeColBeats -> activeCol
  if (block.type === "capital_stack" && Array.isArray(raw.activeColBeats) && !isCover) {
    let active = typeof raw.activeCol === "number" ? raw.activeCol : -1;
    for (let i = 0; i < raw.activeColBeats.length; i += 1) {
      const b = raw.activeColBeats[i];
      if (b === null || b === undefined) continue;
      const bp = beatOrTimeProgress(cue, localT, b, i * 0.8, 0.12, false);
      if (bp > 0.05) active = i;
    }
    raw.activeCol = active;
  }

  // isometric_cube highlightBeat -> highlightP
  if (raw.highlightP === undefined && (raw.highlightBeat || typeof raw.highlightAt === "number")) {
    raw.highlightP = beatOrTimeProgress(
      cue,
      localT,
      raw.highlightBeat,
      typeof raw.highlightAt === "number" ? raw.highlightAt : 0.15,
      typeof raw.highlightDur === "number" ? raw.highlightDur : 0.45,
      isCover
    );
  }

  // prob_tree depthBeats -> fractional revealDepth
  if (block.type === "prob_tree" && Array.isArray(raw.depthBeats)) {
    if (isCover) {
      raw.revealDepth = raw.depthBeats.length;
    } else {
      let depth = typeof raw.initialDepth === "number" ? raw.initialDepth : 0;
      for (let i = 0; i < raw.depthBeats.length; i += 1) {
        const b = raw.depthBeats[i];
        if (b === null || b === undefined) {
          depth = Math.max(depth, i + 1);
          continue;
        }
        const bp = beatOrTimeProgress(cue, localT, b, i * 0.7, 0.45, false);
        depth = Math.max(depth, i + bp);
      }
      raw.revealDepth = depth;
    }
  }

  // Animated threshold slide (number_line)
  if (typeof raw.thresholdFrom === "number" && typeof raw.thresholdTo === "number") {
    const tp = beatOrTimeProgress(
      cue,
      localT,
      raw.thresholdBeat,
      typeof raw.thresholdStart === "number" ? raw.thresholdStart : 0.1,
      typeof raw.thresholdDur === "number" ? raw.thresholdDur : 1.1,
      isCover
    );
    raw.threshold = lerp(raw.thresholdFrom, raw.thresholdTo, easeInOutCubic(tp));
  }

  // Animated tasterCount (matrix_grid)
  if (typeof raw.tasterFrom === "number" && typeof raw.tasterTo === "number") {
    const tp = beatOrTimeProgress(
      cue,
      localT,
      raw.tasterBeat,
      typeof raw.tasterStart === "number" ? raw.tasterStart : 0.1,
      typeof raw.tasterDur === "number" ? raw.tasterDur : 0.9,
      isCover
    );
    raw.tasterCount = Math.round(lerp(raw.tasterFrom, raw.tasterTo, easeOutCubic(tp)));
  }

  // Animated flipP (card_pair / slot_matrix)
  if (raw.flipP === undefined && (raw.flipBeat || typeof raw.flipAt === "number")) {
    raw.flipP = beatOrTimeProgress(
      cue,
      localT,
      raw.flipBeat,
      typeof raw.flipAt === "number" ? raw.flipAt : 0.25,
      typeof raw.flipDur === "number" ? raw.flipDur : 0.48,
      isCover
    );
  }

  // Animated dimPositiveP (bar_breakdown)
  if (raw.dimPositiveP === undefined && (raw.dimBeat || typeof raw.dimAt === "number")) {
    raw.dimPositiveP = beatOrTimeProgress(
      cue,
      localT,
      raw.dimBeat,
      typeof raw.dimAt === "number" ? raw.dimAt : 0.2,
      typeof raw.dimDur === "number" ? raw.dimDur : 0.55,
      isCover
    );
  }

  // Reveal answer / mystery code unmasking on beat
  if (raw.revealBeat || typeof raw.revealAt === "number") {
    const rp = beatOrTimeProgress(
      cue,
      localT,
      raw.revealBeat,
      typeof raw.revealAt === "number" ? raw.revealAt : 0.3,
      0.15,
      isCover
    );
    const revealed = isCover || rp > 0.05;
    if (block.type === "choice_pills" && raw.showAnswer === undefined) {
      raw.showAnswer = revealed;
    }
    if (block.type === "mystery_code" && !revealed && raw.revealMap) {
      // Mask all entries until revealBeat hits
      const masked = {};
      for (const key of Object.keys(raw.revealMap)) {
        masked[key] = "?";
      }
      raw.revealMap = masked;
    }
  }

  // Progress-driven active line progression for coding panels if activeLineBeats is provided
  if ((block.type === "mystery_code" || block.type === "compact_code") && Array.isArray(raw.activeLineBeats) && !isCover) {
    let chosen = raw.activeLines || [];
    for (const entry of raw.activeLineBeats) {
      const bp = beatOrTimeProgress(cue, localT, entry.beat ?? entry.at, 0, 0.05, false);
      if (bp > 0.05) {
        chosen = entry.lines || [];
      }
    }
    raw.activeLines = chosen;
  }

  // Step-synced live branch readout for live_equation (branchSteps array)
  if (block.type === "live_equation" && Array.isArray(raw.branchSteps) && raw.branchSteps.length > 0) {
    const steps = raw.branchSteps;
    let idx = isCover
      ? steps.length - 1
      : Math.min(steps.length - 1, Math.max(0, Math.floor(progress * steps.length)));
    if (typeof raw.branchStepIdx === "number" && Number.isFinite(raw.branchStepIdx)) {
      idx = Math.min(steps.length - 1, Math.max(0, Math.round(raw.branchStepIdx)));
    }
    const chosen = steps[idx];
    if (chosen && typeof chosen === "object") {
      if (chosen.leftBranch !== undefined) raw.leftBranch = chosen.leftBranch;
      if (chosen.rightBranch !== undefined) raw.rightBranch = chosen.rightBranch;
      if (chosen.heroValue !== undefined) raw.heroValue = chosen.heroValue;
      if (chosen.heroUnit !== undefined) raw.heroUnit = chosen.heroUnit;
    }
  }

  // Step-synced trace readout for array_bars (traceSteps array, mirroring branchSteps)
  if (block.type === "array_bars" && Array.isArray(raw.traceSteps) && raw.traceSteps.length > 0) {
    const steps = raw.traceSteps;
    const stepDur = typeof raw.stepDur === "number" && raw.stepDur > 0 ? raw.stepDur : 0.42;
    const origTraceIdx = (block.props || block).traceStepIdx;
    let idx = isCover ? steps.length - 1 : 0;
    let activeStart = 0;
    let computedStepP = 1;

    if (!isCover) {
      if (typeof raw.traceStepIdx === "number" && Number.isFinite(raw.traceStepIdx)) {
        idx = Math.min(steps.length - 1, Math.max(0, Math.round(raw.traceStepIdx)));
        if (
          origTraceIdx &&
          typeof origTraceIdx === "object" &&
          typeof origTraceIdx.from === "number" &&
          typeof origTraceIdx.to === "number"
        ) {
          const span = origTraceIdx.to - origTraceIdx.from;
          const animStart = resolveBeatStartTime(
            cue,
            origTraceIdx.beat,
            typeof origTraceIdx.start === "number" ? origTraceIdx.start : 0
          );
          const animDur = typeof origTraceIdx.dur === "number" && origTraceIdx.dur > 0 ? origTraceIdx.dur : 0.65;
          if (Math.abs(span) > 1e-6 && idx > 0) {
            const thresholdFrac = origTraceIdx.round ? (idx - 0.5 - origTraceIdx.from) / span : (idx - origTraceIdx.from) / span;
            activeStart = animStart + clamp(thresholdFrac, 0, 1) * animDur;
            computedStepP = clamp((localT - activeStart) / stepDur, 0, 1);
          } else {
            activeStart = animStart;
            computedStepP = clamp((localT - activeStart) / stepDur, 0, 1);
          }
        } else {
          computedStepP = 1;
        }
      } else if (steps.some((s) => s && ((s.beat !== undefined && s.beat !== null) || typeof s.at === "number"))) {
        let chosenIdx = 0;
        let chosenStart = 0;
        for (let i = 0; i < steps.length; i += 1) {
          const st = steps[i];
          if (!st) continue;
          if (st.beat === null) {
            chosenIdx = i;
            chosenStart = 0;
            continue;
          }
          if (st.beat === undefined && typeof st.at !== "number") continue;
          const tStart = resolveBeatStartTime(cue, st.beat ?? st.at, i * 0.5);
          if (localT >= tStart) {
            chosenIdx = i;
            chosenStart = tStart;
          }
        }
        idx = chosenIdx;
        activeStart = chosenStart;
        computedStepP = clamp((localT - activeStart) / stepDur, 0, 1);
      } else {
        idx = Math.min(steps.length - 1, Math.max(0, Math.floor(progress * steps.length)));
        const cueDur = Math.max(0.01, (cue?.end ?? 1) - (cue?.start ?? 0));
        activeStart = (idx / steps.length) * cueDur;
        computedStepP = clamp((localT - activeStart) / stepDur, 0, 1);
      }
    }

    const chosen = steps[idx];
    const prevStep = idx > 0 ? steps[idx - 1] : null;
    if (chosen && typeof chosen === "object") {
      if (chosen.heights !== undefined) raw.heights = chosen.heights;
      if (chosen.trappedByCol !== undefined) raw.trappedByCol = chosen.trappedByCol;
      else if (chosen.trapped_by_col !== undefined) raw.trappedByCol = chosen.trapped_by_col;
      if (chosen.leftIdx !== undefined) raw.leftIdx = chosen.leftIdx;
      else if (chosen.l !== undefined) raw.leftIdx = chosen.l;
      if (chosen.rightIdx !== undefined) raw.rightIdx = chosen.rightIdx;
      else if (chosen.r !== undefined) raw.rightIdx = chosen.r;
      if (chosen.leftMax !== undefined) raw.leftMax = chosen.leftMax;
      else if (chosen.l_max !== undefined) raw.leftMax = chosen.l_max;
      if (chosen.rightMax !== undefined) raw.rightMax = chosen.rightMax;
      else if (chosen.r_max !== undefined) raw.rightMax = chosen.r_max;
      if (chosen.rightCallout !== undefined) raw.rightCallout = chosen.rightCallout;
    }

    const prevTrapped = prevStep ? (prevStep.trappedByCol ?? prevStep.trapped_by_col) : null;
    if (Array.isArray(prevTrapped)) {
      raw.prevTrappedByCol = prevTrapped;
    } else {
      const colLen = Array.isArray(raw.trappedByCol)
        ? raw.trappedByCol.length
        : Array.isArray(raw.heights)
          ? raw.heights.length
          : 0;
      raw.prevTrappedByCol = Array.from({ length: colLen }, () => 0);
    }
    raw.stepP = isCover ? 1 : computedStepP;
  }

  // Unified multi-trial state sync & physical motion resolver for stochastic Quant primitives
  const isStochasticTrialBlock =
    block.type === "dice_row" ||
    block.type === "coin_grid" ||
    block.type === "deck_grid" ||
    block.type === "turn_sequence";

  if (isStochasticTrialBlock && Array.isArray(raw.trials) && raw.trials.length > 0) {
    const trials = raw.trials;
    const defaultDur = typeof raw.trialDur === "number" ? raw.trialDur : 0.78;
    const initScoreboard = raw.initialScoreboard !== undefined ? raw.initialScoreboard : null;
    const initScoreLabel = raw.initialScoreLabel !== undefined ? raw.initialScoreLabel : (raw.scoreLabel ?? "");
    const initDice = raw.initialDice !== undefined ? raw.initialDice : raw.dice;
    const initCoins = raw.initialCoins !== undefined ? raw.initialCoins : raw.coins;
    const initCards = raw.initialCards !== undefined ? raw.initialCards : raw.cards;
    const initSlots = raw.initialSlots !== undefined ? raw.initialSlots : raw.slots;

    if (isCover) {
      const coverIdx =
        typeof raw.coverTrial === "number" && Number.isFinite(raw.coverTrial)
          ? clamp(Math.round(raw.coverTrial), 0, trials.length - 1)
          : trials.length - 1;
      const tr = trials[coverIdx] || {};
      if (tr.dice !== undefined) raw.dice = tr.dice;
      if (tr.coins !== undefined) raw.coins = tr.coins;
      if (tr.cards !== undefined) raw.cards = tr.cards;
      if (tr.slots !== undefined) raw.slots = tr.slots;
      if (tr.matchIndices !== undefined) raw.matchIndices = tr.matchIndices;
      if (tr.matchPairs !== undefined) raw.matchPairs = tr.matchPairs;
      if (tr.scoreboard !== undefined) raw.scoreboard = tr.scoreboard;
      if (tr.scoreLabel !== undefined) raw.scoreLabel = tr.scoreLabel;
      if (tr.outcomeBanner !== undefined) raw.outcomeBanner = tr.outcomeBanner;
      if (tr.turnBeats !== undefined) raw.turnBeats = tr.turnBeats;
      raw.trialIndex = coverIdx;
      raw.actionP = 1;
      raw.rollP = 1;
      raw.tossP = 1;
      raw.flipP = 1;
      raw.dealP = 1;
      raw.matchGlowP = 1;
      raw.leftBumpP = 0;
      raw.rightBumpP = 0;
    } else {
      const starts = trials.map((tr, k) => {
        const beatSpec = tr ? (tr.beat ?? tr.rollBeat ?? tr.shakeBeat ?? tr.tossBeat ?? tr.at) : undefined;
        return resolveBeatStartTime(cue, beatSpec, k * 1.4);
      });

      let activeIdx = -1;
      for (let k = 0; k < starts.length; k += 1) {
        if (localT >= starts[k]) activeIdx = k;
      }

      if (activeIdx < 0) {
        if (initDice !== undefined) raw.dice = initDice;
        if (initCoins !== undefined) raw.coins = initCoins;
        if (initCards !== undefined) raw.cards = initCards;
        if (initSlots !== undefined) raw.slots = initSlots;
        raw.scoreboard = initScoreboard;
        raw.scoreLabel = initScoreLabel;
        raw.outcomeBanner = null;
        raw.matchIndices = [];
        raw.matchPairs = [];
        raw.trialIndex = -1;
        raw.actionP = 0;
        raw.rollP = 0;
        raw.tossP = 0;
        raw.dealP = 0;
        raw.matchGlowP = 0;
        raw.leftBumpP = 0;
        raw.rightBumpP = 0;
      } else {
        const tr = trials[activeIdx] || {};
        const tStart = starts[activeIdx];
        const dur = typeof tr.dur === "number" && tr.dur > 0 ? tr.dur : defaultDur;
        const actionP = clamp((localT - tStart) / Math.max(1e-6, dur), 0, 1);

        let prevScoreboard = initScoreboard;
        let prevScoreLabel = initScoreLabel;
        let foundPrevSb = false;
        let foundPrevLbl = false;
        for (let k = activeIdx - 1; k >= 0; k -= 1) {
          const earlier = trials[k];
          if (!earlier) continue;
          if (!foundPrevSb && earlier.scoreboard !== undefined) {
            prevScoreboard = earlier.scoreboard;
            foundPrevSb = true;
          }
          if (!foundPrevLbl && earlier.scoreLabel !== undefined) {
            prevScoreLabel = earlier.scoreLabel;
            foundPrevLbl = true;
          }
          if (foundPrevSb && foundPrevLbl) break;
        }

        if (tr.dice !== undefined) raw.dice = tr.dice;
        if (tr.coins !== undefined) raw.coins = tr.coins;
        if (tr.cards !== undefined) raw.cards = tr.cards;
        if (tr.slots !== undefined) raw.slots = tr.slots;
        if (tr.outcomeBanner !== undefined) raw.outcomeBanner = tr.outcomeBanner;
        if (tr.turnBeats !== undefined) raw.turnBeats = tr.turnBeats;

        raw.trialIndex = activeIdx;
        raw.actionP = actionP;
        raw.rollP = actionP;
        raw.tossP = actionP;
        raw.dealP = actionP;
        if (block.type === "coin_grid") raw.flipP = actionP;

        if (actionP < 0.72) {
          raw.matchGlowP = 0;
          raw.matchIndices = [];
          raw.matchPairs = [];
          raw.scoreboard = prevScoreboard;
          raw.scoreLabel = prevScoreLabel;
          raw.leftBumpP = 0;
          raw.rightBumpP = 0;
        } else {
          raw.matchGlowP = clamp((actionP - 0.72) / 0.28, 0, 1);
          raw.matchIndices = Array.isArray(tr.matchIndices) ? tr.matchIndices : [];
          raw.matchPairs = Array.isArray(tr.matchPairs) ? tr.matchPairs : [];

          if (actionP < 0.78) {
            raw.scoreboard = prevScoreboard;
            raw.scoreLabel = prevScoreLabel;
            raw.leftBumpP = 0;
            raw.rightBumpP = 0;
          } else {
            const nextSb = tr.scoreboard !== undefined ? tr.scoreboard : prevScoreboard;
            raw.scoreboard = nextSb;
            raw.scoreLabel = tr.scoreLabel !== undefined ? tr.scoreLabel : prevScoreLabel;

            const tScore = tStart + 0.78 * dur;
            const bumpP = clamp((localT - tScore) / 0.28, 0, 1);
            const prevL = Number(prevScoreboard?.leftScore ?? prevScoreboard?.host ?? 0);
            const prevR = Number(prevScoreboard?.rightScore ?? prevScoreboard?.you ?? 0);
            const nextL = Number(nextSb?.leftScore ?? nextSb?.host ?? 0);
            const nextR = Number(nextSb?.rightScore ?? nextSb?.you ?? 0);
            raw.leftBumpP = nextL > prevL ? bumpP : 0;
            raw.rightBumpP = nextR > prevR ? bumpP : 0;
          }
        }
      }
    }
  } else {
    // Standalone single-trial physical action beats
    if (
      block.type === "dice_row" &&
      raw.rollP === undefined &&
      (raw.rollBeat || raw.shakeBeat || typeof raw.rollAt === "number")
    ) {
      raw.rollP = beatOrTimeProgress(
        cue,
        localT,
        raw.rollBeat ?? raw.shakeBeat,
        typeof raw.rollAt === "number" ? raw.rollAt : 0.1,
        typeof raw.rollDur === "number" ? raw.rollDur : 0.78,
        isCover
      );
      if (raw.matchGlowP === undefined) {
        raw.matchGlowP = isCover ? 1 : clamp((raw.rollP - 0.72) / 0.28, 0, 1);
      }
    }
    if (
      block.type === "coin_grid" &&
      raw.tossP === undefined &&
      (raw.tossBeat || typeof raw.tossAt === "number")
    ) {
      raw.tossP = beatOrTimeProgress(
        cue,
        localT,
        raw.tossBeat,
        typeof raw.tossAt === "number" ? raw.tossAt : 0.1,
        typeof raw.tossDur === "number" ? raw.tossDur : 0.78,
        isCover
      );
      if (raw.flipP === undefined) raw.flipP = raw.tossP;
      if (raw.matchGlowP === undefined) {
        raw.matchGlowP = isCover ? 1 : clamp((raw.tossP - 0.72) / 0.28, 0, 1);
      }
    }
  }

  // Per-slot coin flip beats on turn_sequence (turnBeats -> slotFlipPs)
  if (block.type === "turn_sequence" && Array.isArray(raw.turnBeats) && raw.slotFlipPs === undefined) {
    const turnDur = typeof raw.turnDur === "number" ? raw.turnDur : 0.55;
    if (isCover) {
      raw.slotFlipPs = raw.turnBeats.map(() => 1);
    } else {
      raw.slotFlipPs = raw.turnBeats.map((b, i) => {
        if (b === null) return 1;
        if (b === undefined) return 0;
        return beatOrTimeProgress(cue, localT, b, i * 0.65, turnDur, false);
      });
    }
  }

  // Fallback progress convenience
  raw._cueProgress = progress;
  return raw;
}

/**
 * Merge persistent blocks (manifest.payload.persistent_blocks) with cue blocks,
 * allowing cue blocks to override by id or omit via hidden_blocks.
 */
function collectBlocksForCue(manifest, cue) {
  const payload = (manifest && manifest.payload) || {};
  const st = (cue && cue.stage_state) || {};
  const hidden = new Set(Array.isArray(st.hidden_blocks) ? st.hidden_blocks : []);

  const baseList = Array.isArray(payload.persistent_blocks)
    ? payload.persistent_blocks
    : [];
  const cueList = Array.isArray(st.blocks)
    ? st.blocks
    : Array.isArray(payload.blocks)
      ? payload.blocks
      : [];

  const merged = [];
  const byId = new Map();

  for (const b of baseList) {
    if (!b || !b.type) continue;
    const bid = b.id || b.type;
    if (hidden.has(bid)) continue;
    const clone = { ...b, id: bid, props: { ...(b.props || {}), persist: true } };
    byId.set(bid, clone);
    merged.push(clone);
  }

  for (const b of cueList) {
    if (!b || !b.type) continue;
    const bid = b.id || b.type;
    if (hidden.has(bid)) continue;
    if (byId.has(bid)) {
      const existing = byId.get(bid);
      const idx = merged.indexOf(existing);
      const updated = {
        ...existing,
        ...b,
        id: bid,
        props: { ...(existing.props || {}), ...(b.props || {}) },
      };
      byId.set(bid, updated);
      if (idx >= 0) merged[idx] = updated;
    } else {
      byId.set(bid, b);
      merged.push(b);
    }
  }

  return merged;
}

function buildFallbackBlocks(manifest, cue, mode) {
  const track = (manifest && manifest.track) || "quant";
  const isCover = mode === "cover";
  const coverText =
    (manifest && manifest.cover && manifest.cover.hook) ||
    (cue && cue.text) ||
    "";

  if (track === "finance") {
    return [
      {
        id: "finance-hook",
        type: "finance_hook",
        props: {
          kicker: (manifest && manifest.badge) || "CLASSIC INTERVIEW QUESTION",
          setupLine: (manifest && manifest.title) || "Finance Interview",
          questionLine: isCover ? coverText : (cue && cue.text) || "",
          y: 210,
        },
      },
      {
        id: "host-callout",
        type: "host_callout",
        props: {
          lines: [
            { text: isCover ? "{gold:Pause & decide}" : (cue && cue.text) || "", size: 34 },
          ],
          x: 405,
          y: 970,
          width: 605,
        },
      },
    ];
  }

  if (track === "coding") {
    return [
      {
        id: "algo-header",
        type: "algo_header",
        props: {
          title: (manifest && manifest.title) || "Algorithm Interview",
          premise: (manifest && manifest.cover && manifest.cover.hook) || "Can you beat brute force?",
          timeText: "O(log n)",
          spaceText: "O(1)",
        },
      },
      {
        id: "synced-caption",
        type: "synced_caption",
        props: {
          text: isCover ? coverText : (cue && cue.text) || "",
        },
      },
      {
        id: "mystery-code",
        type: "mystery_code",
        props: {
          lines: (manifest && manifest.payload && manifest.payload.code_lines) || [
            "def solve(n):",
            "    return ?",
          ],
          activeLines: [2],
          revealMap: { "?": isCover ? "?" : "ans" },
        },
      },
    ];
  }

  // Quant default fallback
  return [
    {
      id: "quant-header",
      type: "quant_header",
      props: {
        label: "Quant interview",
        number: (manifest && manifest.payload && manifest.payload.episode_number) || "#01",
        subtitle: (manifest && manifest.title) || "",
      },
    },
    {
      id: "host-callout",
      type: "host_callout",
      props: {
        lines: [{ text: isCover ? coverText : (cue && cue.text) || "", size: 34 }],
        x: 405,
        y: 970,
        width: 605,
      },
    },
  ];
}

function updateHostForCue(hostRig, manifest, cue, t, lipAmp, inPause, mode) {
  if (!hostRig) return;
  const track = (manifest && manifest.track) || "quant";
  if (track === "coding" || manifest.has_host === false) {
    hostRig.update({ visible: false }, t, 0);
    return;
  }

  const st = (cue && cue.stage_state) || {};
  const h = st.host || {};
  const isCover = mode === "cover";
  const coverHost = (manifest && manifest.payload && manifest.payload.cover_host) || {};

  const src = isCover ? { ...h, ...coverHost } : h;
  const x = typeof src.x === "number" ? src.x : typeof st.x === "number" ? st.x : 215;
  const scale = typeof src.scale === "number" ? src.scale : typeof st.scale === "number" ? st.scale : 1.0;
  const facing = typeof src.facing === "number" ? src.facing : typeof st.facing === "number" ? st.facing : 1;
  const expression =
    src.expression ||
    st.expression ||
    (isCover ? "thinking" : inPause ? "thinking" : "neutral");
  const pointTarget =
    src.pointTarget ||
    st.pointTarget ||
    (isCover ? [540, 620] : [560, 1060]);

  hostRig.update(
    {
      visible: src.visible !== false,
      x,
      scale,
      facing,
      expression,
      pointTarget,
      pointerStick: Boolean(src.pointerStick),
      walking: typeof src.walking === "number" ? src.walking : 0,
    },
    t,
    isCover ? 0.08 : lipAmp
  );
}

/**
 * Main deterministic stage entrypoint called by stage/index.html on every frame.
 */
export function renderEpisodeScene(slug, manifest, t, mode, hostRig, roots) {
  const { sceneRoot, overlayRoot, lipAmp = 0 } = roots || {};
  if (!sceneRoot || !manifest) return;

  const isCover = mode === "cover";
  const cueInfo = cueAt(manifest, t);
  const { index, cue, localT, progress, inPause, pauseProgress } = cueInfo;

  // Determine which block IDs were already present in the immediately preceding cue
  const prevBlockIds = new Set();
  if (!isCover && index > 0 && Array.isArray(manifest.cues)) {
    const prevCue = manifest.cues[index - 1];
    const prevBlocks = collectBlocksForCue(manifest, prevCue);
    for (const pb of prevBlocks) {
      prevBlockIds.add(pb.id || pb.type);
    }
  }

  let blocks;
  if (isCover) {
    const coverBlocks =
      (manifest.payload && manifest.payload.cover_blocks) ||
      (manifest.cover && manifest.cover.blocks);
    if (Array.isArray(coverBlocks) && coverBlocks.length > 0) {
      blocks = coverBlocks;
    } else {
      const firstCue = (manifest.cues && manifest.cues[0]) || cue;
      const candidate = collectBlocksForCue(manifest, firstCue);
      blocks = candidate.length > 0 ? candidate : buildFallbackBlocks(manifest, firstCue, "cover");
    }
  } else {
    blocks = collectBlocksForCue(manifest, cue);
    if (blocks.length === 0) {
      blocks = buildFallbackBlocks(manifest, cue, "video");
    }
  }

  const ctx = {
    slug,
    manifest,
    cue,
    localT,
    progress,
    inPause,
    pauseProgress,
    t,
    isCover,
    prevBlockIds,
  };

  const sceneHtmlParts = [];
  const overlayHtmlParts = [];

  for (const block of blocks) {
    if (!block || !block.type) continue;
    const fn = PRIMITIVE_RENDERERS[block.type];
    if (typeof fn !== "function") continue;
    const resolvedProps = resolveBlockProps(block, ctx);
    const html = fn(resolvedProps);
    if (!html) continue;
    if (block.layer === "overlay") {
      overlayHtmlParts.push(html);
    } else {
      sceneHtmlParts.push(html);
    }
  }

  sceneRoot.innerHTML = sceneHtmlParts.join("\n");
  if (overlayRoot) {
    overlayRoot.innerHTML = overlayHtmlParts.join("\n");
  }

  updateHostForCue(hostRig, manifest, cue, t, lipAmp, inPause, mode);
}
