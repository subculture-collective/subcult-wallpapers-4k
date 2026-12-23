# SUBCULT wallpapers 4K

Twenty-five SUBCULT desktop wallpapers at 3840×2400 (16:10), numbered in rotation order. `01-acid-negative-space.png` is the default.

## How they were made

1. **Generation (2026-11-05).** Each image was generated with Codex's built-in image tool on the Linux workstation, in the `subcult-wallpapers-2026-11-05` project, rounds 3 to 7. Each brief came with one reference image that set the style, materials and recurring characters, not the composition. The originals are 1586×992.
   - [PROMPTS.md](PROMPTS.md) has every brief, word for word.
   - [prompts/prompts.json](prompts/prompts.json) has the same briefs with titles, styles, rounds, source ids, the reference image for each, and the SHA-256 of each 1586×992 original.
   - Each original's hash matches the matching file in the Linux workstation's `subcult-minimal` Omarchy theme, which held 109 images (checked 2026-12-06).
2. **Upscaling (2026-11-07).** 25 of the 109 were picked across the styles and upscaled on the Linux workstation:
   - Real-ESRGAN `realesrgan-x4plus` (ncnn-vulkan) at 4×;
   - then an ImageMagick Lanczos resize to exactly 3840×2400;
   - saved as 8-bit PNG with metadata stripped.
   The selection is recorded in subarchy's ADR 0038, Wallpaper.
3. **Edits.** `17-ova-window-shift.png` was corrected on 2026-12-06: the figure had two right arms, and the one draped over the bench was removed (#1).
   - Gemini's image tool edited a full-resolution crop.
   - The edit was blended back over the arm area only; every other pixel is the original upscale.
   - The edit prompt is under `edits` in `prompts/prompts.json`, and the blend script is [edits/17-ova-window-shift/blend.py](edits/17-ova-window-shift/blend.py). The unedited upscale is in the history before #1.

## What else is here

- [generation/](generation) is the whole generation project, copied unchanged except that absolute home paths in its JSON files were made relative (or `~/`). It holds rounds 1 to 7: every brief, manifest and per-image result record, the review notes and galleries, and all 109 generated 1586×992 images, including the 84 that were not upscaled. Start with [generation/STYLE-INDEX.md](generation/STYLE-INDEX.md).
  - The reference image and original for each 4K wallpaper are linked from `prompts/prompts.json` (`reference.file`, `original.file`); all 50 match their recorded SHA-256.
  - [generation/round-2/references](generation/round-2/references) has the Canva character sheets and portraits used in round 2. They are the previews Canva's connector returned, not full-resolution exports.
- [studio-brand/](studio-brand) has the seven 2560×1440 Studio brand wallpapers that shared the `subcult-minimal` theme with the generated images. Round 1 used `5-subcult-acid.png` as an edit target.
- [inputs/spool.png](inputs/spool.png) is the Spool sprite sheet from the `onnwee.spool` Omarchy plugin, the identity reference for Spool in rounds 1 and 2.
- The SUBCULT and project logos that some briefs used as references are not copied here; they live in the subcult-tv repository under `studio/brands/<project>/logos/`.

## License

GPL-3.0; see [LICENSE](LICENSE).
