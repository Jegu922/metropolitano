<template>
  <v-card
    class="mx-auto pa-4 pa-sm-8"
    elevation="8"
    max-width="450"
    rounded="lg"
  >
    <v-card-title class="text-center text-h5 font-weight-bold mb-6">
      Crear Cuenta
    </v-card-title>

    <v-card-text>
      <v-form @submit.prevent="handleRegister">
        <v-alert
          v-if="error"
          type="error"
          variant="tonal"
          class="mb-4"
          density="compact"
        >
          {{ error }}
        </v-alert>
        <v-alert
          v-if="success"
          type="success"
          variant="tonal"
          class="mb-4"
          density="compact"
        >
          {{ success }}
        </v-alert>

        <v-text-field
          v-model="username"
          label="Nombre de Usuario"
          prepend-inner-icon="mdi-account-outline"
          variant="outlined"
          density="comfortable"
          class="mb-4"
        ></v-text-field>

        <v-text-field
          v-model="nombreCompleto"
          label="Nombre Completo"
          prepend-inner-icon="mdi-card-account-details-outline"
          variant="outlined"
          density="comfortable"
          class="mb-4"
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
        ></v-text-field>

        <v-btn
          :loading="loading"
          type="submit"
          block
          class="mt-4"
          color="blue-darken-4"
          size="large"
        >
          Registrarse
        </v-btn>
      </v-form>
    </v-card-text>
    
    <v-card-actions class="justify-center mt-4">
      <p class="text-center text-body-2">
        ¿Ya tienes una cuenta? 
        <a href="#" @click.prevent="$emit('show-login')" class="text-blue-darken-4 font-weight-bold">
          Inicia sesión aquí
        </a>
      </p>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

defineEmits(['show-login']);

const username = ref('');
const nombreCompleto = ref('');
const password = ref('');
const error = ref(null);
const success = ref(null);
const loading = ref(false);
const showPassword = ref(false);

const handleRegister = async () => {
  error.value = null;
  success.value = null;
  loading.value = true;
  
  if (password.value.length < 8) {
    error.value = "La contraseña debe tener al menos 8 caracteres.";
    loading.value = false;
    return;
  }

  try {
    await axios.post('/api/auth/register/', {
      nombre_usuario: username.value,
      password: password.value,
      nombre_completo: nombreCompleto.value,
    });
    
    success.value = "¡Usuario registrado! Ahora puedes iniciar sesión.";
    username.value = '';
    nombreCompleto.value = '';
    password.value = '';
  } catch (err) {
    if (err.response && err.response.data) {
      const errors = err.response.data;
      let errorMsg = "";
      for (const key in errors) {
        errorMsg += `${key}: ${errors[key].join(', ')} `;
      }
      error.value = errorMsg.trim() || 'Ocurrió un error en el registro.';
    } else {
      error.value = 'No se pudo conectar con el servidor.';
    }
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