<template>
  <v-card
    class="mx-auto pa-4 pa-sm-8"
    elevation="8"
    max-width="450"
    rounded="lg"
  >
    <v-card-title class="text-center text-h5 font-weight-bold mb-6">
      Iniciar Sesión
    </v-card-title>

    <v-card-text>
      <v-form @submit.prevent="handleLogin">
        <v-alert
          v-if="error"
          type="error"
          variant="tonal"
          class="mb-4"
          density="compact"
        >
          {{ error }}
        </v-alert>

        <v-text-field
          v-model="username"
          label="Nombre de Usuario"
          prepend-inner-icon="mdi-account-outline"
          variant="outlined"
          density="comfortable"
          class="mb-4"
          :rules="[v => !!v || 'El usuario es requerido']"
        ></v-text-field>

        <v-text-field
          v-model="password"
          label="Contraseña"
          prepend-inner-icon="mdi-lock-outline"
          variant="outlined"
          density="comfortable"
          :type="showPassword ? 'text' : 'password'"
          :append-inner-icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
          @click:append-inner="showPassword = !showPassword"
          :rules="[v => !!v || 'La contraseña es requerida']"
        ></v-text-field>

        <v-btn
          :loading="loading"
          type="submit"
          block
          class="mt-4"
          color="blue-darken-4"
          size="large"
        >
          Ingresar
        </v-btn>
      </v-form>
    </v-card-text>
    
    <v-card-actions class="justify-center mt-4">
      <p class="text-center text-body-2">
        ¿No tienes una cuenta? 
        <a href="#" @click.prevent="$emit('show-register')" class="text-blue-darken-4 font-weight-bold">
          Regístrate aquí
        </a>
      </p>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { ref } from 'vue';
import { useAuthStore } from '@/stores/auth';

defineEmits(['show-register']);

const authStore = useAuthStore();
const username = ref('');
const password = ref('');
const error = ref(null);
const loading = ref(false);
const showPassword = ref(false);

const handleLogin = async () => {
  error.value = null;
  loading.value = true;
  try {
    await authStore.login({
      nombre_usuario: username.value,
      password: password.value,
    });
  } catch (err) {
    error.value = err || 'Ocurrió un error al intentar iniciar sesión.';
  } finally {
    loading.value = false;
  }
};
</script>

<style scoped>
a {
  text-decoration: none;
}
</style>