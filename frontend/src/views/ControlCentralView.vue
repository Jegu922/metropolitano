<template>
  <v-container fluid class="pa-6">
    <header class="mb-4">
      <h1 class="text-h4 font-weight-bold text-grey-darken-3">Módulo de Control Centralizado</h1>
      <p class="text-grey-darken-1">Gestión de alertas y asignación manual de flota.</p>
    </header>

    <div v-if="loading" class="text-center">
      <v-progress-circular indeterminate color="primary" size="64"></v-progress-circular>
      <p class="mt-4">Cargando datos...</p>
    </div>
    <v-alert v-else-if="error" type="error" variant="tonal" class="mb-6">
      {{ error }}
    </v-alert>

    <v-row v-else>
      <v-col cols="12" lg="7">
        <v-card elevation="2" rounded="lg" class="mb-6">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-alert-decagram" color="red" start></v-icon>
            Alertas Activas
          </v-card-title>
          <v-divider></v-divider>
          
          <v-list v-if="alerts.length > 0" lines="two" class="py-0">
            <template v-for="(alert, i) in alerts" :key="i">
              <v-list-item class="pa-0">
                <v-alert :color="alert.color" :icon="false" border="start" density="comfortable" variant="tonal" rounded="0">
                  <div class="d-flex w-100 justify-space-between">
                    <h6 class="text-subtitle-1 font-weight-bold">Nivel {{ alert.level }}: {{ alert.station }}</h6>
                    <small>{{ alert.time }}</small>
                  </div>
                  <p class="mb-2 text-body-2">{{ alert.message }}</p>
                  <v-btn :color="alert.color" size="small" variant="flat">{{ alert.actionText }}</v-btn>
                </v-alert>
              </v-list-item>
              <v-divider v-if="i < alerts.length - 1"></v-divider>
            </template>
          </v-list>
          <v-card-text v-else class="text-center text-grey-darken-1">
            <v-icon icon="mdi-check-circle-outline" color="green" size="large"></v-icon>
            <p class="mt-2">No hay alertas activas en este momento.</p>
          </v-card-text>
        </v-card>

        <v-card elevation="2" rounded="lg">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-send" color="primary" start></v-icon>
            Despacho Manual de Bus
          </v-card-title>
          <v-divider></v-divider>
          <v-card-text>
            <v-form>
              <v-row>
                <v-col cols="12" md="6">
                  <v-select
                    label="Bus Disponible"
                    :items="despachoData.availableBuses"
                    item-title="placa"
                    item-value="id_bus"
                    variant="outlined"
                    density="comfortable"
                    no-data-text="No hay buses disponibles"
                  >
                    <template v-slot:item="{ props, item }">
                      <v-list-item v-bind="props" :subtitle="'Cap. ' + item.raw.capacidad_maxima_pasajeros"></v-list-item>
                    </template>
                  </v-select>
                </v-col>
                <v-col cols="12" md="6">
                  <v-select
                    label="Estación de Origen"
                    :items="despachoData.stationList"
                    item-title="nombre_estacion"
                    item-value="id_estacion"
                    variant="outlined"
                    density="comfortable"
                  ></v-select>
                </v-col>
                <v-col cols="12" md="6">
                  <v-text-field
                    label="Pasajeros a Recoger"
                    type="number"
                    variant="outlined"
                    density="comfortable"
                    model-value="50"
                  ></v-text-field>
                </v-col>
                <v-col cols="12" md="6" class="d-flex align-center">
                  <v-btn color="primary" block size="large">Confirmar Despacho</v-btn>
                </v-col>
              </v-row>
            </v-form>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" lg="5">
        <v-card elevation="2" rounded="lg" class="h-100">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-bus-multiple" color="green" start></v-icon>
            Estado de la Flota
          </v-card-title>
          <v-divider></v-divider>
          <v-table>
            <thead>
              <tr>
                <th class="text-left">Placa</th>
                <th class="text-left">Estado</th>
                <th class="text-left">Ubicación</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="bus in fleetStatus" :key="bus.placa">
                <td>{{ bus.placa }}</td>
                <td>
                  <v-chip :color="busStatusColors[bus.estado]" size="small">{{ bus.estado }}</v-chip>
                </td>
                <td>{{ bus.location || '--' }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import axios from 'axios';

const loading = ref(true);
const error = ref(null);
let pollingInterval = null;

const alerts = ref([]);
const fleetStatus = ref([]);
const despachoData = ref({ availableBuses: [], stationList: [] });

const busStatusColors = {
  'Inactivo': 'grey',
  'En Estacion': 'blue',
  'En Ruta': 'green',
  'Mantenimiento': 'orange',
};

const fetchData = async () => {
  error.value = null; // Limpia errores previos en cada sondeo
  try {
    const [alertsRes, flotaRes, despachoRes] = await Promise.all([
      axios.get('/api/alertas/'),
      axios.get('/api/flota/'),
      axios.get('/api/despacho-data/'),
    ]);
    alerts.value = alertsRes.data;
    fleetStatus.value = flotaRes.data;
    despachoData.value = despachoRes.data;
  } catch (err) {
    console.error("Error fetching control data:", err);
    error.value = "No se pudieron cargar los datos de control.";
    if (pollingInterval) clearInterval(pollingInterval);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchData();
  pollingInterval = setInterval(fetchData, 7000); // Actualiza cada 7 segundos
});

onUnmounted(() => {
  clearInterval(pollingInterval);
});
</script>