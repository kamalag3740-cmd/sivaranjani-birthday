
(() => {
  function addLoveTimeline() {
    const app = document.getElementById("app");

    if (!app || document.getElementById("loveTimeline")) return;

    const timeline = document.createElement("section");
    timeline.id = "loveTimeline";
    timeline.className = "page";

    timeline.innerHTML = `
      <div class="card content love-timeline">
        <div class="tiny">OUR JOURNEY · CHAPTER 08</div>
        <h2>Our Little <em>Forever</em> ❤️</h2>
        <p>Every little memory became a beautiful part of our story.</p>

        <div class="timeline-list">
          <article class="timeline-item">
            <div class="timeline-dot">♡</div>
            <div class="timeline-card">
              <span>JANUARY 2022</span>
              <h3>Where It Began</h3>
              <p>Poolampatti — Pongal week. A beautiful beginning to our story.</p>
            </div>
          </article>

          <article class="timeline-item">
            <div class="timeline-dot">♡</div>
            <div class="timeline-card">
              <span>31 JANUARY 2022</span>
              <h3>A Little Confession</h3>
              <p>The day I finally shared my feelings with you.</p>
            </div>
          </article>

          <article class="timeline-item">
            <div class="timeline-dot">♥</div>
            <div class="timeline-card">
              <span>7 FEBRUARY 2022</span>
              <h3>You Said Yes</h3>
              <p>The day our story became something even more special.</p>
            </div>
          </article>

          <article class="timeline-item">
            <div class="timeline-dot">♡</div>
            <div class="timeline-card">
              <span>20 FEBRUARY 2026</span>
              <h3>Our First Outing</h3>
              <p>Anna Park, Salem — a memory to keep close to our hearts.</p>
            </div>
          </article>

          <article class="timeline-item">
            <div class="timeline-dot">♡</div>
            <div class="timeline-card">
              <span>OUR FIRST SELFIE</span>
              <h3>A Moment Together</h3>
              <p>Reliance Mall, Salem — one more lovely memory of us.</p>
            </div>
          </article>
        </div>

        <p class="timeline-ending">Different moments, one precious story. Forever us. ❤️</p>
      </div>
    `;

    app.appendChild(timeline);
  }

  window.addEventListener("load", () => {
    setTimeout(addLoveTimeline, 1500);
  });
})();
