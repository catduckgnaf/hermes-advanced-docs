<script setup>
import { withBase } from 'vitepress'
import Glyph from './Glyph.vue'
import CopyCommand from './CopyCommand.vue'
import { findPlugin, plugins } from './plugins.js'

const kanban = findPlugin('advanced-kanban')
const inboxShot = findPlugin('advanced-inbox').shots[0]
const shots = ['advanced-github', 'advanced-clarify', 'advanced-cron', 'advanced-drive']
  .map(findPlugin)
  .filter((plugin) => plugin.shots.length)
  .map((plugin) => ({ ...plugin.shots[0], plugin }))
const posts = [
  ['advanced-kanban', 'Kanban', 'a wait that timed out'],
  ['advanced-clarify', 'Clarify', 'a question for you'],
  ['advanced-skill-review', 'Review', 'a proposed change'],
  ['advanced-cron', 'Cron', 'a failed job'],
]
</script>

<template>
  <main class="home">
    <section class="hero">
      <p class="kick">Community plugins for Hermes Agent</p>
      <h1 class="poster">Hermes Advanced</h1>
      <div class="hero-row">
        <div class="hero-text">
          <p class="lead">Eight plugins for the parts of Hermes I kept coming back to check.</p>
          <p>
            CI, questions from workers, proposed changes, failed jobs, slow compaction, GitHub and my own files.
            Install the ones you need. They extend stock Hermes without patching it.
          </p>
          <p class="actions">
            <a class="cta" href="#plugins">Pick a plugin</a>
            <a class="cta quiet" href="#install">How to install</a>
          </p>
        </div>
        <figure v-if="inboxShot" class="hero-shot">
          <a :href="withBase(inboxShot.src)" target="_blank" data-shot aria-haspopup="dialog">
            <img :src="withBase(inboxShot.src)" :alt="inboxShot.alt" width="1180" height="770" />
          </a>
          <figcaption>{{ inboxShot.caption }}</figcaption>
        </figure>
      </div>
    </section>

    <section id="plugins" class="board" aria-labelledby="plugins-title">
      <h2 id="plugins-title">What keeps going wrong?</h2>
      <ul>
        <li v-for="plugin in plugins" :key="plugin.id">
          <Glyph :name="plugin.glyph" />
          <div class="problem">
            <h3>{{ plugin.problem }}</h3>
            <p>{{ plugin.answer }}</p>
          </div>
          <span class="wire" aria-hidden="true" />
          <div class="stop">
            <a class="tag" :href="withBase(`/${plugin.id}/`)">{{ plugin.label }}</a>
            <span class="version">{{ plugin.version }}</span>
          </div>
        </li>
      </ul>
    </section>

    <section class="together" aria-labelledby="together-title">
      <div>
        <h2 id="together-title">They meet in the Inbox</h2>
        <p>
          Each plugin installs separately and works without the others. Add Advanced Inbox and the notices from Kanban,
          Clarify, Review and Cron land on one page in Hermes Desktop. With Clarify installed too, you answer from there.
        </p>
        <blockquote>
          <p>
            A worker could finish its part of a PR and still need me to come back when CI finished.
            Apparently I was the callback.
          </p>
          <footer>catduck, on why Advanced Kanban exists</footer>
        </blockquote>
      </div>
      <div class="fan">
        <ul>
          <li v-for="[id, name, what] in posts" :key="id">
            <a class="tag" :href="withBase(`/${id}/`)">{{ name }}</a>
            <span>{{ what }}</span>
          </li>
        </ul>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <g v-for="layer in ['glow', 'line', 'core']" :key="layer" :class="layer">
            <path v-for="y in [12.5, 37.5, 62.5, 87.5]" :key="y" :d="`M0 ${y}C50 ${y} 50 50 100 50`" />
          </g>
        </svg>
        <a class="tag" :href="withBase('/advanced-inbox/')">Inbox</a>
      </div>
    </section>

    <section class="shots" aria-labelledby="shots-title">
      <h2 id="shots-title">What it looks like</h2>
      <div class="shot-grid">
        <figure v-for="shot in shots" :key="shot.src">
          <a :href="withBase(shot.src)" target="_blank" data-shot aria-haspopup="dialog">
            <img :src="withBase(shot.src)" :alt="shot.alt" loading="lazy" />
          </a>
          <figcaption>
            <a :href="withBase(`/${shot.plugin.id}/`)">{{ shot.plugin.label }}</a> {{ shot.caption }}
          </figcaption>
        </figure>
      </div>
    </section>

    <section id="install" class="install" aria-labelledby="install-title">
      <div>
        <h2 id="install-title">Install one</h2>
        <p>
          This is Advanced Kanban. Every plugin page has its own command, and its guide says which profiles need it
          and whether to restart the gateway.
        </p>
      </div>
      <div>
        <CopyCommand :command="kanban.install" label="Copy the install command for Advanced Kanban" />
        <dl>
          <div v-for="plugin in plugins" :key="plugin.id">
            <dt>{{ plugin.label }}</dt>
            <dd>Hermes {{ plugin.hermes }}+</dd>
          </div>
        </dl>
      </div>
    </section>
  </main>
</template>
