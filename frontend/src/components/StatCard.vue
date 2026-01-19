<template>
  <v-card>
    <v-card-title>
      <v-icon left>{{ icon }}</v-icon>
      {{ title }}
    </v-card-title>
    <v-card-text>
      <div class="text-h4">{{ value }}</div>
    </v-card-text>
  </v-card>
</template>

<script>
export default {
  name: "StatCard",
  props: {
    title: { type: String, required: true },
    icon: { type: String, required: true },
    value: { type: Number, default: 0 },
  },
};
</script>
