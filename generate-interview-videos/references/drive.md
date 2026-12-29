# Deliver Approved Videos to Google Drive

1. Confirm **every video and its companion copy** (`caption.txt`, `youtube.txt`) has explicit user approval (`"approved"`, `"looks good"`, or `"ship it"`).
2. Ask the user for the destination Google Drive folder name, path, or link only once approval is complete.
3. Prefer a connected Google Drive upload tool if available; otherwise use an already configured `rclone` remote on the host machine.
4. Upload **only** the approved deliverable files per episode:
   - `demo.mp4`
   - `cover.jpg`
   - `qa_sheet.jpg`
   - `storyboard.md`
   - `caption.txt`
   - `youtube.txt`
   Never upload `.wav` caches, `.cache/`, credentials, OAuth tokens, or bundled fonts.
5. For multi-track hub batches (`generate-interview-videos`), place each track inside its subfolder:
   - Quant -> `<parent>/quant`
   - Finance -> `<parent>/finance`
   - LeetCode -> `<parent>/leetcode`

## Portable upload using `rclone`

```bash
# Discover configured remote names (never expose tokens)
rclone listremotes

# Resolve a bare folder name (require one exact match; never create folders without agreement)
rclone lsjson <remote>: --dirs-only --recursive

# Upload immutably and verify checksums
rclone copy "/path/to/staging" "<remote>:<confirmed/folder>" --immutable --checksum
rclone check "/path/to/staging" "<remote>:<confirmed/folder>" --one-way
```

Leave all local deliverables in place and report the destination path and verified file count.
