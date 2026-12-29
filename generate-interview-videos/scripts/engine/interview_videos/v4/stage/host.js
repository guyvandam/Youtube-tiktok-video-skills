/**
 * Interview Videos v4 — White-Sticker Engraving Cutout Stick-Figure Host Rig
 * Loads ../assets/hosts/${persona}/{meta.json, head_upper.png, head_jaw.png}
 * with South Park / Canadian flapping black-bar jaw and bold white stick body.
 * Zero external deps. 100% deterministic (no Date.now(), no Math.random()).
 */

import { clamp, createSvgEl } from "./core.js";

const EXPRESSIONS = ["neutral", "thinking", "money", "shocked", "smug"];
const FLOOR_Y_DEFAULT = 1480;

/**
 * Fetch JSON with small retry loop for local HTTP server resilience.
 */
async function fetchJson(url) {
  let lastError = null;
  for (let attempt = 0; attempt < 5; attempt += 1) {
    try {
      const res = await fetch(url);
      if (!res.ok) {
        throw new Error(`Failed to fetch ${url}: HTTP ${res.status}`);
      }
      return await res.json();
    } catch (err) {
      lastError = err;
      await new Promise((resolve) => setTimeout(resolve, 60 * (attempt + 1)));
    }
  }
  throw lastError;
}

/**
 * Fetch a PNG asset, encode as a data URL, and decode it via Image() so SVG
 * <image> paints synchronously on Frame 0 with zero flicker in headless Chromium.
 */
async function loadPngDataUrl(url) {
  let lastError = null;
  for (let attempt = 0; attempt < 5; attempt += 1) {
    try {
      const res = await fetch(url);
      if (!res.ok) {
        throw new Error(`Failed to fetch host PNG ${url}: HTTP ${res.status}`);
      }
      const buf = await res.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let binary = "";
      const chunk = 0x8000;
      for (let i = 0; i < bytes.length; i += chunk) {
        binary += String.fromCharCode(...bytes.subarray(i, i + chunk));
      }
      const dataUrl = `data:image/png;base64,${btoa(binary)}`;
      await new Promise((resolve, reject) => {
        const img = new Image();
        img.onload = () => resolve();
        img.onerror = () => reject(new Error(`Failed to decode PNG ${url}`));
        img.src = dataUrl;
      });
      return dataUrl;
    } catch (err) {
      lastError = err;
      await new Promise((resolve) => setTimeout(resolve, 60 * (attempt + 1)));
    }
  }
  throw lastError;
}

/**
 * Solve analytical 2-segment 2D inverse kinematics for limb from (sx, sy) to (tx, ty).
 * bendSign: +1 bends clockwise (downward when pointing right), -1 bends counter-clockwise.
 */
function solveTwoBoneIK(sx, sy, tx, ty, l1, l2, bendSign = 1) {
  const dx = tx - sx;
  const dy = ty - sy;
  const rawDist = Math.hypot(dx, dy);
  const minDist = Math.abs(l1 - l2) + 6;
  const maxDist = l1 + l2 - 1.5;
  const d = clamp(rawDist, minDist, maxDist);

  const baseAngle = rawDist > 1e-4 ? Math.atan2(dy, dx) : 0;
  const cosAngle = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const shoulderOffset = Math.acos(cosAngle);
  const theta1 = baseAngle + bendSign * shoulderOffset;

  const ex = sx + Math.cos(theta1) * l1;
  const ey = sy + Math.sin(theta1) * l1;

  const hx = sx + Math.cos(baseAngle) * d;
  const hy = sy + Math.sin(baseAngle) * d;

  return { ex, ey, hx, hy, dist: rawDist, clampedDist: d };
}

function quadPath(x0, y0, cx, cy, x1, y1) {
  return `M ${x0.toFixed(1)} ${y0.toFixed(1)} Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${x1.toFixed(1)} ${y1.toFixed(1)}`;
}

function limbPath(x0, y0, jx, jy, x1, y1) {
  return `M ${x0.toFixed(1)} ${y0.toFixed(1)} L ${jx.toFixed(1)} ${jy.toFixed(1)} L ${x1.toFixed(1)} ${y1.toFixed(1)}`;
}

/**
 * Build the crisp red striped tie vector group for the finance persona.
 * Local origin (0, 0) is right below the collar at the top of the torso.
 */
