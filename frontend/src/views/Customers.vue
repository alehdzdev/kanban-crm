<template>
  <v-card>
    <v-card-title>
      Customers Management
      <v-spacer></v-spacer>
      <v-btn color="primary" @click="openDialog()">
        <v-icon left>mdi-plus</v-icon>
        Add Customer
      </v-btn>
    </v-card-title>
    <FilterBar :filters="filtersConfig" @change="applyFilters" />

    <v-card-text>
      <v-data-table :headers="headers" :items="customers" :loading="loading">
        <template v-slot:item.actions="{ item }">
          <v-icon small class="mr-2" @click="openDialog(item)"> mdi-pencil </v-icon>
          <v-icon small @click="deleteCustomer(item.id)"> mdi-delete </v-icon>
        </template>
      </v-data-table>
    </v-card-text>
  </v-card>

  <v-dialog v-model="dialog" max-width="600px">
    <v-card>
      <v-card-title>
        {{ editMode ? "Edit Customer" : "Add Customer" }}
      </v-card-title>

      <v-card-text>
        <v-form ref="formRef" @submit.prevent="saveCustomer">
          <v-text-field v-model="form.name" label="Name" :rules="[rules.required]"></v-text-field>

          <v-text-field
            v-model="form.email"
            label="Email"
            type="email"
            :rules="[rules.required, rules.email]"
          ></v-text-field>

          <v-text-field v-model="form.phone" label="Phone"></v-text-field>

          <v-text-field v-model="form.company" label="Company"></v-text-field>

          <v-textarea v-model="form.address" label="Address"></v-textarea>
        </v-form>
      </v-card-text>

      <v-card-actions>
        <v-spacer></v-spacer>
        <v-btn text @click="dialog = false">Cancel</v-btn>
        <v-btn color="primary" @click="saveCustomer">Save</v-btn>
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
  name: "Customers",
  components: {
    Layout,
    FilterBar,
  },
  data() {
    return {
      filtersConfig: [
        { type: "text", field: "name", label: "Name" },
        { type: "text", field: "email", label: "Email" },
        { type: "date", field: "created_at", label: "Created At" },
      ],
      customers: [],
      loading: false,
      dialog: false,
      editMode: false,

      headers: [
        { title: "Name", key: "name" },
        { title: "Email", key: "email" },
        { title: "Phone", key: "phone" },
        { title: "Company", key: "company" },
        { title: "Address", key: "address" },
        { title: "Actions", key: "actions", sortable: false },
      ],

      form: {
        name: "",
        email: "",
        phone: "",
        company: "",
        address: "",
      },
      deleteModal: useDeleteModal(),
      rules: {
        required: (v) => !!v || "Required field",
        email: (v) => /.+@.+\..+/.test(v) || "Invalid email",
      },
    };
  },

  async mounted() {
    await this.loadCustomers();
  },

  methods: {
    async loadCustomers() {
      this.loading = true;
      try {
        const response = await api.get("/customers/");
        this.customers = response.data;
      } catch (error) {
        console.error("Error loading customers:", error);
      } finally {
        this.loading = false;
      }
    },

    openDialog(customer = null) {
      if (customer) {
        this.editMode = true;
        this.form = { ...customer };
      } else {
        this.editMode = false;
        this.form = {
          name: "",
          email: "",
          phone: "",
          company: "",
          address: "",
        };
      }
      this.dialog = true;
    },

    async saveCustomer() {
      const { valid } = await this.$refs.formRef.validate();
      if (!valid) return;

      try {
        if (this.editMode) {
          await api.put(`/customers/${this.form.id}/`, this.form);
          alert.success("Customer updated successfully!");
        } else {
          await api.post("/customers/", this.form);
          alert.success("Customer created successfully!");
        }
        this.dialog = false;
        await this.loadCustomers();
      } catch (error) {
        alert.error("Error saving customer!");
        console.error("Error saving customer:", error);
      }
    },

    async deleteCustomer(id) {
      this.deleteModal.open({
        title: "Delete Customer",
        message: `Are you sure you want to delete this customer?`,
        onConfirm: async () => {
          try {
            await api.delete(`/customers/${id}/`);
            await this.loadCustomers();
            alert.success("Customer deleted successfully");
          } catch (error) {
            alert.error("Error deleting customer");
            console.error("Error deleting customer:", error);
          }
        },
      });
    },
    async applyFilters(params) {
      this.loading = true;
      const res = await api.get("customers/", { params });
      this.customers = res.data;
      this.loading = false;
    },
  },
};
</script>
