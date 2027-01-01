<script setup>
import { ref } from 'vue'
const props = defineProps({ command: { type: String, required: true }, label: { type: String, default: 'Copy the install command' } })
const state = ref('Copy')
async function copy() {
  try {
    await navigator.clipboard.writeText(props.command)
    state.value = 'Copied'
  } catch {
    state.value = 'Select it'
  }
  setTimeout(() => (state.value = 'Copy'), 2000)
}
</script>

<template>
  <div class="command">
    <code tabindex="0" role="group" aria-label="Install command">{{ command }}</code>
    <button type="button" :aria-label="label" @click="copy">{{ state }}</button>
    <span class="visually-hidden" role="status">{{ state === 'Copy' ? '' : state }}</span>
  </div>
</template>
