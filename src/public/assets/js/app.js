/**
 * EIMS Client-side Logic (Vanilla JavaScript, CSP-safe)
 *
 * All interactivity is bound via addEventListener + data-* attributes.
 * No inline handlers, no eval, no localStorage for application data.
 */
(function () {
    'use strict';

    var appBase = (function () {
        var meta = document.querySelector('meta[name="app-url-base"]');
        return meta ? meta.getAttribute('content').replace(/\/$/, '') : '';
    })();

    function url(path) {
        if (/^https?:\/\//.test(path)) {
            return path;
        }
        // appBase already includes any deployment subpath (e.g. /eims).
        return appBase + '/' + String(path).replace(/^\/+/, '');
    }

    function csrfToken() {
        var meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : '';
    }

    function toast(message) {
        var el = document.createElement('div');
        el.className = 'eims-toast';
        el.setAttribute('role', 'status');
        el.textContent = message;
        document.body.appendChild(el);
        setTimeout(function () { el.remove(); }, 4200);
    }

    /**
     * CSRF-aware fetch wrapper: attaches the session CSRF token (rendered as
     * the `csrf-token` meta tag) to state-changing requests.
     */
    window.eimsFetch = function (requestUrl, options) {
        options = options || {};
        var method = (options.method || 'GET').toUpperCase();
        if (['POST', 'PUT', 'PATCH', 'DELETE'].indexOf(method) !== -1) {
            options.headers = Object.assign({}, options.headers, { 'X-CSRF-Token': csrfToken() });
        }
        if (options.headers && options.headers['Accept'] === undefined && method === 'GET') {
            options.headers = Object.assign({}, options.headers, { 'Accept': 'application/json' });
        }
        return fetch(requestUrl, options);
    };

    function getJson(requestUrl) {
        return window.eimsFetch(requestUrl, { headers: { 'Accept': 'application/json' } })
            .then(function (res) {
                if (!res.ok) {
                    return res.json().catch(function () { return {}; }).then(function (body) {
                        var err = new Error(body.error || ('HTTP ' + res.status));
                        err.status = res.status;
                        err.body = body;
                        throw err;
                    });
                }
                return res.json();
            });
    }

    /* ------------------------------------------------------------------
     * Mobile navigation toggle
     * ------------------------------------------------------------------ */
    var navToggle = document.getElementById('nav-toggle');
    var siteNav = document.getElementById('site-nav');
    if (navToggle && siteNav) {
        navToggle.addEventListener('click', function () {
            var open = siteNav.classList.toggle('nav-open');
            navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        });
    }

    /* ------------------------------------------------------------------
     * Confirm-gated forms (data-confirm attribute, CSP-safe)
     * ------------------------------------------------------------------ */
    document.addEventListener('submit', function (event) {
        var form = event.target;
        if (!(form instanceof HTMLFormElement)) { return; }
        var confirmMsg = form.getAttribute('data-confirm');
        if (confirmMsg && !window.confirm(confirmMsg)) {
            event.preventDefault();
        }
    });

    /* ------------------------------------------------------------------
     * Generic modal controller ([data-modal] backdrop, [data-modal-close])
     * ------------------------------------------------------------------ */
    document.addEventListener('click', function (event) {
        var closer = event.target.closest('[data-modal-close]');
        if (closer) {
            var modal = closer.closest('[data-modal]');
            if (modal) { modal.classList.add('hidden'); }
            return;
        }
        if (event.target.matches && event.target.matches('[data-modal]')) {
            event.target.classList.add('hidden');
        }
    });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            document.querySelectorAll('[data-modal]:not(.hidden)').forEach(function (m) {
                m.classList.add('hidden');
            });
            var panel = document.getElementById('guest-chat-panel');
            if (panel) { panel.hidden = true; }
        }
    });

    /* ------------------------------------------------------------------
     * Guest booking lookup modal
     * ------------------------------------------------------------------ */
    var lookupModal = document.getElementById('booking-lookup-modal');
    var lookupForm = document.getElementById('booking-lookup-form');
    var lookupResult = document.getElementById('booking-lookup-result');

    document.addEventListener('click', function (event) {
        if (event.target.closest('[data-booking-lookup-open]') && lookupModal) {
            lookupModal.classList.remove('hidden');
            var refInput = document.getElementById('lookup-ref');
            if (refInput) { refInput.focus(); }
        }
    });

    function renderBookingDetails(container, booking, emailUsed) {
        container.innerHTML = '';
        container.classList.remove('hidden');

        var title = document.createElement('strong');
        title.textContent = 'Booking reference: ' + (booking.id || '—');
        container.appendChild(title);
        container.appendChild(document.createElement('br'));
        container.appendChild(document.createTextNode(
            'Restaurant: ' + (booking.restaurant_name || '—') + '\n' +
            'Date & time (UTC): ' + (booking.start_at_utc || '—') + '\n' +
            'Party size: ' + (booking.party_size || '—') + '\n' +
            'Status: ' + String(booking.status || '—').toUpperCase() + '\n' +
            'Email: ' + (booking.customer_email || emailUsed)
        ));

        var actions = document.createElement('div');
        actions.className = 'guest-booking-actions';

        var viewBtn = document.createElement('a');
        viewBtn.className = 'btn secondary';
        viewBtn.href = url('/bookings/' + encodeURIComponent(booking.id));
        viewBtn.textContent = 'View details page';
        actions.appendChild(viewBtn);

        var cancellable = ['pending', 'confirmed'].indexOf(String(booking.status || '').toLowerCase()) !== -1;
        if (cancellable && booking.id) {
            var cancelBtn = document.createElement('button');
            cancelBtn.type = 'button';
            cancelBtn.className = 'btn danger';
            cancelBtn.textContent = 'Cancel reservation';
            cancelBtn.addEventListener('click', function () {
                if (!window.confirm('Are you sure you want to cancel this reservation?')) { return; }
                cancelBtn.disabled = true;
                window.eimsFetch(url('/bookings/' + encodeURIComponent(booking.id) + '/cancel'), {
                    method: 'POST',
                    headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
                    // Backend requires the booking contact email to authorize
                    // guest cancellations; prefer the looked-up address.
                    body: JSON.stringify({ email: booking.customer_email || emailUsed || '' })
                }).then(function (res) {
                    if (!res.ok) { throw new Error('Cancel failed'); }
                    toast('Reservation cancelled.');
                    cancelBtn.textContent = 'Cancelled';
                    viewBtn.remove();
                }).catch(function () {
                    cancelBtn.disabled = false;
                    toast('Could not cancel the reservation. Please try again.');
                });
            });
            actions.appendChild(cancelBtn);
        }
        container.appendChild(actions);
    }

    if (lookupForm && lookupResult) {
        lookupForm.addEventListener('submit', function (event) {
            event.preventDefault();
            var ref = (document.getElementById('lookup-ref').value || '').trim();
            var email = (document.getElementById('lookup-email').value || '').trim().toLowerCase();
            if (!ref || !email) { return; }

            lookupResult.classList.add('hidden');
            lookupResult.innerHTML = '';

            getJson(url('/bookings/' + encodeURIComponent(ref)))
                .then(function (booking) {
                    var bookingEmail = String(booking.customer_email || '').toLowerCase();
                    // Client-side email match guard: the lookup endpoint is
                    // token-based, so we verify the email before revealing data.
                    if (bookingEmail && bookingEmail !== email) {
                        throw new Error('No matching reservation found. Check your reference and email.');
                    }
                    renderBookingDetails(lookupResult, booking, email);
                })
                .catch(function (err) {
                    lookupResult.textContent = err.status === 404 || !err.status
                        ? 'No matching reservation found. Check your reference and email.'
                        : 'Lookup failed (' + err.message + '). Please try again.';
                    lookupResult.classList.remove('hidden');
                });
        });
    }

    /* ------------------------------------------------------------------
     * Shared calendar date-picker modal (booking form + discover filters)
     * ------------------------------------------------------------------ */
    function initDatePickerModal(dateInput, dateModal, dateOpenBtn, onPicked) {
        if (!dateInput || !dateModal || !dateOpenBtn) { return; }
        var pad2 = function (n) { return (n < 10 ? '0' : '') + n; };
        var toYmd = function (dt) {
            return dt.getFullYear() + '-' + pad2(dt.getMonth() + 1) + '-' + pad2(dt.getDate());
        };
        var minDateStr = dateInput.getAttribute('data-min-date') || '';
        var viewDate = new Date();
        var selectedDate = dateInput.value || toYmd(viewDate);
        if (selectedDate) {
            var sp = selectedDate.split('-');
            if (sp.length === 3) { viewDate = new Date(+sp[0], +sp[1] - 1, +sp[2]); }
        }
        var todayStr = toYmd(new Date());

        function renderDateGrid() {
            var grid = dateModal.querySelector('[data-date-grid]');
            var label = dateModal.querySelector('[data-date-month-label]');
            if (!grid || !label) { return; }
            label.textContent = viewDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
            grid.innerHTML = '';
            var daysInMonth = new Date(viewDate.getFullYear(), viewDate.getMonth() + 1, 0).getDate();
            var leadBlanks = new Date(viewDate.getFullYear(), viewDate.getMonth(), 1).getDay();
            for (var b = 0; b < leadBlanks; b++) {
                var pad = document.createElement('span');
                pad.className = 'date-picker-cell date-picker-cell--empty';
                grid.appendChild(pad);
            }
            for (var d = 1; d <= daysInMonth; d++) {
                var cell = document.createElement('button');
                cell.type = 'button';
                cell.className = 'date-picker-cell';
                var ymd = viewDate.getFullYear() + '-' + pad2(viewDate.getMonth() + 1) + '-' + pad2(d);
                cell.setAttribute('data-date-day', ymd);
                cell.textContent = String(d);
                if (minDateStr !== '' && ymd < minDateStr) { cell.disabled = true; }
                if (ymd === selectedDate) { cell.classList.add('is-active'); }
                if (ymd === todayStr) { cell.classList.add('is-today'); }
                grid.appendChild(cell);
            }
        }

        dateOpenBtn.addEventListener('click', function () {
            var sp = (dateInput.value || '').split('-');
            if (sp.length === 3) { viewDate = new Date(+sp[0], +sp[1] - 1, +sp[2]); }
            renderDateGrid();
            dateModal.classList.remove('hidden');
            var active = dateModal.querySelector('.date-picker-cell.is-active:not([disabled])');
            if (active) { active.focus(); }
        });
        dateModal.addEventListener('click', function (event) {
            if (event.target.closest('[data-date-prev]')) {
                viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() - 1, 1);
                renderDateGrid();
            } else if (event.target.closest('[data-date-next]')) {
                viewDate = new Date(viewDate.getFullYear(), viewDate.getMonth() + 1, 1);
                renderDateGrid();
            } else {
                var dayBtn = event.target.closest('[data-date-day]');
                if (dayBtn && !dayBtn.disabled) {
                    selectedDate = dayBtn.getAttribute('data-date-day');
                    dateInput.value = selectedDate;
                    dateInput.dispatchEvent(new Event('change', { bubbles: true }));
                    if (onPicked) { onPicked(); }
                    renderDateGrid();
                } else if (event.target.closest('[data-date-done]') || event.target.closest('[data-modal-close]')) {
                    dateModal.classList.add('hidden');
                }
            }
        });
    }

    /* ------------------------------------------------------------------
     * Booking time picker (PHT hour + 15-minute window selects + modal)
     * ------------------------------------------------------------------ */
    function initBookingForms() {
        document.querySelectorAll('[data-booking-form]').forEach(function (form) {
            var availabilityBase = form.getAttribute('data-availability-base') || '';
            var dateInput = form.querySelector('[data-book-date]');
            var partySelect = form.querySelector('[data-party-size]');
            var hourSelect = form.querySelector('[data-book-hour]');
            var minuteSelect = form.querySelector('[data-book-minute]');
            var startInput = form.querySelector('[data-start-at]');
            var pill = form.querySelector('[data-availability-pill]');
            var note = form.querySelector('[data-availability-note]');
            var timeDisplay = form.querySelector('[data-time-display]');
            var partyDisplay = form.querySelector('[data-party-display]');
            var dateDisplay = form.querySelector('[data-date-display]');
            if (!dateInput || !hourSelect || !minuteSelect || !startInput) { return; }

            var loadSeq = 0;
            var lastSlots = [];
            var minuteWindowEnd = { '00': '14', '15': '29', '30': '44', '45': '59' };

            function selectedPht() {
                return (hourSelect.value || '19') + ':' + (minuteSelect.value || '00');
            }

            function syncStartAt() {
                var date = dateInput.value;
                if (!date) { return; }
                startInput.value = date + 'T' + selectedPht();
            }

            function hourLabel(hhmm) {
                var parts = String(hhmm || '').split(':');
                var h = parseInt(parts[0], 10);
                var m = parts[1] || '00';
                if (isNaN(h)) { return hhmm || ''; }
                var suffix = h < 12 ? 'AM' : 'PM';
                var h12 = h % 12 === 0 ? 12 : h % 12;
                return m === '00' ? h12 + ' ' + suffix : h12 + ':' + m + ' ' + suffix;
            }

            function refreshPill() {
                if (!pill) { return; }
                var pht = selectedPht();
                var slot = null;
                for (var i = 0; i < lastSlots.length; i++) {
                    if (lastSlots[i].time_pht === pht || lastSlots[i].time === pht) { slot = lastSlots[i]; break; }
                }
                if (!slot) {
                    pill.textContent = 'Outside posted dining hours — availability unchecked.';
                    pill.className = 'availability-pill availability-pill--muted';
                    pill.hidden = false;
                    return;
                }
                if (slot.available) {
                    pill.textContent = '✓ ' + (slot.tables_available > 1 ? slot.tables_available + ' tables' : 'A table') + ' available at ' + hourLabel(pht);
                    pill.className = 'availability-pill availability-pill--ok';
                } else {
                    pill.textContent = 'Fully booked at ' + hourLabel(pht) + ' — pick another time.';
                    pill.className = 'availability-pill availability-pill--full';
                }
                pill.hidden = false;
            }

            function loadAvailability() {
                var date = dateInput.value;
                var party = partySelect ? partySelect.value : '2';
                if (!date || !availabilityBase) { return; }
                var seq = ++loadSeq;
                if (note) { note.hidden = true; }

                getJson(availabilityBase + '?date=' + encodeURIComponent(date) + '&party_size=' + encodeURIComponent(party))
                    .then(function (payload) {
                        if (seq !== loadSeq) { return; }
                        var slots = Array.isArray(payload.slots) ? payload.slots : [];
                        lastSlots = slots;
                        var available = slots.filter(function (s) { return s.available; });
                        refreshPill();
                        if (note) {
                            note.textContent = available.length + ' of ' + slots.length + ' time slots have tables free on ' + date + '.';
                            note.hidden = false;
                        }
                    })
                    .catch(function () {
                        if (seq !== loadSeq) { return; }
                        lastSlots = [];
                        refreshPill();
                    });
            }

            function updateTimeDisplay() {
                if (!timeDisplay) { return; }
                var h = parseInt(hourSelect.value, 10);
                var m = minuteSelect.value || '00';
                if (isNaN(h)) { return; }
                var h12 = h % 12 === 0 ? 12 : h % 12;
                var suffix = h < 12 ? 'AM' : 'PM';
                var endMin = minuteWindowEnd[m] || '59';
                timeDisplay.textContent = h12 + ':' + m + ' - ' + h12 + ':' + endMin + ' ' + suffix;
            }

            function updateDateDisplay() {
                if (!dateDisplay || !dateInput.value) { return; }
                var d = new Date(dateInput.value + 'T00:00:00');
                if (isNaN(d.getTime())) { return; }
                dateDisplay.textContent = d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' });
            }

            function updatePartyDisplay() {
                if (!partyDisplay || !partySelect) { return; }
                var n = parseInt(partySelect.value, 10) || 1;
                partyDisplay.textContent = n + ' ' + (n === 1 ? 'guest' : 'guests');
            }

            function onScheduleChange() {
                syncStartAt();
                updateTimeDisplay();
                loadAvailability();
            }

            [dateInput, partySelect, hourSelect, minuteSelect].forEach(function (el) {
                if (el) { el.addEventListener('change', onScheduleChange); }
            });
            // Interactive party-size picker modal (sliding list).
            var partyModal = document.querySelector('[data-party-picker-modal]');
            var partyOpenBtn = form.querySelector('[data-party-picker-open]');
            if (partyModal && partyOpenBtn) {
                function markPartyActive() {
                    partyModal.querySelectorAll('[data-party-option]').forEach(function (b) {
                        var on = b.getAttribute('data-party-option') === String(partySelect ? partySelect.value : '');
                        b.classList.toggle('is-active', on);
                        b.setAttribute('aria-selected', on ? 'true' : 'false');
                    });
                }
                partyOpenBtn.addEventListener('click', function () {
                    markPartyActive();
                    partyModal.classList.remove('hidden');
                    var active = partyModal.querySelector('.party-picker-item.is-active');
                    if (active) {
                        active.focus();
                        active.scrollIntoView({ block: 'center' });
                    }
                });
                partyModal.addEventListener('click', function (event) {
                    var opt = event.target.closest('[data-party-option]');
                    if (opt) {
                        if (partySelect) {
                            partySelect.value = opt.getAttribute('data-party-option');
                            partySelect.dispatchEvent(new Event('change', { bubbles: true }));
                        }
                        updatePartyDisplay();
                        markPartyActive();
                    } else if (event.target.closest('[data-party-done]') || event.target.closest('[data-modal-close]')) {
                        partyModal.classList.add('hidden');
                    }
                });
            }

            // Interactive sliding time-picker modal (progressive enhancement).
            var modal = document.querySelector('[data-time-picker-modal]');
            var openBtn = form.querySelector('[data-time-picker-open]');
            if (modal && openBtn) {
                function markActive() {
                    modal.querySelectorAll('[data-picker-hour]').forEach(function (b) {
                        b.classList.toggle('is-active', b.getAttribute('data-picker-hour') === hourSelect.value);
                    });
                    modal.querySelectorAll('[data-picker-minute]').forEach(function (b) {
                        b.classList.toggle('is-active', b.getAttribute('data-picker-minute') === minuteSelect.value);
                    });
                }
                openBtn.addEventListener('click', function () {
                    markActive();
                    modal.classList.remove('hidden');
                    var first = modal.querySelector('.time-picker-item.is-active') || modal.querySelector('.time-picker-item');
                    if (first) { first.focus(); }
                });
                modal.addEventListener('click', function (event) {
                    var hourBtn = event.target.closest('[data-picker-hour]');
                    var minBtn = event.target.closest('[data-picker-minute]');
                    if (hourBtn) {
                        hourSelect.value = hourBtn.getAttribute('data-picker-hour');
                        hourSelect.dispatchEvent(new Event('change', { bubbles: true }));
                        markActive();
                    } else if (minBtn) {
                        minuteSelect.value = minBtn.getAttribute('data-picker-minute');
                        minuteSelect.dispatchEvent(new Event('change', { bubbles: true }));
                        markActive();
                    } else if (event.target.closest('[data-time-picker-done]') || event.target.closest('[data-modal-close]')) {
                        modal.classList.add('hidden');
                    }
                });
            }

            // Interactive calendar date-picker modal (progressive enhancement).
            initDatePickerModal(
                dateInput,
                document.querySelector('[data-date-picker-modal]'),
                form.querySelector('[data-date-picker-open]'),
                updateDateDisplay
            );

            // Initial sync + availability fetch.
            syncStartAt();
            updateTimeDisplay();
            updateDateDisplay();
            updatePartyDisplay();
            if (dateInput.value) { loadAvailability(); }
        });
    }

    /* ------------------------------------------------------------------
     * Live menu sync (includes 86'd items via /discover/{id}/menu)
     * ------------------------------------------------------------------ */
    function initMenuSync() {
        var list = document.getElementById('digital-menu-list');
        if (!list) { return; }
        var menuUrl = list.getAttribute('data-menu-url');
        if (!menuUrl) { return; }
        var note = document.getElementById('menu-sync-note');

        getJson(menuUrl).then(function (payload) {
            var items = Array.isArray(payload.items) ? payload.items : [];
            if (!items.length) { return; }
            list.innerHTML = '';
            items.forEach(function (item, index) {
                var article = document.createElement('article');
                article.className = 'digital-menu-item';

                var num = document.createElement('div');
                num.className = 'digital-menu-number';
                num.textContent = String(index + 1).padStart(2, '0');

                var copy = document.createElement('div');
                copy.className = 'digital-menu-copy';

                var h4 = document.createElement('h4');
                h4.textContent = item.name || '';
                copy.appendChild(h4);

                if (item.description) {
                    var p = document.createElement('p');
                    p.textContent = item.description;
                    copy.appendChild(p);
                }

                var avail = document.createElement('span');
                var isAvailable = item.is_available === true || item.is_available === 1;
                avail.className = 'menu-availability' + (isAvailable ? '' : ' is-86');
                avail.textContent = isAvailable ? '● Available' : '● Sold Out (86)';
                copy.appendChild(avail);

                var price = document.createElement('strong');
                price.className = 'digital-menu-price';
                var centavos = parseInt(item.price_centavos, 10) || 0;
                price.textContent = '₱' + (centavos / 100).toLocaleString('en-PH', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

                article.appendChild(num);
                article.appendChild(copy);
                article.appendChild(price);
                list.appendChild(article);
            });
            if (note) {
                var soldOut = items.filter(function (i) { return !(i.is_available === true || i.is_available === 1); }).length;
                note.textContent = 'Live menu · ' + items.length + ' items' + (soldOut ? ' · ' + soldOut + ' currently 86\'d' : ' · all available');
                note.hidden = false;
            }
        }).catch(function () {
            // Server-rendered available-only menu remains visible.
        });
    }

    /* ------------------------------------------------------------------
     * Live "tables available today" hints on restaurant cards
     * ------------------------------------------------------------------ */
    function initAvailabilityHints() {
        var partySize = '2';
        var partyInput = document.getElementById('party-size-filter');
        if (partyInput && partyInput.value) { partySize = partyInput.value; }
        var dateInput = document.getElementById('date-filter');
        var date = dateInput && dateInput.value ? dateInput.value : new Date().toISOString().slice(0, 10);

        document.querySelectorAll('.restaurant[data-availability-url]').forEach(function (card) {
            var countEl = card.querySelector('.avail-count');
            var availUrl = card.getAttribute('data-availability-url');
            if (!countEl || !availUrl) { return; }
            getJson(availUrl + '?date=' + encodeURIComponent(date) + '&party_size=' + encodeURIComponent(partySize))
                .then(function (payload) {
                    var slots = Array.isArray(payload.slots) ? payload.slots : [];
                    var open = slots.filter(function (s) { return s.available; });
                    if (!open.length) {
                        countEl.textContent = 'Fully booked ' + date;
                        return;
                    }
                    var maxTables = open.reduce(function (max, s) {
                        return Math.max(max, parseInt(s.tables_available, 10) || 0);
                    }, 0);
                    countEl.textContent = maxTables > 0
                        ? 'Up to ' + maxTables + ' table' + (maxTables === 1 ? '' : 's') + ' free ' + date
                        : open.length + ' time slots open ' + date;
                })
                .catch(function () {
                    countEl.textContent = 'Book online to check tables';
                });
        });
    }

    /* ------------------------------------------------------------------
     * Guest concierge drawer → POST /concierge/ask (LLM, when configured)
     * with GET /concierge/recommendations as the deterministic fallback.
     * ------------------------------------------------------------------ */
    var chatPanel = document.getElementById('guest-chat-panel');
    var chatMessages = document.getElementById('guest-chat-messages');
    var chatForm = document.getElementById('guest-chat-form');
    var chatInput = document.getElementById('guest-chat-input');

    function chatOpen() {
        document.querySelectorAll('[data-concierge-open]').forEach(function () { /* markers only */ });
        if (chatPanel) { chatPanel.hidden = false; }
        if (chatInput) { chatInput.focus(); }
    }
    function chatClose() {
        if (chatPanel) { chatPanel.hidden = true; }
    }
    function chatClear() {
        if (!chatMessages) { return; }
        Array.prototype.slice.call(chatMessages.children).forEach(function (el) {
            if (!el.classList.contains('bot-greeting')) { el.remove(); }
        });
        if (window.sessionStorage) {
            try { sessionStorage.removeItem(CHAT_STORAGE_KEY); } catch (e) { /* storage may be unavailable */ }
        }
    }

    document.addEventListener('click', function (event) {
        if (event.target.closest('[data-concierge-open]')) { chatOpen(); }
        if (event.target.closest('[data-concierge-close]')) { chatClose(); }
        if (event.target.closest('[data-concierge-clear]')) { chatClear(); }
    });

    var CHAT_STORAGE_KEY = 'eims_guest_chat';

    function persistChat() {
        if (!chatMessages || !window.sessionStorage) { return; }
        try {
            var items = Array.prototype.slice.call(chatMessages.children)
                .filter(function (el) { return !el.classList.contains('bot-greeting'); })
                .map(function (el) {
                    return { c: el.className, h: el.innerHTML };
                });
            // Cap at the most recent 60 messages to bound storage.
            sessionStorage.setItem(CHAT_STORAGE_KEY, JSON.stringify(items.slice(-60)));
        } catch (e) { /* storage may be unavailable; chat still works in-page */ }
    }

    function restoreChat() {
        if (!chatMessages || !window.sessionStorage) { return; }
        try {
            var raw = sessionStorage.getItem(CHAT_STORAGE_KEY);
            if (!raw) { return; }
            var items = JSON.parse(raw);
            if (!Array.isArray(items)) { return; }
            // The greeting is static markup — skip any copies persisted by
            // older versions so it never duplicates on restore.
            var greeting = chatMessages.querySelector('.bot-greeting');
            var greetingHtml = greeting ? greeting.innerHTML : null;
            items.forEach(function (item) {
                if (greetingHtml !== null && item.h === greetingHtml) { return; }
                var p = document.createElement('p');
                p.className = item.c === 'user-message' ? 'user-message' : 'bot-message';
                p.innerHTML = item.h;
                chatMessages.appendChild(p);
            });
            chatMessages.scrollTop = chatMessages.scrollHeight;
        } catch (e) { /* corrupted state: start fresh */ }
    }

    function appendChat(role, text) {
        if (!chatMessages) { return; }
        var p = document.createElement('p');
        p.className = role === 'user' ? 'user-message' : 'bot-message';
        p.textContent = text;
        chatMessages.appendChild(p);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        persistChat();
    }

    function appendChatHtml(role, node) {
        if (!chatMessages) { return; }
        var p = document.createElement('p');
        p.className = role === 'user' ? 'user-message' : 'bot-message';
        p.appendChild(node);
        chatMessages.appendChild(p);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        persistChat();
    }

    /**
     * Append a bot message whose restaurant names are rendered as links.
     * `links` is [{name, booking_url}] — names are matched case-insensitively,
     * longest first so overlapping names resolve correctly.
     */
    function appendChatRich(role, text, links) {
        if (!chatMessages) { return; }
        var p = document.createElement('p');
        p.className = role === 'user' ? 'user-message' : 'bot-message';
        var sorted = (Array.isArray(links) ? links : []).slice().sort(function (a, b) {
            return String(b.name || '').length - String(a.name || '').length;
        }).filter(function (l) { return l && l.name && l.booking_url; });
        if (!sorted.length) {
            p.textContent = text;
        } else {
            var names = sorted.map(function (l) {
                return String(l.name).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
            });
            var re = new RegExp('(' + names.join('|') + ')', 'gi');
            text.split(re).forEach(function (part) {
                if (!part) { return; }
                var link = sorted.filter(function (l) {
                    return String(l.name).toLowerCase() === part.toLowerCase();
                })[0];
                if (link) {
                    var a = document.createElement('a');
                    a.href = url(link.booking_url);
                    a.textContent = part;
                    p.appendChild(a);
                } else {
                    p.appendChild(document.createTextNode(part));
                }
            });
        }
        chatMessages.appendChild(p);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        persistChat();
    }

    var DIETARY_MAP = {
        vegan: 'vegan', vegetarian: 'vegetarian', 'gluten-free': 'gluten-free', 'gluten free': 'gluten-free', halal: 'halal'
    };

    function conciergeFallback(question) {
        var q = question.toLowerCase();
        if (/book|reserv|table/.test(q)) {
            return 'To reserve, open a restaurant card, choose “View & book”, then enter your date, time, and party size. Live 15-minute slot availability is checked before you confirm.';
        }
        if (/cancel/.test(q)) {
            return 'Use “Find my booking” in the footer with your booking reference and email. Eligible reservations can be cancelled from the booking details.';
        }
        if (/waitlist|waiting/.test(q)) {
            return 'On a fully booked restaurant, choose “Waitlist”, enter your email and party size, and we will show your live queue position.';
        }
        if (/allerg|diet|vegetarian|vegan|gluten|halal/.test(q)) {
            return 'Add dietary preferences or allergies in the “Special requests / dietary needs” field when booking, and always confirm important allergy precautions directly with the restaurant.';
        }
        if (/menu|food|dish|price/.test(q)) {
            return 'Open any restaurant and choose “View & book” (or the menu section) to see dishes, descriptions, and ₱ prices — including items currently 86’d.';
        }
        if (/review|rating|feedback/.test(q)) {
            return 'After dining, open the restaurant page and use the review form — ratings are moderated before appearing publicly.';
        }
        return 'I can help with restaurant menus, booking a table, cancellations, waitlists, reviews, and dietary notes. What would you like to know?';
    }

    function showThinking() {
        var thinking = document.createElement('p');
        thinking.className = 'bot-message';
        thinking.textContent = 'Checking recommendations…';
        if (chatMessages) { chatMessages.appendChild(thinking); chatMessages.scrollTop = chatMessages.scrollHeight; }
        return thinking;
    }

    function removeThinking(thinking) {
        if (thinking && thinking.parentNode) { thinking.remove(); }
    }

    function fetchRecommendations(question) {
        var q = question.toLowerCase();
        var params = new URLSearchParams();
        params.set('query', question);
        var partyMatch = q.match(/([1-9]|10)\s*(?:people|guests?|persons?|pax)\b/) ||
                         q.match(/(?:for|party of|table for)\s*([1-9]|10)\b/);
        params.set('party_size', partyMatch ? partyMatch[1] : '2');
        var dateMatch = q.match(/\b(\d{4}-\d{2}-\d{2})\b/);
        if (dateMatch) {
            params.set('date', dateMatch[1]);
        } else if (/tomorrow/.test(q)) {
            var t = new Date(); t.setDate(t.getDate() + 1);
            params.set('date', t.toISOString().slice(0, 10));
        } else {
            params.set('date', new Date().toISOString().slice(0, 10));
        }
        Object.keys(DIETARY_MAP).forEach(function (key) {
            if (q.indexOf(key) !== -1) { params.set('dietary', DIETARY_MAP[key]); }
        });

        return getJson(url('/concierge/recommendations') + '?' + params.toString())
            .then(function (payload) {
                var recs = Array.isArray(payload.recommendations) ? payload.recommendations : [];
                if (!recs.length) {
                    appendChat('bot', conciergeFallback(question));
                    return;
                }
                var frag = document.createElement('span');
                frag.appendChild(document.createTextNode('Here are tonight\'s best matches: '));
                recs.slice(0, 3).forEach(function (rec, i) {
                    if (i > 0) { frag.appendChild(document.createTextNode(' · ')); }
                    var a = document.createElement('a');
                    a.href = url(rec.booking_url || '/restaurants');
                    a.textContent = rec.restaurant_name + ' ' + (rec.time || '') + ' (' + rec.score + ')';
                    frag.appendChild(a);
                });
                frag.appendChild(document.createElement('br'));
                frag.appendChild(document.createTextNode((recs[0].reasons || []).join(' · ') || 'Scored by availability, rating, and dietary fit.'));
                appendChatHtml('bot', frag);
            });
    }

    function askLlm(question) {
        return window.eimsFetch(url('/concierge/ask'), {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
            body: JSON.stringify({ message: question })
        }).then(function (res) {
            if (!res.ok) {
                var err = new Error('HTTP ' + res.status);
                err.status = res.status;
                throw err;
            }
            return res.json();
        }).then(function (payload) {
            if (!payload || typeof payload.reply !== 'string' || !payload.reply.trim()) {
                throw new Error('empty reply');
            }
            appendChatRich('bot', payload.reply.trim(), payload.restaurants);
        });
    }

    if (chatForm && chatInput) {
        chatForm.addEventListener('submit', function (event) {
            event.preventDefault();
            var question = (chatInput.value || '').trim();
            if (!question) { return; }
            appendChat('user', question);
            chatInput.value = '';

            var thinking = showThinking();

            // Prefer the LLM concierge when configured; fall back to the
            // deterministic recommendation engine on any failure.
            askLlm(question)
                .catch(function () { return fetchRecommendations(question); })
                .catch(function () { appendChat('bot', conciergeFallback(question)); })
                .then(function () { removeThinking(thinking); });
        });
    }

    /* ------------------------------------------------------------------
     * Discover page filters: calendar date picker + multi-select dietary modal
     * ------------------------------------------------------------------ */
    function initDiscoverFilters() {
        var form = document.getElementById('discover-form');
        if (!form) { return; }

        var dateInput = document.getElementById('date-filter');
        var dateDisplay = document.getElementById('date-filter-display');
        function updateDateDisplay() {
            if (!dateDisplay || !dateInput || !dateInput.value) { return; }
            var d = new Date(dateInput.value + 'T00:00:00');
            if (isNaN(d.getTime())) { return; }
            dateDisplay.textContent = d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' });
        }
        initDatePickerModal(
            dateInput,
            document.querySelector('[data-date-picker-modal]'),
            form.querySelector('[data-date-picker-open]'),
            updateDateDisplay
        );

        var dietaryModal = document.querySelector('[data-dietary-picker-modal]');
        var dietaryOpenBtn = form.querySelector('[data-dietary-picker-open]');
        var dietaryValue = document.getElementById('dietary-filter-value');
        var dietaryDisplay = document.getElementById('dietary-filter-display');
        if (!dietaryModal || !dietaryOpenBtn || !dietaryValue) { return; }

        var labels = {};
        dietaryModal.querySelectorAll('[data-dietary-option]').forEach(function (cb) {
            labels[cb.getAttribute('data-dietary-option')] = cb.getAttribute('data-dietary-label') || cb.getAttribute('data-dietary-option');
        });

        function syncDietary() {
            var vals = Array.prototype.slice.call(dietaryModal.querySelectorAll('[data-dietary-option]'))
                .filter(function (cb) { return cb.checked; })
                .map(function (cb) { return cb.getAttribute('data-dietary-option'); });
            dietaryValue.value = vals.join(',');
            if (dietaryDisplay) {
                dietaryDisplay.textContent = vals.length
                    ? vals.map(function (v) { return labels[v] || v; }).join(', ')
                    : 'Any Dietary';
            }
        }

        function restoreDietaryChecks() {
            var current = dietaryValue.value ? dietaryValue.value.split(',') : [];
            dietaryModal.querySelectorAll('[data-dietary-option]').forEach(function (cb) {
                cb.checked = current.indexOf(cb.getAttribute('data-dietary-option')) !== -1;
            });
        }

        dietaryOpenBtn.addEventListener('click', function () {
            restoreDietaryChecks();
            dietaryModal.classList.remove('hidden');
            var first = dietaryModal.querySelector('[data-dietary-option]');
            if (first) { first.focus(); }
        });
        dietaryModal.addEventListener('change', function (event) {
            if (event.target.matches && event.target.matches('[data-dietary-option]')) {
                syncDietary();
            }
        });
        dietaryModal.addEventListener('click', function (event) {
            if (event.target.closest('[data-dietary-done]') || event.target.closest('[data-modal-close]')) {
                dietaryModal.classList.add('hidden');
            }
        });

        syncDietary();
        updateDateDisplay();
    }

    /* ------------------------------------------------------------------
     * Landing page "Find your table" widget: party/date/time picker modals
     * ------------------------------------------------------------------ */
    function initHeroWidget() {
        var form = document.getElementById('reservation-widget');
        if (!form) { return; }

        var pad2 = function (n) { return (n < 10 ? '0' : '') + n; };

        // Date: shared calendar modal (same partial as booking + discover).
        var dateInput = document.getElementById('hero-date');
        var dateDisplay = document.getElementById('hero-date-display');
        function updateHeroDate() {
            if (!dateDisplay || !dateInput || !dateInput.value) { return; }
            var d = new Date(dateInput.value + 'T00:00:00');
            if (isNaN(d.getTime())) { return; }
            dateDisplay.textContent = d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' });
        }
        initDatePickerModal(
            dateInput,
            document.querySelector('[data-date-picker-modal]'),
            form.querySelector('[data-date-picker-open]'),
            updateHeroDate
        );

        // Party size: option-list modal (same pattern as the booking form).
        var partyModal = document.getElementById('hero-party-picker-modal');
        var partyOpenBtn = form.querySelector('[data-hero-party-open]');
        var partyValue = document.getElementById('hero-guests');
        var partyDisplay = document.getElementById('hero-guests-display');
        function syncHeroParty() {
            if (!partyDisplay || !partyValue) { return; }
            var n = parseInt(partyValue.value, 10) || 1;
            partyDisplay.textContent = n + (n === 1 ? ' Person' : ' People');
        }
        if (partyModal && partyOpenBtn && partyValue) {
            partyOpenBtn.addEventListener('click', function () {
                partyModal.classList.remove('hidden');
                var active = partyModal.querySelector('.party-picker-item.is-active');
                if (active) { active.focus(); }
            });
            partyModal.addEventListener('click', function (event) {
                var opt = event.target.closest('[data-hero-party-option]');
                if (opt) {
                    partyValue.value = opt.getAttribute('data-hero-party-option');
                    partyModal.querySelectorAll('[data-hero-party-option]').forEach(function (b) {
                        var on = b === opt;
                        b.classList.toggle('is-active', on);
                        b.setAttribute('aria-selected', on ? 'true' : 'false');
                    });
                    syncHeroParty();
                } else if (event.target.closest('[data-hero-party-done]')) {
                    partyModal.classList.add('hidden');
                }
            });
        }
        syncHeroParty();

        // Time: hour + 15-minute window modal (booking-style two-column picker).
        var timeModal = document.getElementById('hero-time-picker-modal');
        var timeOpenBtn = form.querySelector('[data-hero-time-open]');
        var timeValue = document.getElementById('hero-time');
        var timeDisplay = document.getElementById('hero-time-display');
        if (timeModal && timeOpenBtn && timeValue) {
            var initial = (timeValue.value || '19:00').split(':');
            var selHour = pad2(parseInt(initial[0], 10) || 19);
            var selMinuteRaw = parseInt(initial[1], 10) || 0;
            var selMinute = '00';
            ['00', '15', '30', '45'].forEach(function (b) {
                if (parseInt(b, 10) <= selMinuteRaw) { selMinute = b; }
            });

            function heroTimeLabel(hh, mm) {
                var h = parseInt(hh, 10);
                var h12 = h % 12 === 0 ? 12 : h % 12;
                return h12 + ':' + mm + ' ' + (h < 12 ? 'AM' : 'PM');
            }
            function markHeroTime() {
                timeModal.querySelectorAll('[data-hero-hour]').forEach(function (b) {
                    b.classList.toggle('is-active', b.getAttribute('data-hero-hour') === selHour);
                });
                timeModal.querySelectorAll('[data-hero-minute]').forEach(function (b) {
                    b.classList.toggle('is-active', b.getAttribute('data-hero-minute') === selMinute);
                });
            }
            function syncHeroTime() {
                timeValue.value = selHour + ':' + selMinute;
                if (timeDisplay) { timeDisplay.textContent = heroTimeLabel(selHour, selMinute); }
            }
            timeOpenBtn.addEventListener('click', function () {
                markHeroTime();
                timeModal.classList.remove('hidden');
                var active = timeModal.querySelector('.time-picker-item.is-active');
                if (active) { active.focus(); }
            });
            timeModal.addEventListener('click', function (event) {
                var hourBtn = event.target.closest('[data-hero-hour]');
                var minuteBtn = event.target.closest('[data-hero-minute]');
                if (hourBtn) {
                    selHour = hourBtn.getAttribute('data-hero-hour');
                } else if (minuteBtn) {
                    selMinute = minuteBtn.getAttribute('data-hero-minute');
                } else if (event.target.closest('[data-hero-time-done]')) {
                    timeModal.classList.add('hidden');
                    return;
                } else {
                    return;
                }
                markHeroTime();
                syncHeroTime();
            });
            syncHeroTime();
        }

        updateHeroDate();
    }

    /* ------------------------------------------------------------------
     * Boot
     * ------------------------------------------------------------------ */
    document.addEventListener('DOMContentLoaded', function () {
        restoreChat();
        initBookingForms();
        initMenuSync();
        initAvailabilityHints();
        initDiscoverFilters();
        initHeroWidget();
    });
})();
