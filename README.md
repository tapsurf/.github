# TapSurf organisation profile

GitHub shows `profile/README.md` on the organisation page when this repository is named `.github` and is public.

## Updating

- **Copy:** edit `profile/README.md`.
- **Graphics:** edit `tools/build_assets.py`, then from the repository root run
  `pip install fonttools brotli`, `npm i @fontsource/montserrat@5` and `python3 tools/build_assets.py`.
  Do not commit `node_modules`.
- **Product names or descriptions:** update both `PRODUCTS` in the script and the list in the profile.
- **Logos:** replace the files in `profile/assets/logos` only with approved artwork, then rebuild.

## Before publishing

Preview in GitHub light and dark modes and on a phone. Confirm that animations play.