function buildFinanceTie(defs) {
  const clipId = "host-finance-tie-clip";
  const clip = createSvgEl("clipPath", { id: clipId });
  // Tapered tie blade polygon
  const bladePoints = "0,10 8,16 11,64 0,76 -11,64 -8,16";
  clip.appendChild(createSvgEl("polygon", { points: bladePoints }));
  defs.appendChild(clip);

  const tieGroup = createSvgEl("g", {
    id: "host-finance-tie",
    filter: "url(#host-stick-shadow)",
  });

  // Main red blade
  tieGroup.appendChild(
    createSvgEl("polygon", {
      points: bladePoints,
      fill: "#D92B2B",
      stroke: "#8F1818",
      "stroke-width": "1.2",
      "stroke-linejoin": "round",
    })
  );

  // Subtle gold & white diagonal stripes clipped to blade
  const stripesGroup = createSvgEl("g", { "clip-path": `url(#${clipId})` });
  for (let y = 12; y <= 76; y += 13) {
    stripesGroup.appendChild(
      createSvgEl("line", {
        x1: "-16",
        y1: String(y + 8),
        x2: "16",
        y2: String(y - 6),
        stroke: "#F5C451",
        "stroke-width": "2.4",
        opacity: "0.78",
      })
    );
    stripesGroup.appendChild(
      createSvgEl("line", {
        x1: "-16",
        y1: String(y + 13),
        x2: "16",
        y2: String(y - 1),
        stroke: "#FFFFFF",
        "stroke-width": "1.3",
        opacity: "0.62",
      })
    );
  }
  tieGroup.appendChild(stripesGroup);

  // Windsor knot at top
  tieGroup.appendChild(
    createSvgEl("polygon", {
      points: "-8,0 8,0 6,13 -6,13",
      fill: "#B91C1C",
      stroke: "#7F1D1D",
      "stroke-width": "1.2",
      "stroke-linejoin": "round",
    })
  );

  return tieGroup;
}

/**
 * Create and mount the animated v4 white-sticker engraving cutout host rig.
 */
