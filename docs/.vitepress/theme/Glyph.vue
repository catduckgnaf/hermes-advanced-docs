<script setup>
// The disc and line glyphs from the banners (tools/make_banners.py in hermes-advanced-plugins).
defineProps({ name: { type: String, required: true } })
const glyphs = {
  kanban: '<rect x="18" y="20" width="48" height="160" rx="4"/><rect x="76" y="20" width="48" height="160" rx="4"/><rect x="134" y="20" width="48" height="160" rx="4"/><g class="f"><rect x="28" y="34" width="28" height="26"/><rect x="28" y="72" width="28" height="26"/><rect x="28" y="110" width="28" height="26"/><rect x="86" y="34" width="28" height="26"/><rect x="86" y="72" width="28" height="26"/><rect x="144" y="34" width="28" height="26"/></g>',
  cron: '<circle cx="100" cy="104" r="78"/><path d="M100 56v48l34 22"/><path d="M38 34l26-20M162 34l-26-20"/><g class="f"><circle cx="100" cy="104" r="9"/></g>',
  clarify: '<path d="M24 34h152a12 12 0 0 1 12 12v86a12 12 0 0 1-12 12H86l-42 34v-34H24a12 12 0 0 1-12-12V46a12 12 0 0 1 12-12z"/><path d="M78 74a22 22 0 1 1 30 20c-6 3-8 7-8 13v4"/><g class="f"><circle cx="100" cy="128" r="7"/></g>',
  'skill-review': '<rect x="22" y="14" width="118" height="152" rx="8"/><path d="M44 52l12 12 22-24M44 100l12 12 22-24"/><path d="M92 58h28M92 106h28"/><circle cx="138" cy="138" r="34"/><path d="M162 162l26 26"/>',
  inbox: '<path d="M20 112l30-80h100l30 80v62H20z"/><path d="M20 112h48l12 24h40l12-24h48"/><path d="M100 18v56M78 52l22 22 22-22"/>',
  drive: '<rect x="16" y="30" width="168" height="56" rx="10"/><rect x="16" y="114" width="168" height="56" rx="10"/><path d="M44 58h60M44 142h60"/><g class="f"><circle cx="152" cy="58" r="9"/><circle cx="152" cy="142" r="9"/></g>',
  github: '<circle cx="52" cy="40" r="20"/><circle cx="52" cy="160" r="20"/><circle cx="148" cy="160" r="20"/><path d="M52 60v80M148 140V84a24 24 0 0 0-24-24H92"/><path d="M110 40l-22 20 22 20"/>',
  compression: '<path d="M100 10v44M76 32l24 24 24-24"/><path d="M100 190v-44M76 168l24-24 24 24"/><rect x="22" y="74" width="156" height="52" rx="8"/><g class="f"><rect x="40" y="88" width="76" height="9"/><rect x="40" y="104" width="120" height="9"/></g>',
}
</script>

<template>
  <span class="disc" aria-hidden="true"><svg viewBox="0 0 200 200" v-html="glyphs[name]" /></span>
</template>
