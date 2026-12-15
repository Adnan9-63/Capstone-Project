(() => {
  "use strict";

  const STORAGE_USERS_KEY = "bingeverse_users_v1";
  const STORAGE_SESSION_KEY = "bingeverse_session_v1";
  const PAGE_SIZE = 24;

  // Curated wide-range genres mapped to exact tags in Combined_Dataset_.csv
  const GENRE_GROUPS = [
    { id: "action", label: "Action & Adventure", tags: ["Action", "Adventure", "Action & Adventure", "TV Action & Adventure"] },
    { id: "drama", label: "Drama", tags: ["Drama", "Dramas", "TV Dramas"] },
    { id: "comedy", label: "Comedy", tags: ["Comedy", "Comedies", "TV Comedies"] },
    { id: "thriller", label: "Thriller & Suspense", tags: ["Suspense", "Thrillers", "TV Thrillers"] },
    { id: "scifi", label: "Sci-Fi & Fantasy", tags: ["Science Fiction", "Fantasy", "Sci-Fi & Fantasy", "TV Sci-Fi & Fantasy"] },
    { id: "romance", label: "Romance", tags: ["Romance", "Romantic Movies", "Romantic TV Shows"] },
    { id: "horror", label: "Horror", tags: ["Horror", "Horror Movies", "TV Horror"] },
    { id: "crime", label: "Crime & Mystery", tags: ["Crime TV Shows", "TV Mysteries"] },
    { id: "documentary", label: "Documentary & Docuseries", tags: ["Documentary", "Documentaries", "Docuseries"] },
    { id: "anime", label: "Anime & Animation", tags: ["Animation", "Anime", "Anime Series", "Anime Features"] },
    { id: "kids", label: "Kids & Family", tags: ["Kids", "Kids' TV", "Children & Family Movies"] },
    { id: "international", label: "International", tags: ["International", "International Movies", "International TV Shows"] },
    { id: "korean", label: "Korean TV", tags: ["Korean TV Shows"] },
    { id: "british", label: "British TV", tags: ["British TV Shows"] },
    { id: "spanish", label: "Spanish-Language TV", tags: ["Spanish-Language TV Shows"] },
    { id: "standup", label: "Stand-Up & Talk Shows", tags: ["Stand-Up Comedy", "Stand-Up Comedy & Talk Shows", "Talk Show and Variety"] },
    { id: "music", label: "Music & Musicals", tags: ["Music & Musicals", "Music Videos and Concerts"] },
    { id: "reality", label: "Reality & Unscripted", tags: ["Reality TV", "Unscripted"] },
    { id: "indie", label: "Independent & Arthouse", tags: ["Independent Movies", "Arthouse"] },
    { id: "classic", label: "Classic & Cult", tags: ["Classic Movies", "Cult Movies", "Classic & Cult TV"] },
    { id: "sports", label: "Sports & Fitness", tags: ["Sports", "Sports Movies", "Fitness"] },
    { id: "lgbtq", label: "LGBTQ+", tags: ["LGBTQ", "LGBTQ Movies"] },
    { id: "teen", label: "Teen & Young Adult", tags: ["Teen TV Shows", "Young Adult Audience"] },
    { id: "western", label: "Western", tags: ["Western"] },
    { id: "history", label: "Historical & War", tags: ["Historical", "Military and War"] },
    { id: "science", label: "Science & Nature", tags: ["Science & Nature TV"] },
    { id: "faith", label: "Faith & Spirituality", tags: ["Faith and Spirituality", "Faith & Spirituality"] },
    { id: "arts", label: "Arts & Culture", tags: ["Arts, Entertainment, and Culture"] },
    { id: "special", label: "Special Interest", tags: ["Special Interest"] }
  ];

  // Build fast lookup: raw tag -> list of genre group ids
  const TAG_TO_GENRES = new Map();
  for (const g of GENRE_GROUPS) {
    for (const tag of g.tags) {
      const key = tag.toLowerCase();
      if (!TAG_TO_GENRES.has(key)) TAG_TO_GENRES.set(key, []);
      TAG_TO_GENRES.get(key).push(g.id);
    }
  }

  function splitTags(listedIn) {
    if (!listedIn) return [];
    // Protect "Arts, Entertainment, and Culture" from comma splitting
    const placeholder = "ARTS_ENTERTAINMENT_CULTURE";
    const normalized = listedIn.replace(/Arts,\s*Entertainment,\s*and Culture/gi, placeholder);
    return normalized
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => (s === placeholder ? "Arts, Entertainment, and Culture" : s));
  }

  // Parse compact rows from data.js
  const rawRows = Array.isArray(window.BINGEVERSE_DATA) ? window.BINGEVERSE_DATA : [];
  const GENRE_COUNTS = Object.fromEntries(GENRE_GROUPS.map((g) => [g.id, 0]));

  const CATALOG = rawRows.map((row, idx) => {
    const [show_id, type, platform, title, director, cast, country, release_year, rating, duration, listed_in, description] = row;
    const rawTags = splitTags(listed_in);
    const genreIds = new Set();

    for (const t of rawTags) {
      const mapped = TAG_TO_GENRES.get(t.toLowerCase());
      if (mapped) {
        for (const gid of mapped) genreIds.add(gid);
      }
    }
    for (const gid of genreIds) {
      GENRE_COUNTS[gid] = (GENRE_COUNTS[gid] || 0) + 1;
    }

    const searchBlob = `${title} ${director} ${cast} ${country} ${listed_in} ${description}`.toLowerCase();

    return {
      idx,
      show_id: show_id || "—",
      type: type || "Title",
      platform: platform || "Unknown",
      title: title || "Untitled",
      director: director || "",
      cast: cast || "",
      country: country || "",
      release_year: Number(release_year) || 0,
      rating: rating || "",
      duration: duration || "",
      listed_in: listed_in || "",
      description: description || "",
      genreIds,
      searchBlob
    };
  });

  // ================= DOM REFERENCES =================
  const authScreen = document.getElementById("auth-screen");
  const appScreen = document.getElementById("app-screen");
  const tabLogin = document.getElementById("tab-login");
  const tabSignup = document.getElementById("tab-signup");
  const nameField = document.getElementById("name-field");
  const authForm = document.getElementById("auth-form");
  const authNameInput = document.getElementById("auth-name");
  const authEmailInput = document.getElementById("auth-email");
  const authPasswordInput = document.getElementById("auth-password");
  const authSubmitBtn = document.getElementById("auth-submit");
  const authError = document.getElementById("auth-error");
  const demoLoginBtn = document.getElementById("demo-login-btn");

  const userAvatar = document.getElementById("user-avatar");
  const userDisplayName = document.getElementById("user-display-name");
  const logoutBtn = document.getElementById("logout-btn");
  const watchlistToggleBtn = document.getElementById("watchlist-toggle-btn");
  const watchlistCountEl = document.getElementById("watchlist-count");

  const totalCatalogCount = document.getElementById("total-catalog-count");
  const genreGrid = document.getElementById("genre-grid");
  const selectedGenresLabel = document.getElementById("selected-genres-label");
  const surpriseBtn = document.getElementById("surprise-btn");
  const clearGenresBtn = document.getElementById("clear-genres-btn");

  const searchInput = document.getElementById("search-input");
  const typeFilter = document.getElementById("type-filter");
  const platformFilter = document.getElementById("platform-filter");
  const yearFilter = document.getElementById("year-filter");
  const sortSelect = document.getElementById("sort-select");

  const resultsHeading = document.getElementById("results-heading");
  const resultsCount = document.getElementById("results-count");
  const resultsGrid = document.getElementById("results-grid");
  const emptyState = document.getElementById("empty-state");
  const resetAllBtn = document.getElementById("reset-all-btn");
  const loadMoreBtn = document.getElementById("load-more-btn");

  const detailModal = document.getElementById("detail-modal");
  const modalBackdrop = document.getElementById("modal-backdrop");
  const modalClose = document.getElementById("modal-close");
  const modalPlatform = document.getElementById("modal-platform");
  const modalType = document.getElementById("modal-type");
  const modalYear = document.getElementById("modal-year");
  const modalRating = document.getElementById("modal-rating");
  const modalDuration = document.getElementById("modal-duration");
  const modalTitle = document.getElementById("modal-title");
  const modalGenres = document.getElementById("modal-genres");
  const modalDescription = document.getElementById("modal-description");
  const modalDirector = document.getElementById("modal-director");
  const modalCast = document.getElementById("modal-cast");
  const modalCountry = document.getElementById("modal-country");
  const modalId = document.getElementById("modal-id");
  const modalWatchlistBtn = document.getElementById("modal-watchlist-btn");

  // ================= STATE =================
  let authMode = "login"; // "login" | "signup"
  let currentUser = null;
  let selectedGenres = new Set();
  let watchlist = new Set();
  let showWatchlistOnly = false;
  let filteredItems = [];
  let visibleCount = PAGE_SIZE;
  let activeModalItem = null;

  // ================= STORAGE HELPERS =================
  function readUsers() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_USERS_KEY) || "{}");
    } catch {
      return {};
    }
  }

  function writeUsers(users) {
    localStorage.setItem(STORAGE_USERS_KEY, JSON.stringify(users));
  }

  function persistUserPrefs() {
    if (!currentUser) return;
    const users = readUsers();
    if (users[currentUser.email]) {
      users[currentUser.email].genres = Array.from(selectedGenres);
      users[currentUser.email].watchlist = Array.from(watchlist);
      writeUsers(users);
    }
    localStorage.setItem(STORAGE_SESSION_KEY, currentUser.email);
  }

  // ================= AUTH LOGIC =================
  function setAuthMode(mode) {
    authMode = mode;
    authError.classList.add("hidden");
    authError.textContent = "";
    if (mode === "signup") {
      tabSignup.classList.add("active");
      tabLogin.classList.remove("active");
      nameField.classList.remove("hidden");
      authSubmitBtn.textContent = "Create Account & Continue";
    } else {
      tabLogin.classList.add("active");
      tabSignup.classList.remove("active");
      nameField.classList.add("hidden");
      authSubmitBtn.textContent = "Sign In to Bingeverse";
    }
  }

  function showAuthError(msg) {
    authError.textContent = msg;
    authError.classList.remove("hidden");
  }

  function loginSuccess(userObj) {
    currentUser = userObj;
    selectedGenres = new Set(Array.isArray(userObj.genres) ? userObj.genres : []);
    watchlist = new Set(Array.isArray(userObj.watchlist) ? userObj.watchlist : []);
    showWatchlistOnly = false;
    watchlistToggleBtn.classList.remove("active");

    localStorage.setItem(STORAGE_SESSION_KEY, userObj.email);
    userDisplayName.textContent = userObj.name || userObj.email;
    userAvatar.textContent = (userObj.name || userObj.email || "U").trim().charAt(0).toUpperCase();
    updateWatchlistCount();

    authScreen.classList.add("hidden");
    appScreen.classList.remove("hidden");

    renderGenres();
    applyFiltersAndRender();
  }

  tabLogin.addEventListener("click", () => setAuthMode("login"));
  tabSignup.addEventListener("click", () => setAuthMode("signup"));

  authForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const email = authEmailInput.value.trim().toLowerCase();
    const password = authPasswordInput.value;
    const name = authNameInput.value.trim();

    if (!email || !password) {
      showAuthError("Please enter both username/email and password.");
      return;
    }

    const users = readUsers();

    if (authMode === "signup") {
      if (!name) {
        showAuthError("Please enter your full name to create an account.");
        return;
      }
      if (password.length < 4) {
        showAuthError("Password must be at least 4 characters.");
        return;
      }
      if (users[email]) {
        showAuthError("An account with that username/email already exists. Please login.");
        return;
      }
      users[email] = {
        email,
        name,
        password,
        genres: [],
        watchlist: []
      };
      writeUsers(users);
      loginSuccess(users[email]);
    } else {
      const existing = users[email];
      if (!existing) {
        showAuthError("Account not found. Switch to 'Create Account' or use the Demo Account.");
        return;
      }
      if (existing.password !== password) {
        showAuthError("Incorrect password. Please try again.");
        return;
      }
      loginSuccess(existing);
    }
  });

  demoLoginBtn.addEventListener("click", () => {
    const users = readUsers();
    const demoEmail = "demo@bingeverse.app";
    if (!users[demoEmail]) {
      users[demoEmail] = {
        email: demoEmail,
        name: "Demo Viewer",
        password: "demo",
        genres: ["action", "scifi", "drama"],
        watchlist: []
      };
      writeUsers(users);
    }
    loginSuccess(users[demoEmail]);
  });

  logoutBtn.addEventListener("click", () => {
    localStorage.removeItem(STORAGE_SESSION_KEY);
    currentUser = null;
    authForm.reset();
    appScreen.classList.add("hidden");
    authScreen.classList.remove("hidden");
  });

  // ================= GENRE UI =================
  function renderGenres() {
    genreGrid.innerHTML = "";
    for (const g of GENRE_GROUPS) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "genre-chip" + (selectedGenres.has(g.id) ? " selected" : "");
      btn.setAttribute("aria-pressed", String(selectedGenres.has(g.id)));

      const nameSpan = document.createElement("span");
      nameSpan.textContent = g.label;

      const countSpan = document.createElement("span");
      countSpan.className = "chip-count";
      countSpan.textContent = (GENRE_COUNTS[g.id] || 0).toLocaleString();

      btn.appendChild(nameSpan);
      btn.appendChild(countSpan);

      btn.addEventListener("click", () => {
        if (selectedGenres.has(g.id)) {
          selectedGenres.delete(g.id);
        } else {
          selectedGenres.add(g.id);
        }
        showWatchlistOnly = false;
        watchlistToggleBtn.classList.remove("active");
        persistUserPrefs();
        renderGenres();
        applyFiltersAndRender();
      });

      genreGrid.appendChild(btn);
    }

    if (selectedGenres.size === 0) {
      selectedGenresLabel.textContent =
        "No genres selected yet — choose one or more interests above, or browse all titles below.";
    } else {
      const labels = GENRE_GROUPS.filter((g) => selectedGenres.has(g.id)).map((g) => g.label);
      selectedGenresLabel.textContent = `Selected interests (${labels.length}): ${labels.join(" • ")}`;
    }
  }

  surpriseBtn.addEventListener("click", () => {
    const pool = [...GENRE_GROUPS];
    selectedGenres.clear();
    const pickCount = 3;
    for (let i = 0; i < pickCount && pool.length > 0; i++) {
      const idx = Math.floor(Math.random() * pool.length);
      selectedGenres.add(pool.splice(idx, 1)[0].id);
    }
    showWatchlistOnly = false;
    watchlistToggleBtn.classList.remove("active");
    persistUserPrefs();
    renderGenres();
    applyFiltersAndRender();
  });

  clearGenresBtn.addEventListener("click", () => {
    selectedGenres.clear();
    persistUserPrefs();
    renderGenres();
    applyFiltersAndRender();
  });

  // ================= FILTERING & RECOMMENDATIONS =================
  function getItemKey(item) {
    return `${item.platform}:${item.show_id}`;
  }

  function updateWatchlistCount() {
    watchlistCountEl.textContent = String(watchlist.size);
  }

  function toggleWatchlist(item) {
    const key = getItemKey(item);
    if (watchlist.has(key)) {
      watchlist.delete(key);
    } else {
      watchlist.add(key);
    }
    persistUserPrefs();
    updateWatchlistCount();
    if (activeModalItem && getItemKey(activeModalItem) === key) {
      syncModalWatchlistBtn(item);
    }
    if (showWatchlistOnly) {
      applyFiltersAndRender();
    }
  }

  function matchesYearEra(year, era) {
    if (era === "all") return true;
    if (!year) return false;
    if (era === "2020s") return year >= 2020;
    if (era === "2010s") return year >= 2010 && year <= 2019;
    if (era === "2000s") return year >= 2000 && year <= 2009;
    if (era === "classic") return year < 2000;
    return true;
  }

  function applyFiltersAndRender() {
    const query = searchInput.value.trim().toLowerCase();
    const typeVal = typeFilter.value;
    const platformVal = platformFilter.value;
    const yearVal = yearFilter.value;
    const sortVal = sortSelect.value;

    const scored = [];
    for (const item of CATALOG) {
      if (showWatchlistOnly && !watchlist.has(getItemKey(item))) continue;
      if (typeVal !== "all" && item.type !== typeVal) continue;
      if (platformVal !== "all" && item.platform !== platformVal) continue;
      if (!matchesYearEra(item.release_year, yearVal)) continue;
      if (query && !item.searchBlob.includes(query)) continue;

      let genreScore = 0;
      if (selectedGenres.size > 0) {
        for (const gid of selectedGenres) {
          if (item.genreIds.has(gid)) genreScore++;
        }
        if (genreScore === 0) continue;
      }

      scored.push({ item, genreScore });
    }

    if (sortVal === "relevance") {
      scored.sort((a, b) => {
        if (b.genreScore !== a.genreScore) return b.genreScore - a.genreScore;
        return b.item.release_year - a.item.release_year;
      });
    } else if (sortVal === "newest") {
      scored.sort((a, b) => b.item.release_year - a.item.release_year || a.item.title.localeCompare(b.item.title));
    } else if (sortVal === "oldest") {
      scored.sort((a, b) => (a.item.release_year || 9999) - (b.item.release_year || 9999) || a.item.title.localeCompare(b.item.title));
    } else if (sortVal === "az") {
      scored.sort((a, b) => a.item.title.localeCompare(b.item.title));
    }

    filteredItems = scored.map((entry) => entry.item);
    visibleCount = PAGE_SIZE;

    if (showWatchlistOnly) {
      resultsHeading.textContent = "Your Saved Watchlist";
    } else if (selectedGenres.size > 0) {
      resultsHeading.textContent = "Recommended For Your Interests";
    } else {
      resultsHeading.textContent = "Browse All Movies & TV Series";
    }

    resultsCount.textContent = `${filteredItems.length.toLocaleString()} ${filteredItems.length === 1 ? "match" : "matches"}`;
    renderResultsGrid();
  }

  function createBadge(text, className) {
    const span = document.createElement("span");
    span.className = `badge ${className}`;
    span.textContent = text;
    return span;
  }

  function renderResultsGrid() {
    resultsGrid.innerHTML = "";

    if (filteredItems.length === 0) {
      emptyState.classList.remove("hidden");
      loadMoreBtn.classList.add("hidden");
      return;
    }

    emptyState.classList.add("hidden");
    const slice = filteredItems.slice(0, visibleCount);
    const fragment = document.createDocumentFragment();

    for (const item of slice) {
      const card = document.createElement("article");
      card.className = "media-card";
      card.tabIndex = 0;

      const badges = document.createElement("div");
      badges.className = "card-badges";
      const platformClass = item.platform.toLowerCase() === "netflix" ? "badge-netflix" : "badge-prime";
      badges.appendChild(createBadge(item.platform === "Prime" ? "Prime Video" : item.platform, platformClass));
      badges.appendChild(createBadge(item.type, "badge-neutral"));
      if (item.release_year) badges.appendChild(createBadge(String(item.release_year), "badge-neutral"));
      if (item.rating) badges.appendChild(createBadge(item.rating, "badge-neutral"));
      if (item.duration) badges.appendChild(createBadge(item.duration, "badge-neutral"));

      const title = document.createElement("h4");
      title.className = "card-title";
      title.textContent = item.title;

      const genres = document.createElement("p");
      genres.className = "card-genres";
      genres.textContent = item.listed_in || "Uncategorized";

      const desc = document.createElement("p");
      desc.className = "card-desc";
      desc.textContent = item.description || "No description available.";

      const meta = document.createElement("div");
      meta.className = "card-meta";

      const dirLine = document.createElement("div");
      const dirLabel = document.createElement("strong");
      dirLabel.textContent = "Director: ";
      dirLine.appendChild(dirLabel);
      dirLine.appendChild(document.createTextNode(item.director || "Not listed"));

      const castLine = document.createElement("div");
      const castLabel = document.createElement("strong");
      castLabel.textContent = "Cast: ";
      const castPreview = item.cast ? (item.cast.length > 75 ? item.cast.slice(0, 75) + "…" : item.cast) : "Not listed";
      castLine.appendChild(castLabel);
      castLine.appendChild(document.createTextNode(castPreview));

      meta.appendChild(dirLine);
      meta.appendChild(castLine);

      const footer = document.createElement("div");
      footer.className = "card-footer";

      const viewMore = document.createElement("span");
      viewMore.className = "card-link";
      viewMore.textContent = "View full details →";

      const saveBtn = document.createElement("button");
      saveBtn.type = "button";
      const isSaved = watchlist.has(getItemKey(item));
      saveBtn.className = "save-mini-btn" + (isSaved ? " saved" : "");
      saveBtn.textContent = isSaved ? "✓ Saved" : "+ Watchlist";
      saveBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        toggleWatchlist(item);
        const nowSaved = watchlist.has(getItemKey(item));
        saveBtn.className = "save-mini-btn" + (nowSaved ? " saved" : "");
        saveBtn.textContent = nowSaved ? "✓ Saved" : "+ Watchlist";
      });

      footer.appendChild(viewMore);
      footer.appendChild(saveBtn);

      card.append(badges, title, genres, desc, meta, footer);
      card.addEventListener("click", () => openModal(item));
      card.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          openModal(item);
        }
      });

      fragment.appendChild(card);
    }

    resultsGrid.appendChild(fragment);

    if (visibleCount < filteredItems.length) {
      const remaining = filteredItems.length - visibleCount;
      loadMoreBtn.textContent = `Load More (${remaining.toLocaleString()} remaining)`;
      loadMoreBtn.classList.remove("hidden");
    } else {
      loadMoreBtn.classList.add("hidden");
    }
  }

  // ================= MODAL LOGIC =================
  function syncModalWatchlistBtn(item) {
    const saved = watchlist.has(getItemKey(item));
    modalWatchlistBtn.textContent = saved ? "✓ Saved in Watchlist (Remove)" : "+ Add to Watchlist";
  }

  function openModal(item) {
    activeModalItem = item;
    modalPlatform.textContent = item.platform === "Prime" ? "Prime Video" : item.platform;
    modalPlatform.className = "badge " + (item.platform.toLowerCase() === "netflix" ? "badge-netflix" : "badge-prime");
    modalType.textContent = item.type;
    modalYear.textContent = item.release_year ? `Released ${item.release_year}` : "Year N/A";
    modalRating.textContent = item.rating || "Not Rated";
    modalDuration.textContent = item.duration || "Duration N/A";

    modalTitle.textContent = item.title;
    modalGenres.textContent = `Genre: ${item.listed_in || "Not specified"}`;
    modalDescription.textContent = item.description || "No description provided.";
    modalDirector.textContent = item.director || "Not listed";
    modalCast.textContent = item.cast || "Not listed";
    modalCountry.textContent = item.country || "Not listed";
    modalId.textContent = `${item.platform} (${item.show_id})`;

    syncModalWatchlistBtn(item);
    detailModal.classList.remove("hidden");
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    detailModal.classList.add("hidden");
    document.body.style.overflow = "";
    activeModalItem = null;
  }

  modalClose.addEventListener("click", closeModal);
  modalBackdrop.addEventListener("click", closeModal);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !detailModal.classList.contains("hidden")) {
      closeModal();
    }
  });

  modalWatchlistBtn.addEventListener("click", () => {
    if (!activeModalItem) return;
    toggleWatchlist(activeModalItem);
    renderResultsGrid();
  });

  // ================= FILTER EVENTS =================
  let searchTimer = null;
  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(applyFiltersAndRender, 160);
  });

  typeFilter.addEventListener("change", applyFiltersAndRender);
  platformFilter.addEventListener("change", applyFiltersAndRender);
  yearFilter.addEventListener("change", applyFiltersAndRender);
  sortSelect.addEventListener("change", applyFiltersAndRender);

  loadMoreBtn.addEventListener("click", () => {
    visibleCount += PAGE_SIZE;
    renderResultsGrid();
  });

  watchlistToggleBtn.addEventListener("click", () => {
    showWatchlistOnly = !showWatchlistOnly;
    watchlistToggleBtn.classList.toggle("active", showWatchlistOnly);
    applyFiltersAndRender();
  });

  resetAllBtn.addEventListener("click", () => {
    selectedGenres.clear();
    searchInput.value = "";
    typeFilter.value = "all";
    platformFilter.value = "all";
    yearFilter.value = "all";
    sortSelect.value = "relevance";
    showWatchlistOnly = false;
    watchlistToggleBtn.classList.remove("active");
    persistUserPrefs();
    renderGenres();
    applyFiltersAndRender();
  });

  // ================= BOOTSTRAP =================
  totalCatalogCount.textContent = CATALOG.length.toLocaleString();

  const savedSessionEmail = localStorage.getItem(STORAGE_SESSION_KEY);
  if (savedSessionEmail) {
    const users = readUsers();
    if (users[savedSessionEmail]) {
      loginSuccess(users[savedSessionEmail]);
    }
  }
})();
