# Working on hermes-advanced-docs (for coding agents)

What the project is and how it stays current: [README.md](README.md).
How to contribute: the [shared contributing guide](https://github.com/catduckgnaf/.github/blob/main/CONTRIBUTING.md).
What is open: [issues](https://github.com/catduckgnaf/hermes-advanced-docs/issues).

## The project in one paragraph

A VitePress site on GitHub Pages for eight Hermes Agent plugins. The plugin pages are copied from three source repos by `scripts/sync-docs.py`. The home page, the theme and the workflows are written here.

## Rules

- **Generated files:** never edit these by hand. Change the plugin's repo and let the sync bring it over.
  - `docs/advanced-*/` (pages and images)
  - `docs/public/synced/` (banners and home page screenshots)
  - `docs/.vitepress/generated/` (versions, page lists, upstream commits)
- **Hand-written files:** everything else. `docs/.vitepress/suite.json` lists the plugins and holds the home page's problem and answer for each.
- **No token:** the workflows use only the built-in `github.token`. Do not add a cross-repo token or a secret.
- **Merging:** work on a branch, open a PR, squash-merge it when `Build documentation` is green. No review is required. Leave `docs-sync/` PRs alone; they merge themselves.
- **Versions:** follow the [shared versioning rule](https://github.com/catduckgnaf/.github/blob/main/VERSIONING.md). Do not bump, tag or release unless asked.
- **Public text:** no secrets, private addresses or personal data. The maintainer is catduck.

## What the sync copies

| In the plugin's folder upstream | On the site |
|---|---|
| `README.md` | `/<plugin id>/` |
| `CHANGELOG.md` | `/<plugin id>/changelog` |
| `docs/**/*.md` | `/<plugin id>/guide/<name>`, lowercase, with `-` for anything else; a subfolder becomes part of the name |
| `name`, `label`, `version`, `requires_hermes` in `plugin.yaml` | page header, home page, sidebar |
| `assets/catalog-banner.png` | page header. Removed from the top of the README copy so it does not show twice |
| images the pages use | copied beside the page |

- New, renamed and removed files under `docs/` need no change here. The sidebar lists them by file name order and uses each file's first `# heading` as its title.
- A link to a file that is also on the site (relative, or a `github.com/.../blob/main/...` URL) becomes a site link. So does a link to a plugin's folder. Every other link into a repo becomes its GitHub URL.
- Markdown and HTML images and links both work. `#anchors` use GitHub's heading ids.
- `<placeholder>` outside code is escaped, so it shows as text. Front matter is dropped.
- `README.md`, `CHANGELOG.md` and `plugin.yaml` must exist, or the sync stops and files an issue.
- The root README of `hermes-advanced-plugins` is not copied. The home page does that job.

## Build and test

| Change | Command | Passes when |
|---|---|---|
| Sync script | `python3 -m unittest discover -s tests` | all tests pass |
| Sync script output | `python3 scripts/sync-docs.py --fetch recorded`, commit the result | the same command with `--check` says `NO DRIFT` |
| Anything on the site | `npm ci && npm run docs:build && python3 scripts/check-site.py` | 0 broken |
| Theme or home page | the above, then look at the home page and one plugin page at 320, 390, 780 and 1440 px | no sideways scroll, nothing clipped |

GitHub stops scheduled workflows in a public repo after 60 days without activity. If the site goes stale, check that Docs auto-sync is still enabled.

## Design

- The look is the plugins' catalog banners: near-black blueprint grid, yellow labels, one red disc, blue wires, off-white text. Colors are variables at the top of `style.css`.
- Dark only. Do not add a light theme or a toggle.
- Barlow Condensed for headings and labels, Barlow for text, JetBrains Mono for code. Self-hosted through `@fontsource`; no font network.
- Screenshots come from the source repos and show sample data. Never add one from a live install.
- Copy is short, plain and a little dry. No marketing language.

## Ask first

Adding a dependency, branch protection, a custom domain, or any change to the source repos.

## Map

| Path | Holds |
|---|---|
| `docs/index.md`, `docs/.vitepress/theme/HomePage.vue` | the home page |
| `docs/.vitepress/theme/` | layout, plugin page header, footer, styles |
| `docs/.vitepress/config.mjs` | navigation, head tags, heading ids |
| `docs/.vitepress/suite.json` | the plugin list and the home page's words |
| `scripts/sync-docs.py` | the sync and its `--check` |
| `scripts/check-site.py` | link check on the built site |
| `.github/workflows/` | sync, deploy, PR check, version bump |
