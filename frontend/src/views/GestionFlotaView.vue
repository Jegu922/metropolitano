<template>
  <v-container fluid class="pa-6">
    <header class="mb-4 d-flex justify-space-between align-center flex-wrap">
      <div>
        <h1 class="text-h4 font-weight-bold text-grey-darken-3">Módulo de Gestión Automatizada</h1>
        <p class="text-grey-darken-1">Simulación de ruta y auditoría de decisiones del sistema.</p>
      </div>
      <v-btn
        color="primary"
        @click="startSimulation"
        :loading="isSimulating"
        prepend-icon="mdi-play-circle-outline"
        size="large"
        class="ma-2"
      >
        Iniciar Simulación de Ruta
      </v-btn>
    </header>

    <v-row>
      <v-col cols="12">
        <v-card elevation="2" rounded="lg">
          <v-card-title>Mapa de la Ruta Principal</v-card-title>
          <v-card-text>
            <div ref="mapContainer" class="map-container"></div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-row>
      <v-col cols="12" lg="5">
        <v-card elevation="2" rounded="lg" class="h-100">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-math-log" start></v-icon>
            Log de Simulación
          </v-card-title>
          <v-divider></v-divider>
          <v-card-text style="max-height: 400px; overflow-y: auto;">
            <div v-if="simulationLog.length === 0" class="text-center text-grey-darken-1">
              Presiona "Iniciar Simulación" para ver los eventos.
            </div>
            <v-timeline v-else side="end" density="compact" truncate-line="both">
              <v-timeline-item
                v-for="(item, i) in simulationLog"
                :key="i"
                :dot-color="getLogColor(item)"
                size="x-small"
              >
                <div class="d-flex text-caption">
                  <strong class="mr-2">{{ i + 1 }}.</strong>
                  <div>{{ item }}</div>
                </div>
              </v-timeline-item>
            </v-timeline>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" lg="7">
        <v-card elevation="2" rounded="lg" class="h-100">
          <v-card-title class="d-flex align-center">
            <v-icon icon="mdi-robot-happy" color="primary" start></v-icon>
            Historial de Decisiones del Algoritmo
          </v-card-title>
          <v-divider></v-divider>
          <v-table hover>
            <thead>
              <tr>
                <th class="text-left">Hora</th>
                <th class="text-left">Estación</th>
                <th class="text-left">Decisión</th>
                <th class="text-left">Estado</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="loading && decisionHistory.length === 0">
                <td colspan="4" class="text-center text-grey-darken-1 py-4">Cargando...</td>
              </tr>
              <tr v-else-if="decisionHistory.length === 0">
                <td colspan="4" class="text-center text-grey-darken-1 py-4">No hay decisiones registradas.</td>
              </tr>
              <tr v-else v-for="(decision, i) in decisionHistory" :key="i">
                <td>{{ new Date(decision.timestamp_decision).toLocaleTimeString() }}</td>
                <td>{{ decision.nombre_estacion }}</td>
                <td>Recoger {{ decision.pasajeros_a_recoger }}pax. con Bus {{ decision.placa_bus }}</td>
                <td>
                  <v-chip :color="statusColors[decision.estado_decision]" size="small">{{ decision.estado_decision }}</v-chip>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import mapboxgl from 'mapbox-gl';
import axios from 'axios';

// --- Estado ---
const decisionHistory = ref([]);
const simulationLog = ref([]);
const loading = ref(true);
const isSimulating = ref(false);
const busLocations = ref([]);
let pollingInterval = null;

const statusColors = {
  'Ejecutada': 'green',
  'Pendiente': 'blue',
  'Cancelada': 'red',
};

// --- Lógica del Mapa ---
const mapContainer = ref(null);
let map = null;
mapboxgl.accessToken = 'pk.eyJ1IjoiamVndTgyIiwiYSI6ImNtZzN6MXR2aDBva24yaW9sOTdocjB6ZTUifQ.doV1v0TAevO9_67DNUSxbw';
const stationPoints = { 'A': [-77.099409, -11.956942], 'B': [-77.092629, -11.967306], 'C': [-77.10649, -11.975122], 'D': [-77.115547, -11.984294] };
const routeGeometry = { type: 'LineString', coordinates: [ [-77.099414,-11.956949],[-77.098982,-11.957401],[-77.098614,-11.957739],[-77.098115,-11.958229],[-77.097847,-11.95851],[-77.097776,-11.958585],[-77.097714,-11.958644],[-77.097128,-11.959205],[-77.09706,-11.95927],[-77.097025,-11.959307],[-77.096997,-11.959334],[-77.096323,-11.959991],[-77.096195,-11.960115],[-77.095444,-11.960848],[-77.095064,-11.961237],[-77.094399,-11.96194],[-77.094136,-11.96222],[-77.094121,-11.962238],[-77.094067,-11.962297],[-77.093984,-11.962391],[-77.093642,-11.962779],[-77.093338,-11.963127],[-77.093299,-11.963168],[-77.093236,-11.963245],[-77.093036,-11.963491],[-77.092968,-11.963579],[-77.092755,-11.963863],[-77.092183,-11.964559],[-77.092136,-11.964617],[-77.092048,-11.964725],[-77.091618,-11.965254],[-77.091645,-11.965326],[-77.091673,-11.965346],[-77.091974,-11.965583],[-77.092261,-11.965864],[-77.092364,-11.965983],[-77.092005,-11.966306],[-77.091709,-11.966607],[-77.092194,-11.967085],[-77.092407,-11.96728],[-77.092533,-11.967401]] };

