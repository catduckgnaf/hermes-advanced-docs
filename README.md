# Hermes Advanced docs

[![The Hermes Advanced site: eight plugins for Hermes Agent](docs/public/share.png)](https://catduckgnaf.github.io/hermes-advanced-docs/)

One site for my eight Hermes Agent plugins, which live in three repos: **<https://catduckgnaf.github.io/hermes-advanced-docs/>**

| Source repo | Plugins |
| --- | --- |
| [hermes-advanced-plugins](https://github.com/catduckgnaf/hermes-advanced-plugins) | Kanban, Clarify, Review, Cron, Inbox, Compression |
| [hermes-advanced-github](https://github.com/catduckgnaf/hermes-advanced-github) | GitHub |
| [advanced-drive](https://github.com/catduckgnaf/advanced-drive) | Drive |

## Something in the docs is wrong

Fix it in the plugin's own repo. The plugin pages here are copies, and the next sync overwrites any edit made to them. "Edit this page on GitHub" on each page opens the right file.

## How it stays current

Every hour [Docs auto-sync](.github/workflows/docs-auto-sync.yml) compares the copies with the three `main` branches. If nothing changed, nothing happens. If something did, it copies the docs, builds the site, opens a PR, merges it and publishes. I am not involved, which was the point. If it fails, it opens an issue called "Docs sync needed" and the site keeps the last good copy.

To run it now: `gh workflow run docs-auto-sync.yml -R catduckgnaf/hermes-advanced-docs`

## Work on the site

Needs Node 24 and Python 3.

```bash
npm ci
npm run docs:dev
```

What is generated, what isn't, and the checks are in [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE). The fonts are Barlow, Barlow Condensed and JetBrains Mono, under the [SIL Open Font License](docs/public/font-licenses.txt).
