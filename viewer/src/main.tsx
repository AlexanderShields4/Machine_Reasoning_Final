import "@fontsource-variable/schibsted-grotesk";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./styles/tokens.css";
import "./styles/app.css";
import { TileSheet } from "./render/TileSheet";
import { App } from "./ui/App";

const sheet = new URLSearchParams(location.search).has("sheet");

createRoot(document.getElementById("root")!).render(
  <StrictMode>{sheet ? <TileSheet /> : <App />}</StrictMode>,
);
