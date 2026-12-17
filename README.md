# BLACKED UNIVERSE — Phase 1: Foundation
Status: audited source trees; architecture and migration checkpoint. No website or image binary has been deployed by this package.

## Source repos
- Big-project-: existing integration baseline (remote image references, art, fashion, creator)
- Art-: curated fine-art archive
- Art-v2-: studio, pose/museum references and seasonal campaigns
- New-product-: gallery and creative studio; selected product/editorial assets
- Game-: product catalogue and standalone original game experiences
- New-show-: standalone original reality-game modes
- Riz-: Svelte/TypeScript character and story studio

## Target
New repository: shaileshkumar7y-max/BLACKED-UNIVERSE (public repository created).
Preserve all seven repositories, and create a new platform instead of replacing them.

## Asset strategy
asset-inventory.json lists each of the 248 image files in the seven recursive Git trees including Git blob SHA, size and source path. 190 distinct blob hashes; 58 redundant copies. Identical Git blob hashes identify exact binary duplicates, not near-duplicates. SVG/icons count as image files. Externally linked URLs are NOT included in these numbers.
Every asset starts pending review. Review visual content, licensing, consent and provenance before approving any for release. Keep rejected or unverified assets out of public builds. Preserve approved source attribution and captions. Retain references to duplicate source paths while storing only one asset binary per hash. Avoid copying entire repositories or image sets blindly.
The import utility works only with user-provided local source clones and an explicit approved SHA list; checks Git blob SHA256-independent SHA1 identity, byte size and source path, and copies into a content-addressed destination. No network calls.
Run inventory verification: python3 validate.py
Run import after manual review: python3 import_approved.py --sources /path/to/clones --approved approved.json --destination /path/to/new-app/public/assets
approved.json must be an array of approved blob SHA strings; it is intentionally empty.

## Architecture
Svelte + TypeScript + Vite, static route-compatible build for GitHub Pages first.
Separate feature modules (fashion/catalog, artwork, original games, character stories, creative lab, wellness education), shared navigation, one design system, and shared local storage repository with versioned migration.
Routes: /, /shop, /art, /play, /show, /characters, /create, /wellness, /profile, /admin.
Use hash routing or static route fallback for GitHub Pages; validate deep links and assets under the repository base URL. Keep relative links and lazy-loaded local media.
Use local-only storage for first release; later move authenticated data, moderation, commerce and AI provider calls to a properly configured backend. No secret keys in client code or Git.
Store public catalogue data separately from personal, wellness or conversational information. Keep sensitive wellness data private by default. Use safe fictional character/story and original game experiences.

## Phase 1 acceptance
- Seven source repositories inventoried on main; no truncated trees.
- Unique and duplicate asset counts reconciled.
- Content/rights approval gate defined; no unreviewed assets uploaded.
- Target architecture, phase roadmap and validation scripts documented.
- No modification to existing repositories.

## Known limitations
No actual image binaries included, downloaded or reviewed visually. External links and runtime features have not been tested. Repository creation and deployment remain pending.
