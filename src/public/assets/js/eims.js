(function () {
  "use strict";

  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") || "" : "";
  const baseMeta = document.querySelector('meta[name="app-url-base"]');
  const appBase = baseMeta ? (baseMeta.getAttribute("content") || "/").replace(/\/$/, "") : "";

  function appUrl(path) {
    return appBase + path;
  }

  function toast(message, isError) {
    let region = document.querySelector(".toast-region");
    if (!region) {
      region = document.createElement("div");
      region.className = "toast-region";
      region.setAttribute("aria-live", "polite");
      document.body.appendChild(region);
    }
    const node = document.createElement("div");
    node.className = "toast" + (isError ? " is-error" : "");
    node.textContent = message;
    region.appendChild(node);
    window.setTimeout(function () { node.remove(); }, 4200);
  }

  function queueFlash(message) {
    try { if (message) sessionStorage.setItem("eims_flash", String(message)); } catch (e) {}
  }

  function consumeFlash() {
    try {
      const msg = sessionStorage.getItem("eims_flash");
      if (msg) { sessionStorage.removeItem("eims_flash"); toast(msg, false); }
    } catch (e) {}
  }

  async function apiFetch(url, options) {
    const opts = Object.assign({ credentials: "same-origin" }, options || {});
    opts.headers = Object.assign({
      "Accept": "application/json",
      "X-Requested-With": "XMLHttpRequest",
      "X-CSRF-Token": csrfToken
    }, opts.headers || {});
    if (opts.body && !(opts.body instanceof FormData) && typeof opts.body !== "string") {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    const resp = await fetch(url, opts);
    let data = null;
    const ct = resp.headers.get("content-type") || "";
    if (ct.indexOf("application/json") !== -1) {
      data = await resp.json().catch(function () { return null; });
    } else {
      data = await resp.text().catch(function () { return ""; });
    }
    if (!resp.ok) {
      const err = new Error(
        data && typeof data === "object"
          ? (data.message || data.error || ("Request failed (" + resp.status + ")"))
          : ("Request failed (" + resp.status + ")")
      );
      if (data && typeof data === "object") {
        err.fields = data.fields || null;
        err.status = resp.status;
      }
      throw err;
    }
    return data;
  }

  // Accessible custom confirmation dialog (replaces native confirm()).
  let pendingConfirm = null;
  function ensureConfirmDialog() {
    let backdrop = document.getElementById("app-confirm-backdrop");
    if (backdrop) return backdrop;
    backdrop = document.createElement("div");
    backdrop.id = "app-confirm-backdrop";
    backdrop.className = "modal-backdrop";
    backdrop.hidden = true;
    const modal = document.createElement("div");
    modal.className = "modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "app-confirm-title");
    const title = document.createElement("h2");
    title.id = "app-confirm-title";
    title.textContent = "Confirm action";
    const body = document.createElement("p");
    body.id = "app-confirm-body";
    body.className = "muted";
    const actions = document.createElement("div");
    actions.className = "modal-actions";
    const cancel = document.createElement("button");
    cancel.type = "button";
    cancel.className = "btn btn-secondary";
    cancel.textContent = "Keep it";
    const ok = document.createElement("button");
    ok.type = "button";
    ok.className = "btn btn-danger";
    ok.id = "app-confirm-ok";
    ok.textContent = "Confirm";
    actions.appendChild(cancel);
    actions.appendChild(ok);
    modal.appendChild(title);
    modal.appendChild(body);
    modal.appendChild(actions);
    backdrop.appendChild(modal);
    document.body.appendChild(backdrop);
    function close() {
      backdrop.hidden = true;
      pendingConfirm = null;
    }
    cancel.addEventListener("click", close);
    backdrop.addEventListener("click", function (ev) { if (ev.target === backdrop) close(); });
    ok.addEventListener("click", function () {
      const cb = pendingConfirm;
      backdrop.hidden = true;
      pendingConfirm = null;
      if (cb) cb();
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && !backdrop.hidden) close();
    });
    return backdrop;
  }

  function askConfirm(message, onConfirm, confirmLabel) {
    const backdrop = ensureConfirmDialog();
    document.getElementById("app-confirm-body").textContent = message || "Proceed with this action?";
    document.getElementById("app-confirm-ok").textContent = confirmLabel || "Confirm";
    pendingConfirm = onConfirm;
    backdrop.hidden = false;
    document.getElementById("app-confirm-ok").focus();
  }

  const ASYNC_FORM_SELECTOR = [
    "form[data-async-form]",
    "form[data-async-action]",
    "form[data-booking-form]",
    "form[data-reschedule-form]",
    "form[data-cancel-booking-form]",
    "form[data-waitlist-form]"
  ].join(",");

  document.addEventListener("submit", function (ev) {
    const form = ev.target;
    if (!(form instanceof HTMLFormElement)) return;
    const isAsync = form.matches(ASYNC_FORM_SELECTOR);
    const message = form.getAttribute("data-confirm");
    if (message && form.getAttribute("data-confirmed") !== "1") {
      ev.preventDefault();
      askConfirm(message, function () {
        form.setAttribute("data-confirmed", "1");
        if (isAsync) {
          submitAsync(form);
        } else {
          form.submit();
        }
        window.setTimeout(function () { form.removeAttribute("data-confirmed"); }, 2000);
      }, form.getAttribute("data-confirm-label") || "Confirm");
      return;
    }
    if (isAsync) {
      ev.preventDefault();
      submitAsync(form);
    }
  });

  function wirePrefill(form) {
    const position = Number(form.getAttribute("data-pick-position") || "-1");
    const fields = Array.prototype.slice.call(form.querySelectorAll("input, select, textarea")).filter(function (el) {
      return el.type !== "hidden" && el.type !== "submit" && el.name;
    });
    const target = position >= 0 ? fields[position] : null;
    if (target && !target.value) {
      target.focus();
    }
  }

  function showFieldErrors(form, err) {
    const box = form.querySelector(".form-error, [role='alert']");
    if (box) {
      box.textContent = "";
      if (err.fields) {
        const list = document.createElement("ul");
        Object.keys(err.fields).forEach(function (key) {
          const text = err.fields[key];
          if (!text) return;
          const li = document.createElement("li");
          li.textContent = String(text);
          list.appendChild(li);
        });
        if (list.children.length > 0) box.appendChild(list);
      } else {
        box.textContent = err.message || "Action failed";
      }
      box.hidden = false;
    }
    if (err.fields) {
      Object.keys(err.fields).forEach(function (key) {
        const input = form.querySelector('[name="' + key + '"]');
        if (input) input.setAttribute("aria-invalid", "true");
      });
    }
  }

  async function submitAsync(form) {
    const action = form.getAttribute("action") || window.location.href;
    const method = (form.getAttribute("method") || "POST").toUpperCase();
    const formData = new FormData(form);
    const submitBtn = form.querySelector('button[type="submit"], button:not([type])');
    if (submitBtn) submitBtn.disabled = true;
    const errBox = form.querySelector(".form-error, [role='alert']");
    if (errBox) { errBox.textContent = ""; errBox.hidden = true; }
    const notice = form.querySelector("[data-success-notice]");
    if (notice) notice.classList.add("hidden");
    try {
      const data = await apiFetch(action, { method: method, body: formData });
      const msg = (data && (data.message || data.success)) || form.dataset.successMessage || "Saved";
      let redirect = (data && (data.redirect || data.view_url || data.tracking_url)) || form.dataset.redirect || "";
      if (!redirect && form.matches("[data-reschedule-form], [data-cancel-booking-form]")) {
        const token = form.getAttribute("data-token");
        if (token) redirect = appUrl("/bookings/" + encodeURIComponent(token));
      }
      if (redirect) {
        queueFlash(msg);
        window.location.assign(redirect);
      } else if (form.dataset.reload === "false") {
        toast(msg, false);
        form.reset();
        if (notice) {
          notice.textContent = String((data && data.moderation_notice) || msg);
          notice.classList.remove("hidden");
        }
      } else {
        queueFlash(msg);
        window.setTimeout(function () { window.location.reload(); }, 250);
      }
    } catch (err) {
      showFieldErrors(form, err);
      toast(err.message || "Action failed", true);
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  }

  // Drawers
  function openDrawer(id) {
    const drawer = document.getElementById(id);
    if (!drawer) return;
    drawer.hidden = false;
    const candidates = drawer.querySelectorAll("input:not([hidden]), select:not([hidden]), textarea, button, a[href], .booking-field-trigger");
    for (let i = 0; i < candidates.length; i++) {
      const rect = candidates[i].getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) { candidates[i].focus(); break; }
    }
  }
  function closeDrawer(drawer) {
    drawer.hidden = true;
  }

  // Guest booking lookup drawer
  function el(tag, attrs, text) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    }
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function renderLookupResult(container, booking, email) {
    container.textContent = "";
    container.classList.remove("hidden");
    const head = el("div", { class: "panel-head" });
    head.appendChild(el("h3", null, booking.restaurant_name || "Reservation"));
    head.appendChild(el("span", { class: "pill pill-" + statusClass(booking.status) }, booking.status));
    container.appendChild(head);
    container.appendChild(el("p", { class: "mono small" }, "Reference " + booking.id));
    const when = booking.start_at_utc ? formatPht(booking.start_at_utc) : "";
    container.appendChild(el("p", { class: "small muted" }, when + " · Party of " + booking.party_size));
    if (Array.isArray(booking.tables) && booking.tables.length) {
      container.appendChild(el("p", { class: "small muted" }, "Tables: " + booking.tables.join(", ")));
    }
    const manage = el("a", { class: "btn btn-sm btn-secondary", href: appUrl("/bookings/" + encodeURIComponent(booking.id)) }, "Open booking page");
    container.appendChild(manage);

    const editable = booking.status === "pending" || booking.status === "confirmed";
    if (!editable) return;

    const rs = el("form", {
      method: "POST",
      action: appUrl("/bookings/" + encodeURIComponent(booking.id) + "/reschedule"),
      "data-reschedule-form": "",
      "data-token": booking.id,
      "data-success-message": "Reservation updated"
    });
    rs.appendChild(el("input", { type: "hidden", name: "_csrf", value: csrfToken }));
    rs.appendChild(el("input", { type: "hidden", name: "email", value: email }));
    rs.appendChild(el("h4", { class: "menu-category-title" }, "Reschedule"));
    const row = el("div", { class: "field-row" });
    const dField = el("div", { class: "field" });
    dField.appendChild(el("label", { for: "lk-rs-date" }, "New date"));
    const dateInput = el("input", { id: "lk-rs-date", type: "date", name: "date", required: "" });
    dField.appendChild(dateInput);
    const tField = el("div", { class: "field" });
    tField.appendChild(el("label", { for: "lk-rs-time" }, "Time (PHT)"));
    const timeInput = el("input", { id: "lk-rs-time", type: "time", name: "time", step: "900", required: "" });
    tField.appendChild(timeInput);
    const pField = el("div", { class: "field" });
    pField.appendChild(el("label", { for: "lk-rs-party" }, "Party size"));
    const partyInput = el("input", { id: "lk-rs-party", type: "number", name: "party_size", min: "1", max: "20", value: String(booking.party_size || 2), required: "" });
    pField.appendChild(partyInput);
    row.appendChild(dField);
    row.appendChild(tField);
    row.appendChild(pField);
    rs.appendChild(row);
    const rsErr = el("div", { class: "form-error", role: "alert", hidden: "" });
    rs.appendChild(rsErr);
    const rsBtn = el("button", { type: "submit", class: "btn btn-secondary btn-block" }, "Update reservation");
    rs.appendChild(rsBtn);
    container.appendChild(rs);

    const cx = el("form", {
      method: "POST",
      action: appUrl("/bookings/" + encodeURIComponent(booking.id) + "/cancel"),
      "data-cancel-booking-form": "",
      "data-token": booking.id,
      "data-confirm": "Cancel this reservation and release the table?",
      "data-success-message": "Reservation cancelled"
    });
    cx.appendChild(el("input", { type: "hidden", name: "_csrf", value: csrfToken }));
    cx.appendChild(el("input", { type: "hidden", name: "email", value: email }));
    const cxErr = el("div", { class: "form-error", role: "alert", hidden: "" });
    cx.appendChild(cxErr);
    const cxBtn = el("button", { type: "submit", class: "btn btn-danger btn-block" }, "Cancel reservation");
    cx.appendChild(cxBtn);
    container.appendChild(cx);
  }

  function statusClass(status) {
    const s = String(status || "").toLowerCase();
    if (s === "confirmed" || s === "completed" || s === "approved" || s === "available") return "available";
    if (s === "pending" || s === "reserved" || s === "waiting") return "reserved";
    if (s === "seated" || s === "occupied") return "occupied";
    if (s === "cancelled" || s === "suspended" || s === "rejected" || s === "no-show") return "cancelled";
    return "neutral";
  }

  function formatPht(value) {
    const raw = String(value || "").replace(" ", "T");
    const d = new Date(/[zZ]|[+-]\d{2}:?\d{2}$/.test(raw) ? raw : raw + "Z");
    if (isNaN(d.getTime())) return String(value || "");
    return d.toLocaleString("en-PH", {
      timeZone: "Asia/Manila",
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "numeric",
      minute: "2-digit"
    });
  }

  document.addEventListener("submit", async function (ev) {
    const form = ev.target;
    if (!(form instanceof HTMLFormElement) || !form.matches("[data-lookup-form]")) return;
    ev.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    const container = document.getElementById("lookup-result");
    const ref = (form.querySelector('[name="ref"]') || {}).value || "";
    const email = ((form.querySelector('[name="email"]') || {}).value || "").trim();
    if (btn) btn.disabled = true;
    if (container) { container.textContent = "Looking up..."; container.classList.remove("hidden"); }
    try {
      const data = await apiFetch(appUrl("/bookings/lookup"), {
        method: "POST",
        body: { ref: ref.trim(), email: email }
      });
      if (container) renderLookupResult(container, data || {}, email);
    } catch (err) {
      if (container) {
        container.textContent = "";
        container.classList.remove("hidden");
        container.appendChild(el("div", { class: "alert alert-error", role: "alert" }, err.message || "Booking not found"));
      }
    } finally {
      if (btn) btn.disabled = false;
    }
  });

  document.addEventListener("click", function (ev) {
    const opener = ev.target.closest("[data-drawer-target]");
    if (opener) {
      ev.preventDefault();
      openDrawer(opener.getAttribute("data-drawer-target"));
      return;
    }
    const closer = ev.target.closest("[data-drawer-close]");
    if (closer) {
      ev.preventDefault();
      const parent = closer.closest(".drawer-backdrop");
      if (parent) closeDrawer(parent);
      return;
    }
    const backdrop = ev.target.closest(".drawer-backdrop");
    if (backdrop && ev.target === backdrop) {
      closeDrawer(backdrop);
    }
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    document.querySelectorAll(".drawer-backdrop:not([hidden]), .modal-backdrop:not([hidden]):not(#app-confirm-backdrop)").forEach(function (el) {
      if (el.id === "app-confirm-backdrop") return;
      el.hidden = true;
    });
  });

  // Tabs
  document.addEventListener("click", function (ev) {
    const openTrigger = ev.target.closest("[data-tab-open]");
    if (openTrigger) {
      ev.preventDefault();
      const target = openTrigger.getAttribute("data-tab-open");
      const group = document.querySelector("[data-tab-group]");
      if (group) {
        const tab = group.querySelector('[data-tab="' + target + '"]');
        if (tab) {
          tab.click();
          tab.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
      return;
    }
    const btn = ev.target.closest("[data-tab]");
    if (!btn) return;
    const group = btn.closest("[data-tab-group]") || document;
    const target = btn.getAttribute("data-tab");
    group.querySelectorAll("[data-tab]").forEach(function (tab) {
      tab.setAttribute("aria-selected", tab === btn ? "true" : "false");
    });
    group.querySelectorAll("[data-tab-panel]").forEach(function (panel) {
      panel.hidden = panel.getAttribute("data-tab-panel") !== target;
    });
  });

  // Floor board table transitions
  document.addEventListener("click", async function (ev) {
    const btn = ev.target.closest("[data-table-action]");
    if (!btn) return;
    ev.preventDefault();
    const url = btn.getAttribute("data-url");
    const status = btn.getAttribute("data-status");
    const run = async function () {
      btn.disabled = true;
      try {
        const payload = status ? { status: status } : { reservation_id: btn.getAttribute("data-reservation-id") || "" };
        const data = await apiFetch(url, { method: "POST", body: payload });
        queueFlash((data && data.message) || "Table updated");
        window.setTimeout(function () { window.location.reload(); }, 250);
      } catch (err) {
        toast(err.message || "Table update failed", true);
        btn.disabled = false;
      }
    };
    if (btn.getAttribute("data-confirm")) {
      askConfirm(btn.getAttribute("data-confirm"), run, btn.getAttribute("data-confirm-label") || "Update");
    } else {
      run();
    }
  });

  // Copy buttons
  document.addEventListener("click", async function (ev) {
    const btn = ev.target.closest("[data-copy]");
    if (!btn) return;
    const text = btn.getAttribute("data-copy") || "";
    try {
      await navigator.clipboard.writeText(text);
      toast("Copied", false);
    } catch (err) {
      toast("Copy unavailable", true);
    }
  });

  // Menu edit modal populate
  document.addEventListener("click", function (ev) {
    const btn = ev.target.closest("[data-menu-edit]");
    if (!btn) return;
    const modal = document.getElementById("menu-edit-drawer");
    if (!modal) return;
    const fields = ["id", "name", "description", "price", "category"];
    fields.forEach(function (f) {
      const input = modal.querySelector('[data-menu-field="' + f + '"]');
      if (!input) return;
      const val = btn.getAttribute("data-" + f) || "";
      if (f === "price") {
        input.value = val ? (Number(val) / 100).toFixed(2) : "";
      } else {
        input.value = val;
      }
    });
    const tags = modal.querySelector('[data-menu-field="dietary_tags"]');
    if (tags) tags.value = btn.getAttribute("data-dietary-tags") || "";
    const allergens = modal.querySelector('[data-menu-field="allergen_tags"]');
    if (allergens) allergens.value = btn.getAttribute("data-allergen-tags") || "";
    const form = modal.querySelector("form");
    if (form) {
      const action = btn.getAttribute("data-action");
      if (action) form.setAttribute("action", action);
    }
    openDrawer("menu-edit-drawer");
  });

  // Auto-submit filter selects
  document.addEventListener("change", function (ev) {
    const el = ev.target;
    if (el.matches("[data-auto-submit]")) {
      const form = el.closest("form");
      if (form && typeof form.requestSubmit === "function") form.requestSubmit();
    }
  });

  // Live slot availability injection on discovery cards
  document.querySelectorAll("[data-live-slots]").forEach(function (container) {
    const url = container.getAttribute("data-live-slots");
    const date = container.getAttribute("data-date") || "";
    const party = container.getAttribute("data-party") || "";
    if (!url) return;
    const qs = new URLSearchParams();
    if (date) qs.set("date", date);
    if (party) qs.set("party_size", party);
    fetch(url + (qs.toString() ? "?" + qs.toString() : ""), { headers: { "Accept": "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data) return;
        const slots = data.slots || data.data || [];
        if (!Array.isArray(slots) || slots.length === 0) {
          container.appendChild(el("span", { class: "small muted" }, "No open slots"));
          return;
        }
        const available = slots.filter(function (s) { return s.available !== false && s.is_available !== false; }).slice(0, 4);
        container.textContent = "";
        if (available.length === 0) {
          container.appendChild(el("span", { class: "small muted" }, "Fully booked for this date"));
          return;
        }
        available.forEach(function (s) {
          const label = s.label || s.time_pht || s.time || "";
          const timeVal = s.time_pht || s.time || label;
          if (!label) return;
          const bookUrl = container.getAttribute("data-book-base") + "?date=" + encodeURIComponent(date) + "&time=" + encodeURIComponent(timeVal) + "&party_size=" + encodeURIComponent(party);
          const a = el("a", { class: "slot-chip", href: bookUrl }, label);
          container.appendChild(a);
        });
      })
      .catch(function () {});
  });

  // Picker modals: shared calendar date, party size, hour/15-minute time, dietary.
  function pad2(n) {
    return (n < 10 ? "0" : "") + n;
  }

  function initDatePicker() {
    const modal = document.querySelector("[data-date-picker-modal]");
    const input = document.querySelector("[data-book-date]");
    const openBtn = document.querySelector("[data-date-picker-open]");
    const display = document.querySelector("[data-date-display]");
    if (!modal || !input || !openBtn) return;

    const minDate = input.getAttribute("data-min-date") || "";
    const toYmd = function (dt) {
      return dt.getFullYear() + "-" + pad2(dt.getMonth() + 1) + "-" + pad2(dt.getDate());
    };
    const todayStr = toYmd(new Date());
    let selectedDate = input.value || todayStr;
    let viewDate = new Date();
    if (/^\d{4}-\d{2}-\d{2}$/.test(selectedDate)) {
      const parts = selectedDate.split("-");
      viewDate = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    }

    function updateDisplay() {
      if (!display || !input.value) return;
      const d = new Date(input.value + "T00:00:00");
      if (isNaN(d.getTime())) return;
      display.textContent = d.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", year: "numeric" });
    }

    function render() {
      const grid = modal.querySelector("[data-date-grid]");
      const label = modal.querySelector("[data-date-month-label]");
      if (!grid || !label) return;
      label.textContent = viewDate.toLocaleDateString("en-US", { month: "long", year: "numeric" });
      grid.textContent = "";
      const daysInMonth = new Date(viewDate.getFullYear(), viewDate.getMonth() + 1, 0).getDate();
      const lead = new Date(viewDate.getFullYear(), viewDate.getMonth(), 1).getDay();
      for (let b = 0; b < lead; b++) {
        const pad = document.createElement("span");
        pad.className = "date-picker-cell date-picker-cell--empty";
        grid.appendChild(pad);
      }
      for (let d = 1; d <= daysInMonth; d++) {
        const cell = document.createElement("button");
        cell.type = "button";
        cell.className = "date-picker-cell";
        const ymd = viewDate.getFullYear() + "-" + pad2(viewDate.getMonth() + 1) + "-" + pad2(d);
        cell.setAttribute("data-date-day", ymd);
        cell.textContent = String(d);
        if (minDate !== "" && ymd < minDate) cell.disabled = true;
        if (ymd === selectedDate) cell.classList.add("is-active");
        if (ymd === todayStr) cell.classList.add("is-today");
        grid.appendChild(cell);
      }
    }

    openBtn.addEventListener("click", function () {
      const parts = (input.value || "").split("-");
      if (parts.length === 3) viewDate = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
      render();
      modal.classList.remove("hidden");
      const active = modal.querySelector(".date-picker-cell.is-active:not([disabled])");
      if (active) active.focus();
    });

    modal.addEventListener("click", function (ev) {
      if (ev.target.closest("[data-date-prev]")) {
        viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() - 1, 1);
        render();
      } else if (ev.target.closest("[data-date-next]")) {
        viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() + 1, 1);
        render();
      } else {
        const day = ev.target.closest("[data-date-day]");
        if (day && !day.disabled) {
          selectedDate = day.getAttribute("data-date-day");
          input.value = selectedDate;
          input.dispatchEvent(new Event("change", { bubbles: true }));
          updateDisplay();
          render();
        } else if (ev.target.closest("[data-date-done]") || ev.target.closest("[data-modal-close]")) {
          modal.classList.add("hidden");
        }
      }
    });
  }

  function initPartyPicker() {
    const modal = document.querySelector("[data-party-picker-modal]");
    const input = document.querySelector("[data-party-size]");
    const openBtn = document.querySelector("[data-party-picker-open]");
    const display = document.querySelector("[data-party-display]");
    if (!modal || !input || !openBtn) return;

    function syncDisplay() {
      if (!display) return;
      const n = parseInt(input.value, 10) || 1;
      const one = display.getAttribute("data-party-one") || "guest";
      const many = display.getAttribute("data-party-many") || (one + "s");
      display.textContent = n + " " + (n === 1 ? one : many);
    }

    function markActive() {
      modal.querySelectorAll("[data-party-option]").forEach(function (btn) {
        const on = btn.getAttribute("data-party-option") === String(input.value);
        btn.classList.toggle("is-active", on);
        btn.setAttribute("aria-selected", on ? "true" : "false");
      });
    }

    openBtn.addEventListener("click", function () {
      markActive();
      modal.classList.remove("hidden");
      const active = modal.querySelector(".party-picker-item.is-active");
      if (active) active.focus();
    });

    modal.addEventListener("click", function (ev) {
      const opt = ev.target.closest("[data-party-option]");
      if (opt) {
        input.value = opt.getAttribute("data-party-option");
        input.dispatchEvent(new Event("change", { bubbles: true }));
        syncDisplay();
        markActive();
      } else if (ev.target.closest("[data-party-done]") || ev.target.closest("[data-modal-close]")) {
        modal.classList.add("hidden");
      }
    });
  }

  function initTimePicker() {
    const modal = document.querySelector("[data-time-picker-modal]");
    const input = document.querySelector("[data-book-time]");
    const openBtn = document.querySelector("[data-time-picker-open]");
    const display = document.querySelector("[data-time-display]");
    if (!modal || !input || !openBtn) return;

    const parts = (input.value || "19:00").split(":");
    let selHour = parts[0] || "19";
    let selMinute = Number(parts[1] || "00");
    selMinute = String((Math.floor(selMinute / 15) * 15)).padStart(2, "0");

    function sync() {
      input.value = selHour + ":" + selMinute;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      if (!display) return;
      const h = parseInt(selHour, 10);
      const h12 = h % 12 === 0 ? 12 : h % 12;
      display.textContent = h12 + ":" + selMinute + " " + (h < 12 ? "AM" : "PM");
    }

    function markActive() {
      modal.querySelectorAll("[data-picker-hour]").forEach(function (btn) {
        btn.classList.toggle("is-active", btn.getAttribute("data-picker-hour") === selHour);
      });
      modal.querySelectorAll("[data-picker-minute]").forEach(function (btn) {
        btn.classList.toggle("is-active", btn.getAttribute("data-picker-minute") === selMinute);
      });
    }

    openBtn.addEventListener("click", function () {
      markActive();
      modal.classList.remove("hidden");
      const active = modal.querySelector(".time-picker-item.is-active") || modal.querySelector(".time-picker-item");
      if (active) active.focus();
    });

    modal.addEventListener("click", function (ev) {
      const hourBtn = ev.target.closest("[data-picker-hour]");
      const minuteBtn = ev.target.closest("[data-picker-minute]");
      if (hourBtn) {
        selHour = hourBtn.getAttribute("data-picker-hour");
        markActive();
        sync();
      } else if (minuteBtn) {
        selMinute = minuteBtn.getAttribute("data-picker-minute");
        markActive();
        sync();
      } else if (ev.target.closest("[data-time-picker-done]") || ev.target.closest("[data-modal-close]")) {
        modal.classList.add("hidden");
      }
    });
  }

  function initDietaryPicker() {
    const modal = document.querySelector("[data-dietary-picker-modal]");
    const openBtn = document.querySelector("[data-dietary-picker-open]");
    const input = document.getElementById("f-dietary");
    const display = document.querySelector("[data-dietary-display]");
    if (!modal || !openBtn || !input) return;

    function sync() {
      const names = [];
      modal.querySelectorAll("[data-dietary-option]").forEach(function (box) {
        if (box.checked) names.push({ value: box.getAttribute("data-dietary-option"), label: box.getAttribute("data-dietary-label") });
      });
      input.value = names.map(function (n) { return n.value; }).join(",");
      if (display) display.textContent = names.length ? names.map(function (n) { return n.label; }).join(", ") : "Any dietary";
    }

    openBtn.addEventListener("click", function () {
      modal.classList.remove("hidden");
      const first = modal.querySelector("input[type=checkbox]");
      if (first) first.focus();
    });

    modal.addEventListener("change", function (ev) {
      if (ev.target.matches("[data-dietary-option]")) sync();
    });

    modal.addEventListener("click", function (ev) {
      if (ev.target.closest("[data-dietary-done]") || ev.target.closest("[data-modal-close]")) {
        modal.classList.add("hidden");
      }
    });
  }

  document.addEventListener("click", function (ev) {
    const closer = ev.target.closest("[data-modal-close]");
    if (closer) {
      const modal = closer.closest("[data-modal]");
      if (modal) modal.classList.add("hidden");
      return;
    }
    if (ev.target.matches && ev.target.matches("[data-modal]")) {
      ev.target.classList.add("hidden");
    }
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    document.querySelectorAll("[data-modal]:not(.hidden)").forEach(function (modal) {
      modal.classList.add("hidden");
    });
  });

  // ---------------------------------------------------------------------------
  // Custom HTML/CSS/JS form controls: selects, date, time, number steppers.
  // Native elements stay in the form for submission; visible triggers drive them.
  // ---------------------------------------------------------------------------
  let fcSeq = 0;
  function fcNextId(prefix) {
    fcSeq += 1;
    return prefix + "-fc-" + fcSeq;
  }
  function fcCollapse(text) {
    return String(text || "").replace(/\s+/g, " ").trim();
  }
  function fcFindLabel(id) {
    if (!id) return null;
    const labels = document.querySelectorAll("label[for]");
    for (let i = 0; i < labels.length; i++) {
      if (labels[i].getAttribute("for") === id) return labels[i];
    }
    return null;
  }
  function fcLabelText(el) {
    const lbl = fcFindLabel(el.id);
    if (lbl) return fcCollapse(lbl.textContent);
    const wrap = el.closest("label");
    if (wrap) return fcCollapse(wrap.textContent);
    return fcCollapse(el.getAttribute("aria-label") || el.getAttribute("placeholder") || el.getAttribute("name") || "Field");
  }
  function fcPad2(n) {
    return (n < 10 ? "0" : "") + n;
  }
  function fcFormatDate(ymd) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(ymd)) return "";
    const p = ymd.split("-");
    const d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    if (isNaN(d.getTime())) return "";
    return d.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", year: "numeric" });
  }
  function fcFormatTime(hm) {
    if (!/^\d{2}:\d{2}$/.test(hm)) return "";
    const p = hm.split(":");
    const h = parseInt(p[0], 10);
    if (isNaN(h)) return "";
    const h12 = h % 12 === 0 ? 12 : h % 12;
    return h12 + ":" + p[1] + " " + (h < 12 ? "AM" : "PM");
  }

  // --- Shared custom date modal ---
  let cdateState = null;
  let cdateModal = null;
  function ensureDateModal() {
    if (cdateModal) return cdateModal;
    const modal = document.createElement("div");
    modal.className = "time-picker-modal hidden";
    modal.id = "cdate-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "cdate-title");
    const panel = el("div", { class: "time-picker-panel date-picker-panel" });
    const head = el("div", { class: "time-picker-head" });
    head.appendChild(el("h3", { id: "cdate-title" }, "Pick a date"));
    const closeBtn = el("button", { type: "button", class: "btn btn-secondary btn-sm time-picker-close", "data-cdate-close": "", "aria-label": "Close date picker" });
    closeBtn.textContent = "\u00D7";
    head.appendChild(closeBtn);
    panel.appendChild(head);
    const nav = el("div", { class: "date-picker-nav" });
    const prev = el("button", { type: "button", class: "date-picker-nav-btn", "data-cdate-prev": "", "aria-label": "Previous month" });
    prev.textContent = "\u2039";
    const next = el("button", { type: "button", class: "date-picker-nav-btn", "data-cdate-next": "", "aria-label": "Next month" });
    next.textContent = "\u203A";
    const month = el("span", { class: "date-picker-month", "data-cdate-month": "", "aria-live": "polite" });
    nav.appendChild(prev);
    nav.appendChild(month);
    nav.appendChild(next);
    panel.appendChild(nav);
    const weekdays = el("div", { class: "date-picker-weekdays", "aria-hidden": "true" });
    ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"].forEach(function (w) { weekdays.appendChild(el("span", null, w)); });
    panel.appendChild(weekdays);
    panel.appendChild(el("div", { class: "date-picker-grid", "data-cdate-grid": "" }));
    const foot = el("div", { class: "time-picker-foot cfield-modal-foot" });
    foot.appendChild(el("button", { type: "button", class: "btn btn-ghost", "data-cdate-clear": "" }, "Clear"));
    foot.appendChild(el("button", { type: "button", class: "btn", "data-cdate-done": "" }, "Done"));
    panel.appendChild(foot);
    modal.appendChild(panel);
    document.body.appendChild(modal);

    function parseYmd(value) {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(value || "")) return null;
      const p = value.split("-");
      return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    }
    function render() {
      if (!cdateState) return;
      const st = cdateState;
      const grid = modal.querySelector("[data-cdate-grid]");
      const label = modal.querySelector("[data-cdate-month]");
      label.textContent = st.viewDate.toLocaleDateString("en-US", { month: "long", year: "numeric" });
      grid.textContent = "";
      const y = st.viewDate.getFullYear();
      const m = st.viewDate.getMonth();
      const days = new Date(y, m + 1, 0).getDate();
      const lead = new Date(y, m, 1).getDay();
      for (let b = 0; b < lead; b++) {
        const pad = el("span", { class: "date-picker-cell date-picker-cell--empty", "aria-hidden": "true" });
        grid.appendChild(pad);
      }
      const today = new Date();
      const todayYmd = today.getFullYear() + "-" + fcPad2(today.getMonth() + 1) + "-" + fcPad2(today.getDate());
      for (let d = 1; d <= days; d++) {
        const ymd = y + "-" + fcPad2(m + 1) + "-" + fcPad2(d);
        const cell = el("button", { type: "button", class: "date-picker-cell", "data-cdate-day": ymd }, String(d));
        if (st.min && ymd < st.min) cell.disabled = true;
        if (st.max && ymd > st.max) cell.disabled = true;
        if (ymd === st.pending) cell.classList.add("is-active");
        if (ymd === todayYmd) cell.classList.add("is-today");
        grid.appendChild(cell);
      }
    }
    function commit(value) {
      const st = cdateState;
      const input = st ? st.input : null;
      const trigger = st ? st.trigger : null;
      if (input) {
        const changed = input.value !== value;
        input.value = value;
        if (trigger) trigger.querySelector(".cfield-value").textContent = fcFormatDate(value) || (input.getAttribute("placeholder") || "Select date");
        if (changed) {
          input.dispatchEvent(new Event("input", { bubbles: true }));
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
      }
      close();
    }
    function close() {
      modal.classList.add("hidden");
      const st = cdateState;
      cdateState = null;
      if (st && st.trigger) st.trigger.focus();
    }
    modal.addEventListener("click", function (ev) {
      if (!cdateState) return;
      if (ev.target === modal || ev.target.closest("[data-cdate-close]")) {
        close();
        return;
      }
      if (ev.target.closest("[data-cdate-prev]")) {
        cdateState.viewDate = new Date(cdateState.viewDate.getFullYear(), cdateState.viewDate.getMonth() - 1, 1);
        render();
        return;
      }
      if (ev.target.closest("[data-cdate-next]")) {
        cdateState.viewDate = new Date(cdateState.viewDate.getFullYear(), cdateState.viewDate.getMonth() + 1, 1);
        render();
        return;
      }
      const day = ev.target.closest("[data-cdate-day]");
      if (day && !day.disabled) {
        cdateState.pending = day.getAttribute("data-cdate-day");
        render();
        const active = modal.querySelector(".date-picker-cell.is-active");
        if (active) active.focus();
        return;
      }
      if (ev.target.closest("[data-cdate-clear]")) {
        commit("");
        return;
      }
      if (ev.target.closest("[data-cdate-done]")) {
        commit(cdateState.pending || "");
      }
    });
    modal.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") {
        ev.preventDefault();
        ev.stopPropagation();
        close();
      }
    });
    window.addEventListener("resize", function () { if (cdateState) render(); });
    modal._fcRender = render;
    cdateModal = modal;
    return modal;
  }
  function openCustomDate(input, trigger) {
    const modal = ensureDateModal();
    const min = input.getAttribute("min") || "";
    const max = input.getAttribute("max") || "";
    const current = /^\d{4}-\d{2}-\d{2}$/.test(input.value) ? input.value : "";
    let viewDate = new Date();
    if (current) {
      const p = current.split("-");
      viewDate = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
    }
    cdateState = { input: input, trigger: trigger, pending: current, viewDate: viewDate, min: min, max: max };
    const clearBtn = modal.querySelector("[data-cdate-clear]");
    if (clearBtn) clearBtn.hidden = input.required || input.dataset.fcRequired === "1" || input.getAttribute("aria-required") === "true";
    modal._fcRender();
    modal.classList.remove("hidden");
    const active = modal.querySelector(".date-picker-cell.is-active:not([disabled])") || modal.querySelector(".date-picker-cell:not(.date-picker-cell--empty):not([disabled])");
    if (active) active.focus();
  }

  // --- Shared custom time modal ---
  let ctimeState = null;
  let ctimeModal = null;
  function ensureTimeModal() {
    if (ctimeModal) return ctimeModal;
    const modal = document.createElement("div");
    modal.className = "time-picker-modal hidden";
    modal.id = "ctime-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "ctime-title");
    const panel = el("div", { class: "time-picker-panel" });
    const head = el("div", { class: "time-picker-head" });
    head.appendChild(el("h3", { id: "ctime-title" }, "Pick a time"));
    const closeBtn = el("button", { type: "button", class: "btn btn-secondary btn-sm time-picker-close", "data-ctime-close": "", "aria-label": "Close time picker" });
    closeBtn.textContent = "\u00D7";
    head.appendChild(closeBtn);
    panel.appendChild(head);
    const cols = el("div", { class: "time-picker-columns" });
    const hourCol = el("div", { class: "time-picker-col" });
    hourCol.appendChild(el("p", { class: "time-picker-col-label", id: "ctime-hour-label" }, "Hour"));
    const hours = el("ul", { class: "time-picker-list", "data-ctime-hours": "", role: "listbox", "aria-labelledby": "ctime-hour-label" });
    for (let h = 0; h < 24; h++) {
      const li = document.createElement("li");
      const btn = el("button", { type: "button", class: "time-picker-item", "data-ctime-hour": fcPad2(h), "aria-pressed": "false" }, String(h % 12 === 0 ? 12 : h % 12) + " " + (h < 12 ? "AM" : "PM"));
      li.appendChild(btn);
      hours.appendChild(li);
    }
    hourCol.appendChild(hours);
    const minCol = el("div", { class: "time-picker-col" });
    minCol.appendChild(el("p", { class: "time-picker-col-label", id: "ctime-min-label" }, "15-minute window"));
    const mins = el("ul", { class: "time-picker-list", "data-ctime-minutes": "", role: "listbox", "aria-labelledby": "ctime-min-label" });
    [["00", "00"], ["15", "15"], ["30", "30"], ["45", "45"]].forEach(function (pair) {
      const li = document.createElement("li");
      const btn = el("button", { type: "button", class: "time-picker-item", "data-ctime-minute": pair[0], "aria-pressed": "false" });
      btn.appendChild(document.createTextNode(":" + pair[0] + " "));
      btn.appendChild(el("span", { class: "time-picker-sub" }, "(" + pair[1] + "\u2013" + fcPad2(Number(pair[0]) + 14) + " min)"));
      li.appendChild(btn);
      mins.appendChild(li);
    });
    minCol.appendChild(mins);
    cols.appendChild(hourCol);
    cols.appendChild(minCol);
    panel.appendChild(cols);
    const foot = el("div", { class: "time-picker-foot cfield-modal-foot" });
    foot.appendChild(el("button", { type: "button", class: "btn btn-ghost", "data-ctime-clear": "" }, "Clear"));
    foot.appendChild(el("button", { type: "button", class: "btn", "data-ctime-done": "" }, "Done"));
    panel.appendChild(foot);
    modal.appendChild(panel);
    document.body.appendChild(modal);

    function markActive() {
      if (!ctimeState) return;
      modal.querySelectorAll("[data-ctime-hour]").forEach(function (b) {
        const on = b.getAttribute("data-ctime-hour") === ctimeState.hour;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      modal.querySelectorAll("[data-ctime-minute]").forEach(function (b) {
        const on = b.getAttribute("data-ctime-minute") === ctimeState.minute;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    function commit(value) {
      const st = ctimeState;
      const input = st ? st.input : null;
      const trigger = st ? st.trigger : null;
      if (input) {
        const changed = input.value !== value;
        input.value = value;
        if (trigger) trigger.querySelector(".cfield-value").textContent = fcFormatTime(value) || (input.getAttribute("placeholder") || "Select time");
        if (changed) {
          input.dispatchEvent(new Event("input", { bubbles: true }));
          input.dispatchEvent(new Event("change", { bubbles: true }));
        }
      }
      close();
    }
    function close() {
      modal.classList.add("hidden");
      const st = ctimeState;
      ctimeState = null;
      if (st && st.trigger) st.trigger.focus();
    }
    modal.addEventListener("click", function (ev) {
      if (!ctimeState) return;
      if (ev.target === modal || ev.target.closest("[data-ctime-close]")) {
        close();
        return;
      }
      const hourBtn = ev.target.closest("[data-ctime-hour]");
      if (hourBtn) {
        ctimeState.hour = hourBtn.getAttribute("data-ctime-hour");
        markActive();
        return;
      }
      const minBtn = ev.target.closest("[data-ctime-minute]");
      if (minBtn) {
        ctimeState.minute = minBtn.getAttribute("data-ctime-minute");
        markActive();
        return;
      }
      if (ev.target.closest("[data-ctime-clear]")) {
        commit("");
        return;
      }
      if (ev.target.closest("[data-ctime-done]")) {
        commit(ctimeState.hour + ":" + ctimeState.minute);
      }
    });
    modal.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") {
        ev.preventDefault();
        ev.stopPropagation();
        close();
      }
    });
    ctimeModal = modal;
    return modal;
  }
  function openCustomTime(input, trigger) {
    const modal = ensureTimeModal();
    let hour = "19";
    let minute = "00";
    if (/^\d{2}:\d{2}/.test(input.value || "")) {
      hour = input.value.slice(0, 2);
      minute = input.value.slice(3, 5);
    }
    const hNum = parseInt(hour, 10);
    if (isNaN(hNum) || hNum < 0 || hNum > 23) hour = "19";
    if (["00", "15", "30", "45"].indexOf(minute) === -1) minute = "00";
    ctimeState = { input: input, trigger: trigger, hour: hour, minute: minute };
    const clearBtn = modal.querySelector("[data-ctime-clear]");
    if (clearBtn) clearBtn.hidden = input.required || input.dataset.fcRequired === "1" || input.getAttribute("aria-required") === "true";
    modal.querySelectorAll("[data-ctime-hour]").forEach(function (b) {
      const on = b.getAttribute("data-ctime-hour") === hour;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    modal.querySelectorAll("[data-ctime-minute]").forEach(function (b) {
      const on = b.getAttribute("data-ctime-minute") === minute;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    modal.classList.remove("hidden");
    const active = modal.querySelector(".time-picker-item.is-active") || modal.querySelector(".time-picker-item");
    if (active) active.focus();
  }

  function enhanceSelect(select) {
    if (!select || select.dataset.fcReady === "1") return;
    select.dataset.fcReady = "1";
    const label = fcLabelText(select);
    const wrap = document.createElement("div");
    wrap.className = "cselect";
    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "booking-field-trigger cselect-trigger" + (select.className ? " " + select.className : "");
    trigger.id = select.id ? select.id + "-trigger" : fcNextId("cf-select");
    trigger.setAttribute("aria-haspopup", "listbox");
    trigger.setAttribute("aria-expanded", "false");
    const menuId = (select.id || trigger.id) + "-menu";
    trigger.setAttribute("aria-controls", menuId);
    const valueSpan = document.createElement("span");
    valueSpan.className = "cselect-value";
    trigger.appendChild(valueSpan);
    const menu = document.createElement("div");
    menu.className = "cselect-menu";
    menu.id = menuId;
    menu.setAttribute("role", "listbox");
    menu.hidden = true;
    const wasRequired = select.required || select.getAttribute("aria-required") === "true";
    const selAria = select.getAttribute("aria-label");
    const lbl = fcFindLabel(select.id);
    if (wasRequired) {
      select.removeAttribute("required");
      trigger.setAttribute("aria-required", "true");
      wrap.dataset.cfRequired = "1";
    }
    wrap.dataset.cfLabel = label || select.name || "option";
    select.parentNode.insertBefore(wrap, select);
    wrap.appendChild(select);
    wrap.appendChild(trigger);
    wrap.appendChild(menu);
    select.hidden = true;
    select.tabIndex = -1;
    select.setAttribute("aria-hidden", "true");
    if (!selAria) select.setAttribute("aria-label", label || select.name || "Select");
    if (selAria) trigger.setAttribute("aria-label", selAria);
    if (lbl) lbl.setAttribute("for", trigger.id);
    else if (!selAria) trigger.setAttribute("aria-label", label || select.name || "Select");

    Array.prototype.forEach.call(select.options, function (opt, i) {
      const item = document.createElement("button");
      item.type = "button";
      item.className = "cselect-option";
      item.setAttribute("role", "option");
      item.setAttribute("data-index", String(i));
      item.setAttribute("data-value", opt.value);
      if (opt.disabled) { item.disabled = true; item.setAttribute("aria-disabled", "true"); }
      item.textContent = fcCollapse(opt.textContent) || opt.value;
      item.addEventListener("click", function () { choose(i, true); });
      menu.appendChild(item);
    });

    function syncFromSelect() {
      const idx = select.selectedIndex;
      const opt = select.options[idx] || select.options[0];
      valueSpan.textContent = opt ? (fcCollapse(opt.textContent) || opt.value) : "";
      Array.prototype.forEach.call(menu.children, function (item, i) {
        const on = i === idx;
        item.classList.toggle("is-active", on);
        item.setAttribute("aria-selected", on ? "true" : "false");
      });
    }
    function closeMenu(restoreFocus) {
      if (menu.hidden) return;
      menu.hidden = true;
      trigger.setAttribute("aria-expanded", "false");
      if (restoreFocus) trigger.focus();
    }
    function positionMenu() {
      const r = trigger.getBoundingClientRect();
      const vw = window.innerWidth || document.documentElement.clientWidth;
      const vh = window.innerHeight || document.documentElement.clientHeight;
      const width = Math.max(160, Math.min(Math.max(r.width, 200), vw - 16));
      let left = Math.min(r.left, vw - width - 8);
      left = Math.max(8, left);
      const below = vh - r.bottom - 12;
      const above = r.top - 12;
      menu.style.left = left + "px";
      menu.style.width = width + "px";
      if (below < 160 && above > below) {
        const h = Math.min(260, Math.max(120, above));
        menu.style.maxHeight = h + "px";
        const menuH = Math.min(h, menu.scrollHeight || h);
        menu.style.top = Math.max(8, r.top - 6 - menuH) + "px";
      } else {
        menu.style.maxHeight = Math.max(120, Math.min(260, below)) + "px";
        menu.style.top = (r.bottom + 4) + "px";
      }
    }
    function openMenu() {
      closeAllSelectMenus(menu);
      menu.hidden = false;
      trigger.setAttribute("aria-expanded", "true");
      positionMenu();
      const active = menu.querySelector(".cselect-option.is-active:not([disabled])") || menu.querySelector(".cselect-option:not([disabled])");
      if (active) active.focus();
    }
    function choose(index, fire) {
      const before = select.value;
      select.selectedIndex = index;
      syncFromSelect();
      closeMenu(true);
      if (fire && select.value !== before) {
        select.dispatchEvent(new Event("change", { bubbles: true }));
      }
    }
    trigger.addEventListener("click", function () {
      if (menu.hidden) openMenu(); else closeMenu(true);
    });
    trigger.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
        ev.preventDefault();
        if (menu.hidden) openMenu();
      }
    });
    menu.addEventListener("keydown", function (ev) {
      const items = Array.prototype.slice.call(menu.querySelectorAll(".cselect-option:not([disabled])"));
      const idx = items.indexOf(document.activeElement);
      if (ev.key === "Escape") {
        ev.preventDefault();
        ev.stopPropagation();
        closeMenu(true);
      } else if (ev.key === "ArrowDown") {
        ev.preventDefault();
        item2focus(items, idx + 1);
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        item2focus(items, idx - 1);
      } else if (ev.key === "Home") {
        ev.preventDefault();
        item2focus(items, 0);
      } else if (ev.key === "End") {
        ev.preventDefault();
        item2focus(items, items.length - 1);
      } else if (ev.key === "Tab") {
        closeMenu(false);
      } else if (ev.key.length === 1 && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
        const ch = ev.key.toLowerCase();
        const found = items.find(function (b) { return fcCollapse(b.textContent).toLowerCase().indexOf(ch) === 0; });
        if (found) found.focus();
      }
    });
    function item2focus(items, i) {
      if (items.length === 0) return;
      const next = items[(i + items.length) % items.length];
      if (next) next.focus();
    }
    select.addEventListener("change", syncFromSelect);
    select._fcSync = syncFromSelect;
    syncFromSelect();
  }
  function closeAllSelectMenus(except) {
    document.querySelectorAll(".cselect-menu:not([hidden])").forEach(function (m) {
      if (m === except) return;
      m.hidden = true;
      const trig = m.parentNode ? m.parentNode.querySelector(".cselect-trigger") : null;
      if (trig) trig.setAttribute("aria-expanded", "false");
    });
  }
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest(".cselect")) closeAllSelectMenus(null);
  });
  window.addEventListener("resize", function () { closeAllSelectMenus(null); });
  window.addEventListener("scroll", function (ev) {
    if (ev.target && ev.target.closest && ev.target.closest(".cselect-menu")) return;
    closeAllSelectMenus(null);
  }, true);

  function enhanceDateInput(input) {
    if (!input || input.dataset.fcDate === "1") return;
    input.dataset.fcDate = "1";
    const label = fcLabelText(input);
    const wrap = document.createElement("div");
    wrap.className = "cfield-wrap";
    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "booking-field-trigger cfield-trigger";
    trigger.id = input.id ? input.id + "-trigger" : fcNextId("cf-date");
    trigger.setAttribute("aria-haspopup", "dialog");
    const valueSpan = document.createElement("span");
    valueSpan.className = "cfield-value";
    trigger.appendChild(valueSpan);
    const wasRequired = input.required || input.getAttribute("aria-required") === "true";
    const lbl = fcFindLabel(input.id);
    if (wasRequired) {
      input.removeAttribute("required");
      input.dataset.fcRequired = "1";
      trigger.setAttribute("aria-required", "true");
      wrap.dataset.cfRequired = "1";
    }
    wrap.dataset.cfLabel = label || input.name || "date";
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(input);
    wrap.appendChild(trigger);
    input.hidden = true;
    input.tabIndex = -1;
    if (lbl) lbl.setAttribute("for", trigger.id);
    else trigger.setAttribute("aria-label", label || "Choose date");
    if (!input.getAttribute("aria-label")) input.setAttribute("aria-label", label || "Date");
    function syncDisplay() {
      valueSpan.textContent = fcFormatDate(input.value) || (input.getAttribute("placeholder") || "Select date");
    }
    input._fcSync = syncDisplay;
    input.addEventListener("change", syncDisplay);
    trigger.addEventListener("click", function () { openCustomDate(input, trigger); });
    syncDisplay();
  }

  function enhanceTimeInput(input) {
    if (!input || input.dataset.fcTime === "1") return;
    input.dataset.fcTime = "1";
    const label = fcLabelText(input);
    const wrap = document.createElement("div");
    wrap.className = "cfield-wrap";
    const trigger = document.createElement("button");
    trigger.type = "button";
    trigger.className = "booking-field-trigger cfield-trigger";
    trigger.id = input.id ? input.id + "-trigger" : fcNextId("cf-time");
    trigger.setAttribute("aria-haspopup", "dialog");
    const valueSpan = document.createElement("span");
    valueSpan.className = "cfield-value";
    trigger.appendChild(valueSpan);
    const wasRequired = input.required || input.getAttribute("aria-required") === "true";
    const lbl = fcFindLabel(input.id);
    if (wasRequired) {
      input.removeAttribute("required");
      input.dataset.fcRequired = "1";
      trigger.setAttribute("aria-required", "true");
      wrap.dataset.cfRequired = "1";
    }
    wrap.dataset.cfLabel = label || input.name || "time";
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(input);
    wrap.appendChild(trigger);
    input.hidden = true;
    input.tabIndex = -1;
    if (lbl) lbl.setAttribute("for", trigger.id);
    else trigger.setAttribute("aria-label", label || "Choose time");
    if (!input.getAttribute("aria-label")) input.setAttribute("aria-label", label || "Time");
    function syncDisplay() {
      valueSpan.textContent = fcFormatTime(input.value.slice(0, 5)) || (input.getAttribute("placeholder") || "Select time");
    }
    input._fcSync = syncDisplay;
    input.addEventListener("change", syncDisplay);
    trigger.addEventListener("click", function () { openCustomTime(input, trigger); });
    syncDisplay();
  }

  function enhanceNumberInput(input) {
    if (!input || input.dataset.fcNumber === "1") return;
    input.dataset.fcNumber = "1";
    const label = fcLabelText(input);
    const wrap = document.createElement("div");
    wrap.className = "cnumber" + (input.classList.contains("input-narrow") ? " cnumber-narrow" : "");
    const dec = document.createElement("button");
    dec.type = "button";
    dec.className = "cnumber-btn cnumber-dec";
    dec.setAttribute("aria-label", "Decrease " + (label || input.name || "value"));
    dec.textContent = "\u2212";
    const inc = document.createElement("button");
    inc.type = "button";
    inc.className = "cnumber-btn cnumber-inc";
    inc.setAttribute("aria-label", "Increase " + (label || input.name || "value"));
    inc.textContent = "+";
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(dec);
    wrap.appendChild(input);
    wrap.appendChild(inc);
    const stepRaw = input.getAttribute("step") || "1";
    const step = parseFloat(stepRaw);
    const safeStep = isFinite(step) && step > 0 ? step : 1;
    const decimals = stepRaw.indexOf(".") !== -1 ? stepRaw.split(".")[1].replace(/[^0-9]/g, "").length : 0;
    const minAttr = parseFloat(input.getAttribute("min"));
    const maxAttr = parseFloat(input.getAttribute("max"));
    const hasMin = input.hasAttribute("min") && isFinite(minAttr);
    const hasMax = input.hasAttribute("max") && isFinite(maxAttr);
    function formatNumber(n) {
      if (decimals > 0) return String(Number(n.toFixed(decimals)));
      return String(Math.round(n));
    }
    function refresh() {
      const cur = parseFloat(input.value);
      dec.disabled = input.disabled || input.readOnly || (hasMin && isFinite(cur) && cur <= minAttr);
      inc.disabled = input.disabled || input.readOnly || (hasMax && isFinite(cur) && cur >= maxAttr);
    }
    function nudge(direction) {
      if (input.disabled || input.readOnly) return;
      let cur = parseFloat(input.value);
      if (!isFinite(cur)) {
        if (direction > 0) cur = hasMin ? minAttr : 0;
        else cur = hasMax ? maxAttr : 0;
      } else {
        cur = cur + direction * safeStep;
      }
      if (hasMin && cur < minAttr) cur = minAttr;
      if (hasMax && cur > maxAttr) cur = maxAttr;
      const nextVal = formatNumber(cur);
      if (input.value !== nextVal) {
        input.value = nextVal;
        input.dispatchEvent(new Event("input", { bubbles: true }));
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }
      refresh();
    }
    dec.addEventListener("click", function () { nudge(-1); });
    inc.addEventListener("click", function () { nudge(1); });
    input.addEventListener("input", refresh);
    input.addEventListener("change", refresh);
    refresh();
  }

  function enhanceWithin(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.matches("select")) enhanceSelect(root);
    if (root.matches('input[type="date"]')) enhanceDateInput(root);
    if (root.matches('input[type="time"]')) enhanceTimeInput(root);
    if (root.matches('input[type="number"]')) enhanceNumberInput(root);
    root.querySelectorAll("select").forEach(enhanceSelect);
    root.querySelectorAll('input[type="date"]').forEach(enhanceDateInput);
    root.querySelectorAll('input[type="time"]').forEach(enhanceTimeInput);
    root.querySelectorAll('input[type="number"]').forEach(enhanceNumberInput);
  }

  document.addEventListener("submit", function (ev) {
    const form = ev.target;
    if (!(form instanceof HTMLFormElement)) return;
    const missing = [];
    form.querySelectorAll("[data-cf-required='1']").forEach(function (wrap) {
      const native = wrap.querySelector("input, select");
      if (native && !String(native.value || "").trim()) {
        missing.push({ wrap: wrap, native: native, trigger: wrap.querySelector(".cfield-trigger, .cselect-trigger") });
      }
    });
    if (missing.length === 0) return;
    ev.preventDefault();
    ev.stopImmediatePropagation();
    const labels = missing.map(function (m) { return m.wrap.dataset.cfLabel || m.native.name || "field"; });
    const msg = "Please choose: " + labels.join(", ") + ".";
    const box = form.querySelector(".form-error, .alert-error");
    if (box) {
      box.textContent = msg;
      box.hidden = false;
    }
    missing.forEach(function (m) { if (m.trigger) m.trigger.setAttribute("aria-invalid", "true"); });
    toast(msg, true);
    if (missing[0].trigger) missing[0].trigger.focus();
  }, true);

  document.addEventListener("reset", function () {
    window.setTimeout(function () {
      document.querySelectorAll("[data-fc-ready='1'], [data-fc-date='1'], [data-fc-time='1']").forEach(function (el) {
        if (typeof el._fcSync === "function") el._fcSync();
      });
      document.querySelectorAll("input[data-fc-number='1']").forEach(function (el) {
        el.dispatchEvent(new Event("change", { bubbles: true }));
      });
    }, 0);
  });

  function initCustomControls() {
    enhanceWithin(document.body);
    const observer = new MutationObserver(function (mutations) {
      mutations.forEach(function (m) {
        m.addedNodes.forEach(function (node) {
          if (node.nodeType === 1) enhanceWithin(node);
        });
      });
    });
    observer.observe(document.body, { childList: true, subtree: true });
    consumeFlash();
  }

  initDatePicker();
  initPartyPicker();
  initTimePicker();
  initDietaryPicker();
  initCustomControls();

  (function initTabFromQuery() {
    const params = new URLSearchParams(window.location.search);
    const requested = params.get("tab");
    if (!requested) return;
    const group = document.querySelector("[data-tab-group]");
    if (!group) return;
    const match = Array.prototype.slice.call(group.querySelectorAll("[data-tab]")).find(function (tab) {
      return tab.getAttribute("data-tab") === requested;
    });
    if (match) match.click();
  })();

  function initThemeSwitcher() {
    const select = document.querySelector("[data-theme-select]");
    if (!select) return;
    select.addEventListener("change", function () {
      const theme = select.value;
      document.documentElement.setAttribute("data-theme", theme);
      document.cookie = "theme=" + encodeURIComponent(theme) + "; path=/; max-age=31536000; SameSite=Lax";
      try { localStorage.setItem("theme", theme); } catch (e) {}
    });
  }
  initThemeSwitcher();

  window.EIMS = { apiFetch: apiFetch, toast: toast, askConfirm: askConfirm };
})();
