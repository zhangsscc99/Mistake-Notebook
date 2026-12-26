<template>
  <img :src="src.startsWith('/uploads/') ? API_BASE_URL.replace(/\/$/, '') + src : src" alt="" />
</template>
<script setup>
import { API_BASE_URL } from '../api/config'

defineProps({ src: { type: String, required: true } })
</script>
