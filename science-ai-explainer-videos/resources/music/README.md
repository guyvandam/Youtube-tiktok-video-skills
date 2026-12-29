# Background Music Reference Library (Short vs Long Separation)

All tracks in this folder are **100% original, royalty-free, procedural compositions** inspired by the warm, minimal, contemplative soundscape of 3Blue1Brown (no copyrighted tracks included).

## Format Separation (DO NOT Mix Up!)

| Folder / File | Format | Style & Runtime Behavior |
|---|---|---|
| `long/long_rhodes_chill_curious.mp3` | **LONG (16:9, 4–15+ min)** | `76 BPM`, `Eb major` — warm Fender Rhodes chords, slow cello/string pad, sparse floating celesta bells. Zero ear fatigue for long deep dives. |
| `long/long_felt_piano_study.mp3` | **LONG (16:9, 4–15+ min)** | `72 BPM`, `D major` — close-mic felt upright piano rolling arpeggios + soft pad. Blended into middle `dig` passages. |
| `short/short_minimal_pulse_curiosity.mp3` | **SHORT (9:16, 61–75 s)** | `86 BPM`, `C major` — muted Rhodes, hypnotic syncopated kalimba/marimba curiosity pulse, warm rounded bass pulse (`45–105 Hz`) for immediate scroll-stop momentum. |

## Important Rule for Agents
- **Do NOT loop a 36-second MP3 directly for a 5–15 minute video.**
- `studio_v3/music.py` (`build_musical_score(..., is_short=False/True)`) natively synthesizes a **continuous, non-repeating, beat-reactive score** for the exact duration of `beats.json` (shifting harmonies across `curious`, `tension`, and `resolve` beats, resting during `pause_after_s` breathing rooms, and applying a `0.75 s` pre-climax breath duck + swell):
  - **`--format long` (`is_short=False`)**: Automatically plays the **LONG** score (`76 BPM Eb major` Rhodes + pad + celesta + subtle felt-piano `dig` arpeggios).
  - **`--format short` (`is_short=True`)**: Automatically plays the **SHORT** score (`86 BPM C major` muted Rhodes + kalimba/marimba curiosity pulse + rounded bass + subtle pre-climax air riser).
- The MP3 files in `long/` and `short/` serve as **exact sonic references** showing the approved target sound for each format.
