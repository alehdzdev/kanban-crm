<template>
  <v-dialog v-model="show" max-width="450" @update:modelValue="emit('update:modelValue', $event)">
    <v-card>
      <v-card-title>
        {{ isEdit ? "Edit Stage" : "Create Stage" }}
      </v-card-title>

      <v-card-text>
        <v-text-field v-model="form.name" label="Stage name" required></v-text-field>

        <div class="d-flex align-center mb-2">
          <div class="mr-2">Color:</div>
          <v-avatar size="24" :color="form.color" class="mr-2" />
          <code>{{ form.color }}</code>
        </div>

        <div class="d-flex flex-wrap ga-2 mb-4">
          <v-chip
            v-for="color in presetColors"
            :key="color"
            :style="{ backgroundColor: color, width: '32px', height: '32px' }"
            class="pa-0"
            rounded
            @click="form.color = color"
          ></v-chip>
        </div>

        <v-expansion-panels>
          <v-expansion-panel>
            <v-expansion-panel-title> Advanced color picker </v-expansion-panel-title>
            <v-expansion-panel-text>
              <v-color-picker v-model="form.color" hide-inputs hide-sliders canvas-height="150" modes="hex" />
            </v-expansion-panel-text>
          </v-expansion-panel>
        </v-expansion-panels>
      </v-card-text>

      <v-card-actions>
        <v-spacer></v-spacer>
        <v-btn variant="text" @click="close">Cancel</v-btn>
        <v-btn color="primary" @click="save">Save</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, watch, computed } from "vue";

const props = defineProps({
  modelValue: Boolean,
  stage: { type: Object, default: null },
});

const emit = defineEmits(["update:modelValue", "saved"]);

const show = ref(false);

const presetColors = [
  "#6C5CE7", // Purple
  "#0984E3", // Blue
  "#00B894", // Green
  "#FDCB6E", // Yellow
  "#E17055", // Orange
  "#D63031", // Red
  "#2ECC71", // Emerald
  "#8E44AD", // Amethyst
  "#34495E", // Midnight
  "#1ABC9C", // Teal
];

const form = ref({
  name: "",
  color: "#36D8EF",
});

const isEdit = computed(() => !!props.stage?.id);

watch(
  () => props.modelValue,
  (value) => {
    show.value = value;

    if (value) {
      form.value = props.stage ? { ...props.stage } : { name: "", color: presetColors[0] };
    }
  }
);

function close() {
  emit("update:modelValue", false);
}

function save() {
  emit("saved", form.value);
  close();
}
</script>
