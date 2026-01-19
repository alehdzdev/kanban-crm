// src/stores/alert.js
import { reactive } from "vue";

export const alert = reactive({
  show: false,
  type: "info",
  message: "",
  timeout: 3000, // tiempo por defecto en ms
  timer: null,

  trigger(type, msg, timeout = null) {
    this.type = type;
    this.message = msg;
    this.show = true;

    if (this.timer) clearTimeout(this.timer);

    const finalTimeout = timeout ?? this.timeout;

    this.timer = setTimeout(() => {
      this.show = false;
      this.timer = null;
    }, finalTimeout);
  },

  success(msg, timeout) {
    this.trigger("success", msg, timeout);
  },
  error(msg, timeout) {
    this.trigger("error", msg, timeout);
  },
  warning(msg, timeout) {
    this.trigger("warning", msg, timeout);
  },
  info(msg, timeout) {
    this.trigger("info", msg, timeout);
  },
});
