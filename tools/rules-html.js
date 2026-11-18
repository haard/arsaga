(function () {
  var index = window.SEARCH_INDEX;
  if (!index) return;
  var pages = index.pages || [];

  pages.forEach(function (p) {
    p.tl = p.t.toLowerCase();
    p.s.forEach(function (s) {
      s.hl = (s.h + " " + s.x).toLowerCase();
    });
  });

  var prefix = (document.body.dataset.prefix || "");
  var input = document.getElementById("search");
  var results = document.getElementById("search-results");
  var timer = null;

  function esc(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function snippet(text, terms) {
    var low = text.toLowerCase();
    var pos = -1;
    for (var i = 0; i < terms.length; i++) {
      var p = low.indexOf(terms[i]);
      if (p >= 0 && (pos < 0 || p < pos)) pos = p;
    }
    if (pos < 0) pos = 0;
    var start = Math.max(0, pos - 60);
    var frag = text.slice(start, start + 160).replace(/\s+/g, " ");
    var re = new RegExp("(" + terms.map(function (t) {
      return t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    }).join("|") + ")", "gi");
    frag = esc(frag).replace(re, "<mark>$1</mark>");
    return (start > 0 ? "\u2026" : "") + frag;
  }

  function search(q) {
    var terms = q.toLowerCase().split(/\s+/).filter(function (t) { return t.length > 1; });
    if (!terms.length) return [];
    var hits = [];
    pages.forEach(function (p) {
      var pageMatch = terms.every(function (t) { return p.tl.indexOf(t) >= 0; });
      p.s.forEach(function (s) {
        if (pageMatch || terms.every(function (t) { return s.hl.indexOf(t) >= 0; })) {
          var score = 0;
          terms.forEach(function (t) {
            if (s.h.toLowerCase().indexOf(t) >= 0) score += 10;
            if (p.tl.indexOf(t) >= 0) score += 5;
          });
          hits.push({ p: p, s: s, score: score });
        }
      });
    });
    hits.sort(function (a, b) { return b.score - a.score; });
    return hits.slice(0, 40);
  }

  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () {
      var q = input.value.trim();
      if (!q) {
        results.classList.remove("active");
        results.innerHTML = "";
        return;
      }
      var hits = search(q);
      var htmlOut = "";
      hits.forEach(function (h) {
        var href = prefix + h.p.u + (h.s.i ? "#" + h.s.i : "");
        htmlOut +=
          '<a href="' + href + '">' +
          '<span class="r-page">' + esc(h.p.t) + "</span>" +
          esc(h.s.h) +
          "<br>" + snippet(h.s.x, q.toLowerCase().split(/\s+/).filter(function (t) { return t.length > 1; })) +
          "</a>";
      });
      if (!htmlOut) htmlOut = '<div class="r-none">No matches.</div>';
      results.innerHTML = htmlOut;
      results.classList.add("active");
    }, 150);
  });
})();
