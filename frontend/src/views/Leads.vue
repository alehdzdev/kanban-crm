<template>
  <v-card>
    <v-card-title>
      Leads Management
      <v-spacer></v-spacer>
      <v-btn color="primary" @click="openDialog()">
        <v-icon left>mdi-plus</v-icon>
        Register Lead
      </v-btn>
    </v-card-title>
    <FilterBar :filters="filtersConfig" @change="applyFilters" />
    <v-card-text>
      <v-data-table :headers="headers" :items="leads" :loading="loading">
        <template v-slot:item.status="{ item }">
          <v-chip :color="getStatusColor(item.status)">
            {{ item.status }}
          </v-chip>
        </template>
        <template v-slot:item.actions="{ item }">
          <v-icon small class="mr-2" @click="openDialog(item)"> mdi-pencil </v-icon>
          <v-icon small @click="deleteLead(item.id)"> mdi-delete </v-icon>
        </template>
      </v-data-table>
    </v-card-text>
  </v-card>

  <!-- Dialog for Add/Edit -->
  <v-dialog v-model="dialog" max-width="600px">
    <v-card>
      <v-card-title>
        {{ editMode ? "Edit Lead" : "Register Lead" }}
      </v-card-title>
      <v-card-text>
        <v-form ref="formRef" @submit.prevent="saveLead">
          <v-text-field v-model="form.name" label="Name" :rules="[rules.required]"></v-text-field>
          <v-text-field
            v-model="form.email"
            label="Email"
            type="email"
            :rules="[rules.required, rules.email]"
          ></v-text-field>
          <v-text-field v-model="form.phone" label="Phone"></v-text-field>
          <v-text-field v-model="form.company" label="Company"></v-text-field>
          <v-select v-model="form.status" :items="statusOptions" label="Status" :rules="[rules.required]"></v-select>
          <v-text-field v-model="form.source" label="Source"></v-text-field>
          <v-text-field v-model="form.estimated_value" label="Estimated Value" type="number" step="0.01"></v-text-field>
          <v-textarea v-model="form.notes" label="Notes"></v-textarea>
        </v-form>
      </v-card-text>
      <v-card-actions>
        <v-spacer></v-spacer>
        <v-btn text @click="dialog = false">Cancel</v-btn>
        <v-btn color="primary" @click="saveLead">Save</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>

<script>
import api from "@/services/api";

// Components
import FilterBar from "@/components/FilterBar.vue";
import Layout from "@/components/Layout.vue";

// Stores
import { alert } from "@/stores/alert";
import { useDeleteModal } from "@/stores/deleteModal";

export default {
  name: "Leads",
  components: {
    Layout,
    FilterBar,
  },
  data() {
    return {
      filtersConfig: [
        { type: "text", field: "name", label: "Name" },
        { type: "text", field: "email", label: "Email" },
        { type: "text", field: "company", label: "Company" },
        {
          type: "select",
          field: "status",
          label: "Status",
          options: [
            { label: "New", value: "new" },
            { label: "Contacted", value: "contacted" },
            { label: "Qualified", value: "qualified" },
            { label: "Converted", value: "converted" },
            { label: "Lost", value: "lost" },
          ],
        },
      ],
      leads: [],
      loading: false,
      dialog: false,
      editMode: false,
      statusOptions: [
        { title: "New", value: "new" },
        { title: "Contacted", value: "contacted" },
        { title: "Qualified", value: "qualified" },
        { title: "Converted", value: "converted" },
        { title: "Lost", value: "lost" },
      ],
      headers: [
        { title: "Name", key: "name" },
        { title: "Email", key: "email" },
        { title: "Company", key: "company" },
        { title: "Status", key: "status" },
        { title: "Estimated Value", key: "estimated_value" },
        { title: "Actions", key: "actions", sortable: false },
      ],
      form: {
        name: "",
        email: "",
        phone: "",
        company: "",
        status: "new",
        source: "",
        estimated_value: null,
        notes: "",
      },
      deleteModal: useDeleteModal(),
      rules: {
        required: (v) => !!v || "Required field",
        email: (v) => /.+@.+\..+/.test(v) || "Invalid email",
      },
    };
  },
  async mounted() {
    await this.loadLeads();
  },
  methods: {
    async loadLeads() {
      this.loading = true;
      try {
        const response = await api.get("/leads/");
        this.leads = response.data;
      } catch (error) {
        console.error("Error loading leads:", error);
      } finally {
        this.loading = false;
      }
    },
    getStatusColor(status) {
      const colors = {
        new: "blue",
        contacted: "orange",
        qualified: "purple",
        converted: "green",
        lost: "red",
      };
      return colors[status] || "grey";
    },
    openDialog(lead = null) {
      if (lead) {
        this.editMode = true;
        this.form = { ...lead };
      } else {
        this.editMode = false;
        this.form = {
          name: "",
          email: "",
          phone: "",
          company: "",
          status: "new",
          source: "",
          estimated_value: null,
          notes: "",
        };
      }
      this.dialog = true;
    },
    async saveLead() {
      const { valid } = await this.$refs.formRef.validate();
      if (!valid) return;

      try {
        if (this.editMode) {
          await api.put(`/leads/${this.form.id}/`, this.form);
          alert.success("Lead updated successfully!");
        } else {
          await api.post("/leads/", this.form);
          alert.success("Lead created successfully!");
        }
        this.dialog = false;
        await this.loadLeads();
      } catch (error) {
        alert.error("Error saving lead!");
        console.error("Error saving lead:", error);
      }
    },
    async deleteLead(id) {
      this.deleteModal.open({
        title: "Delete Lead",
        message: `Are you sure you want to delete this lead?`,
        onConfirm: async () => {
          try {
            await api.delete(`/leads/${id}/`);
            await this.loadLeads();
            alert.success("Lead deleted successfully");
          } catch (error) {
            alert.error("Error deleting lead");
            console.error("Error deleting lead:", error);
          }
        },
      });
    },
    async applyFilters(params) {
      this.loading = true;
      const res = await api.get("leads/", { params });
      this.leads = res.data;
      this.loading = false;
    },
  },
};
</script>
