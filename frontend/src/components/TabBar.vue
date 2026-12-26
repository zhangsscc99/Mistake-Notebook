<template>
  <van-tabbar v-model="activeTab" class="custom-tabbar">
    <van-tabbar-item to="/camera">
      <template #icon><AppIcon name="camera" /></template>
      拍照
    </van-tabbar-item>
    <van-tabbar-item to="/categories">
      <template #icon><AppIcon name="grid" /></template>
      分类
    </van-tabbar-item>
    <van-tabbar-item to="/paper-builder">
      <template #icon><AppIcon name="paper" /></template>
      组卷
    </van-tabbar-item>
  </van-tabbar>
</template>

<script>
import { ref } from 'vue'

export default {
  name: 'TabBar',
  setup() {
    const activeTab = ref(0)
    
    return {
      activeTab
    }
  }
}
</script>
