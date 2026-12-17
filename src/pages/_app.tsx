import type { AppProps } from "next/app";
import Head from "next/head";
import "leaflet/dist/leaflet.css";
import "../styles/globals.css";

export default function App({ Component, pageProps }: AppProps) {
  return (
    <>
      <Head>
        <link rel="stylesheet" href="/css/ews-theme.css" />
        <link rel="stylesheet" href="/vendor/leaflet.css" />
      </Head>
      <Component {...pageProps} />
    </>
  );
}
