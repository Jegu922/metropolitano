<template>
  <v-layout>
    <v-navigation-drawer
      v-model="drawer"
      app
      permanent
      color="grey-darken-4"
      width="260"
    >
      <v-sheet
        color="grey-darken-4"
        class="pa-4 text-center"
      >
        <img src="https://metrolima.info/wp-content/uploads/2024/04/logo-white.webp" alt="Logo Metrolima" class="mx-auto mb-4" width="120">
        
        <v-card class="mx-auto mt-4" color="grey-darken-3" variant="outlined">
            <v-card-text>
                <h5 class="text-h6 font-weight-medium">{{ authStore.userFullName }}</h5>
                <p class="text-body-2 text-grey-lighten-1">{{ authStore.userName }}</p>
            </v-card-text>
        </v-card>
      </v-sheet>

      <v-divider></v-divider>

      <v-list nav>
        <v-list-item
          prepend-icon="mdi-view-dashboard"
          title="Dashboard"
          to="/dashboard"
          exact
        ></v-list-item>
        <v-list-item
          prepend-icon="mdi-video-box"
          title="Monitoreo"
          to="/monitoreo"
          exact
        ></v-list-item>
        <v-list-item
          prepend-icon="mdi-cpu-64-bit"
          title="Control Central"
          to="/control-central"
          exact
        ></v-list-item>
        <v-list-item
          prepend-icon="mdi-truck"
          title="Gestión de Flota"
          to="/gestion-flota"
          exact
        ></v-list-item>
        <v-list-item
          prepend-icon="mdi-chart-bar"
          title="Analítica"
          to="/analitica" exact
        ></v-list-item>
      </v-list>

      <template v-slot:append>
        <div class="pa-2">
          <v-btn block color="red" @click="authStore.logout()">
            <v-icon left>mdi-logout</v-icon>
            Cerrar Sesión
          </v-btn>
        </div>
      </template>
    </v-navigation-drawer>

    <v-main style="background-color: #f4f6f9;">
      <RouterView />
    </v-main>
  </v-layout>
</template>

<script setup>
import { ref } from 'vue';
import { useAuthStore } from '@/stores/auth';
const authStore = useAuthStore();
const drawer = ref(true);
</script>