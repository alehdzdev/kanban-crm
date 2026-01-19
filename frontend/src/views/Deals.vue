<template>
  <v-card>
    <v-card-title>
      Deals Management
      <v-spacer></v-spacer>
      <v-btn color="primary" @click="openCreateStage()">
        <v-icon left>mdi-plus</v-icon>
        Add Stage
      </v-btn>
    </v-card-title>

    <v-card-text>
      <div class="kanban mt-8">
        <draggable
          v-model="stages"
          item-key="id"
          class="kanban-columns"
          ghost-class="kanban-column-ghost"
          @end="saveStageOrder"
        >
          <template #item="{ element: stage }">
            <v-card class="kanban-column" elevation="4" :style="{ backgroundColor: `${stage.color}33` }">
              <v-card-title
                class="d-flex justify-space-between align-center mb-2"
                :style="{ borderBottom: `3px solid ${stage.color}` }"
              >
                <div class="d-flex align-center">
                  <v-icon :style="{ color: stage.color }" small class="mr-2 grab">mdi-drag</v-icon>
                  <span :style="{ color: stage.color }" class="font-weight-bold grab">{{ stage.name }}</span>
                </div>

                <div>
                  <v-btn icon size="small" variant="text" @click="openCreateStage(stage)">
                    <v-icon small :style="{ color: stage.color }">mdi-pencil</v-icon>
                  </v-btn>
                  <v-btn icon size="small" variant="text" @click="deleteStage(stage)">
                    <v-icon small color="red">mdi-delete</v-icon>
                  </v-btn>
                </div>
              </v-card-title>

              <draggable
                v-model="stage.deals"
                item-key="id"
                group="deals"
                class="kanban-deals"
                ghost-class="deal-ghost"
                @change="(e) => onDealChange(stage, e)"
              >
                <template #item="{ element: deal }">
                  <v-card
                    class="deal-card"
                    @click="openCreateDeal(deal, stage.id)"
                    :style="{ borderLeft: `4px solid ${stage.color}` }"
                  >
                    <v-card-title class="text-body-2 d-flex justify-space-between align-center">
                      {{ deal.title }}

                      <div>
                        <v-btn icon size="small" variant="text" @click.stop="deleteDeal(deal)">
                          <v-icon small color="red">mdi-delete</v-icon>
                        </v-btn>
                      </div>
                    </v-card-title>
                    <v-card-subtitle class="text-caption"> ${{ formatAmount(deal.amount) }} </v-card-subtitle>
                    <v-card-text class="text-caption">
                      {{ deal.customer_name || `Customer #${deal.customer}` }}
                    </v-card-text>
                  </v-card>
                </template>
              </draggable>

              <v-btn
                size="small"
                variant="text"
                id="add-deal"
                @mouseenter="stage.hover = true"
                @mouseleave="stage.hover = false"
                @click="openCreateDeal(null, stage.id)"
                :style="{
                  color: stage.color,
                  borderColor: stage.color,
                  backgroundColor: stage.hover ? `color-mix(in srgb, ${stage.color} 25%, transparent)` : 'transparent',
                }"
              >
                <v-icon left small :style="{ color: stage.color }">mdi-plus</v-icon>
                Add Deal
              </v-btn>
            </v-card>
          </template>
        </draggable>
      </div>
    </v-card-text>
  </v-card>
  <StageModal v-model="showStageModal" :stage="selectedStage" @saved="saveStage" />

  <DealModal v-model="showDealModal" :deal="selectedDeal" :customers="customers" @saved="saveDeal" />
</template>

<script setup>
import api from "@/services/api";
import draggable from "vuedraggable";
import { ref, onMounted, onBeforeUnmount } from "vue";

// Components
import StageModal from "@/components/StageModal.vue";
import DealModal from "@/components/DealModal.vue";

// Stores
import { alert } from "@/stores/alert";
import { useDeleteModal } from "@/stores/deleteModal";

const stages = ref([]);
const loading = ref(false);
const customers = ref([]);
const showStageModal = ref(false);
const selectedStage = ref(null);
const showDealModal = ref(false);
const selectedDeal = ref(null);
const selectedStageId = ref(null);
const deleteModal = useDeleteModal();
let socket = null;

onMounted(() => {
  loadStages();
  loadCustomers();
  initWebSocket();
});

onBeforeUnmount(() => {
  if (socket) socket.close();
});

