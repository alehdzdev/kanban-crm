<template>
  <v-container fluid>
    <h1 class="text-h5 mb-6">CRM Dashboard</h1>

    <v-row>
      <v-col cols="12" md="3" v-for="item in metrics" :key="item.title">
        <v-card>
          <v-card-title class="d-flex align-center">
            <v-icon left>{{ item.icon }}</v-icon>
            {{ item.title }}
          </v-card-title>
          <v-card-text>
            <div class="text-h4 font-weight-bold">
              {{ item.value }}
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-row class="mt-6">
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Deals amount by Stage</v-card-title>
          <v-card-text>
            <BarChart :labels="deals.labels" :values="deals.values" :colors="deals.colors" title="Total Amount" />
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Leads by Status</v-card-title>
          <v-card-text>
            <BarChart :labels="leads.labels" :values="leads.values" :colors="leads.colors" title="Leads" />
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="12" class="mt-6">
        <v-card>
          <v-card-title>Interactions per Month</v-card-title>
          <v-card-text>
            <LineChart :labels="interactions.labels" :values="interactions.values" title="Interactions" />
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import api from "@/services/api";
import BarChart from "@/components/charts/BarChart.vue";
import LineChart from "@/components/charts/LineChart.vue";

export default {
  name: "Dashboard",
  components: { BarChart, LineChart },
  data() {
    return {
      metrics: [
        { title: "Customers", value: 0, icon: "mdi-account-group" },
        { title: "Contacts", value: 0, icon: "mdi-card-account-details" },
        { title: "Interactions", value: 0, icon: "mdi-comment-text-multiple" },
        { title: "Leads", value: 0, icon: "mdi-trending-up" },
        { title: "Deals", value: 0, icon: "mdi-cash-multiple" },
      ],
      deals: { labels: [], values: [], colors: [] },
      leads: { labels: [], values: [], colors: [] },
      interactions: { labels: [], values: [] },
    };
  },

  async mounted() {
    this.loadMetrics();
    this.loadDealsChart();
    this.loadLeadsChart();
    this.loadInteractionsChart();
  },

  methods: {
    async loadMetrics() {
      const [customers, contacts, interactions, leads, deals] = await Promise.all([
        api.get("/customers/"),
        api.get("/contacts/"),
        api.get("/interactions/"),
        api.get("/leads/"),
        api.get("/deals/"),
      ]);

      this.metrics[0].value = customers.data.length;
      this.metrics[1].value = contacts.data.length;
      this.metrics[2].value = interactions.data.length;
      this.metrics[3].value = leads.data.length;
      this.metrics[4].value = deals.data.length;
    },

    async loadDealsChart() {
      const res = await api.get("/deals/deals_by_stage/");
      this.deals.labels = res.data.map((i) => i.stage);
      this.deals.values = res.data.map((i) => i.total_amount);
      this.deals.colors = res.data.map((i) => `${i.color}99`);
    },

    async loadLeadsChart() {
      const leadColors = {
        new: "#0055de99",
        contacted: "#ff7a0599",
        qualified: "#7e05ff99",
        converted: "#21de0099",
        lost: "#de000099",
      };
      const res = await api.get("/leads/leads_by_status/");
      this.leads.labels = res.data.map((i) => i.status);
      this.leads.values = res.data.map((i) => i.total);
      this.leads.colors = res.data.map((i) => leadColors[i.status]);
    },

    async loadInteractionsChart() {
      const res = await api.get("/interactions/interactions_per_month/");
      this.interactions.labels = res.data.map((i) =>
        new Date(i.month).toLocaleDateString("en-US", {
          month: "short",
          year: "numeric",
        })
      );
      this.interactions.values = res.data.map((i) => i.total);
    },
  },
};
</script>
