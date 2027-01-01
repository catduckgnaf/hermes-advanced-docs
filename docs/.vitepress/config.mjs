import { readFileSync } from 'node:fs'
import { defineConfig } from 'vitepress'

const read = (file) => JSON.parse(readFileSync(new URL(file, import.meta.url), 'utf8'))
const suite = read('./suite.json').plugins
const plugins = read('./generated/plugins.json')

const base = '/hermes-advanced-docs/' // also BASE in scripts/sync-docs.py
const site = 'https://catduckgnaf.github.io' + base
const tagline = 'Eight plugins by catduck for the parts of Hermes Agent he kept coming back to check: CI, questions, proposals, failed jobs, compaction, GitHub and files.'

// The same ids GitHub gives headings, so links written for a README work here.
const githubSlug = (text) =>
  text.trim().toLowerCase().replace(/[^\p{L}\p{M}\p{N}\p{Pc}\- ]/gu, '').replace(/ /g, '-')

const sidebar = plugins.map((plugin) => ({
  text: plugin.label,
  collapsed: true,
  items: plugin.pages.map((page) => ({
    text: { guide: 'Guide', changelog: 'Changelog' }[page.kind] ?? page.title,
    link: page.link,
  })),
}))

function describe({ plugin, kind, title }) {
  const entry = plugins.find((item) => item.id === plugin)
  if (!entry) return tagline
  const { problem, answer } = suite.find((item) => item.id === plugin)
  if (kind === 'guide') return `${entry.label} for Hermes Agent. ${problem} ${answer}`
  if (kind === 'changelog') return `What changed in each version of ${entry.label}, a plugin for Hermes Agent.`
  return `${title}: part of the ${entry.label} guide for Hermes Agent.`
}

export default defineConfig({
  lang: 'en-US',
  title: 'Hermes Advanced',
  description: tagline,
  base,
  cleanUrls: true,
  // Dark only, like the banners. No light theme and no toggle.
  appearance: 'force-dark',
  sitemap: { hostname: site },
  markdown: { anchor: { slugify: githubSlug }, theme: 'github-dark-default' },
  head: [
    ['link', { rel: 'icon', href: base + 'favicon.svg', type: 'image/svg+xml' }],
    ['link', { rel: 'icon', href: base + 'favicon.ico', sizes: '32x32' }],
    ['link', { rel: 'apple-touch-icon', href: base + 'apple-touch-icon.png' }],
    ['meta', { name: 'theme-color', content: '#06080d' }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:site_name', content: 'Hermes Advanced' }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
  ],
  transformPageData(page) {
    page.description = describe(page.frontmatter)
  },
  transformHead({ pageData, title, description, assets }) {
    const head = assets
      .filter((file) => /barlow-condensed-latin-700.*\.woff2$|barlow-latin-400.*\.woff2$/.test(file))
      .map((href) => ['link', { rel: 'preload', href, as: 'font', type: 'font/woff2', crossorigin: '' }])
    if (pageData.isNotFound || pageData.relativePath === '404.md') return head
    const url = site + pageData.relativePath.replace(/(index)?\.md$/, '')
    const plugin = plugins.find((item) => item.id === pageData.frontmatter.plugin)
    const [image, alt, width, height] = plugin?.banner
      ? [plugin.banner.slice(1), `${plugin.label} banner`, '2400', '1200']
      : ['share.png', 'Hermes Advanced: eight plugins for Hermes Agent, by catduck', '1200', '630']
    head.push(
      ['link', { rel: 'canonical', href: url }],
      ['meta', { property: 'og:url', content: url }],
      ['meta', { property: 'og:title', content: title }],
      ['meta', { property: 'og:description', content: description }],
      ['meta', { property: 'og:image', content: site + image }],
      ['meta', { property: 'og:image:width', content: width }],
      ['meta', { property: 'og:image:height', content: height }],
      ['meta', { property: 'og:image:alt', content: alt }],
      ['meta', { name: 'twitter:title', content: title }],
      ['meta', { name: 'twitter:description', content: description }],
      ['meta', { name: 'twitter:image', content: site + image }],
    )
    if (pageData.relativePath === 'index.md') {
      head.push(['script', { type: 'application/ld+json' }, JSON.stringify({
        '@context': 'https://schema.org', '@type': 'WebSite', name: 'Hermes Advanced', url: site, description: tagline,
      })])
    }
    return head
  },
  themeConfig: {
    logo: { src: '/favicon.svg', alt: '' },
    siteTitle: 'Hermes Advanced',
    nav: [
      { text: 'Plugins', items: plugins.map((plugin) => ({ text: plugin.label, link: `/${plugin.id}/` })) },
      { text: 'Install', link: '/#install' },
    ],
    sidebar,
    outline: { level: [2, 3], label: 'On this page' },
    socialLinks: [{ icon: 'github', link: 'https://github.com/catduckgnaf/hermes-advanced-docs', ariaLabel: 'This site on GitHub' }],
    search: { provider: 'local' },
    editLink: {
      // Synced pages are edited in the plugin's repo, not in this one.
      pattern: ({ filePath, frontmatter }) => frontmatter.source
        ? frontmatter.source.replace('/blob/', '/edit/')
        : `https://github.com/catduckgnaf/hermes-advanced-docs/edit/main/docs/${filePath}`,
      text: 'Edit this page on GitHub',
    },
  },
})
