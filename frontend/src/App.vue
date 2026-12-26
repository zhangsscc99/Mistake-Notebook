<template>
  <div id="app">
    <div v-if="offline" class="offline" role="status">网络已断开，请检查连接后重试</div>
    <router-view v-slot="{ Component }">
      <component :is="Component" v-if="Component" />
    </router-view>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue'

const offline = ref(!navigator.onLine)
const syncConnection = () => { offline.value = !navigator.onLine }
for (const event of ['online', 'offline']) {
  onMounted(() => window.addEventListener(event, syncConnection))
  onUnmounted(() => window.removeEventListener(event, syncConnection))
}
</script>

<style scoped>
.offline {
  position: fixed;
  z-index: 3100;
  inset: auto 0 calc(var(--tabs) + 12px);
  width: fit-content;
  max-width: 90%;
  margin: auto;
  padding: 8px 16px;
  color: var(--paper);
  background: var(--ink);
  border-radius: var(--r-sm);
  pointer-events: none;
}
</style>
