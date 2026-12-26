<template>
  <svg viewBox="0 0 380 230" fill="none" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
    <g :transform="scan ? 'rotate(-4 190 115)' : 'rotate(-10 190 115)'">
      <rect x="82" y="27" width="222" height="186" rx="11" fill="var(--deep)" />
      <rect x="82" y="19" width="218" height="187" rx="10" fill="var(--brand)" />
      <path d="M279 47h32v32l-8-5-8 5V47" fill="var(--pencil)" />
      <rect x="100" y="18" width="187" height="180" rx="7" fill="var(--wash)" />
      <rect x="100" y="14" width="187" height="179" rx="7" fill="var(--paper)" stroke="var(--line)" />
      <path d="M130 14v179" stroke="#F1C1C0" />
      <path v-for="i in 8" :key="i" :d="'M101 '+(17+i*20)+'h185'" stroke="var(--line)" />
      <g v-for="i in 6" :key="i" :transform="'translate(92 '+(i*26+12)+')'">
        <circle cx="18" r="4" fill="var(--deep)" />
        <path d="M0 0q0-7 8-7t10 7" stroke="var(--ink)" stroke-width="3" />
      </g>
      <g stroke="var(--ink)" stroke-width="2.6">
        <path d="M147 56c4-9 18-4 11 4l-12 11h15M168 57l12 13m0-14-12 15M189 62h14m-7-7v14M211 54c13-5 17 5 6 7 11 0 8 12-6 9M231 59h13m-13 6h13M264 57c-1-10-15-5-12 3 2 6 11 3 12-3q0 10-9 15" />
        <path d="M168 98l12 12m0-13-12 14m24-10h13m-13 6h13m18-14-7 17m-1-7h13" />
      </g>
      <g stroke="var(--danger)" stroke-width="2.6">
        <path d="m211 93 22 20m-1-21-21 22M147 137q7 3 11 12l17-22m11 6 10 14m1-14-13 14m22-11h12m-12 7h12M230 130c17-6 19 6 6 8 13 1 8 14-7 10" />
        <path d="M184 158q36-5 66-2m-58 6 42-2" stroke-width="1.8" />
      </g>
    </g>
    <g transform="translate(318 86) rotate(33)" stroke="var(--ink)" stroke-width="1.5">
      <rect width="19" height="121" rx="5" fill="var(--danger)" />
      <path d="M0 14h19v95l-9.5 22L0 109Z" fill="var(--pencil)" />
      <path d="M0 109h19l-9.5 22Z" fill="var(--paper)" />
      <path d="M6 123h7l-3.5 8Z" fill="var(--ink)" />
      <path d="M6 27v81" stroke="var(--paper)" stroke-width="3" />
      <path d="M0 14h19v8H0Z" fill="var(--line)" />
    </g>
    <path v-if="scan" d="M28 64V37h27m270 0h27v27M28 166v27h27m270 0h27v-27" stroke="var(--brand)" stroke-width="4" />
  </svg>
</template>
<script setup>
defineProps({ scan: Boolean })
</script>
