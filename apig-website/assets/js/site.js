/* Interactive behaviour for the APIG bilingual site: mobile menu, catalogue
   filtering / search, product gallery switching, article table of contents.
   Everything degrades gracefully — the site works with JS switched off. */
(function () {
  "use strict";

  // ------------------------------------------------------------ mobile nav
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".nav");
  if (toggle && nav) {
    var setOpen = function (open) {
      nav.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    };
    toggle.addEventListener("click", function () {
      setOpen(!nav.classList.contains("open"));
    });
    // close after picking a destination, and on Escape
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && nav.classList.contains("open")) {
        setOpen(false);
        toggle.focus();
      }
    });
    // a resize past the breakpoint should not leave an invisible open panel
    window.addEventListener("resize", function () {
      if (window.innerWidth > 860 && nav.classList.contains("open")) setOpen(false);
    });
  }

  // ------------------------------------------- catalogue filter + search
  var filterRoot = document.querySelector("[data-filter-root]");
  if (filterRoot) {
    var scope = filterRoot.closest("[data-catalogue]") || filterRoot.parentNode;
    var buttons = Array.prototype.slice.call(filterRoot.querySelectorAll("[data-cat]"));
    var cards = Array.prototype.slice.call(scope.querySelectorAll("[data-item]"));
    var searchInput = filterRoot.querySelector("[data-search]");
    var counter = document.querySelector("[data-count]");
    var empty = document.querySelector("[data-empty]");
    var active = "all";

    function matches(card) {
      var catOk = active === "all" || card.getAttribute("data-cat") === active;
      var text = (card.getAttribute("data-search-text") || "").toLowerCase();
      var term = (searchInput && searchInput.value || "").trim().toLowerCase();
      var termOk = !term || text.indexOf(term) !== -1;
      return catOk && termOk;
    }

    function syncUrl() {
      if (!window.history || !window.history.replaceState) return;
      var url = new URL(window.location.href);
      if (active !== "all") url.searchParams.set("cat", active);
      else url.searchParams.delete("cat");
      window.history.replaceState(null, "", url.toString());
    }

    function render(countUpdate) {
      var total = 0;
      cards.forEach(function (card) {
        var ok = matches(card);
        if (ok) total += 1;
        card.hidden = !ok;
      });
      if (counter) counter.textContent = total;
      if (empty) empty.hidden = total > 0;
      if (countUpdate) syncUrl();
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        buttons.forEach(function (b) {
          b.classList.remove("on");
          b.setAttribute("aria-pressed", "false");
        });
        btn.classList.add("on");
        btn.setAttribute("aria-pressed", "true");
        active = btn.getAttribute("data-cat") || "all";
        render(true);
      });
    });

    if (searchInput) {
      var timer = null;
      searchInput.addEventListener("input", function () {
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () { render(false); }, 110);
      });
    }

    // A #cat= link (footer, home page family cards) opens the right filter.
    var params = new URL(window.location.href).searchParams;
    var wantedCat = params.get("cat");
    if (wantedCat) {
      for (var k = 0; k < buttons.length; k++) {
        if (buttons[k].getAttribute("data-cat") === wantedCat) {
          buttons.forEach(function (b) {
            b.classList.remove("on");
            b.setAttribute("aria-pressed", "false");
          });
          buttons[k].classList.add("on");
          buttons[k].setAttribute("aria-pressed", "true");
          active = wantedCat;
          break;
        }
      }
    }
    render(false);
  }

  // -------------------------------------------------- product gallery swap
  var gallery = document.querySelector("[data-gallery]");
  if (gallery) {
    var main = gallery.querySelector("[data-gallery-main]");
    var thumbs = Array.prototype.slice.call(gallery.querySelectorAll("[data-gallery-thumb]"));
    thumbs.forEach(function (t) {
      t.addEventListener("click", function () {
        var src = t.getAttribute("data-src");
        var alt = t.getAttribute("data-alt") || "";
        if (main && src) {
          main.setAttribute("src", src);
          main.setAttribute("alt", alt);
        }
        thumbs.forEach(function (x) { x.classList.remove("on"); });
        t.classList.add("on");
      });
    });
  }

  // ---------------------------------------------------- table of contents
  var toc = document.querySelector("[data-toc]");
  if (toc) {
    var headings = Array.prototype.slice.call(document.querySelectorAll(".prose h2"));
    if (headings.length) {
      var list = document.createElement("ul");
      headings.forEach(function (h) {
        var slug = h.textContent.trim().toLowerCase()
          .replace(/[^\w\u4e00-\u9fa5]+/g, "-")
          .replace(/^-+|-+$/g, "");
        if (!slug) return;
        if (document.getElementById(slug)) slug = slug + "-2";
        h.id = slug;
        var li = document.createElement("li");
        var a = document.createElement("a");
        a.href = "#" + slug;
        a.textContent = h.textContent.trim();
        li.appendChild(a);
        list.appendChild(li);
      });
      toc.appendChild(list);
    } else {
      toc.parentNode.removeChild(toc);
    }
  }

  // ------------------------------------------------------ language choice
  // The bare domain lands on the English site. When a visitor explicitly
  // picks a language, remember it so the root gateway honours that choice
  // instead of guessing again.
  var langLinks = document.querySelectorAll("[data-apig-lang]");
  Array.prototype.forEach.call(langLinks, function (link) {
    link.addEventListener("click", function () {
      try {
        localStorage.setItem("apig_lang", link.getAttribute("data-apig-lang"));
      } catch (e) {
        /* private mode - the gateway falls back to English */
      }
    });
  });
})();
