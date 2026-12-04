import { Streamlit } from "streamlit-component-lib";

function render(event) {
  const args = event?.detail?.args || {};
  const snapshot = args.snapshot || {};
  if (typeof window.updateRoboFixSnapshot === "function") {
    window.updateRoboFixSnapshot(snapshot);
  } else {
    // Three.js and OrbitControls load asynchronously from the CDN.
    window.__ROBOFIX_PENDING_SNAPSHOT__ = snapshot;
  }
  Streamlit.setFrameHeight(590);
}

Streamlit.events.addEventListener(Streamlit.RENDER_EVENT, render);
Streamlit.setComponentReady();
Streamlit.setFrameHeight(590);
