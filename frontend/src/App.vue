<template>
  <router-view />
  <GlobalAlert />
  <DeleteModal />
  <v-snackbar v-model="toast.show" :color="toast.color" timeout="3000">
    {{ toast.message }}
  </v-snackbar>
</template>

<script setup>
import { toast } from "@/stores/toast";
import GlobalAlert from "@/components/GlobalAlert.vue";
import DeleteModal from "@/components/DeleteModal.vue";
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
</style>
