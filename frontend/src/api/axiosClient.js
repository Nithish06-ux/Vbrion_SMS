// Preconfigured Axios client supporting FastAPI JWT Bearer + HttpOnly refresh cookie + CSRF double-submit.
import axios from 'axios';

const readCookie = (name) => {
  const match = document.cookie.match(new RegExp(`(?:^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[1]) : null;
};

const axiosClient = axios.create({
  baseURL: '/api/v1',
  withCredentials: true,
});

axiosClient.interceptors.request.use((config) => {
  const method = (config.method || 'get').toUpperCase();
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    const csrf = readCookie('sms_csrf_token');
    if (csrf) config.headers['X-CSRF-Token'] = csrf;
  }
  return config;
});

let refreshPromise = null;

axiosClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const detail = error.response?.data?.detail;
    if (Array.isArray(detail)) {
      error.response.data.detail = detail.map(item => item.msg).join(' ? ');
    }
    const isAuthEndpoint = original?.url?.includes('/auth/login') || original?.url?.includes('/auth/refresh');
    if (error.response?.status === 401 && readCookie("sms_csrf_token") && !original?._retry && !isAuthEndpoint) {
      original._retry = true;
      try {
        if (!refreshPromise) {
          refreshPromise = axiosClient.post('/auth/refresh', {})
            .finally(() => { refreshPromise = null; });
        }
        await refreshPromise;
        return axiosClient(original);
      } catch {
        window.dispatchEvent(new Event('sms:expired'));
      }
    }
    return Promise.reject(error);
  }
);

export default axiosClient;
