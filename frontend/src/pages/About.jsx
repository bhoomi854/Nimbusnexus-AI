export default function About() {
  return (
    <section className="about">
      <h2>NimbusNexus AI · 1.0.0</h2>
      <h3>
        National Weather Big Data Analytics Platform – South India Edition
      </h3>
      <p>
        Weather & Climate Intelligence Platform · Beyond Weather. Into
        Intelligence.
      </p>
      <p>
        Bhoomika Gupta · B.Tech Computer Science and Engineering · Academic
        Minor Project · 2026–27
      </p>
      <p>
        Dr. Shakuntala Misra National Rehabilitation University, Lucknow · Guide
        Mr. Indra Nath Roy
      </p>
      <h3>Scope & method</h3>
      <p>
        Compare Bengaluru, Chennai and Hyderabad across 2016–2025. The target is
        263,016 hourly records. See Dashboard for measured coverage.
      </p>
      <p>
        Python and Pandas validate Open-Meteo hourly batches before PyMongo
        upserts into MongoDB Atlas. FastAPI serves React and Chart.js. IST
        calendar periods use valid hourly means, observed rainfall sums and
        paired Pearson correlation. Completeness counts hours with all five
        measurements.
      </p>
      <p>
        Gridded estimates can differ from local observations. Gaps affect totals
        and trends. Academic thresholds are descriptive only.
      </p>
      <a href="https://open-meteo.com/en/docs/historical-weather-api">
        Open-Meteo historical archive
      </a>{" "}
      · <a href="https://open-meteo.com/en/docs">Forecast API</a>
    </section>
  );
}
