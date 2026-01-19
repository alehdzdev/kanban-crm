<template>
  <v-dialog v-model="show" max-width="500" @update:modelValue="emit('update:modelValue', $event)">
    <v-card>
      <v-card-title>
        {{ isEdit ? "Edit Deal" : "Create Deal" }}
      </v-card-title>

      <v-card-text>
        <v-form ref="formRef" @submit.prevent="save">
          <v-text-field v-model="form.title" label="Title" :rules="[rules.required]"></v-text-field>
          <v-text-field v-model="form.amount" type="number" label="Amount" :rules="[rules.required]"></v-text-field>

          <v-select
            v-model="form.customer"
            :items="customers"
            item-value="id"
            item-title="name"
            label="Customer"
            :rules="[rules.required]"
          ></v-select>
        </v-form>
      </v-card-text>

      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="close">Cancel</v-btn>
        <v-btn color="primary" @click="save">Save</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, watch, computed, onBeforeUnmount } from "vue";

const props = defineProps({
  modelValue: Boolean,
  deal: { type: Object, default: null },
  customers: Array,
});

const emit = defineEmits(["update:modelValue", "saved"]);

const show = ref(false);
const form = ref({});
const formRef = ref(null);
const rules = {
  required: (value) => !!value || "Required field",
};

const isEdit = computed(() => !!props.deal?.id);

watch(
  () => props.modelValue,
  (value) => {
    show.value = value;

    if (value) {
      form.value = props.deal ? { ...props.deal } : { title: "", amount: 0, customer: null };
    }
  }
);

function close() {
  emit("update:modelValue", false);
}

async function save() {
  const { valid } = await formRef.value.validate();
  if (!valid) return;
  emit("saved", form.value);
  close();
}
</script>
