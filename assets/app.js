(function () {
  "use strict";
  var root = document.documentElement;

  // Theme toggle. Remembers the choice when storage is available.
  var toggle = document.getElementById("theme-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var current = root.dataset.theme ||
        (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
      var next = current === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (_) {}
    });
  }

  // Mobile menu
  var menu = document.getElementById("menu-toggle");
  var nav = document.getElementById("nav");
  if (menu && nav) {
    menu.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menu.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  // Video library: search, path chips, format toggle, sort
  var grid = document.getElementById("vgrid");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.children);
    cards.forEach(function (c, i) { c.dataset.order = i; });
    var state = { q: "", path: "all", type: "all", sort: "new" };
    var count = document.getElementById("vcount");
    var empty = document.getElementById("vempty");
    var params = new URLSearchParams(location.search);
    if (params.get("q")) state.q = params.get("q").toLowerCase();
    if (params.get("path")) state.path = params.get("path");

    function apply() {
      var shown = 0;
      var words = state.q.split(/\s+/).filter(Boolean);
      cards.forEach(function (c) {
        var ok = (state.path === "all" || c.dataset.path === state.path) &&
          (state.type === "all" || c.dataset.type === state.type) &&
          words.every(function (w) { return c.dataset.search.indexOf(w) !== -1; });
        c.hidden = !ok;
        if (ok) shown++;
      });
      var sorted = cards.slice().sort(function (a, b) {
        return state.sort === "popular" ? b.dataset.views - a.dataset.views : a.dataset.order - b.dataset.order;
      });
      sorted.forEach(function (c) { grid.appendChild(c); });
      count.textContent = shown + (shown === 1 ? " video" : " videos");
      empty.hidden = shown !== 0;
    }

    var input = document.getElementById("vsearch");
    input.value = state.q;
    input.addEventListener("input", function () { state.q = input.value.trim().toLowerCase(); apply(); });
    document.getElementById("vsort").addEventListener("change", function (ev) { state.sort = ev.target.value; apply(); });
    document.querySelectorAll("#vchips .chip").forEach(function (chip) {
      if (chip.dataset.filter === state.path) {
        document.querySelectorAll("#vchips .chip").forEach(function (c) { c.classList.toggle("is-active", c === chip); });
      }
      chip.addEventListener("click", function () {
        state.path = chip.dataset.filter;
        document.querySelectorAll("#vchips .chip").forEach(function (c) { c.classList.toggle("is-active", c === chip); });
        apply();
      });
    });
    document.querySelectorAll(".seg button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.type = btn.dataset.type;
        document.querySelectorAll(".seg button").forEach(function (b) { b.classList.toggle("is-active", b === btn); });
        apply();
      });
    });
    apply();
  }

  // Blog category chips
  var bgrid = document.getElementById("bgrid");
  if (bgrid) {
    document.querySelectorAll("#bchips .chip").forEach(function (chip) {
      chip.addEventListener("click", function () {
        var cat = chip.dataset.cat;
        document.querySelectorAll("#bchips .chip").forEach(function (c) { c.classList.toggle("is-active", c === chip); });
        Array.prototype.forEach.call(bgrid.children, function (card) {
          card.hidden = cat !== "all" && card.dataset.cat !== cat;
        });
      });
    });
  }

  // Code blocks: copy button, then syntax highlighting loaded only when needed
  var blocks = document.querySelectorAll(".code");
  if (blocks.length) {
    blocks.forEach(function (fig) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "copy";
      btn.textContent = "Copy";
      btn.addEventListener("click", function () {
        var text = fig.querySelector("code").innerText;
        (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject())
          .then(function () { btn.textContent = "Copied"; })
          .catch(function () { btn.textContent = "Select and copy"; });
        setTimeout(function () { btn.textContent = "Copy"; }, 1800);
      });
      fig.querySelector("figcaption").appendChild(btn);
    });
    var s = document.createElement("script");
    s.src = "https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js";
    s.onload = function () {
      document.querySelectorAll(".code code").forEach(function (el) {
        try { window.hljs.highlightElement(el); } catch (_) {}
      });
    };
    document.head.appendChild(s);
  }

  // Table of contents: highlight the section in view
  var tocLinks = document.querySelectorAll(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    var map = {};
    tocLinks.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          tocLinks.forEach(function (a) { a.classList.remove("is-active"); });
          map[en.target.id].classList.add("is-active");
        }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    Object.keys(map).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) obs.observe(el);
    });
  }
})();
