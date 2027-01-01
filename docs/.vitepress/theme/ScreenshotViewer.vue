<script setup>
// Opens a screenshot at its real size, in a box you can pan. Home page screenshots are links marked data-shot,
// so they still open without JavaScript. Synced pages have plain images, which are made into buttons here.
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { onContentUpdated } from 'vitepress'

const SMALLEST = 600 // px wide; anything narrower is a badge or an icon
const dialog = ref()
const pan = ref()
const shot = ref(null)

function mark(img) {
  if (img.naturalWidth < SMALLEST) return
  img.dataset.shot = ''
  img.tabIndex = 0
  img.setAttribute('role', 'button')
  img.setAttribute('aria-haspopup', 'dialog')
  img.setAttribute('aria-label', `Open full size: ${img.alt || 'screenshot'}`)
}
function markAll() {
  for (const img of document.querySelectorAll('.vp-doc img:not([data-shot])')) {
    if (img.closest('a')) continue
    if (img.complete) mark(img)
    else img.addEventListener('load', () => mark(img), { once: true })
  }
}
async function open(event) {
  const target = event.target.closest?.('[data-shot]')
  if (!target || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  const img = target.matches('img') ? target : target.querySelector('img')
  shot.value = { src: img.currentSrc || img.src, alt: img.alt }
  await nextTick()
  if (!dialog.value.open) dialog.value.showModal()
  pan.value.scrollTo(0, 0)
  pan.value.focus() // so the arrow keys pan at once
}
function onKey(event) {
  // Links already turn Enter into a click.
  if ((event.key === 'Enter' || event.key === ' ') && event.target.matches?.('img[data-shot]')) open(event)
}

onMounted(() => {
  document.addEventListener('click', open)
  document.addEventListener('keydown', onKey)
  markAll()
})
onBeforeUnmount(() => {
  document.removeEventListener('click', open)
  document.removeEventListener('keydown', onKey)
})
onContentUpdated(() => {
  dialog.value?.close()
  markAll()
})
</script>

<template>
  <dialog ref="dialog" class="viewer" aria-label="Full-size screenshot" @close="shot = null">
    <button type="button" @click="dialog.close()">Close</button>
    <div ref="pan" class="pan" tabindex="0" role="group" aria-label="Screenshot, scroll to see all of it" @click.self="dialog.close()">
      <img v-if="shot" :src="shot.src" :alt="shot.alt" />
    </div>
  </dialog>
</template>
