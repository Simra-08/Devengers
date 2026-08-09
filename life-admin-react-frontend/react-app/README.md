# Life Admin Autopilot — React frontend

A React rewrite of the original frontend, styled with a custom "desk at night /
paperwork" design system and a few animated components from React Bits
(reactbits.dev): ShinyText, GradientText, SpotlightCard, CountUp.

## Setup

1. Make sure your FastAPI backend is running on http://127.0.0.1:8000
   (see backend/ instructions from earlier).
2. From this folder, install dependencies:

   npm install

3. Start the dev server:

   npm run dev

4. Open the URL Vite prints (defaults to http://localhost:5500).

The old vanilla index.html / script.js / style.css frontend is no longer
needed — this replaces it entirely. Point your browser only at the Vite
dev server URL from now on.
