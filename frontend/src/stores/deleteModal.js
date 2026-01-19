import { defineStore } from "pinia";
import { ref } from "vue";

export const useDeleteModal = defineStore("deleteModal", () => {
  const show = ref(false);
  const title = ref("");
  const message = ref("");
  const loading = ref(false);
  let onConfirmFn = null;

  function open({ title: t, message: m, onConfirm }) {
    title.value = t;
    message.value = m;
    onConfirmFn = onConfirm;
    show.value = true;
  }

  async function confirm() {
    if (!onConfirmFn) return;
    loading.value = true;
    try {
      await onConfirmFn();
      close();
    } finally {
      loading.value = false;
    }
  }

  function close() {
    show.value = false;
    title.value = "";
    message.value = "";
    onConfirmFn = null;
  }

  return { show, title, message, loading, open, confirm, close };
});
