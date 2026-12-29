const api = process.env.FASTAPI_ORIGIN || 'http://127.0.0.1:8000'
export default {
  experimental: { cpus: 2 },
  async rewrites() {
    return { beforeFiles: [{ source: '/api/:path*', destination: api + '/api/:path*' }] }
  },
}
