(function () {
  const basePath = window.__BLOG_BASE_PATH__ || "";

  // Click-to-load YouTube embeds.
  document.querySelectorAll("[data-youtube]").forEach((button) => {
    button.addEventListener("click", () => {
      const id = button.getAttribute("data-youtube");
      const title = button.getAttribute("data-title") || "Embedded video";
      const iframe = document.createElement("iframe");
      iframe.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?autoplay=1";
      iframe.title = title;
      iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      iframe.allowFullscreen = true;
      button.replaceChildren(iframe);
      button.classList.add("is-loaded");
    }, { once: true });
  });

  // Obfuscated e-mail links on the About page.
  document.querySelectorAll("[data-email-link]").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const encoded = link.getAttribute("data-email-encoded") || "";
      const address = encoded.split("-")
        .filter(Boolean)
        .map((code) => String.fromCharCode(Number.parseInt(code, 36)))
        .join("");
      if (address) window.location.href = "mailto:" + address;
    });
  });

  // Groups of the QSP guide overview fold on narrow screens; a button shows or hides their cards.
  const narrow = window.matchMedia("(max-width: 760px)");
  const foldGroup = (cat, collapsed) => {
    const button = cat.querySelector("[data-cat-toggle]");
    cat.classList.toggle("is-collapsed", collapsed);
    if (!button) return;
    const count = button.getAttribute("data-count") || button.textContent;
    button.setAttribute("data-count", count);
    button.setAttribute("aria-expanded", String(!collapsed));
    button.textContent = (collapsed ? "Show the " : "Hide the ") + count;
  };
  document.querySelectorAll("[data-cat-toggle]").forEach((button) => {
    const cat = button.closest(".cat");
    foldGroup(cat, narrow.matches && window.location.hash !== "#" + cat.id);
    button.addEventListener("click", () => foldGroup(cat, !cat.classList.contains("is-collapsed")));
  });

  // Filter box on the QSP guide overview.
  const filterInput = document.querySelector("[data-filter-input]");
  if (filterInput) {
    const groups = Array.from(document.querySelectorAll("[data-filter-group]"));
    const stages = Array.from(document.querySelectorAll("[data-filter-stage]"));
    const empty = document.querySelector("[data-filter-empty]");
    filterInput.addEventListener("input", () => {
      const terms = filterInput.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      groups.forEach((group) => {
        let any = false;
        group.querySelectorAll("[data-filter-item]").forEach((item) => {
          const text = item.getAttribute("data-text") || "";
          const hit = terms.every((term) => text.includes(term));
          item.hidden = !hit;
          any = any || hit;
          if (hit) shown += 1;
        });
        group.hidden = !any;
        if (terms.length && any) foldGroup(group, false);
        else if (!terms.length) foldGroup(group, narrow.matches);
      });
      stages.forEach((stage) => {
        stage.hidden = !stage.querySelector("[data-filter-group]:not([hidden])");
      });
      if (empty) empty.hidden = shown > 0;
    });
  }

  // Site search (posts, pages and the QSP guide).
  const searchRoot = document.querySelector("[data-search]");
  if (searchRoot) {
    const input = searchRoot.querySelector("input");
    const results = searchRoot.querySelector("[data-search-results]");
    const status = searchRoot.querySelector("[data-search-status]");
    let index = [];

    fetch(basePath + "/search-index.json")
      .then((response) => response.json())
      .then((items) => {
        index = items;
        const query = new URLSearchParams(window.location.search).get("q");
        if (query) input.value = query;
        renderResults(input.value);
      })
      .catch(() => {
        status.textContent = "Search index could not be loaded.";
      });

    input.addEventListener("input", () => renderResults(input.value));

    function renderResults(query) {
      const terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
      const matches = !terms.length
        ? index
        : index.filter((item) => terms.every((term) => item.search.includes(term)));

      status.textContent = matches.length === 1 ? "1 result" : matches.length + " results";
      results.replaceChildren(...matches.slice(0, 30).map(renderItem));
    }

    function renderItem(item) {
      const entry = document.createElement("li");
      entry.className = "result";

      const meta = document.createElement("p");
      meta.className = "post-meta";
      const where = document.createElement("span");
      where.textContent = item.dateLabel;
      const time = document.createElement("span");
      time.className = "read-time";
      time.textContent = item.readingTime + " min read";
      meta.append(where, time);

      const title = document.createElement("h3");
      const link = document.createElement("a");
      link.href = basePath + item.url;
      link.textContent = item.title;
      title.append(link);

      const summary = document.createElement("p");
      summary.className = "post-summary";
      summary.textContent = item.summary;

      entry.append(title, summary, meta);
      return entry;
    }
  }
})();

// In the sidebar of the QSP guide, bring the current page into view when the sidebar scrolls on its own.
(function () {
  const sidebar = document.querySelector(".guide-sidebar");
  const current = sidebar && sidebar.querySelector('[aria-current="page"]');
  if (!current || sidebar.scrollHeight <= sidebar.clientHeight) return;
  const top = current.getBoundingClientRect().top - sidebar.getBoundingClientRect().top;
  if (top > sidebar.clientHeight * 0.7) sidebar.scrollTop = top - sidebar.clientHeight * 0.35;
})();
