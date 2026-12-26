<template>
  <svg class="app-icon" viewBox="0 0 24 24" :width="size" :height="size"
       fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"
       stroke-linejoin="round" aria-hidden="true" focusable="false">
    <path :d="paths[name]" :fill="filled ? 'currentColor' : 'none'" />
  </svg>
</template>

<script setup>
defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 22 },
  filled: Boolean
})

const paths = {
  home: 'M3 10 12 2.8 21 10v9a2 2 0 0 1-2 2h-5v-7h-4v7H5a2 2 0 0 1-2-2Z',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  chat: 'M21 11a9 8 0 0 1-9 8 11 11 0 0 1-4-.8L3 21l1.4-5.5A9 8 0 1 1 21 11ZM8 10h8m-8 4h5',
  paper: 'M5 3h10l4 4v14H5zM14 3v5h5M9 12h6m-6 4h4',
  people: 'M15 21v-2a6 5 0 0 0-12 0v2M13 7.5a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM16 4a4 4 0 0 1 0 7.5M17 14a5 5 0 0 1 4 5v2',
  user: 'M16.5 7.5a4.5 4.5 0 1 1-9 0 4.5 4.5 0 1 1 9 0ZM4 21a8 6.5 0 0 1 16 0',
  camera: 'M4 7h3l2-3h6l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0Z',
  photo: 'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM3 17l5-5 5 5 3-3 5 5M17 8a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0Z',
  plus: 'M5 12h14M12 5v14',
  cross: 'M6 6l12 12M6 18 18 6',
  arrow: 'm9 5 7 7-7 7',
  back: 'm15 5-7 7 7 7',
  'arrow-down': 'm5 9 7 7 7-7',
  'arrow-up': 'm5 15 7-7 7 7',
  checked: 'm4 12 5 5L20 6',
  complete: 'M21 12a9 9 0 1 1-5-8M8 11l4 4L21 5',
  star: 'm12 2 3 6.3 7 1-5 4.9L18.2 21 12 17.8 5.8 21 7 14.2 2 9.3l7-1Z',
  edit: 'm4 16 12-12q1-1 2 0l2 2q1 1 0 2L8 20l-5 1ZM14 6l4 4M13 21h8',
  sync: 'M3 10a9 9 0 0 1 16-4l2 3m0-6v6h-6M21 14a9 9 0 0 1-16 4l-2-3m0 6v-6h6',
  info: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 11v5m0-9v.5',
  share: 'M12 15V3m-5 5 5-5 5 5M5 11H3v10h18V11h-2',
  trash: 'M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6',
  book: 'M12 6C8 3 5 3 2 4v15c4-1 6-1 10 2 4-3 6-3 10-2V4c-3-1-6-1-10 2Zm0 0v15',
  rank: 'M3 21V10h6v11zm6 0V3h6v18zm6 0V13h6v8z',
  calendar: 'M3 5h18v16H3zM7 3v4m10-4v4M3 10h18M9 15l2 2 4-4',
  school: 'M2 9 12 4l10 5-10 5zM6 11v6q6 5 12 0v-6M22 9v7',
  board: 'M3 4h18v13H3zM8 21l4-4 4 4M7 12l4-4 3 3 3-3'
}
</script>

<style scoped>
.app-icon { flex: none; vertical-align: middle; }
</style>
