<template>
  <v-container fluid class="pa-6">
    <header class="mb-4">
      <h1 class="text-h4 font-weight-bold text-grey-darken-3">Módulo de Analítica y Reportes</h1>
      <p class="text-grey-darken-1">Métricas clave, análisis históricos y generación de reportes.</p>
    </header>

    <v-row>
      <v-col v-for="metric in metrics" :key="metric.title" cols="12" sm="6" md="3">
        <v-card class="mx-auto" elevation="2" rounded="lg">
          <v-card-text>
            <div class="d-flex align-center">
              <v-avatar :color="metric.color" size="50" class="mr-4">
                <v-icon :icon="metric.icon" color="white" size="x-large"></v-icon>
              </v-avatar>
              <div>
                <h6 class="text-subtitle-1 font-weight-semibold text-grey-darken-1">{{ metric.title }}</h6>
                <h4 class="text-h5 font-weight-bold text-grey-darken-4">{{ metric.value }}</h4>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-row class="mt-4">
      <v-col cols="12" lg="7">
        <v-card elevation="2" rounded="lg" class="h-100">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-history" color="primary" start></v-icon>
            Análisis Histórico: Aforo Promedio Diario
          </v-card-title>
          <v-divider></v-divider>
          <v-card-text class="d-flex flex-column justify-center align-center text-center text-grey-lighten-1" style="min-height: 350px;">
            <v-icon icon="mdi-chart-gantt" size="64" class="mb-4"></v-icon>
            <p>Visualización de datos históricos para la mejora continua.</p>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" lg="5">
        <v-card elevation="2" rounded="lg" class="h-100">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-file-document-edit" color="green" start></v-icon>
            Generación de Reportes
          </v-card-title>
          <v-divider></v-divider>
          <v-card-text>
            <p class="text-body-2 text-grey-darken-1 mb-4">Selecciona los parámetros para generar un reporte de desempeño.</p>
            <v-form>
              <v-select
                label="Tipo de Reporte"
                :items="reportTypes"
                variant="outlined"
                density="comfortable"
                class="mb-4"
              ></v-select>
              <v-text-field
                label="Rango de Fechas"
                variant="outlined"
                density="comfortable"
                prepend-inner-icon="mdi-calendar-range"
                class="mb-4"
                hint="Ej: 2025-09-01 a 2025-09-28"
              ></v-text-field>
              <v-select
                label="Formato"
                :items="['PDF', 'Excel (CSV)', 'JSON']"
                variant="outlined"
                density="comfortable"
                class="mb-4"
              ></v-select>
              <v-btn block color="green" size="large">
                <v-icon left>mdi-download</v-icon>
                Generar Reporte
              </v-btn>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref } from 'vue';

const metrics = ref([
  { title: 'Tiempo Promedio de Espera', value: '3.5 min', icon: 'mdi-timer-sand', color: 'purple' },
  { title: 'Eficiencia de Flota', value: '92%', icon: 'mdi-bus-clock', color: 'teal' },
  { title: 'Pasajeros por Viaje', value: '85', icon: 'mdi-account-multiple', color: 'indigo' },
  { title: 'Alertas por Hora', value: '1.2', icon: 'mdi-alert-circle-check', color: 'pink' },
]);

const reportTypes = ref([
  'Reporte de Aforo por Estación',
  'Reporte de Eficiencia de Flota',
  'Historial de Alertas',
  'Reporte de Tiempos de Viaje',
]);
</script>