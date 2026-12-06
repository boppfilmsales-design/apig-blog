/* Interactive behaviour for the APIG bilingual site: mobile menu, catalogue
   filtering / search / pagination, product gallery switching, article table of
   contents.  Everything degrades gracefully — the site works with JS switched
   off (page 1 of the catalogue is rendered by the generator). */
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

  // ------------------------------- catalogue filter + search + pagination
  var filterRoot = document.querySelector("[data-filter-root]");
  if (filterRoot) {
    var scope = filterRoot.closest("[data-catalogue]") || filterRoot.parentNode;
    var buttons = Array.prototype.slice.call(filterRoot.querySelectorAll("[data-cat]"));
    var cards = Array.prototype.slice.call(scope.querySelectorAll("[data-item]"));
    var searchInput = filterRoot.querySelector("[data-search]");
    var counter = document.querySelector("[data-count]");
    var empty = document.querySelector("[data-empty]");
    var pager = document.querySelector("[data-pager]");
    var pagerRange = pager && pager.querySelector("[data-pager-range]");
    var pagerNums = pager && pager.querySelector("[data-pager-nums]");
    var pagerControls = pager && pager.querySelector("[data-pager-controls]");
    var prevBtn = pager && pager.querySelector("[data-pager-prev]");
    var nextBtn = pager && pager.querySelector("[data-pager-next]");
    var perPage = (pager && parseInt(pager.getAttribute("data-per-page"), 10)) || 24;
    var rangeTpl = (pager && pager.getAttribute("data-tpl-range")) || "{start}–{end} of {total}";
    var gotoLabel = (pager && pager.getAttribute("data-tpl-goto")) || "page {page}";
    var active = "all";
    var page = 1;
    var pages = 1;

    function matches(card) {
      var catOk = active === "all" || card.getAttribute("data-cat") === active;
      var text = (card.getAttribute("data-search-text") || "").toLowerCase();
      var term = (searchInput && searchInput.value || "").trim().toLowerCase();
      var termOk = !term || text.indexOf(term) !== -1;
      return catOk && termOk;
    }

    function pageWindow(current, total) {
      // Same rule as page_window() in build/generate_site.py.
      if (total <= 9) {
        var all = [];
        for (var i = 1; i <= total; i += 1) all.push(i);
        return all;
      }
      var out = [1];
      var start = Math.max(2, current - 2);
      var end = Math.min(total - 1, current + 2);
      if (start > 2) out.push(null);
      for (var n = start; n <= end; n += 1) out.push(n);
      if (end < total - 1) out.push(null);
      out.push(total);
      return out;
    }

    function syncUrl(push) {
      if (!window.history || !window.history.replaceState) return;
      var url = new URL(window.location.href);
      if (active !== "all") url.searchParams.set("cat", active);
      else url.searchParams.delete("cat");
      if (page > 1) url.searchParams.set("page", page);
      else url.searchParams.delete("page");
      var next = url.pathname + url.search + url.hash;
      var now = window.location.pathname + window.location.search + window.location.hash;
      if (next === now) return;
      if (push && window.history.pushState) window.history.pushState({ page: page }, "", url.toString());
      else window.history.replaceState(null, "", url.toString());
    }

    function drawPager(total) {
      if (!pager) return;
      var start = total ? (page - 1) * perPage + 1 : 0;
      var end = Math.min(page * perPage, total);
      if (pagerRange) {
        pagerRange.textContent = total
          ? rangeTpl.replace("{start}", String(start))
              .replace("{end}", String(end))
              .replace("{total}", String(total))
          : "";
      }
      if (pagerNums) {
        while (pagerNums.firstChild) pagerNums.removeChild(pagerNums.firstChild);
        pageWindow(page, Math.max(pages, 1)).forEach(function (n) {
          if (n === null) {
            var gap = document.createElement("span");
            gap.className = "pager-gap";
            gap.setAttribute("aria-hidden", "true");
            gap.textContent = "…";
            pagerNums.appendChild(gap);
            return;
          }
          var b = document.createElement("button");
          b.type = "button";
          b.className = n === page ? "pager-num on" : "pager-num";
          b.setAttribute("data-page", String(n));
          b.textContent = String(n);
          if (n === page) b.setAttribute("aria-current", "page");
          else b.setAttribute("aria-label", gotoLabel.replace("{page}", String(n)));
          pagerNums.appendChild(b);
        });
      }
      if (prevBtn) prevBtn.disabled = page <= 1;
      if (nextBtn) nextBtn.disabled = page >= pages;
      // One page of results: keep the range line, drop the dead controls.
      if (pagerControls) pagerControls.hidden = pages <= 1;
      pager.hidden = total === 0;
    }

    function scrollToGrid() {
      var grid = scope.querySelector("[data-grid]") || scope;
      var header = document.querySelector(".site-header");
      // The filter chips stick to the top on desktop, so land below them.
      var bar = document.querySelector(".filter-bar");
      var barH = 0;
      if (bar && window.getComputedStyle(bar).position === "sticky") barH = bar.offsetHeight;
      var offset = (header ? header.offsetHeight : 0) + barH + 14;
      var top = grid.getBoundingClientRect().top + window.pageYOffset - offset;
      var reduce = window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: Math.max(0, top), behavior: reduce ? "auto" : "smooth" });
    }

    // Renders the filtered set for the current page. ``push`` records a
    // history entry, ``scroll`` brings the card grid back into view.
    function render(push, scroll) {
      var pool = cards.filter(matches);
      var total = pool.length;
      pages = Math.max(1, Math.ceil(total / perPage));
      if (page > pages) page = pages;
      if (page < 1) page = 1;
      var start = (page - 1) * perPage;
      var end = start + perPage;
      cards.forEach(function (card) { card.hidden = true; });
      pool.forEach(function (card, i) {
        if (i >= start && i < end) card.hidden = false;
      });
      if (counter) counter.textContent = total;
      if (empty) empty.hidden = total > 0;
      drawPager(total);
      syncUrl(push);
      if (scroll) scrollToGrid();
    }

    function goTo(n, push) {
      var target = Math.min(Math.max(1, n), pages);
      if (target === page) return;
      page = target;
      render(push, true);
    }

    function readUrl() {
      var params = new URL(window.location.href).searchParams;
      var wantedCat = params.get("cat");
      active = "all";
      if (wantedCat) {
        for (var k = 0; k < buttons.length; k += 1) {
          if (buttons[k].getAttribute("data-cat") === wantedCat) {
            active = wantedCat;
            break;
          }
        }
      }
      buttons.forEach(function (b) {
        var on = (b.getAttribute("data-cat") || "all") === active;
        b.classList.toggle("on", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      var wantedPage = parseInt(params.get("page"), 10);
      page = isNaN(wantedPage) || wantedPage < 1 ? 1 : wantedPage;
    }

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        active = btn.getAttribute("data-cat") || "all";
        buttons.forEach(function (b) {
          var on = b === btn;
          b.classList.toggle("on", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        // A new filter always starts on page 1 and keeps the visitor in place.
        page = 1;
        render(false, false);
      });
    });

    if (searchInput) {
      var timer = null;
      searchInput.addEventListener("input", function () {
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () {
          page = 1;
          render(false, false);
        }, 110);
      });
    }

    if (prevBtn) prevBtn.addEventListener("click", function () { goTo(page - 1, true); });
    if (nextBtn) nextBtn.addEventListener("click", function () { goTo(page + 1, true); });
    if (pagerNums) {
      pagerNums.addEventListener("click", function (event) {
        var btn = event.target.closest("[data-page]");
        if (!btn) return;
        goTo(parseInt(btn.getAttribute("data-page"), 10), true);
      });
    }

    // Back / forward re-applies ?cat= and ?page= from the address bar.
    window.addEventListener("popstate", function () {
      readUrl();
      render(false, false);
    });

    // A ?cat= link (footer, home page family cards) opens the right filter,
    // and ?page=N opens that page of the catalogue directly.
    readUrl();
    render(false, false);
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

  // -------------------------------------------------------- video facade
  // Hub products ship a YouTube link, not an embed: the poster is loaded from
  // i.ytimg.com and the player (youtube-nocookie) is only added on a click, so
  // the page keeps its speed and sets no third-party cookie on load.
  Array.prototype.forEach.call(document.querySelectorAll("[data-yt]"), function (box) {
    function play() {
      var id = box.getAttribute("data-yt");
      if (!id) return;
      var frame = document.createElement("iframe");
      frame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?autoplay=1&rel=0";
      frame.title = box.getAttribute("aria-label") || "YouTube";
      frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
      frame.setAttribute("allowfullscreen", "");
      frame.loading = "lazy";
      box.innerHTML = "";
      box.appendChild(frame);
      box.removeAttribute("role");
      box.removeAttribute("tabindex");
    }
    box.addEventListener("click", play);
    box.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); play(); }
    });
  });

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
