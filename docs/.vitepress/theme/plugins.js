import suite from '../suite.json'
import generated from '../generated/plugins.json'
import upstream from '../generated/upstream.json'

/** Every plugin: the synced facts joined with suite.json's words for it. */
export const plugins = generated.map((plugin) => {
  const { repo, path, glyph, problem, answer } = suite.plugins.find((item) => item.id === plugin.id)
  const whole = path === '.'
  return {
    ...plugin,
    glyph,
    problem,
    answer,
    hermes: plugin.requires_hermes.replace(/^>=\s*/, ''),
    install: `hermes plugins install ${whole ? repo : `'${repo}#${path}'`} --enable`,
    source: `https://github.com/${repo}${whole ? '' : `/tree/main/${path}`}`,
    commit: upstream[repo],
    commitUrl: `https://github.com/${repo}/commit/${upstream[repo]}`,
  }
})

export const findPlugin = (id) => plugins.find((plugin) => plugin.id === id)
