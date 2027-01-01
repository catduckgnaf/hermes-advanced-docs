<script setup>
import { computed } from 'vue'
import DefaultTheme from 'vitepress/theme-without-fonts'
import { useData, withBase } from 'vitepress'
import PluginHeader from './PluginHeader.vue'
import ScreenshotViewer from './ScreenshotViewer.vue'
import SiteFooter from './SiteFooter.vue'
import { findPlugin } from './plugins.js'

const { frontmatter } = useData()
const plugin = computed(() => findPlugin(frontmatter.value.plugin))
</script>

<template>
  <DefaultTheme.Layout>
    <template #doc-before>
      <PluginHeader v-if="plugin" :plugin="plugin" :kind="frontmatter.kind" />
    </template>
    <template #not-found>
      <main class="lost">
        <p class="kick">404</p>
        <h1 class="poster">No such card</h1>
        <p>This page moved, or it was never here. The plugins are all on the front page.</p>
        <a class="cta" :href="withBase('/')">Go to the front page</a>
      </main>
    </template>
    <template #layout-bottom>
      <SiteFooter />
      <ScreenshotViewer />
    </template>
  </DefaultTheme.Layout>
</template>
