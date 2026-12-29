"""Playwright layout, theme, host rig, and geometry-audit tests for v4 stage."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import sync_playwright

from interview_videos.v4.renderer import (
    _launch_kwargs,
    _page_kwargs,
    _serve_v2_root,
    _stop_server,
    audit_frame_geometry,
)


def _synthetic_manifest(track: str = "coding", has_host: bool = False) -> dict[str, Any]:
    return {
        "slug": "test_layout_audit",
        "track": track,
        "badge": "TEST",
        "title": "Layout Audit",
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "duration": 2.0,
        "has_host": has_host,
        "host_persona": "quant",
        "cues": [
            {
                "id": "hook",
                "scene": "hook",
                "style": "hook",
                "start": 0.0,
                "speech_end": 1.8,
                "end": 2.0,
                "pause_duration": 0.2,
                "text": "Test cue.",
                "stage_state": {},
            }
        ],
        "lip_sync": [0.0] * 120,
        "sfx_events": [],
        "payload": {},
        "cover": {},
    }


def test_track_themes_and_utility_classes() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.on(
                    "console",
                    lambda msg: errors.append(msg.text) if msg.type == "error" else None,
                )
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                # Finance warm espresso theme
                page.evaluate("() => { document.body.dataset.track = 'finance'; }")
                fin = page.evaluate(
                    """() => {
                      const cs = getComputedStyle(document.body);
                      const after = getComputedStyle(document.querySelector('#backdrop'), '::after');
                      return {
                        bgEdge: cs.getPropertyValue('--bg-edge').trim().toUpperCase(),
                        bgGlow: cs.getPropertyValue('--bg-glow').trim().toUpperCase(),
                        accent: cs.getPropertyValue('--accent-primary').trim().toUpperCase(),
                        good: cs.getPropertyValue('--accent-good').trim().toUpperCase(),
                        afterShadow: after.boxShadow,
                      };
                    }"""
                )
                assert fin["bgEdge"] == "#2A1B13"
                assert fin["bgGlow"] == "#422B1E"
                assert fin["accent"] == "#E6B84C"
                assert fin["good"] == "#2FB86E"
                assert "90px" in fin["afterShadow"]

                # Quant deep slate-navy theme
                page.evaluate("() => { document.body.dataset.track = 'quant'; }")
                quant = page.evaluate(
                    """() => {
                      const cs = getComputedStyle(document.body);
                      return {
                        bgEdge: cs.getPropertyValue('--bg-edge').trim().toUpperCase(),
                        bgGlow: cs.getPropertyValue('--bg-glow').trim().toUpperCase(),
                        accent: cs.getPropertyValue('--accent-primary').trim().toUpperCase(),
                      };
                    }"""
                )
                assert quant["bgEdge"] == "#0B0F17"
                assert quant["bgGlow"] == "#141C2B"
                assert quant["accent"] == "#F0BE4F"

                # Coding pure OLED #000000 backdrop with zero radial glow & zero grain
                page.evaluate("() => { document.body.dataset.track = 'coding'; }")
                coding = page.evaluate(
                    """() => {
                      const cs = getComputedStyle(document.body);
                      const bd = getComputedStyle(document.querySelector('#backdrop'));
                      const before = getComputedStyle(document.querySelector('#backdrop'), '::before');
                      const after = getComputedStyle(document.querySelector('#backdrop'), '::after');
                      return {
                        bgEdge: cs.getPropertyValue('--bg-edge').trim().toUpperCase(),
                        bgGlow: cs.getPropertyValue('--bg-glow').trim().toUpperCase(),
                        backdropBgColor: bd.backgroundColor,
                        backdropBgImage: bd.backgroundImage,
                        beforeContent: before.content,
                        afterContent: after.content,
                      };
                    }"""
                )
                assert coding["bgEdge"] == "#000000"
                assert coding["bgGlow"] == "#000000"
                assert coding["backdropBgColor"] == "rgb(0, 0, 0)"
                assert coding["backdropBgImage"] == "none"
                assert coding["beforeContent"] == "none"
                assert coding["afterContent"] == "none"

                # v4 utility classes exist and style cleanly
                util = page.evaluate(
                    """() => {
                      const root = document.getElementById('scene-root');
                      root.innerHTML = `
                        <div id="u-gold" class="gold-card">Gold</div>
                        <div id="u-stamp" class="stamp-failed">FAILED</div>
                        <div id="u-code" class="code-card-v4">Code</div>
                      `;
                      return {
                        goldBg: getComputedStyle(document.getElementById('u-gold')).backgroundColor,
                        stampTransform: getComputedStyle(document.getElementById('u-stamp')).transform,
                        codeBg: getComputedStyle(document.getElementById('u-code')).backgroundColor,
                        codeRadius: getComputedStyle(document.getElementById('u-code')).borderRadius,
                      };
                    }"""
                )
                assert "18, 12, 8" in util["goldBg"]
                assert util["stampTransform"] != "none"
                assert util["codeBg"] == "rgb(11, 18, 27)"
                assert util["codeRadius"] == "18px"
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_host_rig_finance_and_quant_engraving_cutout() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.on(
                    "console",
                    lambda msg: errors.append(msg.text) if msg.type == "error" else None,
                )
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                # Test finance persona (red tie + floorY == 1480 + jaw drops on lipAmp = 0.9)
                fin_res = page.evaluate(
                    """async () => {
                      const { createHostRig } = await import('./host.js');
                      const container = document.getElementById('host-root');
                      const rig = await createHostRig(container, 'finance');
                      const initialFloorY = Number(document.getElementById('host-floor-line').getAttribute('y1'));

                      rig.update({ visible: true, x: 240, pointTarget: [640, 720], pointerStick: true }, 0.5, 0.0);
                      const closedTransform = document.getElementById('host-head-jaw').getAttribute('transform');
                      const closedTop = document.getElementById('host-head-jaw').getBoundingClientRect().top;
                      const closedMouthOpacity = document.getElementById('host-mouth-interior').getAttribute('opacity');
                      const stickEnabledDisplay = document.getElementById('host-pointer-stick')?.getAttribute('display');
                      const stickShaftFill = document.getElementById('host-pointer-shaft')?.getAttribute('fill');
                      const stickSpecularStroke = document.getElementById('host-pointer-specular')?.getAttribute('stroke');
                      const hasNeonBlur = Boolean(document.querySelector('#host-layer feGaussianBlur'));

                      rig.update({ visible: true, x: 240, pointTarget: [640, 720], pointerStick: false }, 0.5, 0.9);
                      const openTransform = document.getElementById('host-head-jaw').getAttribute('transform');
                      const openTop = document.getElementById('host-head-jaw').getBoundingClientRect().top;
                      const openMouthOpacity = document.getElementById('host-mouth-interior').getAttribute('opacity');
                      const stickDisabledDisplay = document.getElementById('host-pointer-stick')?.getAttribute('display');

                      return {
                        persona: rig.persona,
                        initialFloorY,
                        updatedFloorY: Number(document.getElementById('host-floor-line').getAttribute('y1')),
                        hasTie: Boolean(document.getElementById('host-finance-tie')),
                        stickEnabledDisplay,
                        stickDisabledDisplay,
                        stickShaftFill,
                        stickSpecularStroke,
                        hasNeonBlur,
                        upperHrefPrefix: (document.getElementById('host-head-upper').getAttribute('href') || '').slice(0, 22),
                        closedTransform,
                        openTransform,
                        jawDeltaPx: openTop - closedTop,
                        closedMouthOpacity,
                        openMouthOpacity,
                      };
                    }"""
                )
                assert fin_res["persona"] == "finance"
                assert fin_res["initialFloorY"] == 1480.0
                assert fin_res["updatedFloorY"] == 1480.0
                assert fin_res["hasTie"] is True
                assert fin_res["stickEnabledDisplay"] == "inline"
                assert fin_res["stickDisabledDisplay"] == "none"
                assert fin_res["stickShaftFill"] == "#E6B84C"
                assert fin_res["stickSpecularStroke"] == "#FFF6D6"
                assert fin_res["hasNeonBlur"] is False
                assert fin_res["upperHrefPrefix"] == "data:image/png;base64,"
                assert fin_res["closedTransform"] == "translate(0, 0.00)"
                assert fin_res["openTransform"] == "translate(0, 21.60)"
                assert fin_res["jawDeltaPx"] > 10.0
                assert fin_res["closedMouthOpacity"] == "0"
                assert fin_res["openMouthOpacity"] == "1"

                # Test quant persona (no finance tie + floorY == 1480 + jaw drops on lipAmp = 0.9)
                quant_res = page.evaluate(
                    """async () => {
                      const { createHostRig } = await import('./host.js');
                      const container = document.getElementById('host-root');
                      const rig = await createHostRig(container, 'quant');
                      rig.update({ visible: true, x: 240 }, 1.0, 0.0);
                      const closedJawTop = document.getElementById('host-head-jaw').getBoundingClientRect().top;
                      const closedUpperTop = document.getElementById('host-head-upper').getBoundingClientRect().top;
                      rig.update({ visible: true, x: 240 }, 1.0, 0.9);
                      const openJawTop = document.getElementById('host-head-jaw').getBoundingClientRect().top;
                      const openUpperTop = document.getElementById('host-head-upper').getBoundingClientRect().top;
                      return {
                        persona: rig.persona,
                        floorY: Number(document.getElementById('host-floor-line').getAttribute('y1')),
                        hasTie: Boolean(document.getElementById('host-finance-tie')),
                        openTransform: document.getElementById('host-head-jaw').getAttribute('transform'),
                        jawDeltaPx: openJawTop - closedJawTop,
                        relativeJawDropPx: (openJawTop - openUpperTop) - (closedJawTop - closedUpperTop),
                      };
                    }"""
                )
                assert quant_res["persona"] == "quant"
                assert quant_res["floorY"] == 1480.0
                assert quant_res["hasTie"] is False
                assert quant_res["openTransform"] == "translate(0, 21.60)"
                assert quant_res["jawDeltaPx"] > 6.0
                assert quant_res["relativeJawDropPx"] > 12.0
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_audit_frame_geometry_overlap_and_safe_zone(tmp_path: Path) -> None:
    manifest = _synthetic_manifest(track="coding", has_host=False)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    # 1. Intentional overlap inside safe bounds must be caught
    overlap_js = """() => {
      const root = document.getElementById('scene-root');
      root.innerHTML = `
        <div data-box="card-a" style="position:absolute;left:100px;top:240px;width:400px;height:200px;">A</div>
        <div data-box="card-b" style="position:absolute;left:300px;top:340px;width:400px;height:200px;">B</div>
      `;
    }"""
    res_overlap = audit_frame_geometry(
        manifest,
        manifest_path,
        sample_times=[0.5],
        post_render_js=overlap_js,
    )
    assert res_overlap["ok"] is False
    assert res_overlap["checked_frames"] == 1
    assert any(v["type"] == "overlap" and v["boxes"] == ["card-a", "card-b"] for v in res_overlap["violations"])

    # 2. Separated boxes inside safe bounds must pass
    clean_js = """() => {
      const root = document.getElementById('scene-root');
      root.innerHTML = `
        <div data-box="card-a" style="position:absolute;left:80px;top:200px;width:420px;height:220px;">A</div>
        <div data-box="card-b" style="position:absolute;left:80px;top:460px;width:420px;height:220px;">B</div>
      `;
    }"""
    res_clean = audit_frame_geometry(
        manifest,
        manifest_path,
        sample_times=[0.25, 1.0],
        post_render_js=clean_js,
    )
    assert res_clean["ok"] is True
    assert res_clean["violations"] == []
    assert res_clean["checked_frames"] == 2

    # 3. Safe-zone out-of-bounds box must be caught
    oob_js = """() => {
      const root = document.getElementById('scene-root');
      root.innerHTML = `
        <div data-box="too-low" style="position:absolute;left:80px;top:1380px;width:400px;height:200px;">Low</div>
      `;
    }"""
    res_oob = audit_frame_geometry(
        manifest,
        manifest_path,
        sample_times=[0.5],
        post_render_js=oob_js,
    )
    assert res_oob["ok"] is False
    assert any(v["type"] == "safe_zone" and v["box"] == "too-low" for v in res_oob["violations"])

    # 4. data-allow-overlap="true" suppresses pairwise overlap violation
    allowed_js = """() => {
      const root = document.getElementById('scene-root');
      root.innerHTML = `
        <div data-box="base" style="position:absolute;left:100px;top:240px;width:400px;height:200px;">Base</div>
        <div data-box="stamp" data-allow-overlap="true" style="position:absolute;left:220px;top:280px;width:240px;height:90px;">Stamp</div>
      `;
    }"""
    res_allowed = audit_frame_geometry(
        manifest,
        manifest_path,
        sample_times=[0.5],
        post_render_js=allowed_js,
    )
    assert res_allowed["ok"] is True
    assert res_allowed["violations"] == []


def test_quant_card_flip_symmetric_and_countdown_ring() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")
                res = page.evaluate(
                    """async () => {
                      const { renderCardPair } = await import('./components/quant_viz.js');
                      const { renderChoicePills, renderBinaryDecision } = await import('./components/editorial.js');
                      const cards = [
                        { value: 37, hiddenLabel: '?', revealed: true, badge: 'FLIPPED' },
                        { value: 71, hiddenLabel: '?', revealed: false },
                      ];
                      const html0 = renderCardPair({ cards, flipP: 0 });
                      const htmlMid = renderCardPair({ cards, flipP: 0.5 });
                      const html1 = renderCardPair({ cards, flipP: 1 });
                      const pillsHtml0 = renderChoicePills({ options: ['A', 'B'], inPause: true, pauseProgress: 0.08, pauseSeconds: 3 });
                      const pillsHtml1 = renderChoicePills({ options: ['A', 'B'], inPause: true, pauseProgress: 0.30, pauseSeconds: 3 });
                      const binHtml0 = renderBinaryDecision({ inPause: true, pauseProgress: 0.08, pauseSeconds: 3 });
                      const binHtml1 = renderBinaryDecision({ inPause: true, pauseProgress: 0.30, pauseSeconds: 3 });
                      const binHtmlOff = renderBinaryDecision({ inPause: false, pauseProgress: 0.08, pauseSeconds: 3 });

                      const inspectShake = (html) => {
                        const root = document.getElementById('scene-root');
                        root.innerHTML = html;
                        const nodes = Array.from(root.querySelectorAll('[data-pause-shake]'));
                        const ringSvg = root.querySelector('svg');
                        return {
                          states: nodes.map((n) => n.getAttribute('data-pause-shake')),
                          transforms: nodes.map((n) => n.style.transform || ''),
                          ringWidth: ringSvg ? Number(ringSvg.getAttribute('width')) : 0,
                          ringRadius: ringSvg ? Number(ringSvg.querySelector('circle')?.getAttribute('r')) : 0,
                        };
                      };

                      const pills0 = inspectShake(pillsHtml0);
                      const pills1 = inspectShake(pillsHtml1);
                      const bin0 = inspectShake(binHtml0);
                      const bin1 = inspectShake(binHtml1);
                      const binOff = inspectShake(binHtmlOff);

                      return {
                        html0HasFullWidth: html0.includes('scaleX(1.0000)'),
                        html0Hides37: !html0.includes('>37<'),
                        html0HidesBadge: !html0.includes('FLIPPED'),
                        htmlMidHasThicknessFloor: htmlMid.includes('scaleX(0.0600)'),
                        html1HasFullWidth: html1.includes('scaleX(1.0000)'),
                        html1Shows37: html1.includes('>37<'),
                        html1ShowsBadge: html1.includes('FLIPPED'),
                        pillsHasRing: pillsHtml0.includes('stroke-dashoffset') && pillsHtml0.includes('justify-content:center'),
                        binHasRing: binHtml0.includes('stroke-dashoffset') && binHtml0.includes('justify-content:center'),
                        pills0,
                        pills1,
                        bin0,
                        bin1,
                        binOff,
                      };
                    }"""
                )
                assert res["html0HasFullWidth"] is True
                assert res["html0Hides37"] is True
                assert res["html0HidesBadge"] is True
                assert res["htmlMidHasThicknessFloor"] is True
                assert res["html1HasFullWidth"] is True
                assert res["html1Shows37"] is True
                assert res["html1ShowsBadge"] is True
                assert res["pillsHasRing"] is True
                assert res["binHasRing"] is True
                # Enlarged 48px countdown ring (r=20)
                assert res["pills0"]["ringWidth"] == 48
                assert res["pills0"]["ringRadius"] == 20
                assert res["bin0"]["ringWidth"] == 48
                assert res["bin0"]["ringRadius"] == 20
                # Alternating option-box shake during inPause === true
                assert res["pills0"]["states"] == ["active", "idle"]
                assert "translateX(" in res["pills0"]["transforms"][0]
                assert "rotate(" in res["pills0"]["transforms"][0]
                assert "scale(" in res["pills0"]["transforms"][0]
                assert res["pills0"]["transforms"][1] == "none"
                assert res["pills1"]["states"] == ["idle", "active"]
                assert res["pills1"]["transforms"][0] == "none"
                assert "translateX(" in res["pills1"]["transforms"][1]
                assert res["bin0"]["states"] == ["active", "idle"]
                assert "translateX(" in res["bin0"]["transforms"][0]
                assert res["bin0"]["transforms"][1] == "none"
                assert res["bin1"]["states"] == ["idle", "active"]
                assert res["bin1"]["transforms"][0] == "none"
                assert "translateX(" in res["bin1"]["transforms"][1]
                assert res["binOff"]["states"] == ["idle", "idle"]
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_finance_waterfall_zero_ghost_and_live_morph() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderWaterfallBridge } = await import('./components/finance_viz.js');
                      const baseSteps = [
                        { label: 'Net Inc', value: -8, display: '-$8', kind: 'base', tone: 'bad', toValue: -6, toDisplay: '-$6' },
                        { label: 'Add D&A', value: 10, display: '+$10', kind: 'add', tone: 'good' },
                        { label: 'Cash', value: 2, display: '+$2', kind: 'total', tone: 'good', toValue: 4, toDisplay: '+$4', deltaTag: '40% TAX' },
                      ];

                      // 1. Unrevealed bars (itemRevealPs: [1, 0, 0]) must NOT render ghost bars or labels
                      const htmlPartial = renderWaterfallBridge({
                        id: 'wf-partial',
                        title: 'Cash Bridge',
                        steps: baseSteps,
                        itemRevealPs: [1, 0, 0],
                        x: 56, y: 380, width: 968, height: 420,
                      });
                      const root = document.getElementById('scene-root');
                      root.innerHTML = htmlPartial;
                      const partialText = root.textContent || '';
                      const partialZeroOpacityGroups = Array.from(root.querySelectorAll('g')).filter(
                        (g) => g.getAttribute('opacity') === '0'
                      ).length;

                      // 2. Native live morph: _morphP = 0 vs _morphP = 1 changes Cash bar geometry
                      const steps0 = baseSteps.map((s) => ({ ...s, _morphP: 0 }));
                      const steps1 = baseSteps.map((s) => ({ ...s, _morphP: 1 }));
                      root.innerHTML = renderWaterfallBridge({
                        id: 'wf-morph-0',
                        title: 'Cash Bridge',
                        steps: steps0,
                        itemRevealPs: [1, 1, 1],
                        x: 56, y: 380, width: 968, height: 420,
                      });
                      const cashRect0 = root.querySelector('g[data-step="2"] rect');
                      const cash0 = cashRect0 ? { y: Number(cashRect0.getAttribute('y') || 0), h: Number(cashRect0.getAttribute('height') || 0) } : { y: 0, h: 0 };

                      root.innerHTML = renderWaterfallBridge({
                        id: 'wf-morph-1',
                        title: 'Cash Bridge',
                        steps: steps1,
                        itemRevealPs: [1, 1, 1],
                        x: 56, y: 380, width: 968, height: 420,
                      });
                      const cashRect1 = root.querySelector('g[data-step="2"] rect');
                      const cash1 = cashRect1 ? { y: Number(cashRect1.getAttribute('y') || 0), h: Number(cashRect1.getAttribute('height') || 0) } : { y: 0, h: 0 };
                      const morphedText = root.textContent || '';

                      return {
                        partialHasNetInc: partialText.includes('-$8'),
                        partialHidesUnrevealedCash: !partialText.includes('+$2') && !partialText.includes('+$10'),
                        partialZeroOpacityGroups,
                        cash0,
                        cash1,
                        lastBarHeightChanged: Math.abs(cash1.h - cash0.h) > 5 && Math.abs(cash1.y - cash0.y) > 5,
                        morphedHasNewDisplay: morphedText.includes('+$4') && morphedText.includes('40% TAX'),
                      };
                    }"""
                )
                assert errors == []
                assert res["partialHasNetInc"] is True
                assert res["partialHidesUnrevealedCash"] is True
                assert res["lastBarHeightChanged"] is True
                assert res["morphedHasNewDisplay"] is True
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_quant_six_new_primitives_render_and_pass_geometry_audit(tmp_path: Path) -> None:
    manifest = _synthetic_manifest(track="quant", has_host=False)
    manifest_path = tmp_path / "manifest_quant6.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    # Render all 6 new Quant primitives one-by-one inside safe bounds and verify zero JS errors + clean geometry
    primitives_js = [
        """async () => {
          const { renderCoinGrid } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderCoinGrid({
            id: 'q-coin', rows: 2, cols: 5,
            coins: ['H','T','H','T','H','T','H','T','H','T'],
            flipP: 1, scoreboard: { host: 1, you: 3 }, simSummary: '1,000 games: You win 75.4%',
            x: 56, y: 340, width: 968, height: 420, enterP: 1, t: 1.0,
          });
        }""",
        """async () => {
          const { renderDistributionBars } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderDistributionBars({
            id: 'q-dist', title: '10-Coin Heads Distribution',
            labels: ['2','3','4','5','6','7','8'],
            values: [4.4, 11.7, 20.5, 24.6, 20.5, 11.7, 4.4],
            highlightIndices: [3], modeIndex: 3, callout: 'Peak = 24.6%',
            itemRevealPs: [1,1,1,1,1,1,1],
            x: 56, y: 340, width: 968, height: 420, enterP: 1,
          });
        }""",
        """async () => {
          const { renderDeckGrid } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderDeckGrid({
            id: 'q-deck', revealCount: 52, matchPairs: [[12, 13]], scoreLabel: 'Pair found!',
            x: 56, y: 320, width: 968, height: 480, enterP: 1, t: 1.0,
          });
        }""",
        """async () => {
          const { renderBankrollPaths } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderBankrollPaths({
            id: 'q-bankroll', title: '10,000 Players ($100 Start)',
            paths: [[100, 95, 80, 60, 20, 0], [100, 110, 90, 70, 40, 0], [100, 120, 130, 115, 105, 118]],
            startVal: 100, ruinVal: 0, drawP: 1, ruinStat: '93% hit zero',
            x: 56, y: 340, width: 968, height: 440, enterP: 1,
          });
        }""",
        """async () => {
          const { renderDiceRow } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderDiceRow({
            id: 'q-dice', dice: [2, 5, 2, 6],
            fractions: ['6/6', '5/6', '4/6', '3/6'],
            revealFractionsPs: [1, 1, 1, 1],
            matchIndices: [0, 2], scoreboard: { host: 1, you: 2 },
            morphToCount: 3, morphP: 0.5,
            x: 56, y: 340, width: 968, height: 400, enterP: 1, t: 1.0,
          });
        }""",
        """async () => {
          const { renderTurnSequence } = await import('./components/quant_viz.js');
          document.getElementById('scene-root').innerHTML = renderTurnSequence({
            id: 'q-turn',
            slots: [{ label: '1 ME', face: 'T' }, { label: '2 YOU', face: 'T' }, { label: '3 ME', face: '?' }],
            rows: [
              { coins: ['H'], outcome: 'Win', prob: '1/2', tone: 'good' },
              { coins: ['T', 'H'], outcome: 'Lose', prob: '1/4', tone: 'bad' },
              { coins: ['T', 'T'], outcome: 'Restart', prob: '1/4 P', tone: 'gold' },
            ],
            rowRevealPs: [1, 1, 1], biasPct: 50, morphBiasPct: 60, morphP: 0.5,
            x: 56, y: 320, width: 968, height: 460, enterP: 1, t: 1.0,
          });
        }""",
    ]
    for idx, js in enumerate(primitives_js):
        res = audit_frame_geometry(
            manifest,
            manifest_path,
            sample_times=[0.5],
            post_render_js=js,
        )
        assert res["ok"] is True, f"Quant primitive #{idx} failed geometry audit: {res['violations']}"
        assert res["violations"] == []


