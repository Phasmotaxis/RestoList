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
                    body: JSON.stringify({})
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
     * Booking slot picker (progressive enhancement over datetime-local)
     * ------------------------------------------------------------------ */
    function initBookingForms() {
        document.querySelectorAll('[data-booking-form]').forEach(function (form) {
            var availabilityBase = form.getAttribute('data-availability-base') || '';
            if (!availabilityBase) { return; }

            var dateInput = form.querySelector('[data-book-date]');
            var timeSelect = form.querySelector('[data-book-time]');
            var partySelect = form.querySelector('[data-party-size]');
            var startInput = form.querySelector('[data-start-at]');
            var picker = form.querySelector('[data-slot-picker]');
            var note = form.querySelector('[data-availability-note]');
            if (!dateInput || !startInput || !picker) { return; }

            var loadSeq = 0;

            // The booking form is PHT-native: diners see and submit Philippine
            // time (UTC+8, no DST). Server slots expose start_at_utc as a UTC
            // 'YYYY-MM-DDTHH:MM' wall string; convert it to the matching PHT
            // wall time for the datetime-local input.
            function utcToPhtLocal(utcStr) {
                var d = new Date(String(utcStr) + ':00Z');
                if (isNaN(d.getTime())) { return null; }
                d.setUTCHours(d.getUTCHours() + 8);
                var p = function (n) { return String(n).padStart(2, '0'); };
                return d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate())
                    + 'T' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes());
            }

            function applySlot(date, phtTime, slotStartUtc) {
                startInput.value = utcToPhtLocal(slotStartUtc) || (date + 'T' + phtTime);
                if (timeSelect) {
                    var opt = Array.prototype.find.call(timeSelect.options, function (o) { return o.value === phtTime; });
                    if (opt) { timeSelect.value = phtTime; }
                }
                picker.querySelectorAll('.slot-chip').forEach(function (chip) {
                    chip.classList.toggle('is-selected', chip.getAttribute('data-slot-time') === phtTime);
                });
            }

            function loadSlots() {
                var date = dateInput.value;
                var party = partySelect ? partySelect.value : '2';
                if (!date) { return; }
                var seq = ++loadSeq;
                picker.hidden = false;
                if (note) { note.hidden = true; }
                picker.innerHTML = '';
                var loading = document.createElement('span');
                loading.className = 'availability-note';
                loading.textContent = 'Checking live table availability…';
                picker.appendChild(loading);

                getJson(availabilityBase + '?date=' + encodeURIComponent(date) + '&party_size=' + encodeURIComponent(party))
                    .then(function (payload) {
                        if (seq !== loadSeq) { return; }
                        picker.innerHTML = '';
                        var slots = Array.isArray(payload.slots) ? payload.slots : [];
                        var available = slots.filter(function (s) { return s.available; });
                        var bookable = available.filter(function (s) {
                            return /^\d{2}:\d{2}$/.test(s.time_pht || s.time || '');
                        });

                        if (!bookable.length) {
                            var none = document.createElement('span');
                            none.className = 'availability-note';
                            none.textContent = 'No tables free on this date for that party size — try another day or join the waitlist.';
                            picker.appendChild(none);
                            if (note) {
                                note.textContent = 'Fully booked for ' + date + '.';
                                note.hidden = false;
                            }
                            return;
                        }

                        bookable.forEach(function (slot) {
                            var chip = document.createElement('button');
                            chip.type = 'button';
                            chip.className = 'slot-chip';
                            var phtTime = slot.time_pht || slot.time;
                            chip.setAttribute('data-slot-time', phtTime);
                            var chipLabel = slot.label || phtTime;
                            chip.textContent = chipLabel + (slot.tables_available > 1 ? ' · ' + slot.tables_available + ' tables' : '');
                            chip.title = slot.message || '';
                            chip.addEventListener('click', function () { applySlot(date, phtTime, slot.start_at_utc); });
                            picker.appendChild(chip);
                        });

                        // Keep the preferred-time select in sync when untouched.
                        if (timeSelect && !timeSelect.dataset.touched) {
                            var first = bookable[0].time_pht || bookable[0].time;
                            if (timeSelect.querySelector('option[value="' + first + '"]')) {
                                timeSelect.value = first;
                            }
                        }

                        if (note) {
                            note.textContent = available.length + ' of ' + slots.length + ' time slots have tables free on ' + date + '.';
                            note.hidden = false;
                        }
                    })
                    .catch(function () {
                        if (seq !== loadSeq) { return; }
                        picker.innerHTML = '';
                        var err = document.createElement('span');
                        err.className = 'availability-note';
                        err.textContent = 'Live availability is unreachable — you can still pick an exact time below.';
                        picker.appendChild(err);
                    });
            }

            [dateInput, partySelect].forEach(function (el) {
                if (el) { el.addEventListener('change', loadSlots); }
            });
            if (timeSelect) {
                timeSelect.addEventListener('change', function () {
                    timeSelect.dataset.touched = '1';
                    var date = dateInput.value;
                    if (date && /^\d{2}:\d{2}$/.test(timeSelect.value)) {
                        startInput.value = date + 'T' + timeSelect.value;
                    }
                });
            }

            // Initial population + prefill sync.
            if (dateInput.value) {
                var initialTime = timeSelect ? timeSelect.value : '';
                if (initialTime) { startInput.value = dateInput.value + 'T' + initialTime; }
                loadSlots();
            }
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
     * Guest concierge drawer → GET /concierge/recommendations
     * (Deterministic recommendation engine; no POST chat endpoint exists.)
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

    document.addEventListener('click', function (event) {
        if (event.target.closest('[data-concierge-open]')) { chatOpen(); }
        if (event.target.closest('[data-concierge-close]')) { chatClose(); }
    });

    function appendChat(role, text) {
        if (!chatMessages) { return; }
        var p = document.createElement('p');
        p.className = role === 'user' ? 'user-message' : 'bot-message';
        p.textContent = text;
        chatMessages.appendChild(p);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function appendChatHtml(role, node) {
        if (!chatMessages) { return; }
        var p = document.createElement('p');
        p.className = role === 'user' ? 'user-message' : 'bot-message';
        p.appendChild(node);
        chatMessages.appendChild(p);
        chatMessages.scrollTop = chatMessages.scrollHeight;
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

    if (chatForm && chatInput) {
        chatForm.addEventListener('submit', function (event) {
            event.preventDefault();
            var question = (chatInput.value || '').trim();
            if (!question) { return; }
            appendChat('user', question);
            chatInput.value = '';

            var q = question.toLowerCase();
            var params = new URLSearchParams();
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

            var thinking = document.createElement('p');
            thinking.className = 'bot-message';
            thinking.textContent = 'Checking recommendations…';
            if (chatMessages) { chatMessages.appendChild(thinking); chatMessages.scrollTop = chatMessages.scrollHeight; }

            getJson(url('/concierge/recommendations') + '?' + params.toString())
                .then(function (payload) {
                    if (thinking.parentNode) { thinking.remove(); }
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
                        a.href = url(rec.booking_url || ('/bookings/new?restaurant_id=' + encodeURIComponent(rec.restaurant_id || '')));
                        a.textContent = rec.restaurant_name + ' ' + (rec.time || '') + ' (' + rec.score + ')';
                        frag.appendChild(a);
                    });
                    frag.appendChild(document.createElement('br'));
                    frag.appendChild(document.createTextNode((recs[0].reasons || []).join(' · ') || 'Scored by availability, rating, and dietary fit.'));
                    appendChatHtml('bot', frag);
                })
                .catch(function () {
                    if (thinking.parentNode) { thinking.remove(); }
                    appendChat('bot', conciergeFallback(question));
                });
        });
    }

    /* ------------------------------------------------------------------
     * Boot
     * ------------------------------------------------------------------ */
    document.addEventListener('DOMContentLoaded', function () {
        initBookingForms();
        initMenuSync();
        initAvailabilityHints();
    });
})();
