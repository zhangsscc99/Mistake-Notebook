<template>
  <van-nav-bar>
    <template v-if="leftArrow" #left>
      <button type="button" aria-label="返回" class="icon-button back-button">
        <AppIcon name="back" />
      </button>
    </template>
    <template v-if="$slots.right" #right><slot name="right" /></template>
    <template v-if="$slots.title" #title><slot name="title" /></template>
  </van-nav-bar>
</template>

<script setup>
defineProps({ leftArrow: Boolean })
</script>

<style scoped>
.back-button { margin-left: -12px; }
</style>
