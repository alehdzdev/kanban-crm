<template>
  <v-dialog v-model="modal.show" max-width="420">
    <v-card>
      <v-card-title class="text-h6">
        {{ modal.title }}
      </v-card-title>

      <v-card-text>
        <p>{{ modal.message }}</p>
      </v-card-text>

      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="modal.close" :disabled="modal.loading">
          Cancel
        </v-btn>

        <v-btn color="red" @click="modal.confirm" :loading="modal.loading">
          Delete
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { useDeleteModal } from "@/stores/deleteModal";
const modal = useDeleteModal();
</script>
