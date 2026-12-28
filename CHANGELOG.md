# Changelog

All notable changes to this project are documented here.

## [1.1.0] - 2026-12-29

### Added

- DSH bundle manifest (`package.json` with `dsh.bundle`) and `cordis.patch.yml` insertion row.
- Zero-runtime-dependency Host plugin (`index.js`) that exposes the repository's `SKILL.md` through `ctx.skills.registerProvider`.
- Localized DSH bundle metadata (`locale/en.json`, `locale/zh.json`) and a 512×512 transparent plugin icon.
- Node contract test for the bundle manifest and skill provider; CI now runs it in a dedicated job.

### Changed

- `SKILL.md` metadata version bumped to `1.1.0`.
- README now documents installation as both an Agent Skill and a DSH plugin.

## [1.0.0] - 2026-12-28

### Added

- Initial public release of the `game-ui-image-text-redraw` Agent Skill.
- Pixel-first workflow: source triage, palette / stroke / size measurement, zone-specific text removal, supersampled redraw, readback checks, composite preview, and in-game verification notes.
- `scripts/directional_inpaint.py` for isophote-direction interpolation on thin glyphs.
- `scripts/render_layer.py` for supersampled outlined text layers and alpha compositing.
- Smoke tests, GitHub Actions CI, README and promotional assets.

### Notes

- TLG/XP3 codecs and game assets are not bundled. The workflow points to project-specific implementations and requires original backups and explicit installation steps.
