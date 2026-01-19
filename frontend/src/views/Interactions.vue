<template>
  <v-card>
    <v-card-title>
      Interactions Management
      <v-spacer></v-spacer>
      <v-btn color="primary" @click="openDialog()">
        <v-icon left>mdi-plus</v-icon>
        Add Interaction
      </v-btn>
    </v-card-title>
    <FilterBar :filters="filtersConfig" @change="applyFilters" />
    <v-card-text>
      <v-data-table :headers="headers" :items="interactions" :loading="loading">
        <template v-slot:item.actions="{ item }">
          <v-icon small class="mr-2" @click="openDialog(item)"> mdi-pencil </v-icon>
          <v-icon small @click="deleteInteraction(item.id)"> mdi-delete </v-icon>
        </template>
      </v-data-table>
    </v-card-text>
  </v-card>

  <v-dialog v-model="dialog" max-width="600px">
    <v-card>
      <v-card-title>
        {{ editMode ? "Edit Interaction" : "Add Interaction" }}
      </v-card-title>
      <v-card-text>
        <v-form ref="formRef" @submit.prevent="saveInteraction">
          <v-select
            v-model="form.customer"
            :items="customers"
            item-title="name"
            item-value="id"
            label="Customer"
            :rules="[rules.required]"
          ></v-select>
          <v-select
            v-model="form.contact"
            :items="contacts"
            item-title="full_name"
            item-value="id"
            label="Contact (Optional)"
          ></v-select>
          <v-select
            v-model="form.interaction_type"
            :items="interactionTypes"
            label="Interaction Type"
            :rules="[rules.required]"
          ></v-select>
          <v-text-field v-model="form.subject" label="Subject" :rules="[rules.required]"></v-text-field>
          <v-textarea v-model="form.notes" label="Notes" :rules="[rules.required]"></v-textarea>
          <v-text-field
            v-model="form.interaction_date"
            label="Interaction Date"
            type="datetime-local"
            :rules="[rules.required]"
          ></v-text-field>
        </v-form>
      </v-card-text>
      <v-card-actions>
        <v-spacer></v-spacer>
        <v-btn text @click="dialog = false">Cancel</v-btn>
        <v-btn color="primary" @click="saveInteraction">Save</v-btn>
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
  name: "Interactions",
  components: {
    Layout,
    FilterBar,
  },
  data() {
    return {
      interactions: [],
      customers: [],
      contacts: [],
      loading: false,
      dialog: false,
      editMode: false,
      interactionTypes: [
        { title: "Email", value: "email" },
        { title: "Phone Call", value: "phone" },
        { title: "Meeting", value: "meeting" },
        { title: "Other", value: "other" },
      ],
      headers: [
        { title: "Customer", key: "customer_name" },
        { title: "Contact", key: "contact_name" },
        { title: "Type", key: "interaction_type" },
        { title: "Subject", key: "subject" },
        { title: "Date", key: "interaction_date" },
        { title: "Actions", key: "actions", sortable: false },
      ],
      form: {
        customer: null,
        contact: null,
        interaction_type: "",
        subject: "",
        notes: "",
        interaction_date: "",
      },
      deleteModal: useDeleteModal(),
      rules: {
        required: (v) => !!v || "Required field",
      },
    };
  },
  computed: {
    filtersConfig() {
      return [
        {
          type: "autocomplete",
          field: "customer",
          label: "Customer",
          options: this.customers.map((c) => ({
            label: c.name,
            value: c.id,
          })),
        },
        {
          type: "autocomplete",
          field: "contact",
          label: "Contact",
          options: this.contacts.map((ct) => ({
            label: ct.full_name,
            value: ct.id,
          })),
        },
        {
          type: "select",
          field: "interaction_type",
          label: "Interaction Type",
          options: [
            { label: "Email", value: "email" },
            { label: "Phone Call", value: "phone" },
            { label: "Meeting", value: "meeting" },
            { label: "Other", value: "other" },
          ],
        },
        {
          type: "daterange",
          field: "interaction_date",
          label: "Interaction Date",
        },
      ];
    },
  },
  async mounted() {
    await this.loadInteractions();
    await this.loadCustomers();
    await this.loadContacts();
  },
  methods: {
    async loadInteractions() {
      this.loading = true;
      try {
        const response = await api.get("/interactions/");
        this.interactions = response.data;
      } catch (error) {
        console.error("Error loading interactions:", error);
      } finally {
        this.loading = false;
      }
    },
    async loadCustomers() {
      try {
        const response = await api.get("/customers/");
        this.customers = response.data;
      } catch (error) {
        console.error("Error loading customers:", error);
      }
    },
    async loadContacts() {
      try {
        const response = await api.get("/contacts/");
        this.contacts = response.data.map((contact) => ({
          ...contact,
          full_name: `${contact.first_name} ${contact.last_name}`,
        }));
      } catch (error) {
        console.error("Error loading contacts:", error);
      }
    },
    openDialog(interaction = null) {
      if (interaction) {
        this.editMode = true;
        this.form = { ...interaction };
      } else {
        this.editMode = false;
        const now = new Date();
        const localDateTime = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
        this.form = {
          customer: null,
          contact: null,
          interaction_type: "",
          subject: "",
          notes: "",
          interaction_date: localDateTime,
        };
      }
      this.dialog = true;
    },
    async saveInteraction() {
      const { valid } = await this.$refs.formRef.validate();
      if (!valid) return;

      try {
        if (this.editMode) {
          await api.put(`/interactions/${this.form.id}/`, this.form);
          alert.success("Interaction updated successfully!");
        } else {
          await api.post("/interactions/", this.form);
          alert.success("Interaction created successfully!");
        }
        this.dialog = false;
        await this.loadInteractions();
      } catch (error) {
        alert.error("Error saving interaction!");
        console.error("Error saving interaction:", error);
      }
    },
    async deleteInteraction(id) {
      this.deleteModal.open({
        title: "Delete Interaction",
        message: `Are you sure you want to delete this interaction?`,
        onConfirm: async () => {
          try {
            await api.delete(`/interactions/${id}/`);
            await this.loadInteractions();
            alert.success("Interaction deleted successfully");
          } catch (error) {
            alert.error("Error deleting interaction");
            console.error("Error deleting interaction:", error);
          }
        },
      });
    },
    async applyFilters(params) {
      this.loading = true;
      const res = await api.get("interactions/", { params });
      this.interactions = res.data;
      this.loading = false;
    },
  },
};
</script>
