<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'
import { findPlugin } from './plugins.js'

const { frontmatter } = useData()
const plugin = computed(() => findPlugin(frontmatter.value.plugin))
</script>

<template>
  <footer class="site-footer" aria-label="About this site">
    <p v-if="plugin">
      Copied from <a :href="plugin.source">the {{ plugin.label }} source</a> at commit
      <a :href="plugin.commitUrl">{{ plugin.commit.slice(0, 7) }}</a>.
    </p>
    <p v-else>The plugin pages are copied from their repositories once a day.</p>
    <p>
      Made by <a href="https://github.com/catduckgnaf">catduck</a>, not Nous Research.
      <a href="https://github.com/catduckgnaf/hermes-advanced-docs/blob/main/LICENSE">MIT</a>.
    </p>
  </footer>
</template>