// --- Funciones ---
const getLogColor = (logItem) => {
  if (logItem.startsWith('DECISIÓN')) return 'primary';
  if (logItem.startsWith('INICIO') || logItem.startsWith('FIN')) return 'green';
  if (logItem.startsWith('ERROR')) return 'red';
  return 'grey';
};

const fetchData = async () => {
  try {
    const [historyRes, locationsRes] = await Promise.all([
      axios.get('/api/historial-decisiones/'),
      axios.get('/api/bus-locations/')
    ]);
    decisionHistory.value = historyRes.data;
    busLocations.value = locationsRes.data;

    // Detiene el polling si la simulación ha terminado (no hay buses en ruta)
    if (locationsRes.data.length === 0 && !isSimulating.value && pollingInterval) {
        clearInterval(pollingInterval);
        pollingInterval = null;
    }
  } catch (error) {
    console.error("Error al cargar datos:", error);
    if(pollingInterval) clearInterval(pollingInterval);
  } finally {
    loading.value = false;
  }
};

const startSimulation = async () => {
  isSimulating.value = true;
  simulationLog.value = ['Generando plan de ruta, por favor espera...'];
  decisionHistory.value = [];
  loading.value = true;
  if (pollingInterval) clearInterval(pollingInterval); // Detiene cualquier sondeo anterior

  try {
    const response = await axios.post('/api/simulacion/iniciar/');
    simulationLog.value = response.data.log;
    
    // Inicia un nuevo polling para la simulación actual
    await fetchData(); // Carga inicial de datos
    pollingInterval = setInterval(fetchData, 3000); // 3 segundos para una animación fluida
  } catch (error) {
    console.error("Error al iniciar la simulación:", error);
    simulationLog.value.push('ERROR: La simulación no pudo completarse. Revisa la consola de Django.');
  } finally {
    isSimulating.value = false;
  }
};

// --- Watcher y Ciclo de Vida ---
watch(busLocations, (newLocations) => {
  if (map && map.getSource('buses')) {
    const geojson = {
      type: 'FeatureCollection',
      features: newLocations.map(bus => ({
        type: 'Feature',
        geometry: { type: 'Point', coordinates: bus.coordinates },
        properties: { placa: bus.placa }
      }))
    };
    map.getSource('buses').setData(geojson);
  }
});

onMounted(() => {
  if (mapContainer.value) {
    map = new mapboxgl.Map({
      container: mapContainer.value,
      style: 'mapbox://styles/mapbox/streets-v12',
      center: [-77.10, -11.97],
      zoom: 13,
    });

    map.on('load', () => {
      map.addSource('route', { 'type': 'geojson', 'data': routeGeometry });
      map.addLayer({ 'id': 'route', 'type': 'line', 'source': 'route', 'paint': { 'line-color': '#064d94', 'line-width': 6 } });
      
      for (const [name, coords] of Object.entries(stationPoints)) {
        const el = document.createElement('div');
        el.className = 'station-marker';
        el.innerText = name;
        new mapboxgl.Marker(el).setLngLat(coords).addTo(map);
      }
      
      map.addSource('buses', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
      map.addLayer({
        id: 'buses-layer',
        type: 'symbol',
        source: 'buses',
        layout: { 'icon-image': 'bus', 'icon-size': 1.5, 'icon-allow-overlap': true }
      });

      fetchData(); // Carga los datos del historial al montar la página
    });
  }
});

onUnmounted(() => {
  if (pollingInterval) clearInterval(pollingInterval);
  if (map) map.remove();
});
</script>

<style>
.map-container {
  height: 400px;
  border-radius: 8px;
}
.station-marker {
  background-color: #064d94;
  color: white;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  font-weight: bold;
  border: 2px solid white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
</style>