def test_quant_dice_row_multi_trial_shake_roll_and_score_sync() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderEpisodeScene } = await import('./directors.js');
                      const manifest = {
                        slug: 'test_dice_trials',
                        track: 'quant',
                        has_host: false,
                        cues: [
                          {
                            id: 'trial',
                            scene: 'trial',
                            start: 0.0,
                            speech_end: 4.0,
                            end: 4.5,
                            pause_duration: 0.5,
                            text: 'Roll one pair of fours. Roll two pair of twos.',
                            sub_beats: { roll1: 0.8, roll2: 2.4 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'dice-stage',
                                  type: 'dice_row',
                                  props: {
                                    dice: [1, 4, 2, 6],
                                    initialScoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 0 },
                                    trialDur: 0.78,
                                    trials: [
                                      {
                                        beat: 'roll1',
                                        dice: [4, 2, 4, 6],
                                        matchIndices: [0, 2],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 1 },
                                      },
                                      {
                                        beat: 'roll2',
                                        dice: [2, 5, 2, 1],
                                        matchIndices: [0, 2],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 2 },
                                      },
                                    ],
                                    x: 64, y: 365, width: 952, height: 460,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };

                      const sceneRoot = document.getElementById('scene-root');
                      const overlayRoot = document.getElementById('overlay-root');

                      const sample = (t, mode = 'video') => {
                        renderEpisodeScene('test_dice_trials', manifest, t, mode, null, { sceneRoot, overlayRoot, lipAmp: 0 });
                        const diceNodes = Array.from(sceneRoot.querySelectorAll('[data-die-idx]'));
                        const leftEl = sceneRoot.querySelector('[data-score-side="left"]');
                        const rightEl = sceneRoot.querySelector('[data-score-side="right"]');
                        return {
                          vals: diceNodes.map((n) => Number(n.getAttribute('data-die-val'))),
                          glows: diceNodes.map((n) => Number(n.getAttribute('data-match-glow'))),
                          transforms: diceNodes.map((n) => n.getAttribute('transform') || ''),
                          leftScore: leftEl ? Number(leftEl.textContent.trim()) : null,
                          rightScore: rightEl ? Number(rightEl.textContent.trim()) : null,
                          leftBump: leftEl ? Number(leftEl.getAttribute('data-bump-scale')) : null,
                          rightBump: rightEl ? Number(rightEl.getAttribute('data-bump-scale')) : null,
                        };
                      };

                      return {
                        beforeT0: sample(0.20),
                        midRoll1: sample(1.05),
                        landedRoll1: sample(1.48),
                        midRoll2: sample(2.65),
                        landedRoll2: sample(3.08),
                        cover: sample(0.0, 'cover'),
                      };
                    }"""
                )
                assert errors == []

                # Before Trial 0: neutral dice [1,4,2,6], 0—0, zero glow, no rotation
                assert res["beforeT0"]["vals"] == [1, 4, 2, 6]
                assert res["beforeT0"]["leftScore"] == 0
                assert res["beforeT0"]["rightScore"] == 0
                assert all(g == 0.0 for g in res["beforeT0"]["glows"])
                assert all("rotate(" not in tf for tf in res["beforeT0"]["transforms"])

                # Mid-Roll 1 (actionP ~ 0.32): active tumble rotation, 0—0, zero glow
                assert any("rotate(" in tf for tf in res["midRoll1"]["transforms"])
                assert res["midRoll1"]["leftScore"] == 0
                assert res["midRoll1"]["rightScore"] == 0
                assert all(g == 0.0 for g in res["midRoll1"]["glows"])

                # Post-landing Roll 1 (actionP ~ 0.87): landed [4,2,4,6], gold glow on 0&2, score 0—1 + right pop
                assert res["landedRoll1"]["vals"] == [4, 2, 4, 6]
                assert res["landedRoll1"]["glows"][0] > 0.3
                assert res["landedRoll1"]["glows"][2] > 0.3
                assert res["landedRoll1"]["glows"][1] == 0.0
                assert res["landedRoll1"]["glows"][3] == 0.0
                assert res["landedRoll1"]["leftScore"] == 0
                assert res["landedRoll1"]["rightScore"] == 1
                assert res["landedRoll1"]["leftBump"] == 1.0
                assert res["landedRoll1"]["rightBump"] > 1.05

                # Mid-Roll 2 (actionP ~ 0.32): active tumble, matchGlowP RESET to 0 (no Trial 1 bleed), score holds 0—1
                assert any("rotate(" in tf for tf in res["midRoll2"]["transforms"])
                assert all(g == 0.0 for g in res["midRoll2"]["glows"])
                assert res["midRoll2"]["leftScore"] == 0
                assert res["midRoll2"]["rightScore"] == 1

                # Post-landing Roll 2 (actionP ~ 0.87): landed [2,5,2,1], gold glow on 0&2, score 0—2 + right pop
                assert res["landedRoll2"]["vals"] == [2, 5, 2, 1]
                assert res["landedRoll2"]["glows"][0] > 0.3
                assert res["landedRoll2"]["glows"][2] > 0.3
                assert res["landedRoll2"]["leftScore"] == 0
                assert res["landedRoll2"]["rightScore"] == 2
                assert res["landedRoll2"]["leftBump"] == 1.0
                assert res["landedRoll2"]["rightBump"] > 1.05

                # Cover: final settled trial [2,5,2,1], 0—2, full glow 1.0
                assert res["cover"]["vals"] == [2, 5, 2, 1]
                assert res["cover"]["leftScore"] == 0
                assert res["cover"]["rightScore"] == 2
                assert res["cover"]["glows"][0] == 1.0
                assert res["cover"]["glows"][2] == 1.0
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_quant_coin_grid_multi_trial_toss_and_array_bars_trace_steps() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderEpisodeScene } = await import('./directors.js');
                      const sceneRoot = document.getElementById('scene-root');
                      const overlayRoot = document.getElementById('overlay-root');

                      // 1. Coin grid multi-trial toss + scoreboard pop
                      const coinManifest = {
                        slug: 'test_coin_trials',
                        track: 'quant',
                        has_host: false,
                        cues: [
                          {
                            id: 'trial',
                            scene: 'trial',
                            start: 0.0,
                            speech_end: 3.5,
                            end: 4.0,
                            pause_duration: 0.5,
                            text: 'Toss one. Toss two.',
                            sub_beats: { t1: 0.5, t2: 2.0 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'coin-stage',
                                  type: 'coin_grid',
                                  props: {
                                    rows: 1,
                                    cols: 4,
                                    coins: ['?', '?', '?', '?'],
                                    initialScoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 0 },
                                    trialDur: 0.78,
                                    trials: [
                                      {
                                        beat: 't1',
                                        coins: ['H', 'H', 'T', 'H'],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 1 },
                                      },
                                      {
                                        beat: 't2',
                                        coins: ['T', 'T', 'T', 'H'],
                                        scoreboard: { leftName: 'Host', leftScore: 1, rightName: 'You', rightScore: 1 },
                                      },
                                    ],
                                    x: 64, y: 380, width: 952, height: 420,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };

                      const sampleCoins = (t) => {
                        renderEpisodeScene('test_coin_trials', coinManifest, t, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                        const coins = Array.from(sceneRoot.querySelectorAll('[data-coin-idx]'));
                        const leftEl = sceneRoot.querySelector('[data-score-side="left"]');
                        const rightEl = sceneRoot.querySelector('[data-score-side="right"]');
                        return {
                          faces: coins.map((c) => c.getAttribute('data-coin-face')),
                          transforms: coins.map((c) => c.style.transform || ''),
                          leftScore: leftEl ? Number(leftEl.textContent.trim()) : null,
                          rightScore: rightEl ? Number(rightEl.textContent.trim()) : null,
                          leftBump: leftEl ? Number(leftEl.getAttribute('data-bump-scale')) : null,
                          rightBump: rightEl ? Number(rightEl.getAttribute('data-bump-scale')) : null,
                        };
                      };

                      const cBefore = sampleCoins(0.10);
                      const cMid1 = sampleCoins(0.76);
                      const cJustLanded1 = sampleCoins(0.5 + 0.74 * 0.78);
                      const cLand1 = sampleCoins(1.18);
                      const cLand2 = sampleCoins(2.68);

                      // 2. array_bars traceSteps resolver
                      const barsManifest = {
                        slug: 'test_bars_trace',
                        track: 'coding',
                        has_host: false,
                        cues: [
                          {
                            id: 'trace',
                            scene: 'trace',
                            start: 0.0,
                            speech_end: 3.0,
                            end: 3.2,
                            pause_duration: 0.2,
                            text: 'Step one then step two.',
                            sub_beats: { s1: 0.2, s2: 1.4 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'bars-stage',
                                  type: 'array_bars',
                                  props: {
                                    heights: [0, 2, 0, 2, 0],
                                    traceSteps: [
                                      { beat: 's1', leftIdx: 0, rightIdx: 4, trappedByCol: [0, 0, 0, 0, 0] },
                                      { beat: 's2', leftIdx: 2, rightIdx: 3, trappedByCol: [0, 0, 2, 0, 0] },
                                    ],
                                    x: 64, y: 425, width: 952, height: 470,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };

                      renderEpisodeScene('test_bars_trace', barsManifest, 0.5, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                      const htmlS1 = sceneRoot.innerHTML;
                      renderEpisodeScene('test_bars_trace', barsManifest, 1.8, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                      const htmlS2 = sceneRoot.innerHTML;

                      return {
                        cBefore,
                        cMid1,
                        cJustLanded1,
                        cLand1,
                        cLand2,
                        barsChangedBetweenSteps: htmlS1 !== htmlS2,
                      };
                    }"""
                )
                assert errors == []
                assert res["cBefore"]["faces"] == ["?", "?", "?", "?"]
                assert res["cBefore"]["leftScore"] == 0 and res["cBefore"]["rightScore"] == 0
                assert any("translateY(-" in tf for tf in res["cMid1"]["transforms"])
                # Immediately post-landing (actionP = 0.74): ALL coins already landed on true faces, score still 0-0
                assert res["cJustLanded1"]["faces"] == ["H", "H", "T", "H"]
                assert res["cJustLanded1"]["leftScore"] == 0 and res["cJustLanded1"]["rightScore"] == 0
                assert res["cLand1"]["faces"] == ["H", "H", "T", "H"]
                assert res["cLand1"]["leftScore"] == 0 and res["cLand1"]["rightScore"] == 1
                assert res["cLand1"]["rightBump"] > 1.05 and res["cLand1"]["leftBump"] == 1.0
                assert res["cLand2"]["faces"] == ["T", "T", "T", "H"]
                assert res["cLand2"]["leftScore"] == 1 and res["cLand2"]["rightScore"] == 1
                assert res["cLand2"]["leftBump"] > 1.05 and res["cLand2"]["rightBump"] == 1.0
                assert res["barsChangedBetweenSteps"] is True
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_quant_deck_grid_turn_sequence_and_three_trial_carryover(tmp_path: Path) -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderEpisodeScene } = await import('./directors.js');
                      const sceneRoot = document.getElementById('scene-root');
                      const overlayRoot = document.getElementById('overlay-root');

                      // 1. deck_grid multi-trial deal + post-landing pair glow + 3-trial carryover (omitted mid scoreboard)
                      const deckManifest = {
                        slug: 'test_deck_trials',
                        track: 'quant',
                        has_host: false,
                        cues: [
                          {
                            id: 'trial',
                            scene: 'trial',
                            start: 0.0,
                            speech_end: 5.0,
                            end: 5.5,
                            pause_duration: 0.5,
                            text: 'Deal one. Deal two tie. Deal three.',
                            sub_beats: { d1: 0.4, d2: 1.8, d3: 3.2 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'deck-stage',
                                  type: 'deck_grid',
                                  props: {
                                    initialScoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 0 },
                                    trialDur: 0.78,
                                    trials: [
                                      {
                                        beat: 'd1',
                                        matchPairs: [[4, 5]],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 1 },
                                        scoreLabel: 'Pair found!',
                                      },
                                      {
                                        beat: 'd2',
                                        matchPairs: [],
                                        scoreLabel: 'No pair',
                                      },
                                      {
                                        beat: 'd3',
                                        matchPairs: [[10, 11]],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 2 },
                                        scoreLabel: 'Second pair!',
                                      },
                                    ],
                                    x: 64, y: 380, width: 952, height: 480,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };

                      const sampleDeck = (t) => {
                        renderEpisodeScene('test_deck_trials', deckManifest, t, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                        const glowEl = sceneRoot.querySelector('[data-pair-glow]');
                        const leftEl = sceneRoot.querySelector('[data-score-side="left"]');
                        const rightEl = sceneRoot.querySelector('[data-score-side="right"]');
                        return {
                          hasPairGlow: Boolean(glowEl),
                          pairGlowVal: glowEl ? Number(glowEl.getAttribute('data-pair-glow')) : 0,
                          leftScore: leftEl ? Number(leftEl.textContent.trim()) : null,
                          rightScore: rightEl ? Number(rightEl.textContent.trim()) : null,
                          rightBump: rightEl ? Number(rightEl.getAttribute('data-bump-scale')) : null,
                        };
                      };

                      const deckMid1 = sampleDeck(0.65);
                      const deckLand1 = sampleDeck(1.08);
                      const deckMid3 = sampleDeck(3.45);
                      const deckLand3 = sampleDeck(3.88);

                      // 2. turn_sequence trials + turnBeats
                      const turnManifest = {
                        slug: 'test_turn_trials',
                        track: 'quant',
                        has_host: false,
                        cues: [
                          {
                            id: 'trial',
                            scene: 'trial',
                            start: 0.0,
                            speech_end: 3.5,
                            end: 4.0,
                            pause_duration: 0.5,
                            text: 'Turn trial one.',
                            sub_beats: { t1: 0.4, f1: 0.5, f2: 1.2, f3: 1.9 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'turn-stage',
                                  type: 'turn_sequence',
                                  props: {
                                    slots: [
                                      { turn: 1, player: 'ME', state: '?' },
                                      { turn: 2, player: 'YOU', state: '?' },
                                      { turn: 3, player: 'ME', state: '?' },
                                    ],
                                    initialScoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 0 },
                                    trialDur: 0.78,
                                    trials: [
                                      {
                                        beat: 't1',
                                        slots: [
                                          { turn: 1, player: 'ME', state: 'T' },
                                          { turn: 2, player: 'YOU', state: 'T' },
                                          { turn: 3, player: 'ME', state: 'H' },
                                        ],
                                        scoreboard: { leftName: 'Host', leftScore: 0, rightName: 'You', rightScore: 1 },
                                      },
                                    ],
                                    x: 64, y: 380, width: 952, height: 480,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };

                      const sampleTurn = (t) => {
                        renderEpisodeScene('test_turn_trials', turnManifest, t, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                        const coins = Array.from(sceneRoot.querySelectorAll('[data-mini-coin-face]'));
                        return {
                          // First 3 mini coins are the 3 slots (4th is bias badge)
                          slotFaces: coins.slice(0, 3).map((c) => c.getAttribute('data-mini-coin-face')),
                          slotTransforms: coins.slice(0, 3).map((c) => c.style.transform || ''),
                        };
                      };

                      const turnBefore = sampleTurn(0.10);
                      const turnJustLanded = sampleTurn(0.4 + 0.74 * 0.78);

                      return {
                        deckMid1,
                        deckLand1,
                        deckMid3,
                        deckLand3,
                        turnBefore,
                        turnJustLanded,
                      };
                    }"""
                )
                assert errors == []
                # deck_grid: no glow during deal, glow + score pop after landing, 3-trial carryover holds 0-1 (not 0-0!)
                assert res["deckMid1"]["hasPairGlow"] is False
                assert res["deckMid1"]["rightScore"] == 0
                assert res["deckLand1"]["hasPairGlow"] is True and res["deckLand1"]["pairGlowVal"] > 0.3
                assert res["deckLand1"]["rightScore"] == 1 and res["deckLand1"]["rightBump"] > 1.05
                assert res["deckMid3"]["hasPairGlow"] is False
                assert res["deckMid3"]["rightScore"] == 1
                assert res["deckLand3"]["hasPairGlow"] is True
                assert res["deckLand3"]["rightScore"] == 2 and res["deckLand3"]["rightBump"] > 1.05

                # turn_sequence: pre-trial all '?', by actionP = 0.74 all 3 slots landed cleanly on ['T', 'T', 'H']
                assert res["turnBefore"]["slotFaces"] == ["?", "?", "?"]
                assert res["turnJustLanded"]["slotFaces"] == ["T", "T", "H"]
                assert all(tf == "" for tf in res["turnJustLanded"]["slotTransforms"])
            finally:
                browser.close()
    finally:
        _stop_server(httpd)

    # Geometry audit on actual quant_four_dice_match_demo trial cue (zero overlaps / zero safe-zone violations)
    from interview_videos.v4.episodes.quant_four_dice_match_demo import EPISODE as dice_ep

    trial_cue = next(c for c in dice_ep.cues if c.id == "trial")
    trial_manifest = {
        "slug": dice_ep.slug,
        "track": dice_ep.track,
        "badge": dice_ep.badge,
        "title": dice_ep.title,
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "duration": 6.0,
        "has_host": dice_ep.has_host,
        "host_persona": dice_ep.host_persona,
        "cues": [
            {
                "id": trial_cue.id,
                "scene": trial_cue.scene,
                "style": trial_cue.style,
                "start": 0.0,
                "speech_end": 5.5,
                "end": 6.0,
                "pause_duration": 0.5,
                "text": trial_cue.text,
                "sub_beats": {"roll1": 1.0, "fours": 1.8, "roll2": 3.0, "twos": 3.8, "two_zero": 4.8},
                "stage_state": trial_cue.stage_state,
            }
        ],
        "lip_sync": [0.0] * 360,
        "sfx_events": [],
        "payload": dice_ep.payload,
        "cover": dice_ep.cover,
    }
    m_path = tmp_path / "manifest_dice_trial.json"
    m_path.write_text(json.dumps(trial_manifest), encoding="utf-8")
    geom = audit_frame_geometry(trial_manifest, m_path, sample_times=[0.2, 1.3, 1.9, 3.3, 3.9])
    assert geom["ok"] is True, f"quant_four_dice_match_demo trial cue geometry violations: {geom['violations']}"
    assert geom["violations"] == []


def test_coding_array_bars_realistic_water_waves_raindrops_and_rising_fill(tmp_path: Path) -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderArrayBarsSim, renderMatrixGridSim } = await import('./components/coding_viz.js');
                      const { renderEpisodeScene } = await import('./directors.js');
                      const sceneRoot = document.getElementById('scene-root');
                      const overlayRoot = document.getElementById('overlay-root');

                      // 1. Animated wave <path> + raindrops + rising stepP interpolation + +1 pop badge + sightlines
                      const heights = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1];
                      const prevTrapped = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];
                      const nextTrapped = [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0];

                      const sampleDirect = (opts) => {
                        sceneRoot.innerHTML = renderArrayBarsSim({
                          id: 'rain-test',
                          heights,
                          trappedByCol: nextTrapped,
                          prevTrappedByCol: prevTrapped,
                          leftIdx: 2,
                          rightIdx: 11,
                          leftMax: 1,
                          rightMax: 1,
                          x: 64,
                          y: 525,
                          width: 952,
                          height: 450,
                          enterP: 1,
                          ...opts,
                        });
                        const pool = sceneRoot.querySelector('path[data-water-pool="2"]');
                        const drops = sceneRoot.querySelectorAll('[data-raindrop]');
                        const pop = sceneRoot.querySelector('[data-water-pop="2"]');
                        const leftSight = sceneRoot.querySelector('[data-sightline="left"]');
                        const rightSight = sceneRoot.querySelector('[data-sightline="right"]');
                        return {
                          hasPool: Boolean(pool),
                          poolD: pool ? pool.getAttribute('d') : '',
                          poolH: pool ? Number(pool.getAttribute('data-water-height')) : 0,
                          dropCount: drops.length,
                          popText: pop ? (pop.textContent || '').trim() : '',
                          hasSightlines: Boolean(leftSight) && Boolean(rightSight),
                        };
                      };

                      const sMidT0 = sampleDirect({ stepP: 0.35, showRain: true, t: 0.0 });
                      const sMidT1 = sampleDirect({ stepP: 0.35, showRain: true, t: 0.45 });
                      const sHigh = sampleDirect({ stepP: 0.85, showRain: false, t: 0.45 });

                      // 2. directors.js traceSteps passes prevTrappedByCol and smooth stepP
                      const traceManifest = {
                        slug: 'test_rain_trace_stepp',
                        track: 'coding',
                        has_host: false,
                        cues: [
                          {
                            id: 'trace',
                            scene: 'trace',
                            start: 0.0,
                            speech_end: 3.0,
                            end: 3.2,
                            pause_duration: 0.2,
                            text: 'Fill column two.',
                            sub_beats: { s0: 0.0, s1: 1.0 },
                            stage_state: {
                              blocks: [
                                {
                                  id: 'array-bars',
                                  type: 'array_bars',
                                  props: {
                                    heights,
                                    traceSteps: [
                                      { beat: 's0', leftIdx: 1, rightIdx: 11, leftMax: 1, rightMax: 1, trappedByCol: prevTrapped },
                                      { beat: 's1', leftIdx: 2, rightIdx: 11, leftMax: 1, rightMax: 1, trappedByCol: nextTrapped },
                                    ],
                                    x: 64, y: 525, width: 952, height: 450,
                                  },
                                },
                              ],
                            },
                          },
                        ],
                      };
                      renderEpisodeScene('test_rain_trace_stepp', traceManifest, 1.12, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                      const traceEarlyH = Number(sceneRoot.querySelector('path[data-water-pool="2"]')?.getAttribute('data-water-height') || 0);
                      const traceEarlyPop = (sceneRoot.querySelector('[data-water-pop="2"]')?.textContent || '').trim();
                      renderEpisodeScene('test_rain_trace_stepp', traceManifest, 1.50, 'video', null, { sceneRoot, overlayRoot, lipAmp: 0 });
                      const traceFullH = Number(sceneRoot.querySelector('path[data-water-pool="2"]')?.getAttribute('data-water-height') || 0);

                      // 3. 2D matrix_grid wave cells animate smoothly
                      sceneRoot.innerHTML = renderMatrixGridSim({
                        id: 'wave-2d',
                        rows: 6,
                        cols: 6,
                        totalCount: 36,
                        cellStates: { '0': 'gold' },
                        ambientMode: 'wave',
                        x: 64, y: 525, width: 952, height: 450, enterP: 1, t: 0.0,
                      });
                      const waveCellT0 = sceneRoot.querySelector('[data-wave-cell="7"] path')?.getAttribute('d') || '';
                      sceneRoot.innerHTML = renderMatrixGridSim({
                        id: 'wave-2d',
                        rows: 6,
                        cols: 6,
                        totalCount: 36,
                        cellStates: { '0': 'gold' },
                        ambientMode: 'wave',
                        x: 64, y: 525, width: 952, height: 450, enterP: 1, t: 0.6,
                      });
                      const waveCellT1 = sceneRoot.querySelector('[data-wave-cell="7"] path')?.getAttribute('d') || '';

                      return {
                        sMidT0,
                        sMidT1,
                        sHigh,
                        traceEarlyH,
                        traceEarlyPop,
                        traceFullH,
                        waveCellAnimated: Boolean(waveCellT0) && waveCellT0 !== waveCellT1,
                      };
                    }"""
                )
                assert errors == []
                assert res["sMidT0"]["hasPool"] is True
                assert res["sMidT0"]["poolD"] != res["sMidT1"]["poolD"]
                assert res["sMidT0"]["dropCount"] >= 16
                assert res["sHigh"]["dropCount"] == 0
                assert 0.2 < res["sMidT0"]["poolH"] < res["sHigh"]["poolH"] <= 1.0
                assert res["sMidT0"]["popText"] == "+1"
                assert res["sMidT0"]["hasSightlines"] is True
                assert 0.15 < res["traceEarlyH"] < 0.98
                assert res["traceEarlyPop"] == "+1"
                assert res["traceFullH"] == 1.0
                assert res["waveCellAnimated"] is True
            finally:
                browser.close()
    finally:
        _stop_server(httpd)

    # Geometry audit on coding_trapping_rain_water_demo hook (showRain=True) + optimal_trace (traceSteps) + outro (2D wave)
    from interview_videos.v4.episodes.coding_trapping_rain_water_demo import EPISODE as rain_ep

    hook_cue = next(c for c in rain_ep.cues if c.id == "hook")
    trace_cue = next(c for c in rain_ep.cues if c.id == "optimal_trace")
    outro_cue = next(c for c in rain_ep.cues if c.id == "outro")
    rain_manifest = {
        "slug": rain_ep.slug,
        "track": rain_ep.track,
        "badge": rain_ep.badge,
        "title": rain_ep.title,
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "duration": 12.0,
        "has_host": rain_ep.has_host,
        "host_persona": rain_ep.host_persona,
        "cues": [
            {
                "id": hook_cue.id,
                "scene": hook_cue.scene,
                "style": hook_cue.style,
                "start": 0.0,
                "speech_end": 2.5,
                "end": 3.0,
                "pause_duration": 0.5,
                "text": hook_cue.text,
                "sub_beats": {"rain": 0.8, "bars": 1.6},
                "stage_state": hook_cue.stage_state,
            },
            {
                "id": trace_cue.id,
                "scene": trace_cue.scene,
                "style": trace_cue.style,
                "start": 3.0,
                "speech_end": 8.5,
                "end": 9.0,
                "pause_duration": 0.5,
                "text": trace_cue.text,
                "sub_beats": {"inward": 0.5, "two": 1.6, "basin": 3.2, "nine": 4.8},
                "stage_state": trace_cue.stage_state,
            },
            {
                "id": outro_cue.id,
                "scene": outro_cue.scene,
                "style": outro_cue.style,
                "start": 9.0,
                "speech_end": 11.5,
                "end": 12.0,
                "pause_duration": 0.5,
                "text": outro_cue.text,
                "sub_beats": {"grid": 0.6, "structure": 1.6},
                "stage_state": outro_cue.stage_state,
            },
        ],
        "lip_sync": [0.0] * 720,
        "sfx_events": [],
        "payload": rain_ep.payload,
        "cover": rain_ep.cover,
    }
    rm_path = tmp_path / "manifest_rain_water.json"
    rm_path.write_text(json.dumps(rain_manifest), encoding="utf-8")
    geom = audit_frame_geometry(rain_manifest, rm_path, sample_times=[0.4, 4.5, 6.2, 10.2])
    assert geom["ok"] is True, f"coding_trapping_rain_water_demo geometry violations: {geom['violations']}"
    assert geom["violations"] == []


def test_default_pivot_host_and_explicit_face_option() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                # Omitted host_persona defaults to faceless Pivot-man
                q_manifest = _synthetic_manifest(track="quant", has_host=True)
                q_manifest["host_persona"] = None
                page.evaluate("(m) => window.loadEpisode(m)", q_manifest)
                q_pivot = page.evaluate(
                    "() => Boolean(document.querySelector('#host-layer[data-persona=\"pivot_quant\"]') || document.querySelector('#host-root [data-persona=\"pivot_quant\"]') || !document.getElementById('host-head-upper'))"
                )
                assert q_pivot is True

                f_manifest = _synthetic_manifest(track="finance", has_host=True)
                f_manifest["host_persona"] = None
                page.evaluate("(m) => window.loadEpisode(m)", f_manifest)
                f_pivot = page.evaluate(
                    "() => !document.getElementById('host-head-upper')"
                )
                assert f_pivot is True

                # Explicit with-face option mounts illustrated face rig
                face_manifest = _synthetic_manifest(track="quant", has_host=True)
                face_manifest["host_persona"] = "quant"
                page.evaluate("(m) => window.loadEpisode(m)", face_manifest)
                has_face = page.evaluate(
                    "() => Boolean(document.getElementById('host-head-upper'))"
                )
                assert has_face is True
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_quant_turn_sequence_hero_scaling_and_playable_examples(tmp_path: Path) -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                res = page.evaluate(
                    """async () => {
                      const { renderTurnSequence } = await import('./components/quant_viz.js');
                      const root = document.getElementById('scene-root');

                      // Hero mode (!hasRows): large coins >= 100px, HEADS/TAILS micro-sublabel, EMPTY slot, WIN! & banner
                      root.innerHTML = renderTurnSequence({
                        id: 'turn-hero',
                        slots: [
                          { turn: 1, player: 'YOU', state: 'T' },
                          { turn: 2, player: 'ME', state: 'H', winner: true },
                          { turn: 3, player: 'YOU', state: '—', dim: true, arrow: true },
                        ],
                        actionP: 1.0,
                        matchGlowP: 1.0,
                        outcomeBanner: { text: 'TAILS, THEN HEADS → I WIN!', tone: 'warn' },
                        rows: [],
                        x: 64, y: 365, width: 952, height: 450,
                      });
                      const heroCoins = Array.from(root.querySelectorAll('[data-mini-coin-face]')).filter(
                        (el) => el.getBoundingClientRect().width >= 50
                      );
                      const heroWidths = heroCoins.map((el) => Math.round(el.getBoundingClientRect().width));
                      const heroFaces = heroCoins.map((el) => el.getAttribute('data-mini-coin-face'));
                      const heroText = root.textContent || '';

                      // Compact mode (hasRows): 66px header coins + rows
                      root.innerHTML = renderTurnSequence({
                        id: 'turn-rows',
                        slots: [
                          { turn: 1, player: 'YOU', state: 'T' },
                          { turn: 2, player: 'ME', state: 'T' },
                          { turn: 3, player: 'YOU', state: '?', arrow: true },
                        ],
                        rows: [
                          { tokens: ['H'], outcome: 'You win', equation: '1/2', tone: 'good' },
                        ],
                        x: 64, y: 365, width: 952, height: 470,
                      });
                      const compactCoins = Array.from(root.querySelectorAll('[data-mini-coin-face]')).filter(
                        (el) => el.getBoundingClientRect().width >= 55
                      );
                      const compactWidth = compactCoins.length ? Math.round(compactCoins[0].getBoundingClientRect().width) : 0;

                      return {
                        heroWidths,
                        heroFaces,
                        hasHeadsSublabel: heroText.includes('HEADS'),
                        hasTailsSublabel: heroText.includes('TAILS'),
                        hasWinBadge: heroText.includes('WIN!'),
                        hasBanner: heroText.includes('TAILS, THEN HEADS'),
                        compactWidth,
                      };
                    }"""
                )
                assert errors == []
                assert len(res["heroWidths"]) == 3
                assert all(w >= 100 for w in res["heroWidths"]), f"Expected hero coins >= 100px, got {res['heroWidths']}"
                assert res["heroFaces"] == ["T", "H", "EMPTY"]
                assert res["hasHeadsSublabel"] is True
                assert res["hasTailsSublabel"] is True
                assert res["hasWinBadge"] is True
                assert res["hasBanner"] is True
                assert res["compactWidth"] == 66
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_on_the_run_question_and_option_reveals() -> None:
    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")

                manifest = {
                    "slug": "test_on_the_run_reveals",
                    "track": "quant",
                    "badge": "TEST",
                    "title": "On The Run",
                    "fps": 60,
                    "width": 1080,
                    "height": 1920,
                    "duration": 4.0,
                    "has_host": False,
                    "host_persona": None,
                    "cues": [
                        {
                            "id": "question",
                            "scene": "question",
                            "style": "explain",
                            "start": 0.0,
                            "speech_end": 3.5,
                            "end": 4.0,
                            "pause_duration": 0.5,
                            "text": "Setup first. Now flip heads. What is your chance?",
                            "sub_beats": {"heads": 1.2, "chance": 2.4},
                            "stage_state": {
                                "blocks": [
                                    {
                                        "id": "qh",
                                        "type": "quant_header",
                                        "props": {
                                            "label": "Quant interview",
                                            "number": "#99",
                                            "subtitle": "First to flip Heads wins",
                                            "subtitleBeat": "heads",
                                        },
                                    },
                                    {
                                        "id": "cp",
                                        "type": "choice_pills",
                                        "props": {
                                            "prompt": "Your chance?",
                                            "promptBeat": "chance",
                                            "optionsBeat": "chance",
                                            "options": ["1/2", "2/3"],
                                            "x": 405, "y": 970, "width": 605,
                                        },
                                    },
                                    {
                                        "id": "bd",
                                        "type": "binary_decision",
                                        "props": {
                                            "leftLabel": "YES",
                                            "rightLabel": "NO",
                                            "optionsBeat": "chance",
                                            "x": 400, "y": 1160, "width": 610,
                                        },
                                    },
                                ]
                            },
                        }
                    ],
                    "lip_sync": [0.0] * 240,
                    "sfx_events": [],
                    "payload": {},
                    "cover": {},
                }

                page.evaluate("(m) => window.loadEpisode(m)", manifest)

                # t = 0.5s (before heads=1.2s and chance=2.4s): subtitle hidden, choice_pills & binary_decision hidden
                page.evaluate("() => window.renderAt(0.5, 'video')")
                early = page.evaluate(
                    """() => {
                      const qhSub = document.querySelector('[data-box="qh"] > div:last-child');
                      const cp = document.querySelector('[data-box="cp"]');
                      const bd = document.querySelector('[data-box="bd"]');
                      return {
                        subVis: getComputedStyle(qhSub).visibility,
                        cpVis: getComputedStyle(cp).visibility,
                        bdVis: getComputedStyle(bd).visibility,
                      };
                    }"""
                )
                assert early["subVis"] == "hidden"
                assert early["cpVis"] == "hidden"
                assert early["bdVis"] == "hidden"

                # t = 1.8s (after heads=1.2s, before chance=2.4s): subtitle visible, choices still hidden
                page.evaluate("() => window.renderAt(1.8, 'video')")
                mid = page.evaluate(
                    """() => {
                      const qhSub = document.querySelector('[data-box="qh"] > div:last-child');
                      const cp = document.querySelector('[data-box="cp"]');
                      const bd = document.querySelector('[data-box="bd"]');
                      return {
                        subVis: getComputedStyle(qhSub).visibility,
                        subOp: parseFloat(getComputedStyle(qhSub).opacity),
                        cpVis: getComputedStyle(cp).visibility,
                        bdVis: getComputedStyle(bd).visibility,
                      };
                    }"""
                )
                assert mid["subVis"] == "visible" and mid["subOp"] > 0.8
                assert mid["cpVis"] == "hidden"
                assert mid["bdVis"] == "hidden"

                # t = 3.2s (after chance=2.4s): all visible
                page.evaluate("() => window.renderAt(3.2, 'video')")
                late = page.evaluate(
                    """() => {
                      const cp = document.querySelector('[data-box="cp"]');
                      const bd = document.querySelector('[data-box="bd"]');
                      return {
                        cpVis: getComputedStyle(cp).visibility,
                        cpOp: parseFloat(getComputedStyle(cp).opacity),
                        bdVis: getComputedStyle(bd).visibility,
                        bdOp: parseFloat(getComputedStyle(bd).opacity),
                      };
                    }"""
                )
                assert late["cpVis"] == "visible" and late["cpOp"] > 0.9
                assert late["bdVis"] == "visible" and late["bdOp"] > 0.9
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_svg_text_overlap_audit_and_curve_chart_collision_resolution(tmp_path: Path) -> None:
    manifest = _synthetic_manifest(track="finance", has_host=False)
    manifest_path = tmp_path / "manifest_svg_audit.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    # 1. Synthetic overlapping SVG <text> must be flagged as svg_text_overlap
    bad_svg_js = """() => {
      const root = document.getElementById('scene-root');
      root.innerHTML = `
        <div data-box="bad-chart" style="position:absolute;left:64px;top:400px;width:952px;height:460px;">
          <svg width="952" height="460" viewBox="0 0 952 460">
            <text x="200" y="200" font-size="26" fill="#fff">Linear Bond</text>
            <text x="210" y="204" font-size="26" fill="#fff">Real Bond</text>
          </svg>
        </div>
      `;
    }"""
    bad_res = audit_frame_geometry(manifest, manifest_path, sample_times=[0.5], post_render_js=bad_svg_js)
    assert bad_res["ok"] is False
    assert any(v["type"] == "svg_text_overlap" for v in bad_res["violations"])

    # 2. Tight colliding curves in renderCurveChart must resolve with zero svg_text_overlap & zero svg_text_clip
    curve_manifest = _synthetic_manifest(track="finance", has_host=False)
    curve_manifest["cues"][0]["stage_state"] = {
        "blocks": [
            {
                "id": "tight-curve",
                "type": "curve_chart",
                "props": {
                    "title": "Tight Curves Collision Stress Test",
                    "xLabel": "Yield (%)",
                    "yLabel": "Price",
                    "curves": [
                        {
                            "label": "Linear (D=8)",
                            "tone": "warn",
                            "dashed": True,
                            "points": [
                                [1.0, 132.0],
                                {"x": 3.0, "y": 116.0, "label": "$116"},
                                {"x": 5.0, "y": 100.0, "label": "$100", "highlight": True},
                                {"x": 7.0, "y": 84.0, "label": "$84"},
                                [9.0, 74.0],
                            ],
                        },
                        {
                            "label": "Real Bond",
                            "tone": "gold",
                            "points": [
                                [1.0, 138.4],
                                {"x": 3.0, "y": 117.6, "label": "$117.6 (+17.6%)", "highlight": True},
                                {"x": 5.0, "y": 100.0, "highlight": True},
                                {"x": 7.0, "y": 85.6, "label": "$85.6 (-14.4%)", "highlight": True},
                                [9.0, 74.4],
                            ],
                        },
                    ],
                    "shockPoint": {
                        "curveIndex": 1,
                        "fromT": 0.5,
                        "toT": 0.75,
                        "deltaLabel": "+1.6% Edge",
                        "tone": "good",
                    },
                    "shockP": 1.0,
                    "drawP": 1.0,
                    "x": 64, "y": 420, "width": 952, "height": 470,
                },
            }
        ]
    }
    cm_path = tmp_path / "manifest_tight_curve.json"
    cm_path.write_text(json.dumps(curve_manifest), encoding="utf-8")
    curve_res = audit_frame_geometry(curve_manifest, cm_path, sample_times=[1.0])
    assert curve_res["ok"] is True, f"Curve chart SVG text violations: {curve_res['violations']}"


def test_leetcode_prominent_animated_complexity_cards(tmp_path: Path) -> None:
    manifest = {
        "slug": "test_complexity_cards",
        "track": "coding",
        "badge": "TEST",
        "title": "Complexity Cards",
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "duration": 3.0,
        "has_host": False,
        "host_persona": None,
        "cues": [
            {
                "id": "complexity",
                "scene": "complexity",
                "style": "explain",
                "start": 0.0,
                "speech_end": 2.5,
                "end": 3.0,
                "pause_duration": 0.5,
                "text": "Linear time and constant space.",
                "sub_beats": {"time": 0.8, "space": 1.6},
                "stage_state": {
                    "blocks": [
                        {
                            "id": "live-equation",
                            "type": "live_equation",
                            "props": {
                                "mode": "equation",
                                "equationTokens": ["7", "×", "min(8, 7)"],
                                "equationResult": "49",
                                "heroValue": "49",
                                "heroUnit": "maximum water area",
                                "timeText": "O(n)",
                                "spaceText": "O(1)",
                                "timeBeat": "time",
                                "spaceBeat": "space",
                                "timeSubtitle": "single pass",
                                "spaceSubtitle": "two pointers",
                                "x": 64, "y": 1005, "width": 952, "height": 265,
                            },
                        },
                        {
                            "id": "synced-caption",
                            "type": "synced_caption",
                            "props": {
                                "text": "Complexity: {alt:O(n) time} and {good:O(1) space.}",
                                "x": 64, "y": 1315, "width": 952, "height": 72,
                            },
                        },
                    ]
                },
            }
        ],
        "lip_sync": [0.0] * 180,
        "sfx_events": [],
        "payload": {},
        "cover": {},
    }
    m_path = tmp_path / "manifest_complexity.json"
    m_path.write_text(json.dumps(manifest), encoding="utf-8")

    # Geometry audit at t=2.4s (both cards revealed) must pass cleanly with zero overlap above synced_caption
    geom = audit_frame_geometry(manifest, m_path, sample_times=[0.3, 1.2, 2.4])
    assert geom["ok"] is True, f"Complexity cards geometry violations: {geom['violations']}"

    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")
                page.evaluate("(m) => window.loadEpisode(m)", manifest)

                # Before time beat (t=0.3s): both complexity cards hidden
                page.evaluate("() => window.renderAt(0.3, 'video')")
                t0 = page.evaluate(
                    """() => ({
                      tVis: getComputedStyle(document.querySelector('[data-complexity-card="time"]')).visibility,
                      sVis: getComputedStyle(document.querySelector('[data-complexity-card="space"]')).visibility,
                    })"""
                )
                assert t0["tVis"] == "hidden" and t0["sVis"] == "hidden"

                # Between time (0.8s) and space (1.6s): time visible, space hidden
                page.evaluate("() => window.renderAt(1.3, 'video')")
                t1 = page.evaluate(
                    """() => ({
                      tVis: getComputedStyle(document.querySelector('[data-complexity-card="time"]')).visibility,
                      sVis: getComputedStyle(document.querySelector('[data-complexity-card="space"]')).visibility,
                    })"""
                )
                assert t1["tVis"] == "visible" and t1["sVis"] == "hidden"

                # After space (t=2.4s): both visible and prominent
                page.evaluate("() => window.renderAt(2.4, 'video')")
                t2 = page.evaluate(
                    """() => {
                      const tEl = document.querySelector('[data-complexity-card="time"]');
                      const sEl = document.querySelector('[data-complexity-card="space"]');
                      return {
                        tVis: getComputedStyle(tEl).visibility,
                        sVis: getComputedStyle(sEl).visibility,
                        tH: Math.round(tEl.getBoundingClientRect().height),
                        sH: Math.round(sEl.getBoundingClientRect().height),
                      };
                    }"""
                )
                assert t2["tVis"] == "visible" and t2["sVis"] == "visible"
                assert t2["tH"] >= 80 and t2["sH"] >= 80
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)


def test_standalone_complexity_cards_and_glow_line_chart_zero_overlap(tmp_path: Path) -> None:
    # 1. Standalone complexity_cards primitive: hidden until timeBeat, staggered reveal, zero overlap
    cc_manifest = {
        "slug": "test_standalone_complexity_cards",
        "track": "coding",
        "badge": "TEST",
        "title": "Standalone Complexity Cards",
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "duration": 3.0,
        "has_host": False,
        "host_persona": None,
        "cues": [
            {
                "id": "complexity",
                "scene": "complexity",
                "style": "explain",
                "start": 0.0,
                "speech_end": 2.5,
                "end": 3.0,
                "pause_duration": 0.5,
                "text": "Linear time and constant space.",
                "sub_beats": {"time": 0.8, "space": 1.6},
                "stage_state": {
                    "blocks": [
                        {
                            "id": "cc-box",
                            "type": "complexity_cards",
                            "props": {
                                "title": "FINAL COMPLEXITY",
                                "timeText": "O(n)",
                                "spaceText": "O(1)",
                                "timeBeat": "time",
                                "spaceBeat": "space",
                                "timeSubtitle": "one pass",
                                "spaceSubtitle": "two pointers",
                                "x": 64, "y": 1005, "width": 952, "height": 265,
                            },
                        },
                        {
                            "id": "synced-caption",
                            "type": "synced_caption",
                            "props": {
                                "text": "O(n) time and O(1) space.",
                                "x": 64, "y": 1315, "width": 952, "height": 72,
                            },
                        },
                    ]
                },
            }
        ],
        "lip_sync": [0.0] * 180,
        "sfx_events": [],
        "payload": {},
        "cover": {},
    }
    cc_path = tmp_path / "manifest_standalone_cc.json"
    cc_path.write_text(json.dumps(cc_manifest), encoding="utf-8")
    cc_geom = audit_frame_geometry(cc_manifest, cc_path, sample_times=[0.3, 1.3, 2.4])
    assert cc_geom["ok"] is True, f"Standalone complexity_cards violations: {cc_geom['violations']}"

    httpd, port = _serve_v2_root()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(**_launch_kwargs())
            try:
                page = browser.new_page(**_page_kwargs())
                errors: list[str] = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(f"http://127.0.0.1:{port}/stage/index.html", wait_until="load")
                page.evaluate("(m) => window.loadEpisode(m)", cc_manifest)

                page.evaluate("() => window.renderAt(0.3, 'video')")
                outer_early = page.evaluate("() => getComputedStyle(document.querySelector('[data-box=\"cc-box\"]')).visibility")
                assert outer_early == "hidden"

                page.evaluate("() => window.renderAt(1.3, 'video')")
                mid = page.evaluate(
                    """() => ({
                      outer: getComputedStyle(document.querySelector('[data-box="cc-box"]')).visibility,
                      tVis: getComputedStyle(document.querySelector('[data-complexity-card="time"]')).visibility,
                      sVis: getComputedStyle(document.querySelector('[data-complexity-card="space"]')).visibility,
                    })"""
                )
                assert mid == {"outer": "visible", "tVis": "visible", "sVis": "hidden"}

                page.evaluate("() => window.renderAt(2.4, 'video')")
                late = page.evaluate(
                    """() => ({
                      tVis: getComputedStyle(document.querySelector('[data-complexity-card="time"]')).visibility,
                      sVis: getComputedStyle(document.querySelector('[data-complexity-card="space"]')).visibility,
                    })"""
                )
                assert late == {"tVis": "visible", "sVis": "visible"}
                assert errors == []
            finally:
                browser.close()
    finally:
        _stop_server(httpd)

    # 2. glow_line_chart regression: endLabel + name stacked pairs must never trigger svg_text_overlap
    gl_manifest = _synthetic_manifest(track="finance", has_host=False)
    gl_manifest["cues"][0]["stage_state"] = {
        "blocks": [
            {
                "id": "glow-capm",
                "type": "glow_line_chart",
                "props": {
                    "title": "1-Year Cumulative Return",
                    "baseline": 100,
                    "series": [
                        {"name": "stock", "endLabel": "+12%", "tone": "good", "values": [100, 104, 108, 112]},
                        {"name": "market", "endLabel": "+10%", "tone": "gold", "values": [100, 103, 107, 110]},
                    ],
                    "drawP": 1.0,
                    "x": 64, "y": 415, "width": 952, "height": 470,
                },
            }
        ]
    }
    gl_path = tmp_path / "manifest_glow_line.json"
    gl_path.write_text(json.dumps(gl_manifest), encoding="utf-8")
    gl_geom = audit_frame_geometry(gl_manifest, gl_path, sample_times=[1.0])
    assert gl_geom["ok"] is True, f"glow_line_chart SVG text violations: {gl_geom['violations']}"

