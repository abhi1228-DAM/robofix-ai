import { Streamlit } from "streamlit-component-lib";

function render(event) {
  const args = event?.detail?.args || {};
  const snapshot = args.snapshot || {};
  if (typeof window.updateRoboFixMap === "function") {
    window.updateRoboFixMap(snapshot);
  }
  Streamlit.setFrameHeight(590);
}

Streamlit.events.addEventListener(Streamlit.RENDER_EVENT, render);
Streamlit.setComponentReady();
Streamlit.setFrameHeight(590);
