<template>
  <v-alert v-model="alert.show" :type="alert.type" :text="alert.message" class="global-alert" :elevation="10" />
</template>

<script setup>
import { alert } from "@/stores/alert";
</script>

<style scoped>
.global-alert {
  position: fixed;
  top: 20px;
  right: 20px;
  width: 320px;
  z-index: 9999;
  animation: fadeDown 0.25s ease;
}

@keyframes fadeDown {
  from {
    opacity: 0;
    transform: translateY(-12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
