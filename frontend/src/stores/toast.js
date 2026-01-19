// src/stores/toast.js
import { reactive } from "vue";

export const toast = reactive({
  show: false,
  color: "success",
  message: "",
  
  success(msg) {
    this.message = msg;
    this.color = "success";
    this.show = true;
  },

  error(msg) {
    this.message = msg;
    this.color = "error";
    this.show = true;
  }
});
