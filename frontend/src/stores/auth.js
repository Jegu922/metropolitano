import { defineStore } from 'pinia'
import axios from 'axios'
import router from '@/router'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user')),
    token: localStorage.getItem('token'),
  }),
  getters: {
    isAuthenticated: (state) => !!state.token,
    userName: (state) => (state.user ? state.user.nombre_usuario : 'Invitado'),
    userFullName: (state) => (state.user ? state.user.nombre_completo : 'Usuario Anónimo'),
  },
  actions: {
    async login(credentials) {
      try {
        const response = await axios.post('/api/auth/login/', credentials);
        
        const { token, user } = response.data;
        this.token = token;
        this.user = user;

        localStorage.setItem('token', token);
        localStorage.setItem('user', JSON.stringify(user));

        axios.defaults.headers.common['Authorization'] = `Token ${token}`;

        router.push('/dashboard');
      } catch (error) {
        throw error.response.data.error;
      }
    },
    logout() {
      this.token = null;
      this.user = null;
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      delete axios.defaults.headers.common['Authorization'];
      router.push('/login');
    },
  },
})