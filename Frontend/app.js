const API_BASE = "https://ai-movie-sentiment-api.onrender.com";
const reviewText = document.getElementById("reviewText");
const analyzeBtn = document.getElementById("analyzeBtn");
const sentimentText = document.getElementById("sentimentText");
const confidenceText = document.getElementById("confidenceText");
const confidenceBar = document.getElementById("confidenceBar");
const movieGrid = document.getElementById("movieGrid");
const moviesMeta = document.getElementById("moviesMeta");
const genreButtons = Array.from(document.querySelectorAll(".poster-button"));

function setResult(sentimentMessage, confidenceMessage, barPercent = 0) {
  sentimentText.textContent = sentimentMessage;
  confidenceText.textContent = confidenceMessage;
  confidenceBar.style.width = `${barPercent}%`;
}

async function analyzeSentiment() {
  const text = reviewText.value.trim();
  if (!text) {
    setResult("Sentiment: Please enter a review.", "Confidence: -", 0);
    return;
  }

  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing...";
  setResult("Sentiment: Checking...", "Confidence: Calculating...", 0);

  try {
    const response = await fetch(`${API_BASE}/predict`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ text })
    });

    if (!response.ok) {
      let errorMessage = `Request failed (${response.status})`;
      try {
        const errorData = await response.json();
        if (errorData?.detail) {
          errorMessage = errorData.detail;
        }
      } catch {
        // Keep default message when response is not JSON.
      }
      throw new Error(errorMessage);
    }

    const data = await response.json();
    const confidencePercent = Number((data.confidence * 100).toFixed(2));

    setResult(`Sentiment: ${data.sentiment}`, `Confidence: ${confidencePercent}%`, confidencePercent);
  } catch (error) {
    setResult(`Sentiment: Error - ${error.message}`, "Confidence: -", 0);
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Analyze";
  }
}

analyzeBtn.addEventListener("click", analyzeSentiment);
reviewText.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    analyzeSentiment();
  }
});

function renderMovies(payload) {
  const { genre, source, updated_at: updatedAt, movies } = payload;
  const sourceLabel = source === "tmdb-live" ? "Live TMDB data" : "Fallback ranked data";
  const updated = new Date(updatedAt).toLocaleString();
  moviesMeta.textContent = `${genre} • ${sourceLabel} • Updated: ${updated}`;

  movieGrid.innerHTML = movies
    .map((movie) => {
      const rating = Number(movie.rating).toFixed(1);
      const votes = Number(movie.votes).toLocaleString();
      return `
        <article class="movie-card">
          <h3>${movie.title}</h3>
          <p>${movie.reason}</p>
          <p>Rating ${rating} • Votes ${votes}</p>
        </article>
      `;
    })
    .join("");
}

async function loadPopularMovies(genre) {
  moviesMeta.textContent = `Loading ${genre} movies...`;
  movieGrid.innerHTML = `<article class="movie-card"><h3>Loading...</h3><p>Fetching latest ranking.</p></article>`;
  try {
    const response = await fetch(`${API_BASE}/popular-movies?genre=${encodeURIComponent(genre)}&limit=4`);
    if (!response.ok) {
      throw new Error(`Failed to load (${response.status})`);
    }
    const payload = await response.json();
    renderMovies(payload);
  } catch (error) {
    moviesMeta.textContent = `Could not load ${genre} movies.`;
    movieGrid.innerHTML = `<article class="movie-card"><h3>Error</h3><p>${error.message}</p></article>`;
  }
}

genreButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const genre = button.dataset.genre;
    genreButtons.forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    loadPopularMovies(genre);
  });
});

loadPopularMovies("Action");

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("bg-canvas"), alpha: true, antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
camera.position.z = 5;

const stars = new THREE.Group();
for (let i = 0; i < 140; i += 1) {
  const geometry = new THREE.SphereGeometry(0.015, 8, 8);
  const material = new THREE.MeshBasicMaterial({ color: 0x6be8ff });
  const star = new THREE.Mesh(geometry, material);
  star.position.set((Math.random() - 0.5) * 10, (Math.random() - 0.5) * 8, (Math.random() - 0.5) * 6);
  stars.add(star);
}
scene.add(stars);

function animate() {
  requestAnimationFrame(animate);
  stars.rotation.y += 0.0015;
  stars.rotation.x += 0.0006;
  renderer.render(scene, camera);
}
animate();

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
