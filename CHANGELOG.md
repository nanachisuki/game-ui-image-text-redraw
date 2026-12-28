# Changelog

All notable changes to this project are documented here.

## [1.0.0] - 2026-12-28

### Added

- Initial public release of the `game-ui-image-text-redraw` Agent Skill.
- Pixel-first workflow: source triage, palette / stroke / size measurement, zone-specific text removal, supersampled redraw, readback checks, composite preview, and in-game verification notes.
- `scripts/directional_inpaint.py` for isophote-direction interpolation on thin glyphs.
- `scripts/render_layer.py` for supersampled outlined text layers and alpha compositing.
- Smoke tests, GitHub Actions CI, README and promotional assets.

### Notes

- TLG/XP3 codecs and game assets are not bundled. The workflow points to project-specific implementations and requires original backups and explicit installation steps.
