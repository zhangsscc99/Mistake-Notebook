<template>
  <img :src="resolveUploadUrl(src)" alt="" />
</template>
<script setup>
import { resolveUploadUrl } from '../api/config'

defineProps({ src: { type: String, required: true } })
</script>
