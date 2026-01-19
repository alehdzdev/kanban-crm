<template>
  <v-card elevation="2" class="my-4 mx-4">
    <v-card-title
      class="d-flex align-center justify-space-between px-4 py-3"
      @click="toggleCollapse"
      style="cursor: pointer"
    >
      <div class="d-flex align-center ga-2">
        <v-icon>mdi-filter-variant</v-icon>
        <span class="text-subtitle-1">Filters</span>

        <v-chip v-if="activeCount > 0" size="small" color="primary" variant="flat"> {{ activeCount }} active </v-chip>
      </div>

      <v-icon>{{ collapsed ? "mdi-chevron-down" : "mdi-chevron-up" }}</v-icon>
    </v-card-title>

    <v-expand-transition>
      <div v-show="!collapsed">
        <v-divider></v-divider>

        <v-card-text class="pt-4 pb-1">
          <v-row dense>
            <template v-for="filter in filters" :key="filter.field">
              <v-col cols="12" md="3" v-if="filter.type === 'text'">
                <v-text-field
                  variant="outlined"
                  density="comfortable"
                  clearable
                  :label="filter.label"
                  v-model="local[filter.field]"
                  @input="emitFilters"
                />
              </v-col>

              <v-col cols="12" md="3" v-if="filter.type === 'number'">
                <v-text-field
                  type="number"
                  variant="outlined"
                  density="comfortable"
                  clearable
                  :label="filter.label"
                  v-model="local[filter.field]"
                  @input="emitFilters"
                />
              </v-col>

              <v-col cols="12" md="3" v-if="filter.type === 'select'">
                <v-select
                  variant="outlined"
                  density="comfortable"
                  clearable
                  :label="filter.label"
                  :items="filter.options"
                  item-title="label"
                  item-value="value"
                  v-model="local[filter.field]"
                  @update:modelValue="emitFilters"
                />
              </v-col>

              <v-col cols="12" md="3" v-if="filter.type === 'autocomplete'">
                <v-autocomplete
                  variant="outlined"
                  density="comfortable"
                  clearable
                  :label="filter.label"
                  :items="filter.options"
                  item-title="label"
                  item-value="value"
                  v-model="local[filter.field]"
                  @update:modelValue="emitFilters"
                />
              </v-col>

              <v-col cols="12" md="3" v-if="filter.type === 'date'">
                <v-text-field
                  type="date"
                  variant="outlined"
                  density="comfortable"
                  clearable
                  :label="filter.label"
                  v-model="local[filter.field]"
                  @input="emitFilters"
                />
              </v-col>

              <v-col cols="12" md="6" v-if="filter.type === 'daterange'">
                <v-row dense>
                  <v-col cols="6">
                    <v-text-field
                      type="date"
                      variant="outlined"
                      density="comfortable"
                      :label="`${filter.label} (From)`"
                      v-model="local[filter.field + '_from']"
                      @input="emitFilters"
                    />
                  </v-col>
                  <v-col cols="6">
                    <v-text-field
                      type="date"
                      variant="outlined"
                      density="comfortable"
                      :label="`${filter.label} (To)`"
                      v-model="local[filter.field + '_to']"
                      @input="emitFilters"
                    />
                  </v-col>
                </v-row>
              </v-col>
            </template>
            <v-col cols="12" md="3" class="mt-2 d-flex justify-start">
              <v-btn v-if="activeCount > 0" variant="text" color="red" @click="resetFilters">
                <v-icon left small>mdi-close-circle</v-icon>
                Reset filters
              </v-btn>
            </v-col>
          </v-row>
        </v-card-text>
      </div>
    </v-expand-transition>
  </v-card>
</template>

<script>
import { reactive, ref, computed } from "vue";

function debounce(fn, delay = 300) {
  let timeout;
  return (...args) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => fn(...args), delay);
  };
}

export default {
  name: "FilterBar",
  props: {
    filters: { type: Array, required: true },
  },
  setup(props, { emit }) {
    const collapsed = ref(true);
    const local = reactive({});

    const emitFilters = debounce(() => {
      emit("change", { ...local });
    }, 300);

    const toggleCollapse = () => {
      collapsed.value = !collapsed.value;
    };

    const resetFilters = () => {
      Object.keys(local).forEach((key) => (local[key] = null));
      emit("change", {});
    };

    const activeCount = computed(
      () => Object.values(local).filter((v) => v !== null && v !== "" && v !== undefined).length
    );

    return {
      local,
      collapsed,
      toggleCollapse,
      emitFilters,
      resetFilters,
      activeCount,
    };
  },
};
</script>

<style scoped>
.v-card {
  border-radius: 12px;
}

.v-card-title:hover {
  background: rgba(0, 0, 0, 0.03);
  transition: background 0.2s ease;
}
</style>
