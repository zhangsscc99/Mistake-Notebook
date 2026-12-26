<template>
  <van-tabbar route class="app-tabbar" safe-area-inset-bottom>
    <van-tabbar-item to="/teacher">
      <template #icon><AppIcon name="board" /></template>
      班级
    </van-tabbar-item>
    <van-tabbar-item to="/teacher/capture">
      <template #icon><AppIcon name="camera" /></template>
      拍照
    </van-tabbar-item>
    <van-tabbar-item to="/teacher/questions">
      <template #icon><AppIcon name="grid" /></template>
      题目
    </van-tabbar-item>
    <van-tabbar-item to="/teacher/assistant">
      <template #icon><AppIcon name="chat" /></template>
      助手
    </van-tabbar-item>
    <van-tabbar-item to="/teacher/paper">
      <template #icon><AppIcon name="paper" /></template>
      组卷
    </van-tabbar-item>
    <van-tabbar-item to="/teacher/mine">
      <template #icon><AppIcon name="user" /></template>
      我的
    </van-tabbar-item>
  </van-tabbar>
</template>

<script>
export default { name: 'TeacherTabBar' }
</script>
