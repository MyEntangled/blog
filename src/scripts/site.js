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

// The site has two versions. The standard version shows no pictures of Nina, except the small icon in the
// header. Three clicks or taps in a row on this icon switch to the raccoon version, and three more switch
// back. Nina winks twice when the raccoon version starts, and once when it ends.
//
// The raccoon version is the attribute data-ui="raccoon" on <html>; src/styles/site.css does the rest. The
// choice is kept in localStorage. A line in the <head> of every page (scripts/build.mjs) applies it before
// the page is drawn.
(function () {
  const key = "myentangled-ui";
  const seriesKey = "myentangled-ui-clicks";
  const root = document.documentElement;
  const brand = document.querySelector("[data-brand]");
  const icon = document.querySelector("[data-brand-mark]");
  if (!brand || !icon) return;

  const clicksNeeded = 3;
  const longestPause = 1500;  // between two clicks of a series, in milliseconds
  const homeDelay = 450;      // a single click leads home if no other click follows within this time
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)");

  // The wink is a strip of eight drawings: the eyelid closes first, and the brow and the smile follow. Each pair
  // holds the number of a drawing, and the time in milliseconds for which it is visible.
  const drawings = 8;
  const winks = {
    once: [[0, 40], [1, 40], [2, 40], [3, 230], [4, 45], [5, 45], [6, 60], [7, 70]],
    twice: [[0, 40], [1, 40], [2, 40], [3, 90], [4, 45], [5, 45], [6, 140], [5, 40], [4, 40], [3, 250], [4, 45], [5, 45], [6, 60], [7, 70]]
  };
  // Nina tilts her head towards the closed eye. Each pair holds a time in milliseconds and an angle in degrees.
  const tilts = {
    once: [[0, 0], [150, 6.5], [360, 6], [720, 0]],
    twice: [[0, 0], [150, 6], [360, 5], [600, 7.5], [780, 7], [1140, 0]]
  };

  // A browser can block the storage. Then the choice holds for the open page only.
  const withStorage = (action) => { try { return action(); } catch (error) { return null; } };
  const chosen = () => withStorage(() => window.localStorage.getItem(key)) === "raccoon";

  // A slow series of clicks may go on after the link has led home, so the count moves on to the next page.
  let [count, lastClick] = (withStorage(() => window.sessionStorage.getItem(seriesKey)) || "0 0").split(" ").map(Number);
  const remember = (clicks) => {
    count = clicks;
    withStorage(() => window.sessionStorage.setItem(seriesKey, count + " " + lastClick));
  };
  let homeTimer = 0;
  let winking = false;

  const show = (raccoon) => {
    if (raccoon) root.setAttribute("data-ui", "raccoon");
    else root.removeAttribute("data-ui");
  };

  // The pictures take room, so the text below them moves. The paragraph at the top of the window stays where it is.
  const showInPlace = (raccoon) => {
    let anchor = null;
    if (window.scrollY > 0) {
      const header = brand.closest("header").getBoundingClientRect().bottom;
      for (let y = header + 10; y < window.innerHeight && !anchor; y += 30) {
        const hit = document.elementFromPoint(window.innerWidth / 2, y);
        anchor = hit && hit.closest("main :is(p, li, h1, h2, h3, h4, figure, table)");
      }
    }
    const before = anchor ? anchor.getBoundingClientRect().top : 0;
    show(raccoon);
    if (anchor) window.scrollBy({ top: anchor.getBoundingClientRect().top - before, behavior: "instant" });
  };

  const wink = (kind) => {
    const tilt = tilts[kind];
    const tiltTime = tilt[tilt.length - 1][0];
    winking = true;
    window.setTimeout(() => { winking = false; }, tiltTime);
    if (!icon.animate) return;

    const winkTime = winks[kind].reduce((sum, [, time]) => sum + time, 0);
    let start = 0;
    const frames = winks[kind].map(([drawing, time]) => {
      const frame = { opacity: 1, backgroundPosition: (100 * drawing) / (drawings - 1) + "% 0", offset: start / winkTime, easing: "steps(1, end)" };
      start += time;
      return frame;
    });
    icon.querySelector(".brand-wink").animate([...frames, { opacity: 0, backgroundPosition: "100% 0", offset: 1 }], { duration: winkTime });

    if (calm.matches) return;
    icon.animate(tilt.map(([time, angle]) => ({ transform: "rotate(" + angle + "deg)", offset: time / tiltTime, easing: "ease-in-out" })), { duration: tiltTime });
  };

  const goHome = () => {
    if (brand.pathname !== window.location.pathname) window.location.href = brand.href;
    else window.scrollTo({ top: 0, behavior: calm.matches ? "instant" : "smooth" });
  };

  brand.addEventListener("click", (event) => {
    // The name next to the icon stays an ordinary link, unless a series of clicks has just begun on the icon.
    // Clicks that open a new tab or window are left to the browser. The Enter key counts as a click on the icon.
    const now = Date.now();
    const onIcon = icon.contains(event.target) || event.detail === 0 || now - lastClick < homeDelay;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (!onIcon) return remember(0);
    event.preventDefault();
    if (winking) return;

    const clicks = now - lastClick <= longestPause ? count + 1 : 1;
    lastClick = now;
    remember(clicks < clicksNeeded ? clicks : 0);
    window.clearTimeout(homeTimer);

    if (clicks === clicksNeeded) {
      const raccoon = root.getAttribute("data-ui") !== "raccoon";
      withStorage(() => (raccoon ? window.localStorage.setItem(key, "raccoon") : window.localStorage.removeItem(key)));
      showInPlace(raccoon);
      wink(raccoon ? "twice" : "once");
    } else {
      homeTimer = window.setTimeout(goHome, homeDelay);
      if (icon.animate && !calm.matches) icon.animate([{ transform: "scale(0.98, 0.94)" }, { transform: "none" }], { duration: 200, easing: "ease-out" });
      // one more click may show the pictures of this page, so load them now
      if (clicks === clicksNeeded - 1) document.querySelectorAll("img.raccoon-only, .raccoon-only img").forEach((image) => { image.loading = "eager"; });
    }
  });

  // A click on anything else ends the series.
  document.addEventListener("click", (event) => { if (!brand.contains(event.target)) remember(0); });

  // A small movement of the mouse during a click must not start to drag the link.
  brand.addEventListener("dragstart", (event) => event.preventDefault());

  // Follow a change in another tab, and a change made before the reader comes back to this page.
  window.addEventListener("storage", (event) => { if (event.key === key || event.key === null) show(chosen()); });
  window.addEventListener("pageshow", (event) => { if (event.persisted) show(chosen()); });
  window.addEventListener("pagehide", () => window.clearTimeout(homeTimer));
})();

// In the sidebar of the QSP guide, bring the current page into view when the sidebar scrolls on its own.
(function () {
  const sidebar = document.querySelector(".guide-sidebar");
  const current = sidebar && sidebar.querySelector('[aria-current="page"]');
  if (!current || sidebar.scrollHeight <= sidebar.clientHeight) return;
  const top = current.getBoundingClientRect().top - sidebar.getBoundingClientRect().top;
  if (top > sidebar.clientHeight * 0.7) sidebar.scrollTop = top - sidebar.clientHeight * 0.35;
})();
