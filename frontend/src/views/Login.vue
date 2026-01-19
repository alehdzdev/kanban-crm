<template>
  <v-app>
    <div class="d-flex align-center justify-center mt-16">
      <v-card class="pa-8 rounded-lg" elevation="10">
        <v-card-title class="text-h5 text-center fade-in pb-6">
          <div class="text-center">
            <img src="@/assets/panda_logo.png" alt="CRM" height="60" />
          </div>
        </v-card-title>

        <v-card-text class="fade-in">
          <v-form @submit.prevent="handleLogin">
            <v-text-field
              v-model="username"
              label="Username"
              variant="outlined"
              prepend-inner-icon="mdi-account"
              required
            ></v-text-field>

            <v-text-field
              v-model="password"
              :type="showPassword ? 'text' : 'password'"
              label="Password"
              variant="outlined"
              prepend-inner-icon="mdi-lock"
              :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
              @click:append-inner="showPassword = !showPassword"
              required
            ></v-text-field>

            <v-alert v-if="error" type="error" class="mb-3" border="start">
              {{ error }}
            </v-alert>

            <v-btn type="submit" color="primary" block class="mt-2 py-6" :loading="loading"> Login </v-btn>

            <v-btn text block class="mt-4" @click="$router.push('/signup')"> Don't have an account? Sign up </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </div>
  </v-app>
</template>

<script>
import axios from "axios";

export default {
  name: "Login",
  data() {
    return {
      username: "",
      password: "",
      showPassword: false,
      error: "",
      loading: false,
    };
  },
  methods: {
    async handleLogin() {
      this.loading = true;
      this.error = "";

      try {
        const response = await axios.post("http://127.0.0.1:8000/api/token/", {
          username: this.username,
          password: this.password,
        });

        localStorage.setItem("access_token", response.data.access);
        localStorage.setItem("refresh_token", response.data.refresh);

        this.$router.push("/dashboard");
      } catch (err) {
        this.error = "Invalid username or password";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
