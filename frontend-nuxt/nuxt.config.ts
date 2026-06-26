// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-03-01',
  devtools: { enabled: true },

  components: [
    {
      path: '~/components',
      pathPrefix: false,
    },
  ],

  css: [
    'bootstrap/dist/css/bootstrap-grid.min.css',
    'bootstrap/dist/css/bootstrap-utilities.min.css',
    '@fontsource/onest/400.css',
    '@fontsource/onest/500.css',
    '@fontsource/onest/600.css',
    '@fontsource/onest/700.css',
    '@fontsource/golos-text/400.css',
    '@fontsource/golos-text/500.css',
    '@fontsource/golos-text/600.css',
    '~/assets/scss/main.scss',
  ],

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000',
    },
  },

  app: {
    head: {
      title: 'Rent Platform',
      htmlAttrs: { lang: 'ru' },
    },
  },
})
