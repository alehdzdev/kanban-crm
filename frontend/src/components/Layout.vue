<template>
  <v-app>
    <v-app-bar color="primary" dark>
      <v-btn icon class="mr-2 d-md-none" @click="drawer = !drawer">
        <v-icon>mdi-menu</v-icon>
      </v-btn>

      <v-app-bar-title class="pt-2 d-none d-md-flex">
        <img src="@/assets/panda_logo_white.png" alt="CRM" height="60" />
      </v-app-bar-title>

      <v-spacer></v-spacer>

      <v-btn icon @click="logout">
        <v-icon>mdi-logout</v-icon>
      </v-btn>
    </v-app-bar>

    <v-navigation-drawer v-model="drawer" :permanent="!isMobile" :temporary="isMobile">
      <v-list>
        <v-list-item to="/dashboard" prepend-icon="mdi-view-dashboard" title="Dashboard"></v-list-item>
        <v-list-item to="/customers" prepend-icon="mdi-account-group" title="Customers"></v-list-item>
        <v-list-item to="/contacts" prepend-icon="mdi-card-account-details" title="Contacts"></v-list-item>
        <v-list-item to="/interactions" prepend-icon="mdi-comment-text-multiple" title="Interactions"></v-list-item>
        <v-list-item to="/leads" prepend-icon="mdi-trending-up" title="Leads"></v-list-item>
        <v-list-item to="/deals" prepend-icon="mdi-cash-multiple" title="Deals"></v-list-item>
      </v-list>
    </v-navigation-drawer>

    <v-main>
      <v-container fluid>
        <router-view />
      </v-container>
    </v-main>
  </v-app>
</template>

<script>
import { useDisplay } from "vuetify";

export default {
  name: "Layout",

  setup() {
    const { mdAndUp } = useDisplay();

    return {
      isMobile: !mdAndUp,
    };
  },

  data() {
    return {
      drawer: true,
    };
  },

  computed: {
    pageTitle() {
      return this.$route.meta.title || "Dashboard";
    },
  },

  methods: {
    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      this.$router.push("/login");
    },
  },
};
</script>
