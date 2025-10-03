<template>
  <v-layout class="split-container">
    <v-sheet
      class="d-none d-md-flex flex-column align-center justify-center branding-panel text-center"
      color="#064d94"
    >
      <div> <v-img
          src="https://metrolima.info/wp-content/uploads/2024/04/logo-white.webp"
          alt="Logo Metrolima"
          max-width="250"
          class="mb-6"
        ></v-img>
        <h1 class="text-h4 font-weight-light text-white">
          Sistema de Gestión de Aforos y Flota
        </h1>
      </div>
    </v-sheet>

    <v-sheet class="d-flex align-center justify-center flex-grow-1 pa-4">
      <RouterView @show-register="goToRegister" @show-login="goToLogin" />
    </v-sheet>
  </v-layout>
</template>

<script setup>
import { useRouter } from 'vue-router';
const router = useRouter();

const goToLogin = () => router.push('/login');
const goToRegister = () => router.push('/register');
</script>

<style scoped>
.split-container {
  height: 100vh;
}
.branding-panel {
  flex-basis: 50%;
}
</style>