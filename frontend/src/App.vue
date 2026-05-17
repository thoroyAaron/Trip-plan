<template>
  <a-layout class="app-layout">
    <a-layout-header class="app-header">
      <div class="app-title">Trip Planner</div>
    </a-layout-header>

    <a-layout-content class="app-content">
      <router-view />
    </a-layout-content>

    <a-layout-footer class="app-footer">
      Trip Planner
    </a-layout-footer>
  </a-layout>
</template>

<script setup lang="ts">
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
}

.app-header {
  display: flex;
  align-items: center;
  background: #001529;
}

.app-title {
  color: #ffffff;
  font-size: 20px;
  font-weight: 600;
}

.app-content {
  padding: 24px;
  background: #f5f7fa;
}

.app-footer {
  text-align: center;
}
</style>
