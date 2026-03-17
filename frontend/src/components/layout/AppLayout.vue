<script setup lang="ts">
import SidebarNav from './SidebarNav.vue'
</script>

<template>
  <div class="app-layout">
    <SidebarNav />
    <main class="main-content">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.app-layout {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

.main-content {
  margin-left: 64px;
  height: 100vh;
  overflow-y: auto;
  padding: 24px;
  min-height: 0;
}
</style>
