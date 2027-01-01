<script setup>
import { withBase } from 'vitepress'
import CopyCommand from './CopyCommand.vue'
defineProps({ plugin: { type: Object, required: true }, kind: { type: String, required: true } })
</script>

<template>
  <section v-if="kind === 'guide'" class="plugin-header" aria-label="Version and install">
    <img v-if="plugin.banner" class="banner" :src="withBase(plugin.banner)" :alt="`${plugin.label} banner`" width="2400" height="1200" />
    <div class="facts">
      <p><span>Version</span> <strong>{{ plugin.version }}</strong></p>
      <p><span>Needs Hermes</span> <strong>{{ plugin.hermes }} or newer</strong></p>
      <p class="links">
        <a :href="withBase(`/${plugin.id}/changelog`)">Changelog</a>
        <a :href="plugin.source">Source on GitHub</a>
      </p>
    </div>
    <CopyCommand :command="plugin.install" :label="`Copy the install command for ${plugin.label}`" />
  </section>
  <nav v-else class="crumb" aria-label="Plugin">
    <a class="tag" :href="withBase(`/${plugin.id}/`)">{{ plugin.label }}</a>
    <span>{{ plugin.version }}</span>
  </nav>
</template>
