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
          <v-form @submit.prevent="handleSignup">
            <v-text-field
              v-model="username"
              label="Username"
              variant="outlined"
              prepend-inner-icon="mdi-account"
              required
            ></v-text-field>

            <v-text-field
              v-model="email"
              label="Email"
              type="email"
              variant="outlined"
              prepend-inner-icon="mdi-email"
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

            <v-text-field
              v-model="confirmPassword"
              :type="showConfirmPassword ? 'text' : 'password'"
              label="Confirm Password"
              variant="outlined"
              prepend-inner-icon="mdi-lock-check"
              :append-inner-icon="showConfirmPassword ? 'mdi-eye-off' : 'mdi-eye'"
              @click:append-inner="showConfirmPassword = !showConfirmPassword"
              required
            ></v-text-field>

            <v-alert v-if="error" type="error" class="mb-3" border="start">
              {{ error }}
            </v-alert>

            <v-alert v-if="success" type="success" class="mb-3" border="start">
              {{ success }}
            </v-alert>

            <v-btn type="submit" color="primary" block class="mt-2 py-6" :loading="loading"> Sign Up </v-btn>

            <v-btn text block class="mt-4" @click="$router.push('/login')"> Already have an account? Login </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </div>
  </v-app>
</template>

<script>
import axios from "axios";

export default {
  name: "Signup",
  data() {
    return {
      username: "",
      email: "",
      password: "",
      confirmPassword: "",
      showPassword: false,
      showConfirmPassword: false,
      error: "",
      success: "",
      loading: false,
    };
  },
  methods: {
    async handleSignup() {
      this.loading = true;
      this.error = "";
      this.success = "";

      if (this.password !== this.confirmPassword) {
        this.error = "Passwords do not match";
        this.loading = false;
        return;
      }

      try {
        await axios.post("http://127.0.0.1:8000/api/register/", {
          username: this.username,
          email: this.email,
          password: this.password,
        });

        this.success = "Account created successfully! Redirecting to login...";
        setTimeout(() => this.$router.push("/login"), 2000);
      } catch (err) {
        this.error = err.response?.data?.email?.[0] || err.response?.data?.username?.[0] || "Registration failed";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
