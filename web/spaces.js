/* 会员空间平台 · 空间列表筛选与详情跳转（mock 前端样品）。
 * 依赖：页面内嵌 <script type="application/json" id="spaces-data">。
 * 容纳人数下拉档位：1-10 / 11-30 / 31-100 / 100+（与 mock 数据 capacity_bucket 一一对应）。
 * 筛选条件写入 URL 查询参数（type 可多选，逗号分隔；capacity 单选），
 * 刷新后从 URL 读回并恢复筛选与结果。无结果时显示空状态与「清除筛选」按钮。
 */
(function () {
  "use strict";

  var CAPACITY_OPTIONS = ["", "1-10", "11-30", "31-100", "100+"];

  function parseFilters(search) {
    var params = new URLSearchParams(search || "");
    var types = (params.get("type") || "")
      .split(",")
      .map(function (t) { return t.trim(); })
      .filter(Boolean);
    var capacity = params.get("capacity") || "";
    if (CAPACITY_OPTIONS.indexOf(capacity) === -1) capacity = "";
    return { types: types, capacity: capacity };
  }

  function buildSearch(filters) {
    var params = new URLSearchParams();
    if (filters.types.length) params.set("type", filters.types.join(","));
    if (filters.capacity) params.set("capacity", filters.capacity);
    var s = params.toString();
    return s ? "?" + s : "";
  }

  function filterSpaces(spaces, filters) {
    return spaces.filter(function (sp) {
      if (filters.types.length && filters.types.indexOf(sp.type) === -1) return false;
      if (filters.capacity && sp.capacity_bucket !== filters.capacity) return false;
      return true;
    });
  }

  function facilityIcons(sp) {
    return sp.facilities.slice(0, 3);
  }

  function cardHtml(sp) {
    var icons = facilityIcons(sp)
      .map(function (f) { return '<span class="facility-icon">' + f + "</span>"; })
      .join("");
    return (
      '<article class="space-card" data-slug="' + sp.slug + '">' +
      '<div class="space-cover">' + sp.name + "</div>" +
      '<h3 class="space-name"><a href="/spaces/' + sp.slug + '/">' + sp.name + "</a></h3>" +
      '<p class="space-meta">' + sp.type + " · 容纳人数：" + sp.capacity_label + "</p>" +
      '<p class="space-facilities">' + icons + "</p>" +
      "</article>"
    );
  }

  function initList() {
    var dataEl = document.getElementById("spaces-data");
    if (!dataEl) return;
    var spaces = JSON.parse(dataEl.textContent).spaces;
    var listEl = document.getElementById("space-list");
    var emptyEl = document.getElementById("empty-state");
    var clearBtn = document.getElementById("clear-filters");
    var typeBoxes = Array.prototype.slice.call(document.querySelectorAll('input[name="space-type"]'));
    var capacitySel = document.getElementById("capacity-select");

    function currentFilters() {
      var types = typeBoxes.filter(function (b) { return b.checked; }).map(function (b) { return b.value; });
      return { types: types, capacity: capacitySel.value || "" };
    }

    function render(filters, pushUrl) {
      var result = filterSpaces(spaces, filters);
      listEl.innerHTML = result.map(cardHtml).join("");
      if (result.length === 0) {
        emptyEl.hidden = false;
      } else {
        emptyEl.hidden = true;
      }
      if (pushUrl) {
        history.replaceState(null, "", buildSearch(filters) || window.location.pathname);
      }
    }

    function applyFromUrl() {
      var filters = parseFilters(window.location.search);
      typeBoxes.forEach(function (b) { b.checked = filters.types.indexOf(b.value) !== -1; });
      capacitySel.value = filters.capacity;
      render(filters, false);
    }

    typeBoxes.forEach(function (b) { b.addEventListener("change", function () { render(currentFilters(), true); }); });
    capacitySel.addEventListener("change", function () { render(currentFilters(), true); });
    clearBtn.addEventListener("click", function () {
      typeBoxes.forEach(function (b) { b.checked = false; });
      capacitySel.value = "";
      render({ types: [], capacity: "" }, true);
    });

    applyFromUrl();
  }

  function initVisit() {
    var select = document.getElementById("space-select");
    if (!select) return;
    var params = new URLSearchParams(window.location.search);
    var slug = params.get("space_slug") || "";
    var found = false;
    Array.prototype.forEach.call(select.options, function (opt) {
      if (opt.value === slug) found = true;
    });
    if (found) {
      select.value = slug;
      var nameEl = document.getElementById("selected-space-name");
      if (nameEl) {
        var opt = select.options[select.selectedIndex];
        nameEl.textContent = opt ? opt.textContent : "";
      }
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { parseFilters: parseFilters, buildSearch: buildSearch, filterSpaces: filterSpaces, facilityIcons: facilityIcons };
  }
  if (typeof document !== "undefined") {
    document.addEventListener("DOMContentLoaded", function () {
      initList();
      initVisit();
    });
  }
})();
