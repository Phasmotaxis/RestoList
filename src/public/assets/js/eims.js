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
    try {
      const data = await apiFetch(action, { method: method, body: formData });
      const msg = (data && (data.message || data.success)) || form.dataset.successMessage || "Saved";
      toast(msg, false);
      let redirect = (data && (data.redirect || data.view_url || data.tracking_url)) || form.dataset.redirect || "";
      if (!redirect && form.matches("[data-reschedule-form], [data-cancel-booking-form]")) {
        const token = form.getAttribute("data-token");
        if (token) redirect = appUrl("/bookings/" + encodeURIComponent(token));
      }
      if (redirect) {
        window.location.assign(redirect);
      } else if (form.dataset.reload === "false") {
        form.reset();
      } else {
        window.setTimeout(function () { window.location.reload(); }, 350);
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
    const focusable = drawer.querySelector("input, select, textarea, button, a[href]");
    if (focusable) focusable.focus();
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
        toast((data && data.message) || "Table updated", false);
        window.setTimeout(function () { window.location.reload(); }, 300);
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

  window.EIMS = { apiFetch: apiFetch, toast: toast, askConfirm: askConfirm };
})();
