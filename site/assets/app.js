
(function () {
  "use strict";

  // ---- theme ----
  var root = document.documentElement;
  var btn = document.getElementById("themeBtn");
  if (btn) {
    btn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
    });
  }

  // ---- filtering ----
  var toolbar = document.querySelector(".toolbar");
  if (!toolbar) return;

  var isVs = toolbar.getAttribute("data-page") === "vs";
  var search = toolbar.querySelector(".search");
  var statusSel = toolbar.querySelector(".status-sel");
  var gapsOnly = toolbar.querySelector(".gaps-only");
  var counter = toolbar.querySelector(".result-count");
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
  var groups = Array.prototype.slice.call(document.querySelectorAll(".cat-group"));

  var state = { cat: "all", status: "all", q: "", gaps: false };

  // remember the counts printed in each heading so we can restore them
  groups.forEach(function (group) {
    var n = group.querySelector(".cat-n");
    group.dataset.orig = n ? n.textContent : "";
  });

  function matches(row) {
    if (state.cat !== "all" && row.getAttribute("data-cat") !== state.cat) return false;
    if (!isVs && state.status !== "all" && row.getAttribute("data-status") !== state.status) return false;
    if (isVs && state.gaps && row.getAttribute("data-gaps") === "0") return false;
    if (state.q) {
      var text = row.getAttribute("data-text") || "";
      if (text.indexOf(state.q) === -1) return false;
    }
    return true;
  }

  function apply() {
    var total = 0;
    groups.forEach(function (group) {
      var rows = group.querySelectorAll("tr.item");
      var visible = 0;
      Array.prototype.forEach.call(rows, function (row) {
        var ok = matches(row);
        row.classList.toggle("hidden", !ok);
        if (ok) visible++;
      });
      group.classList.toggle("hidden", visible === 0);
      total += visible;

      // heading count reflects what is currently visible in that category
      var n = group.querySelector(".cat-n");
      if (n) {
        n.textContent =
          state.cat === "all" && !state.q && state.status === "all" && !state.gaps
            ? group.dataset.orig
            : visible;
      }
    });
    if (counter) {
      counter.textContent = total + (isVs ? " capabilities" : " services");
    }
  }

  if (search) {
    search.addEventListener("input", function () {
      state.q = search.value.trim().toLowerCase();
      apply();
    });
  }
  if (statusSel) {
    statusSel.addEventListener("change", function () {
      state.status = statusSel.value;
      apply();
    });
  }
  if (gapsOnly) {
    gapsOnly.addEventListener("change", function () {
      state.gaps = gapsOnly.checked;
      apply();
    });
  }
  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      chips.forEach(function (c) { c.classList.remove("on"); });
      chip.classList.add("on");
      state.cat = chip.getAttribute("data-cat");
      apply();
    });
  });

  // "/" focuses search (unless already typing somewhere)
  document.addEventListener("keydown", function (ev) {
    var el = document.activeElement;
    var typing = el && (el.tagName === "INPUT" || el.tagName === "TEXTAREA" || el.tagName === "SELECT");
    if (ev.key === "/" && !typing) {
      ev.preventDefault();
      if (search) search.focus();
    }
    if (ev.key === "Escape" && el === search) {
      search.value = "";
      state.q = "";
      apply();
      search.blur();
    }
  });

  apply();
})();