export async function createHostRig(containerEl, persona = "quant") {
  const isPivot = typeof persona === "string" && persona.startsWith("pivot");
  const isFinance = persona === "finance" || persona === "pivot_finance";
  const safePersona = isPivot
    ? isFinance
      ? "pivot_finance"
      : "pivot_quant"
    : isFinance
      ? "finance"
      : "quant";

  let headSize = 420;
  let mouthY = 260;
  let mouthX0 = 140;
  let mouthX1 = 300;
  let neckXLocal = 210;
  let neckYLocal = 390;
  let headUpperUrl = null;
  let headJawUrl = null;

  if (!isPivot) {
    const basePath = `../assets/hosts/${safePersona}`;
    const [meta, upperUrl, jawUrl] = await Promise.all([
      fetchJson(`${basePath}/meta.json`),
      loadPngDataUrl(`${basePath}/head_upper.png`),
      loadPngDataUrl(`${basePath}/head_jaw.png`),
    ]);
    headSize = Number(meta.size) || 420;
    mouthY = Number(meta.mouth_y) || 260;
    mouthX0 = Number(meta.mouth_x0) || 140;
    mouthX1 = Number(meta.mouth_x1) || 300;
    neckXLocal = Number(meta.neck_x) || headSize * 0.5;
    neckYLocal = Number(meta.neck_y) || 390;
    headUpperUrl = upperUrl;
    headJawUrl = jawUrl;
  }

  containerEl.innerHTML = "";
  const svg = createSvgEl("svg", {
    id: "host-layer",
    viewBox: "0 0 1080 1920",
    width: "1080",
    height: "1920",
    role: "img",
    "aria-label": isPivot
      ? `${safePersona} animated pivot stickman host`
      : `${safePersona} animated engraving host`,
    "data-persona": safePersona,
    "data-host-style": isPivot ? "pivot" : "engraved",
    "data-floor-y": String(FLOOR_Y_DEFAULT),
  });
  svg.style.position = "absolute";
  svg.style.inset = "0";
  svg.style.width = "1080px";
  svg.style.height = "1920px";
  svg.style.overflow = "visible";

  const defs = createSvgEl("defs");

  const bodyShadow = createSvgEl("filter", {
    id: "host-stick-shadow",
    x: "-30%",
    y: "-30%",
    width: "160%",
    height: "160%",
  });
  bodyShadow.appendChild(
    createSvgEl("feDropShadow", {
      dx: "0",
      dy: "5",
      stdDeviation: "5.5",
      "flood-color": "#000000",
      "flood-opacity": "0.52",
    })
  );
  defs.appendChild(bodyShadow);

  const headShadow = createSvgEl("filter", {
    id: "host-head-shadow",
    x: "-25%",
    y: "-25%",
    width: "150%",
    height: "150%",
  });
  headShadow.appendChild(
    createSvgEl("feDropShadow", {
      dx: "0",
      dy: "10",
      stdDeviation: "9",
      "flood-color": "#000000",
      "flood-opacity": "0.50",
    })
  );
  defs.appendChild(headShadow);

  const tieGroup = isFinance ? buildFinanceTie(defs) : null;

  svg.appendChild(defs);

  const rootGroup = createSvgEl("g", { id: "host-rig-root" });

  // Subtle thin horizontal floor line + grounded shadow under feet (default y = 1480)
  const floorGroup = createSvgEl("g", { id: "host-floor" });
  const floorLine = createSvgEl("line", {
    id: "host-floor-line",
    x1: "88",
    y1: String(FLOOR_Y_DEFAULT),
    x2: "992",
    y2: String(FLOOR_Y_DEFAULT),
    stroke: "#FFFFFF",
    "stroke-width": "1.5",
    opacity: "0.22",
    "stroke-linecap": "round",
  });
  const footShadow = createSvgEl("ellipse", {
    cx: "240",
    cy: String(FLOOR_Y_DEFAULT + 2),
    rx: "58",
    ry: "8",
    fill: "#000000",
    opacity: "0.42",
  });
  floorGroup.appendChild(floorLine);
  floorGroup.appendChild(footShadow);
  rootGroup.appendChild(floorGroup);

  // Bold white stick-figure body layer (stroke-width: 10 * scale)
  const stickStrokeColor = "#FFFFFF";
  const bodyGroup = createSvgEl("g", {
    id: "host-stick-body",
    filter: "url(#host-stick-shadow)",
    fill: "none",
    stroke: stickStrokeColor,
    "stroke-width": "10",
    "stroke-linecap": "round",
    "stroke-linejoin": "round",
  });

  const backLegEl = createSvgEl("path", { opacity: "0.88" });
  const backFootEl = createSvgEl("path", { opacity: "0.88" });
  const frontLegEl = createSvgEl("path");
  const frontFootEl = createSvgEl("path");
  const torsoEl = createSvgEl("path");
  const backArmEl = createSvgEl("path", { opacity: "0.90" });
  const backHandEl = createSvgEl("circle", {
    r: "7.5",
    fill: stickStrokeColor,
    stroke: "none",
    opacity: "0.90",
  });
  const frontArmEl = createSvgEl("path");
  const frontHandEl = createSvgEl("circle", {
    r: "7.5",
    fill: stickStrokeColor,
    stroke: "none",
  });

  bodyGroup.appendChild(backLegEl);
  bodyGroup.appendChild(backFootEl);
  bodyGroup.appendChild(backArmEl);
  bodyGroup.appendChild(backHandEl);
  bodyGroup.appendChild(torsoEl);
  bodyGroup.appendChild(frontLegEl);
  bodyGroup.appendChild(frontFootEl);
  bodyGroup.appendChild(frontArmEl);
  bodyGroup.appendChild(frontHandEl);
  rootGroup.appendChild(bodyGroup);

  // Pivot Animator subtle joint pins (only in pivot mode)
  const pivotJointsGroup = isPivot
    ? createSvgEl("g", { id: "host-pivot-joints", opacity: "0.92" })
    : null;
  const pivotJointEls = {};
  if (pivotJointsGroup) {
    const pinFill = isFinance ? "#E6B84C" : "#38BDF8";
    for (const key of ["hip", "shoulder", "neck", "fElbow", "bElbow", "fKnee", "bKnee"]) {
      const dot = createSvgEl("circle", {
        r: key === "hip" ? "4.6" : "3.4",
        fill: key === "hip" ? "#F59E0B" : pinFill,
        stroke: "#0B0F17",
        "stroke-width": "1.2",
      });
      pivotJointEls[key] = dot;
      pivotJointsGroup.appendChild(dot);
    }
    rootGroup.appendChild(pivotJointsGroup);
  }

  // Refined matte-gold / warm-wood editorial professor pointer stick (toggled via pointerStick: true)
  const pointerStickGroup = createSvgEl("g", {
    id: "host-pointer-stick",
    filter: "url(#host-stick-shadow)",
    display: "none",
  });
  const pointerShaftEl = createSvgEl("polygon", {
    id: "host-pointer-shaft",
    fill: "#E6B84C",
    stroke: "#B38626",
    "stroke-width": "0.8",
    "stroke-linejoin": "round",
  });
  const pointerSpecularEl = createSvgEl("line", {
    id: "host-pointer-specular",
    stroke: "#FFF6D6",
    "stroke-width": "1.1",
    opacity: "0.58",
    "stroke-linecap": "round",
  });
  const pointerTipEl = createSvgEl("circle", {
    id: "host-pointer-tip",
    r: "4.5",
    fill: "#E6B84C",
    stroke: "#FFF6D6",
    "stroke-width": "1.0",
  });
  pointerStickGroup.appendChild(pointerShaftEl);
  pointerStickGroup.appendChild(pointerSpecularEl);
  pointerStickGroup.appendChild(pointerTipEl);
  rootGroup.appendChild(pointerStickGroup);

  // Red striped tie for finance persona (sits cleanly atop torso, below collar)
  if (tieGroup) {
    rootGroup.appendChild(tieGroup);
  }

  // Head layer: either classic Pivot Animator round stickman head or white-sticker engraving cutout
  const headOuterGroup = createSvgEl("g", {
    id: "host-head-outer",
    filter: "url(#host-head-shadow)",
  });

  let mouthInteriorRect = null;
  let jawGroup = null;
  let pivotSpeechArcs = null;

  if (isPivot) {
    // Classic Pivot Animator bold white round head (zero photo face)
    headOuterGroup.appendChild(
      createSvgEl("circle", {
        id: "host-pivot-head-circle",
        cx: "0",
        cy: "-46",
        r: "46",
        fill: "#FFFFFF",
        stroke: "#0B0F17",
        "stroke-width": "3.2",
      })
    );
    // Subtle specular highlight crescent for editorial polish
    headOuterGroup.appendChild(
      createSvgEl("path", {
        d: "M -24 -74 A 34 34 0 0 1 18 -74",
        fill: "none",
        stroke: isFinance ? "rgba(230, 184, 76, 0.35)" : "rgba(148, 163, 184, 0.35)",
        "stroke-width": "3.5",
        "stroke-linecap": "round",
      })
    );
    // Subtle animated speech-wave arcs beside head when speaking
    pivotSpeechArcs = createSvgEl("g", {
      id: "host-pivot-speech-arcs",
      fill: "none",
      stroke: isFinance ? "#E6B84C" : "#F0BE4F",
      "stroke-linecap": "round",
      opacity: "0",
    });
    pivotSpeechArcs.appendChild(
      createSvgEl("path", {
        d: "M 58 -58 A 20 20 0 0 1 58 -34",
        "stroke-width": "3.6",
      })
    );
    pivotSpeechArcs.appendChild(
      createSvgEl("path", {
        d: "M 70 -66 A 32 32 0 0 1 70 -26",
        "stroke-width": "3.0",
        opacity: "0.72",
      })
    );
    headOuterGroup.appendChild(pivotSpeechArcs);
  } else {
    // Dark mouth interior rect behind upper & jaw PNG cutouts (South Park flapping jaw)
    mouthInteriorRect = createSvgEl("rect", {
      id: "host-mouth-interior",
      x: String(mouthX0),
      y: String(mouthY - 3),
      width: String(Math.max(10, mouthX1 - mouthX0)),
      height: "6",
      rx: "3",
      fill: "#0B0D12",
      opacity: "0",
    });
    headOuterGroup.appendChild(mouthInteriorRect);

    // Stationary upper head PNG cutout
    const upperHeadImg = createSvgEl("image", {
      id: "host-head-upper",
      href: headUpperUrl,
      x: "0",
      y: "0",
      width: String(headSize),
      height: String(headSize),
      preserveAspectRatio: "xMidYMid meet",
    });
    headOuterGroup.appendChild(upperHeadImg);

    // Flapping jaw PNG cutout group (translated vertically by jawDrop)
    jawGroup = createSvgEl("g", {
      id: "host-head-jaw",
      transform: "translate(0, 0.00)",
    });
    const jawImg = createSvgEl("image", {
      href: headJawUrl,
      x: "0",
      y: "0",
      width: String(headSize),
      height: String(headSize),
      preserveAspectRatio: "xMidYMid meet",
    });
    jawGroup.appendChild(jawImg);
    headOuterGroup.appendChild(jawGroup);
  }

  rootGroup.appendChild(headOuterGroup);
  svg.appendChild(rootGroup);
  containerEl.appendChild(svg);

  /**
   * Deterministically update full host rig at time t (sec) and lipAmp [0, 1].
   */
  function update(rawState = {}, t = 0, lipAmp = 0) {
    const visible = rawState.visible !== false;
    rootGroup.setAttribute("display", visible ? "inline" : "none");
    if (!visible) return;

    const x = typeof rawState.x === "number" ? rawState.x : 240;
    const floorY =
      typeof rawState.y === "number" ? rawState.y : FLOOR_Y_DEFAULT;
    const scale = clamp(
      typeof rawState.scale === "number" ? rawState.scale : 1.0,
      0.35,
      1.8
    );
    const facing = (rawState.facing ?? 1) < 0 ? -1 : 1;
    const expression = EXPRESSIONS.includes(rawState.expression)
      ? rawState.expression
      : "neutral";
    const pointTarget =
      Array.isArray(rawState.pointTarget) && rawState.pointTarget.length >= 2
        ? rawState.pointTarget
        : null;
    const pointerStick = rawState.pointerStick === true;
    const walking = clamp(Number(rawState.walking) || 0, 0, 1);
    const amp = clamp(Number(lipAmp) || 0, 0, 1);

    svg.setAttribute("data-floor-y", floorY.toFixed(1));

    // Bold stick-figure stroke thickness & circular white hand dots
    const strokeW = (isPivot ? 14.5 : 10) * scale;
    const handR = (isPivot ? 9.0 : 7.5) * scale;
    bodyGroup.setAttribute("stroke-width", strokeW.toFixed(2));
    backHandEl.setAttribute("r", handR.toFixed(2));
    frontHandEl.setAttribute("r", handR.toFixed(2));

    // Floor & foot shadow positioning
    floorLine.setAttribute("y1", floorY.toFixed(1));
    floorLine.setAttribute("y2", floorY.toFixed(1));
    footShadow.setAttribute("cx", x.toFixed(1));
    footShadow.setAttribute("cy", (floorY + 2).toFixed(1));
    footShadow.setAttribute("rx", ((56 + walking * 12) * scale).toFixed(1));
    footShadow.setAttribute("ry", (7.5 * scale).toFixed(1));

    // Continuous idle breathing bob + walk bounce
    const breathBob = 3.0 * Math.sin(t * 2.8) * scale;
    const walkPhase = t * 8.5;
    const walkBounce =
      -Math.abs(Math.sin(walkPhase)) * 7.5 * walking * scale;

    // Expression posture bias
    const postureLeanX =
      expression === "shocked"
        ? -9 * facing * scale
        : expression === "thinking"
          ? -3 * facing * scale
          : expression === "smug"
            ? -5 * facing * scale
            : 3 * facing * scale;

    // Core skeleton proportions: legs ~125 * scale, torso ~145 * scale
    const thighLen = 64 * scale;
    const shinLen = 63 * scale;
    const legSpanStand = 125 * scale;
    const torsoLen = 145 * scale;

    const hipX = x + postureLeanX * 0.25;
    const hipY = floorY - legSpanStand + breathBob * 0.45 + walkBounce;
    const neckX = hipX + postureLeanX;
    const neckY = hipY - torsoLen + breathBob * 0.55;
    const shoulderX = hipX + postureLeanX * 0.86;
    const shoulderY = neckY + 20 * scale;

    // Clean slightly organic spine
    const spineMidX = (hipX + neckX) * 0.5 + facing * 4 * scale;
    const spineMidY = (hipY + neckY) * 0.5;
    torsoEl.setAttribute(
      "d",
      quadPath(hipX, hipY, spineMidX, spineMidY, neckX, neckY)
    );

    // Position red striped tie right below collar for finance persona
    if (tieGroup) {
      const spineAngleDeg =
        (Math.atan2(hipY - neckY, hipX - neckX) * 180) / Math.PI - 90;
      const tieX = neckX + facing * 2 * scale;
      const tieY = neckY + 8 * scale;
      tieGroup.setAttribute(
        "transform",
        `translate(${tieX.toFixed(1)}, ${tieY.toFixed(1)}) rotate(${(spineAngleDeg * 0.5).toFixed(2)}) scale(${scale.toFixed(4)})`
      );
    }

    // ---- Legs (planted stance resting cleanly on y = floorY, or walk cycle) ----
    const strideX = 34 * walking * scale;
    const stepLift = 18 * walking * scale;

    const standFrontFootX = x + facing * 24 * scale;
    const standBackFootX = x - facing * 22 * scale;

    const frontCycle = Math.sin(walkPhase);
    const backCycle = Math.sin(walkPhase + Math.PI);

    const frontFootX =
      standFrontFootX * (1 - walking) +
      (x + facing * strideX * frontCycle) * walking;
    const frontFootY =
      floorY - Math.max(0, Math.cos(walkPhase)) * stepLift;

    const backFootX =
      standBackFootX * (1 - walking) +
      (x + facing * strideX * backCycle) * walking;
    const backFootY =
      floorY - Math.max(0, Math.cos(walkPhase + Math.PI)) * stepLift;

    const kneeBendSign = -facing;
    const frontLegIK = solveTwoBoneIK(
      hipX,
      hipY,
      frontFootX,
      frontFootY,
      thighLen,
      shinLen,
      kneeBendSign
    );
    const backLegIK = solveTwoBoneIK(
      hipX,
      hipY,
      backFootX,
      backFootY,
      thighLen,
      shinLen,
      kneeBendSign
    );

    frontLegEl.setAttribute(
      "d",
      limbPath(
        hipX,
        hipY,
        frontLegIK.ex,
        frontLegIK.ey,
        frontLegIK.hx,
        frontLegIK.hy
      )
    );
    backLegEl.setAttribute(
      "d",
      limbPath(
        hipX,
        hipY,
        backLegIK.ex,
        backLegIK.ey,
        backLegIK.hx,
        backLegIK.hy
      )
    );

    // Directional feet stubs sitting cleanly on y = floorY
    const footStub = 16 * scale;
    frontFootEl.setAttribute(
      "d",
      `M ${frontLegIK.hx.toFixed(1)} ${frontLegIK.hy.toFixed(1)} L ${(frontLegIK.hx + facing * footStub).toFixed(1)} ${frontLegIK.hy.toFixed(1)}`
    );
    backFootEl.setAttribute(
      "d",
      `M ${backLegIK.hx.toFixed(1)} ${backLegIK.hy.toFixed(1)} L ${(backLegIK.hx + facing * footStub * 0.92).toFixed(1)} ${backLegIK.hy.toFixed(1)}`
    );

    // ---- Arms (2-segment IK ending in crisp white hand dots + optional matte-gold pointer stick) ----
    const upperArmLen = 74 * scale;
    const foreArmLen = 70 * scale;
    const talkPulse = Math.sin(t * 6.4) * amp;

    let fTargetX;
    let fTargetY;
    let fElbowX = shoulderX;
    let fElbowY = shoulderY;

    if (pointTarget) {
      const tx = Number(pointTarget[0]);
      const ty = Number(pointTarget[1]);
      const dx = tx - shoulderX;
      const dy = ty - shoulderY;
      const dist = Math.hypot(dx, dy);
      const maxReach = (upperArmLen + foreArmLen) * 0.95;
      const reach = Math.min(dist, maxReach);
      const ux = dist > 1e-4 ? dx / dist : facing;
      const uy = dist > 1e-4 ? dy / dist : -0.2;
      fTargetX = shoulderX + ux * reach;
      fTargetY = shoulderY + uy * reach;

      const armBend = dx >= 0 ? 1 : -1;
      const fArmIK = solveTwoBoneIK(
        shoulderX,
        shoulderY,
        fTargetX,
        fTargetY,
        upperArmLen,
        foreArmLen,
        armBend
      );
      frontArmEl.setAttribute(
        "d",
        limbPath(
          shoulderX,
          shoulderY,
          fArmIK.ex,
          fArmIK.ey,
          fArmIK.hx,
          fArmIK.hy
        )
      );
      fElbowX = fArmIK.ex;
      fElbowY = fArmIK.ey;
      frontHandEl.setAttribute("cx", fArmIK.hx.toFixed(1));
      frontHandEl.setAttribute("cy", fArmIK.hy.toFixed(1));

      if (pointerStick) {
        const pdx = tx - fArmIK.hx;
        const pdy = ty - fArmIK.hy;
        const pDist = Math.hypot(pdx, pdy);
        const pux = pDist > 1e-4 ? pdx / pDist : ux;
        const puy = pDist > 1e-4 ? pdy / pDist : uy;
        const stickLen = clamp(pDist - 40, 60 * scale, 280 * scale);

        const startX = fArmIK.hx + pux * (2 * scale);
        const startY = fArmIK.hy + puy * (2 * scale);
        const tipX = startX + pux * stickLen;
        const tipY = startY + puy * stickLen;

        const perpX = -puy;
        const perpY = pux;
        const baseHalf = 2.9 * scale;
        const tipHalf = 1.15 * scale;

        const pts = [
          `${(startX + perpX * baseHalf).toFixed(1)},${(startY + perpY * baseHalf).toFixed(1)}`,
          `${(tipX + perpX * tipHalf).toFixed(1)},${(tipY + perpY * tipHalf).toFixed(1)}`,
          `${(tipX - perpX * tipHalf).toFixed(1)},${(tipY - perpY * tipHalf).toFixed(1)}`,
          `${(startX - perpX * baseHalf).toFixed(1)},${(startY - perpY * baseHalf).toFixed(1)}`,
        ].join(" ");
        pointerShaftEl.setAttribute("points", pts);
        pointerShaftEl.setAttribute("stroke-width", (0.8 * scale).toFixed(2));

        pointerSpecularEl.setAttribute(
          "x1",
          (startX + perpX * baseHalf * 0.45).toFixed(1)
        );
        pointerSpecularEl.setAttribute(
          "y1",
          (startY + perpY * baseHalf * 0.45).toFixed(1)
        );
        pointerSpecularEl.setAttribute(
          "x2",
          (tipX + perpX * tipHalf * 0.45).toFixed(1)
        );
        pointerSpecularEl.setAttribute(
          "y2",
          (tipY + perpY * tipHalf * 0.45).toFixed(1)
        );
        pointerSpecularEl.setAttribute("stroke-width", (1.1 * scale).toFixed(2));

        pointerTipEl.setAttribute("cx", tipX.toFixed(1));
        pointerTipEl.setAttribute("cy", tipY.toFixed(1));
        pointerTipEl.setAttribute("r", (4.5 * scale).toFixed(2));
        pointerTipEl.setAttribute("stroke-width", (1.0 * scale).toFixed(2));
        pointerStickGroup.setAttribute("display", "inline");
      } else {
        pointerStickGroup.setAttribute("display", "none");
      }
    } else {
      pointerStickGroup.setAttribute("display", "none");
      if (expression === "thinking") {
        fTargetX = shoulderX + facing * 34 * scale;
        fTargetY = neckY - 8 * scale + Math.sin(t * 2.2) * 3 * scale;
      } else if (expression === "shocked") {
        fTargetX = shoulderX + facing * 66 * scale;
        fTargetY = shoulderY - 34 * scale + talkPulse * 8 * scale;
      } else if (expression === "money") {
        fTargetX = shoulderX + facing * 74 * scale;
        fTargetY = shoulderY + 12 * scale - Math.abs(talkPulse) * 18 * scale;
      } else if (walking > 0.1) {
        const armSwing = -frontCycle * 42 * walking * scale;
        fTargetX = shoulderX + facing * (18 * scale + armSwing);
        fTargetY = shoulderY + 96 * scale;
      } else {
        fTargetX =
          shoulderX + facing * (54 + amp * 26 + talkPulse * 8) * scale;
        fTargetY =
          shoulderY + (52 - amp * 34 + Math.cos(t * 3.1) * 5) * scale;
      }

      const fArmIK = solveTwoBoneIK(
        shoulderX,
        shoulderY,
        fTargetX,
        fTargetY,
        upperArmLen,
        foreArmLen,
        facing
      );
      frontArmEl.setAttribute(
        "d",
        limbPath(
          shoulderX,
          shoulderY,
          fArmIK.ex,
          fArmIK.ey,
          fArmIK.hx,
          fArmIK.hy
        )
      );
      fElbowX = fArmIK.ex;
      fElbowY = fArmIK.ey;
      frontHandEl.setAttribute("cx", fArmIK.hx.toFixed(1));
      frontHandEl.setAttribute("cy", fArmIK.hy.toFixed(1));
    }

    // Back / secondary arm
    let bTargetX;
    let bTargetY;
    if (expression === "smug") {
      bTargetX = hipX - facing * 10 * scale;
      bTargetY = hipY - 12 * scale;
    } else if (expression === "shocked") {
      bTargetX = shoulderX - facing * 64 * scale;
      bTargetY = shoulderY - 26 * scale - talkPulse * 6 * scale;
    } else if (walking > 0.1) {
      const armSwing = -backCycle * 42 * walking * scale;
      bTargetX = shoulderX + facing * (-16 * scale + armSwing);
      bTargetY = shoulderY + 110 * scale;
    } else {
      bTargetX =
        shoulderX - facing * (26 + Math.sin(t * 1.9) * 4) * scale;
      bTargetY =
        shoulderY + (114 - amp * 8 + Math.cos(t * 2.1) * 3) * scale;
    }

    const backArmBend = expression === "shocked" ? -facing : facing;
    const bArmIK = solveTwoBoneIK(
      shoulderX,
      shoulderY,
      bTargetX,
      bTargetY,
      upperArmLen,
      foreArmLen,
      backArmBend
    );
    backArmEl.setAttribute(
      "d",
      limbPath(
        shoulderX,
        shoulderY,
        bArmIK.ex,
        bArmIK.ey,
        bArmIK.hx,
        bArmIK.hy
      )
    );
    backHandEl.setAttribute("cx", bArmIK.hx.toFixed(1));
    backHandEl.setAttribute("cy", bArmIK.hy.toFixed(1));

    // Update Pivot Animator joint pins if active
    if (pivotJointsGroup) {
      const setPin = (key, px, py) => {
        const el = pivotJointEls[key];
        if (!el) return;
        el.setAttribute("cx", px.toFixed(1));
        el.setAttribute("cy", py.toFixed(1));
      };
      setPin("hip", hipX, hipY);
      setPin("shoulder", shoulderX, shoulderY);
      setPin("neck", neckX, neckY);
      setPin("fElbow", fElbowX, fElbowY);
      setPin("bElbow", bArmIK.ex, bArmIK.ey);
      setPin("fKnee", frontLegIK.ex, frontLegIK.ey);
      setPin("bKnee", backLegIK.ex, backLegIK.ey);
    }

    // ---- Head Transform & Talking Animation ----
    const exprTilt =
      expression === "thinking"
        ? -5.5
        : expression === "shocked"
          ? -4.5
          : expression === "smug"
            ? 3.5
            : expression === "money"
              ? 2.0
              : 0;
    const idleTilt = Math.sin(t * 1.45) * 1.3;
    const talkNod = Math.sin(t * 7.2) * amp * (isPivot ? 5.2 : 2.4);
    const totalHeadTilt = (exprTilt + idleTilt + talkNod) * facing;
    const talkLiftY = -amp * (isPivot ? 4.5 : 2.0) * scale;

    if (isPivot) {
      const pivotHeadTransform = [
        `translate(${neckX.toFixed(1)}, ${(neckY - 6 * scale + talkLiftY).toFixed(1)})`,
        `rotate(${totalHeadTilt.toFixed(2)})`,
        `scale(${(facing * scale).toFixed(4)}, ${scale.toFixed(4)})`,
      ].join(" ");
      headOuterGroup.setAttribute("transform", pivotHeadTransform);
      if (pivotSpeechArcs) {
        const arcOp = amp < 0.08 ? 0 : clamp((amp - 0.08) * 1.65, 0, 0.92);
        const arcScale = 0.92 + amp * 0.22;
        pivotSpeechArcs.setAttribute("opacity", arcOp.toFixed(3));
        pivotSpeechArcs.setAttribute("transform", `scale(${arcScale.toFixed(3)})`);
      }
    } else {
      const headScale = 0.62 * scale;
      const headTransform = [
        `translate(${neckX.toFixed(1)}, ${(neckY + talkLiftY).toFixed(1)})`,
        `rotate(${totalHeadTilt.toFixed(2)})`,
        `scale(${(facing * headScale).toFixed(4)}, ${headScale.toFixed(4)})`,
        `translate(${(-neckXLocal).toFixed(1)}, ${(-neckYLocal).toFixed(1)})`,
      ].join(" ");
      headOuterGroup.setAttribute("transform", headTransform);

      // ---- South Park / Canadian Flapping Black-Bar Jaw ----
      const jawDrop = amp < 0.06 ? 0.0 : amp * 24.0;
      jawGroup.setAttribute("transform", `translate(0, ${jawDrop.toFixed(2)})`);
      mouthInteriorRect.setAttribute("height", (jawDrop + 6).toFixed(2));
      mouthInteriorRect.setAttribute("opacity", jawDrop > 0 ? "1" : "0");
    }
  }

  return {
    persona: safePersona,
    svg,
    update,
  };
}
