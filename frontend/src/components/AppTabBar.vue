<template>
  <van-tabbar route class="app-tabbar" safe-area-inset-bottom>
    <van-tabbar-item to="/homepage">
      <template #icon><AppIcon name="home" /></template>
      首页
    </van-tabbar-item>
    <van-tabbar-item to="/categories">
      <template #icon><AppIcon name="grid" /></template>
      分类
    </van-tabbar-item>
    <van-tabbar-item to="/ai-chat">
      <template #icon><AppIcon name="chat" /></template>
      对话
    </van-tabbar-item>
    <van-tabbar-item to="/paper-builder">
      <template #icon><AppIcon name="paper" /></template>
      组卷
    </van-tabbar-item>
    <van-tabbar-item to="/community">
      <template #icon><AppIcon name="people" /></template>
      社区
    </van-tabbar-item>
    <van-tabbar-item to="/profile">
      <template #icon><AppIcon name="user" /></template>
      我的
    </van-tabbar-item>
  </van-tabbar>
</template>

<script>
export default { name: 'AppTabBar' }
</script>
