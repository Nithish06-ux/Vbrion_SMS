import type { AppProps } from 'next/app'
import Head from 'next/head'
import '../src/index.css'

export default function SchoolApp({ Component, pageProps }: AppProps) {
  return <>
    <Head><title>EduPulse | School Management</title></Head>
    <Component {...pageProps} />
  </>
}
