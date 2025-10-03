<template>
  <v-container fluid class="pa-6">
    <header class="mb-4">
      <h1 class="text-h4 font-weight-bold text-grey-darken-3">Dashboard Operativo</h1>
      <p class="text-grey-darken-1">Resumen del estado del sistema en tiempo real.</p>
    </header>
    <v-row>
      <v-col v-for="card in statCards" :key="card.title" cols="12" md="6" xl="3">
        </v-col>
    </v-row>
    </v-container>
</template>

<script setup>
import { ref } from 'vue';
const statCards = ref([
  { title: 'Aforo General', value: '0%', icon: 'mdi-account-group', color: 'blue' },
  { title: 'Buses en Ruta', value: '0', icon: 'mdi-bus', color: 'green' },
  { title: 'Alertas Activas', value: '0', icon: 'mdi-alert-triangle', color: 'red' },
  { title: 'Estación Crítica', value: '--', icon: 'mdi-bus-stop-unpresent', color: 'orange' },
]);
</script>