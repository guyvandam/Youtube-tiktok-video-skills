"""Command line for Interview Videos v4: verify, preview, audit frames, and render."""

from __future__ import annotations

import argparse
import time
import webbrowser

from interview_videos.v4.episodes import EPISODES, get_episode
from interview_videos.v4.verify import verify_episode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m interview_videos.v4.cli",
        description="Verify, preview, audit, and render Interview Videos v4 episodes.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify", help="Run the independent episode verifiers")
    verify.add_argument("slug", nargs="?", default="all", help="Episode slug or 'all'")

    preview = sub.add_parser("preview", help="Build assets and serve the interactive stage")
    preview.add_argument("slug", help="Episode slug")
    preview.add_argument("--open", action="store_true", help="Open the preview URL in a browser")
    preview.add_argument("--fps", type=int, default=60)
    preview.add_argument("--provider", default="kokoro")
    preview.add_argument("--voice", default=None, help="Voice id (provider default if omitted)")

    audit = sub.add_parser("audit-frames", help="Write cover.jpg and a 3x3 qa_sheet.jpg")
    audit.add_argument("slug", help="Episode slug or 'all'")
    audit.add_argument("--safe-zones", action="store_true", help="Draw the safe-zone overlay")
    audit.add_argument("--fps", type=int, default=60)
    audit.add_argument("--provider", default="kokoro")
    audit.add_argument("--voice", default=None)

    render = sub.add_parser("render", help="Build assets and encode demo.mp4")
    render.add_argument("slug", help="Episode slug or 'all'")
    render.add_argument("--fps", type=int, default=60)
    render.add_argument("--workers", type=int, default=4)
    render.add_argument("--provider", default="kokoro")
    render.add_argument("--voice", default=None)

    return parser


def _slugs(spec: str) -> list[str]:
    if spec == "all":
        return list(EPISODES)
    get_episode(spec)
    return [spec]


def _voice(args: argparse.Namespace) -> str:
    if getattr(args, "voice", None):
        return str(args.voice)
    from interview_videos.v4.voice import DEFAULT_VOICE

    return DEFAULT_VOICE


def _cmd_verify(args: argparse.Namespace) -> int:
    failed = False
    for slug in _slugs(args.slug):
        report = verify_episode(slug)
        if not report.get("ok"):
            print(f"FAIL  {slug}  {report}", flush=True)
            failed = True
            continue
        print(f"OK    {slug}  answer={report.get('answer')}", flush=True)
    return 1 if failed else 0


def _cmd_preview(args: argparse.Namespace) -> int:
    if args.slug == "all":
        raise SystemExit("preview accepts one episode slug, not 'all'")
    from interview_videos.v4.renderer import _serve_v2_root, _stop_server, build_episode_assets

    get_episode(args.slug)
    build_episode_assets(
        args.slug,
        fps=args.fps,
        voice=_voice(args),
        provider=args.provider,
    )
    httpd, port = _serve_v2_root()
    url = (
        f"http://127.0.0.1:{port}/stage/index.html"
        f"?preview=1&manifest=/output/{args.slug}/manifest.json"
    )
    print(url, flush=True)
    print("Serving interview_videos/v4 — press Ctrl+C to stop.", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
    finally:
        _stop_server(httpd)
    return 0


def _cmd_audit(args: argparse.Namespace) -> int:
    from interview_videos.v4.renderer import build_episode_assets, render_qa_sheet

    for slug in _slugs(args.slug):
        manifest, _audio, manifest_path = build_episode_assets(
            slug,
            fps=args.fps,
            voice=_voice(args),
            provider=args.provider,
        )
        qa_path, cover_path = render_qa_sheet(
            manifest,
            manifest_path,
            manifest_path.parent,
            safe_zones=bool(args.safe_zones),
        )
        print(f"{slug}  cover={cover_path}  qa_sheet={qa_path}", flush=True)
    return 0


def _print_render_result(result: dict) -> None:
    probe = result["probe"]
    print(f"rendered {result['slug']}", flush=True)
    for key in ("video", "audio", "cover", "qa_sheet", "manifest", "storyboard"):
        print(f"  {key}: {result[key]}", flush=True)
    print(
        "  probe: "
        f"{probe['width']}x{probe['height']} {probe['fps']:.3f}fps "
        f"{probe['vcodec']}/{probe['acodec']} {probe['pix_fmt']} "
        f"{probe['duration']:.3f}s",
        flush=True,
    )


def _cmd_render(args: argparse.Namespace) -> int:
    from interview_videos.v4.renderer import render_episode

    for slug in _slugs(args.slug):
        result = render_episode(
            slug,
            fps=args.fps,
            workers=args.workers,
            voice=_voice(args),
            provider=args.provider,
        )
        _print_render_result(result)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "verify":
        return _cmd_verify(args)
    if args.command == "preview":
        return _cmd_preview(args)
    if args.command == "audit-frames":
        return _cmd_audit(args)
    if args.command == "render":
        return _cmd_render(args)
    parser.error(f"Unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