function initWebSocket() {
  const token = localStorage.getItem("access_token");
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  const wsUrl = `${protocol}://127.0.0.1:8000/kanban?token=${token}`;

  socket = new WebSocket(wsUrl);

  socket.onopen = () => {
    console.log("[WS] Connected to Kanban channel");
  };

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log("[WS] Event received:", data);

    const validEvents = [
      "deal_created",
      "deal_updated",
      "deal_deleted",
      "deal_reordered",
      "stage_created",
      "stage_updated",
      "stage_deleted",
      "stage_reordered",
    ];

    if (validEvents.includes(data.type)) {
      loadStages();
    }
  };

  socket.onclose = () => {
    console.warn("[WS] Disconnected — reconnecting in 3s...");
    setTimeout(initWebSocket, 3000);
  };

  socket.onerror = (err) => {
    console.error("[WS] Error:", err);
  };
}

async function loadCustomers() {
  try {
    const response = await api.get("/customers/");
    customers.value = response.data;
  } catch (error) {
    console.error("Error loading customers:", error);
  }
}

async function loadStages() {
  loading.value = true;
  try {
    const res = await api.get("pipeline-stages/");
    stages.value = res.data;
  } finally {
    loading.value = false;
  }
}

function openCreateStage(stage) {
  selectedStage.value = stage ? stage : null;
  showStageModal.value = true;
}

async function saveStage(data) {
  try {
    if (data.id) {
      await api.patch(`pipeline-stages/${data.id}/`, data);
      alert.success("Stage saved successfully");
    } else {
      await api.post("pipeline-stages/", data);
      alert.success("Stage created successfully");
    }

    await loadStages();
  } catch (error) {
    console.error(error);
    alert.error("Error saving stage");
  }
}

function openCreateDeal(deal, stage) {
  selectedDeal.value = deal ? deal : null;
  selectedStageId.value = stage;
  showDealModal.value = true;
}

async function saveDeal(data) {
  data.stage = selectedStageId.value;
  try {
    if (data.id) {
      await api.patch(`deals/${data.id}/`, data);
      alert.success("Deal saved successfully");
    } else {
      await api.post("deals/", data);
      alert.success("Deal created successfully");
    }
    await loadStages();
  } catch (error) {
    console.error(error);
    alert.error("Error saving deal");
  }
}

async function deleteStage(stage) {
  if (stage.deals.length > 0) {
    alert.warning("This column has at least one deal. Please move your deals to another column before deleting it.");
    return;
  }

  deleteModal.open({
    title: "Delete Stage",
    message: `Are you sure you want to delete: ${stage.name}?`,
    onConfirm: async () => {
      try {
        await api.delete(`pipeline-stages/${stage.id}/`);
        await loadStages();
        alert.success("Stage deleted successfully");
      } catch (error) {
        alert.error("Error deleting stage");
        console.error(error);
      }
    },
  });
}

async function deleteDeal(deal) {
  deleteModal.open({
    title: "Delete Deal",
    message: `Are you sure you want to delete: ${deal.title}?`,
    onConfirm: async () => {
      try {
        await api.delete(`deals/${deal.id}/`);
        await loadStages();
        alert.success("Deal deleted successfully");
      } catch (error) {
        alert.error("Error deleting deal");
        console.error(error);
      }
    },
  });
}

async function saveStageOrder() {
  const order = stages.value.map((s) => s.id);
  await api.post("pipeline-stages/reorder/", { order });
  await saveDealOrder(stages.value[0]);
}

async function onDealChange(targetStage, evt) {
  if (evt.added) {
    const deal = evt.added.element;

    await api.patch(`deals/${deal.id}/`, { stage: targetStage.id });
    deal.stage = targetStage.id;

    await saveDealOrder(targetStage);
  }

  if (evt.moved) {
    await saveDealOrder(targetStage);
  }
}

async function saveDealOrder(stage) {
  const order = stage.deals.map((d) => d.id);
  await api.post("deals/reorder/", {
    stage: stage.id,
    order,
  });
  await loadStages();
}

function formatAmount(val) {
  if (val == null) return "0";
  return Number(val).toLocaleString();
}
</script>

<style scoped>
.kanban {
  overflow-x: auto;
  overflow-y: hidden;
  padding-bottom: 8px;
}

.kanban-columns {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  flex-wrap: nowrap;
}

.kanban-column {
  width: 280px;
  border-radius: 12px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.kanban-deals {
  min-height: 30px;
}

.deal-card {
  margin-bottom: 8px;
  cursor: grab;
}

.kanban-column-ghost {
  opacity: 0.6;
}

.deal-ghost {
  opacity: 0.5;
}

#add-deal {
  margin: 8px;
  justify-self: center;
  min-height: 40px;
  border: 2px solid;
  font-weight: bold;
}

.grab {
  cursor: grab;
}
</style>
