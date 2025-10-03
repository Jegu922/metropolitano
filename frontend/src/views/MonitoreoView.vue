<template>
  <v-container fluid class="pa-6">
    <header class="mb-4">
      <h1 class="text-h4 font-weight-bold text-grey-darken-3">Módulo de Monitoreo Inteligente</h1>
      <p class="text-grey-darken-1">Estado de la red de sensores y flujo de datos en tiempo real.</p>
    </header>

    <div v-if="loading" class="text-center">
      <v-progress-circular indeterminate color="primary" size="64"></v-progress-circular>
      <p class="mt-4 text-grey-darken-1">Cargando datos de monitoreo...</p>
    </div>

    <v-alert v-else-if="error" type="error" variant="tonal">
      No se pudieron cargar los datos. Por favor, intente de nuevo más tarde.
      <br><small>{{ error }}</small>
    </v-alert>

    <template v-else>
      <v-row>
        <v-col v-for="station in stations" :key="station.id_estacion" cols="12" md="6">
          <v-card elevation="2" rounded="lg">
            <v-card-title class="d-flex align-center text-blue-darken-4">
              <v-icon start icon="mdi-map-marker"></v-icon>
              {{ station.nombre_estacion }}
            </v-card-title>
            
            <v-card-text class="py-0">
              <div class="d-flex justify-space-between align-center">
                <div class="d-flex align-baseline">
                  <span class="text-h4 font-weight-bold">{{ station.aforo_actual }}</span>
                  <span class="text-grey-darken-1 ml-1">/ {{ station.capacidad_maxima }} usuarios</span>
                </div>
                <v-chip :color="getAforoColor(station.aforo_actual, station.capacidad_maxima)">
                  {{ calculatePercentage(station.aforo_actual, station.capacidad_maxima) }}%
                </v-chip>
              </div>
              <v-progress-linear
                :model-value="calculatePercentage(station.aforo_actual, station.capacidad_maxima)"
                :color="getAforoColor(station.aforo_actual, station.capacidad_maxima)"
                height="7"
                rounded
                class="mt-2"
              ></v-progress-linear>
            </v-card-text>
            <v-divider class="mt-4"></v-divider>

            <v-table v-if="station.sensores.length" density="compact">
              <thead>
                <tr>
                  <th class="text-left">ID Sensor</th>
                  <th class="text-left">Ubicación</th>
                  <th class="text-left">Estado</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="sensor in station.sensores" :key="sensor.id_sensor">
                  <td>{{ sensor.id_sensor }}</td>
                  <td>{{ sensor.ubicacion_puerta }}</td>
                  <td>
                    <v-chip :color="statusInfo[sensor.estado.toLowerCase()]?.color || 'grey'" size="small" label>
                      {{ sensor.estado }}
                    </v-chip>
                  </td>
                </tr>
              </tbody>
            </v-table>
            <v-card-text v-else class="text-center text-grey-lighten-1">
              No hay sensores registrados para esta estación.
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
      
      <v-row class="mt-4">
        <v-col cols="12" lg="7">
          <v-card elevation="2" rounded="lg">
            <v-card-title class="d-flex align-center">
              <v-icon start icon="mdi-broadcast"></v-icon>
              Visor de Eventos en Tiempo Real
            </v-card-title>
            <v-table>
              <thead>
                <tr>
                  <th class="text-left">Hora</th>
                  <th class="text-left">Estación</th>
                  <th class="text-left">Sensor</th>
                  <th class="text-center">Evento</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="liveEvents.length === 0">
                  <td colspan="4" class="text-center text-grey-lighten-1 py-4">
                    No hay eventos recientes para mostrar.
                  </td>
                </tr>
                <tr v-else v-for="event in liveEvents" :key="event.id_registro">
                  <td>{{ new Date(event.timestamp_evento).toLocaleTimeString() }}</td>
                  <td>{{ event.nombre_estacion }}</td>
                  <td>{{ event.id_sensor_str }}</td>
                  <td class="text-center">
                    <v-icon :color="event.tipo_evento === 'Entrada' ? 'green' : 'red'">
                      {{ event.tipo_evento === 'Entrada' ? 'mdi-arrow-up-circle' : 'mdi-arrow-down-circle' }}
                    </v-icon>
                    <span class="ml-2">{{ event.tipo_evento }}</span>
                  </td>
                </tr>
              </tbody>
            </v-table>
          </v-card>
        </v-col>
        <v-col cols="12" lg="5">
           <v-card elevation="2" rounded="lg" class="h-100">
             <v-card-title class="d-flex align-center">
               <v-icon start icon="mdi-chart-line"></v-icon>
               Gráfico de Flujo (Últimos 30 Min.)
             </v-card-title>
             <v-card-text class="text-center d-flex flex-column justify-center align-center">
               <p class="text-grey-darken-1 mb-4">Visualización del total de entradas y salidas.</p>
               <v-img src="https://i.imgur.com/eBwD23j.png" class="rounded" alt="Gráfico de ejemplo"></v-img>
             </v-card-text>
           </v-card>
        </v-col>
      </v-row>
    </template>
  </v-container>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import axios from 'axios';

const stations = ref([]);
const liveEvents = ref([]); // <-- AÑADIDO: Estado para los eventos
const loading = ref(true);
const error = ref(null);
let pollingInterval = null;

const statusInfo = ref({
  operativo: { color: 'green' },
  fallo: { color: 'red' },
  mantenimiento: { color: 'orange' },
});

const calculatePercentage = (current, max) => {
  if (!max || max === 0) return 0;
  return Math.round((current / max) * 100);
};

const getAforoColor = (current, max) => {
  const percentage = calculatePercentage(current, max);
  if (percentage >= 80) return 'red';
  if (percentage >= 70) return 'orange';
  return 'green';
};

// CORREGIDO: Renombramos la función y ahora busca ambos tipos de datos
const fetchData = async () => {
  error.value = null;
  try {
    // Hacemos ambas peticiones al mismo tiempo para mayor eficiencia
    const [stationsResponse, eventsResponse] = await Promise.all([
      axios.get('/api/monitoreo/'),
      axios.get('/api/eventos/')
    ]);
    stations.value = stationsResponse.data;
    liveEvents.value = eventsResponse.data; // <-- Guardamos los eventos en su estado
  } catch (err) {
    console.error("Error al cargar los datos:", err);
    error.value = err.message || 'Error desconocido del servidor.';
    if (pollingInterval) clearInterval(pollingInterval);
  } finally {
    if (loading.value) {
      loading.value = false;
    }
  }
};

onMounted(() => {
  fetchData();
  pollingInterval = setInterval(fetchData, 1000); // 5 segundos
});

onUnmounted(() => {
  clearInterval(pollingInterval);
});
</script>