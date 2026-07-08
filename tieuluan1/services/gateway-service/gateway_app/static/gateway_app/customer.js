(function () {
    "use strict";

    var DOMAINS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"];
    var CATEGORY_LABELS = {
        "1": "\u0110i\u1EC7n t\u1EED",
        "2": "S\u00E1ch",
        "3": "M\u1EF9 ph\u1EA9m",
        "4": "Th\u1EDDi trang",
        "5": "Nh\u00E0 c\u1EEDa",
        "6": "Th\u1EC3 thao",
        "7": "\u0110\u1ED3 ch\u01A1i",
        "8": "Th\u1EF1c ph\u1EA9m",
        "9": "S\u1EE9c kh\u1ECFe",
        "10": "V\u0103n ph\u00F2ng",
        all: "T\u1EA5t c\u1EA3",
    };
    var CAT_ID_TO_DOMAIN = {
        "1": "Electronics",
        "2": "Books",
        "3": "Cosmetics",
        "4": "Fashion",
        "5": "Home & Kitchen",
        "6": "Sports",
        "7": "Toys",
        "8": "Food",
        "9": "Health Care",
        "10": "Office"
    };
    var TYPE_LABELS = CATEGORY_LABELS;
    var DOMAIN_TO_TYPE = {};
    var TYPE_TO_DOMAIN = {};
    var SESSION_KEY = "customer_ui_session_v1";
    var SHIPPING_METHOD_FEES = {
        standard: 30000,
        express: 45000,
        pickup: 0,
    };

    var state = {
        page: "dashboard",
        dashboardCategory: "1",
        search: {
            keyword: "",
            category: "all",
            sort: "relevant",
            brand: "",
        },
        cartSummary: {
            subtotal: 0,
            quantity: 0,
        },
        checkoutBusy: false,
        pendingProduct: null,
        toastTimer: null,
    };

    var els = {};

    function bindElements() {
        els.topSearchInput = document.getElementById("topSearchInput");
        els.cartBadge = document.getElementById("cartBadge");
        els.sessionLabel = document.getElementById("sessionLabel");
        els.authActionBtn = document.getElementById("authActionBtn");
        els.logoutBtn = document.getElementById("logoutBtn");

        els.toast = document.getElementById("toast");

        els.authModal = document.getElementById("authModal");
        els.authCloseBtn = document.getElementById("authCloseBtn");
        els.authMessage = document.getElementById("authMessage");
        els.loginForm = document.getElementById("loginForm");
        els.registerForm = document.getElementById("registerForm");
        els.authTabs = document.querySelectorAll("[data-auth-tab]");

        els.dashboardSwitch = document.getElementById("dashboardCategorySwitch");
        els.dashboardGrid = document.getElementById("dashboardGrid");
        els.dashboardEmpty = document.getElementById("dashboardEmpty");
        els.dashboardTitle = document.getElementById("dashboardTitle");
        els.dashboardViewAll = document.getElementById("dashboardViewAll");

        els.searchTitle = document.getElementById("searchTitle");
        els.searchSummary = document.getElementById("searchSummary");
        els.searchGrid = document.getElementById("searchGrid");
        els.searchEmpty = document.getElementById("searchEmpty");
        els.searchCategoryChips = document.getElementById("searchCategoryChips");
        els.searchSortChips = document.getElementById("searchSortChips");
        els.brandFilterInput = document.getElementById("brandFilterInput");
        els.applyBrandFilterBtn = document.getElementById("applyBrandFilterBtn");

        els.cartCustomerLabel = document.getElementById("cartCustomerLabel");
        els.cartAuthGate = document.getElementById("cartAuthGate");
        els.cartAuthBtn = document.getElementById("cartAuthBtn");
        els.cartContent = document.getElementById("cartContent");
        els.cartList = document.getElementById("cartList");
        els.cartEmpty = document.getElementById("cartEmpty");
        els.cartSummaryBar = document.getElementById("cartSummaryBar");
        els.cartSubtotal = document.getElementById("cartSubtotal");
        els.cartMeta = document.getElementById("cartMeta");
        els.cartShippingFee = document.getElementById("cartShippingFee");
        els.cartGrandTotal = document.getElementById("cartGrandTotal");
        els.checkoutBtn = document.getElementById("checkoutBtn");
        els.checkoutNotice = document.getElementById("checkoutNotice");
        els.checkoutRecipientName = document.getElementById("checkoutRecipientName");
        els.checkoutPhone = document.getElementById("checkoutPhone");
        els.checkoutAddressLine = document.getElementById("checkoutAddressLine");
        els.checkoutDistrict = document.getElementById("checkoutDistrict");
        els.checkoutCity = document.getElementById("checkoutCity");
        els.checkoutNotes = document.getElementById("checkoutNotes");
        els.shippingMethodSelect = document.getElementById("shippingMethodSelect");
        els.deliveryModeInputs = document.querySelectorAll("input[name='delivery_mode']");
        els.deliveryAddressFields = document.getElementById("deliveryAddressFields");
        els.customerSummaryName = document.getElementById("customerSummaryName");
        els.customerSummaryEmail = document.getElementById("customerSummaryEmail");
        els.customerSummaryPhone = document.getElementById("customerSummaryPhone");
        els.paymentMethodInputs = document.querySelectorAll("input[name='payment_method']");
        els.latestPaymentStatus = document.getElementById("latestPaymentStatus");
        els.latestPaymentMeta = document.getElementById("latestPaymentMeta");
        els.latestShipmentStatus = document.getElementById("latestShipmentStatus");
        els.latestShipmentMeta = document.getElementById("latestShipmentMeta");

        els.ordersBtn = document.getElementById("ordersBtn");
        els.ordersDrawer = document.getElementById("ordersDrawer");
        els.ordersCloseBtn = document.getElementById("ordersCloseBtn");
        els.ordersList = document.getElementById("ordersList");
        els.ordersEmpty = document.getElementById("ordersEmpty");
        els.ordersAuthGate = document.getElementById("ordersAuthGate");
        els.ordersLoading = document.getElementById("ordersLoading");

        els.detailRoot = document.getElementById("detailRoot");
        els.detailNotFound = document.getElementById("detailNotFound");
        els.detailName = document.getElementById("detailName");
        els.detailMainImage = document.getElementById("detailMainImage");
        els.detailImageFallback = document.getElementById("detailImageFallback");
        els.detailThumbs = document.getElementById("detailThumbs");
        els.detailDescription = document.getElementById("detailDescription");
        els.detailBrand = document.getElementById("detailBrand");
        els.detailPrice = document.getElementById("detailPrice");
        els.detailStatus = document.getElementById("detailStatus");
        els.detailVariantRow = document.getElementById("detailVariantRow");
        els.detailMetaStock = document.getElementById("detailMetaStock");
        els.detailMetaCreated = document.getElementById("detailMetaCreated");
        els.detailMetaUpdated = document.getElementById("detailMetaUpdated");
        els.detailSpecs = document.getElementById("detailSpecs");
        els.detailAddCartBtn = document.getElementById("detailAddCartBtn");
    }

    function readSession() {
        try {
            return JSON.parse(localStorage.getItem(SESSION_KEY) || "null");
        } catch (error) {
            return null;
        }
    }

    function writeSession(sessionObj) {
        localStorage.setItem(SESSION_KEY, JSON.stringify(sessionObj));
    }

    function clearSession() {
        localStorage.removeItem(SESSION_KEY);
    }

    function getPageKey() {
        var raw = document.body && document.body.dataset ? document.body.dataset.page : "dashboard";
        return raw || "dashboard";
    }

    function toNumber(value) {
        var parsed = Number(value);
        return Number.isFinite(parsed) ? parsed : 0;
    }

    function formatCurrency(value) {
        var numeric = toNumber(value);
        return new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 0 }).format(numeric) + " VND";
    }

    function formatDateTime(value) {
        if (!value) {
            return "--";
        }

        var parsed = new Date(value);
        if (Number.isNaN(parsed.getTime())) {
            return "--";
        }

        return new Intl.DateTimeFormat("vi-VN", {
            year: "numeric",
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
        }).format(parsed);
    }

    function getShippingMethod() {
        var checkedDelivery = document.querySelector("input[name='delivery_mode']:checked");
        if (checkedDelivery && checkedDelivery.value === "pickup") {
            return "pickup";
        }
        if (!els.shippingMethodSelect) {
            return "standard";
        }
        return els.shippingMethodSelect.value || "standard";
    }

    function syncDeliveryModeUi() {
        var checkedDelivery = document.querySelector("input[name='delivery_mode']:checked");
        var isPickup = !!(checkedDelivery && checkedDelivery.value === "pickup");

        Array.prototype.forEach.call(els.deliveryModeInputs || [], function (input) {
            var card = input.closest(".delivery-mode-card");
            if (card) {
                card.classList.toggle("active", input.checked);
            }
        });

        if (els.shippingMethodSelect) {
            els.shippingMethodSelect.value = isPickup ? "pickup" : (els.shippingMethodSelect.value === "pickup" ? "standard" : (els.shippingMethodSelect.value || "standard"));
        }

        if (els.deliveryAddressFields) {
            els.deliveryAddressFields.classList.toggle("pickup-mode", isPickup);
        }

        [els.checkoutCity, els.checkoutDistrict, els.checkoutAddressLine].forEach(function (input) {
            if (!input) {
                return;
            }
            input.disabled = isPickup;
            if (isPickup) {
                input.dataset.lastValue = input.value;
                if (input === els.checkoutAddressLine) {
                    input.value = "Nhận tại cửa hàng dkstore";
                } else {
                    input.value = "";
                }
            } else if (input.dataset.lastValue && input.value === "Nhận tại cửa hàng dkstore") {
                input.value = input.dataset.lastValue;
            }
        });

        updateCartSummary(state.cartSummary.subtotal, state.cartSummary.quantity);
    }

    function calculateShippingFee(method) {
        return toNumber(SHIPPING_METHOD_FEES[method] || 0);
    }

    function getSelectedPaymentMethod() {
        var checked = document.querySelector("input[name='payment_method']:checked");
        return checked ? checked.value : "card";
    }

    function toDisplayLabel(key) {
        var map = {
            id: "M\u00E3 s\u1EA3n ph\u1EA9m",
            sku: "SKU",
            name: "T\u00EAn s\u1EA3n ph\u1EA9m",
            brand: "Th\u01B0\u01A1ng hi\u1EC7u",
            price: "Gi\u00E1",
            stock_qty: "T\u1ED3n kho",
            status: "Tr\u1EA1ng th\u00E1i",
            ram_gb: "RAM (GB)",
            storage_gb: "B\u1ED9 nh\u1EDB (GB)",
            battery_mah: "Pin (mAh)",
            os: "H\u1EC7 \u0111i\u1EC1u h\u00E0nh",
            cpu: "CPU",
            storage_type: "Lo\u1EA1i l\u01B0u tr\u1EEF",
            gpu: "GPU",
            size: "K\u00EDch c\u1EE1",
            color: "M\u00E0u s\u1EAFc",
            material: "Ch\u1EA5t li\u1EC7u",
            gender: "Gi\u1EDBi t\u00EDnh",
            created_at: "Ng\u00E0y t\u1EA1o",
            updated_at: "Ng\u00E0y c\u1EADp nh\u1EADt",
            description: "M\u00F4 t\u1EA3",
        };

        if (map[key]) {
            return map[key];
        }

        return key.replace(/_/g, " ").replace(/\b\w/g, function (ch) {
            return ch.toUpperCase();
        });
    }

    function showElement(element, visible) {
        if (!element) {
            return;
        }
        element.classList.toggle("hidden", !visible);
    }

    function showToast(message, ok) {
        if (!els.toast) {
            return;
        }

        var isOk = ok !== false;
        els.toast.textContent = message;
        els.toast.classList.remove("hidden", "ok", "err");
        els.toast.classList.add(isOk ? "ok" : "err");

        if (state.toastTimer) {
            window.clearTimeout(state.toastTimer);
        }

        state.toastTimer = window.setTimeout(function () {
            if (els.toast) {
                els.toast.classList.add("hidden");
            }
        }, 2400);
    }

    function setAuthMessage(message, ok) {
        if (!els.authMessage) {
            return;
        }
        els.authMessage.textContent = message || "";
        els.authMessage.classList.remove("ok", "err");
        if (!message) {
            return;
        }
        els.authMessage.classList.add(ok === false ? "err" : "ok");
    }

    function setCheckoutNotice(message, ok) {
        if (!els.checkoutNotice) {
            return;
        }

        if (!message) {
            els.checkoutNotice.textContent = "";
            els.checkoutNotice.classList.add("hidden");
            els.checkoutNotice.classList.remove("ok", "err");
            return;
        }

        els.checkoutNotice.textContent = message;
        els.checkoutNotice.classList.remove("hidden", "ok", "err");
        els.checkoutNotice.classList.add(ok === false ? "err" : "ok");
    }

    function normalizePayload(payload) {
        if (payload && Array.isArray(payload.results)) {
            return payload.results;
        }
        if (payload && Array.isArray(payload.data)) {
            return payload.data;
        }
        if (Array.isArray(payload)) {
            return payload;
        }
        return [];
    }

    function normalizeObject(payload) {
        if (payload && payload.data && typeof payload.data === "object" && !Array.isArray(payload.data)) {
            return payload.data;
        }
        return payload;
    }

    async function fetchCustomerProfile(customerId) {
        if (!customerId) {
            return null;
        }
        var payload = await requestJson("/api/customers/" + encodeURIComponent(customerId) + "/");
        return normalizeObject(payload) || null;
    }

    function populateCheckoutForm(profile) {
        if (!profile) {
            return;
        }

        if (els.customerSummaryName) {
            els.customerSummaryName.textContent = profile.full_name || "Khách hàng";
        }
        if (els.customerSummaryEmail) {
            els.customerSummaryEmail.textContent = profile.email || "--";
        }
        if (els.customerSummaryPhone) {
            els.customerSummaryPhone.textContent = profile.phone || "--";
        }

        if (els.checkoutRecipientName && !els.checkoutRecipientName.value) {
            els.checkoutRecipientName.value = profile.full_name || "";
        }
        if (els.checkoutPhone && !els.checkoutPhone.value) {
            els.checkoutPhone.value = profile.phone || "";
        }
        if (els.checkoutAddressLine && !els.checkoutAddressLine.value) {
            els.checkoutAddressLine.value = profile.address || "";
        }
    }

    function renderLatestPayment(payload) {
        var latest = normalizePayload(payload)[0] || null;
        if (!latest) {
            if (els.latestPaymentStatus) {
                els.latestPaymentStatus.textContent = "Chưa có";
            }
            if (els.latestPaymentMeta) {
                els.latestPaymentMeta.textContent = "Chưa có giao dịch thanh toán nào.";
            }
            return;
        }

        if (els.latestPaymentStatus) {
            els.latestPaymentStatus.textContent = (latest.status || "pending").toUpperCase();
        }
        if (els.latestPaymentMeta) {
            els.latestPaymentMeta.textContent =
                formatCurrency(latest.amount) + " • " +
                (latest.method || "--") + " • " +
                formatDateTime(latest.created_at);
        }
    }

    function renderLatestShipment(payload) {
        var latest = normalizePayload(payload)[0] || null;
        if (!latest) {
            if (els.latestShipmentStatus) {
                els.latestShipmentStatus.textContent = "Chưa có";
            }
            if (els.latestShipmentMeta) {
                els.latestShipmentMeta.textContent = "Chưa có vận đơn nào được tạo.";
            }
            return;
        }

        if (els.latestShipmentStatus) {
            els.latestShipmentStatus.textContent = (latest.status || "processing").toUpperCase();
        }
        if (els.latestShipmentMeta) {
            els.latestShipmentMeta.textContent =
                (latest.tracking_code || "--") + " • " +
                (latest.shipping_method || "standard") + " • " +
                formatDateTime(latest.created_at);
        }
    }

    function renderLatestShipment(payload) {
        var latest = normalizePayload(payload)[0] || null;
        if (!latest) {
            if (els.latestShipmentStatus) {
                els.latestShipmentStatus.textContent = "Chưa có";
            }
            if (els.latestShipmentMeta) {
                els.latestShipmentMeta.textContent = "Chưa có vận đơn nào được tạo.";
            }
            return;
        }

        if (els.latestShipmentStatus) {
            els.latestShipmentStatus.textContent = (latest.status || "processing").toUpperCase();
        }
        if (els.latestShipmentMeta) {
            els.latestShipmentMeta.textContent =
                (latest.tracking_code || "--") + " • " +
                (latest.shipping_method || "standard") + " • " +
                formatDateTime(latest.created_at);
        }
    }

    // ── Orders Drawer ────────────────────────────────────────────────────────

    var ORDER_STATUS_LABEL = {
        pending: "Chờ xử lý",
        confirmed: "Đã xác nhận",
        processing: "Đang xử lý",
        shipped: "Đang giao",
        delivered: "Đã giao",
        cancelled: "Đã huỷ",
    };

    function openOrdersDrawer() {
        if (!els.ordersDrawer) {
            return;
        }
        els.ordersDrawer.classList.remove("hidden");
        document.body.classList.add("drawer-open");
        loadOrdersDrawer();
    }

    function closeOrdersDrawer() {
        if (!els.ordersDrawer) {
            return;
        }
        els.ordersDrawer.classList.add("hidden");
        document.body.classList.remove("drawer-open");
    }

    function buildOrderCard(order) {
        var status = order.status || "pending";
        var statusLabel = ORDER_STATUS_LABEL[status] || status.toUpperCase();
        var items = order.items || order.order_items || [];
        var total = toNumber(order.total_price || order.total_amount || 0);
        var date = formatDateTime(order.created_at);
        var address = [
            order.delivery_address || order.address_line,
            order.delivery_district || order.district,
            order.delivery_city || order.city,
        ].filter(Boolean).join(", ") || "Nhận tại cửa hàng";

        var itemCardsHtml = items.map(function (it) {
            var name = it.product_name || it.name || ("Sản phẩm #" + (it.product_id || it.id || "?"));
            var qty = toNumber(it.quantity || 1);
            var unitPrice = toNumber(it.price || it.unit_price || 0);
            var subtotal = toNumber(it.subtotal) || (unitPrice * qty);
            var pid = it.product_id || it.id;
            var domain = it.product_domain || it.domain || 'Electronics';
            var href = pid ? "/customer-ui/product/" + encodeURIComponent(domain) + "/" + encodeURIComponent(pid) + "/" : null;
            var inner =
                '<div class="order-item-card-body">' +
                '<div class="order-item-card-img"><span class="order-item-icon">&#128722;</span></div>' +
                '<div class="order-item-card-info">' +
                '<p class="order-item-card-name">' + escapeHtml(name) + '</p>' +
                '<p class="order-item-card-meta">Số lượng: <strong>' + escapeHtml(qty) + '</strong> &nbsp;|&nbsp; Đơn giá: ' + escapeHtml(formatCurrency(unitPrice)) + '</p>' +
                '</div>' +
                '<div class="order-item-card-price">' + escapeHtml(formatCurrency(subtotal)) + '</div>' +
                '</div>';
            if (href) {
                return '<a class="order-item-card order-item-card--link" href="' + href + '">' + inner + '</a>';
            }
            return '<div class="order-item-card">' + inner + '</div>';
        }).join("");

        var expandHtml =
            '<div class="order-items-expand order-items-collapsed">' +
            (itemCardsHtml || '<p class="order-item-empty">Kh\u00f4ng c\u00f3 s\u1ea3n ph\u1ea9m</p>') +
            '<div class="order-expand-foot">' +
            '<span class="order-expand-address"><span class="order-expand-addr-label">\u0110\u1ecba ch\u1ec9:</span> ' + escapeHtml(address) + '</span>' +
            '<span class="order-expand-total">T\u1ed5ng c\u1ed9ng: <strong>' + escapeHtml(formatCurrency(total)) + '</strong></span>' +
            '</div>' +
            '</div>';

        return (
            '<article class="order-card">' +
            '<button class="order-card-toggle" type="button" aria-expanded="false">' +
            '<div class="order-card-toggle-main">' +
            '<span class="order-id">#' + escapeHtml(order.id) + '</span>' +
            '<span class="order-status order-status--' + escapeHtml(status) + '">' + escapeHtml(statusLabel) + '</span>' +
            '</div>' +
            '<div class="order-card-toggle-sub">' +
            '<span class="order-date">' + escapeHtml(date) + '</span>' +
            '<span class="order-summary-total">' + escapeHtml(formatCurrency(total)) + '</span>' +
            '</div>' +
            '<span class="order-chevron" aria-hidden="true">&#8250;</span>' +
            '</button>' +
            expandHtml +
            '</article>'
        );
    }

    async function loadOrdersDrawer() {
        if (!els.ordersList) {
            return;
        }

        showElement(els.ordersLoading, true);
        showElement(els.ordersEmpty, false);
        showElement(els.ordersAuthGate, false);
        els.ordersList.innerHTML = "";

        var session = readSession();
        if (!session || !session.id) {
            showElement(els.ordersLoading, false);
            showElement(els.ordersAuthGate, true);
            return;
        }

        try {
            var payload = await requestJson(
                "/api/orders/?customer_id=" + encodeURIComponent(session.id) + "&limit=20"
            );
            var orders = normalizePayload(payload);
            showElement(els.ordersLoading, false);

            if (!orders.length) {
                showElement(els.ordersEmpty, true);
                return;
            }

            els.ordersList.innerHTML = orders.map(buildOrderCard).join("");
        } catch (err) {
            showElement(els.ordersLoading, false);
            showElement(els.ordersEmpty, true);
            if (els.ordersEmpty) {
                els.ordersEmpty.textContent = "Không thể tải đơn hàng.";
            }
        }
    }

    function setCheckoutBusy(isBusy) {
        state.checkoutBusy = isBusy;
        if (!els.checkoutBtn) {
            return;
        }

        els.checkoutBtn.disabled = isBusy;
        els.checkoutBtn.textContent = isBusy ? "Đang xử lý..." : "Xác nhận đặt hàng";
    }

    function updateMethodCardUi() {
        var cards = document.querySelectorAll(".method-card");
        Array.prototype.forEach.call(cards, function (card) {
            var input = card.querySelector("input[type='radio']");
            card.classList.toggle("active", !!(input && input.checked));
        });
    }

    function updateCartSummary(subtotal, totalQty) {
        var shippingFee = calculateShippingFee(getShippingMethod());
        var grandTotal = subtotal + shippingFee;

        state.cartSummary.subtotal = subtotal;
        state.cartSummary.quantity = totalQty;

        if (els.cartSubtotal) {
            els.cartSubtotal.textContent = formatCurrency(subtotal);
        }
        if (els.cartMeta) {
            els.cartMeta.textContent = totalQty + " sản phẩm";
        }
        if (els.cartShippingFee) {
            els.cartShippingFee.textContent = "Phí vận chuyển: " + formatCurrency(shippingFee);
        }
        if (els.cartGrandTotal) {
            els.cartGrandTotal.textContent = formatCurrency(grandTotal);
        }
    }

    async function requestJson(url, options) {
        var response = await fetch(url, options || {});
        var payload = {};

        try {
            payload = await response.json();
        } catch (error) {
            payload = {};
        }

        if (!response.ok) {
            var message =
                (payload.error && payload.error.message) ||
                (payload.error && typeof payload.error === "string" ? payload.error : "") ||
                payload.message ||
                payload.detail ||
                "Yêu cầu thất bại";
            throw new Error(message);
        }

        return payload;
    }

    function getSessionCustomerId() {
        var session = readSession();
        if (!session || !session.id) {
            return 0;
        }
        return toNumber(session.id);
    }

    // ── AI Recommendation helpers ────────────────────────────────────────
    async function fetchAIRecommendations(customerId) {
        if (!customerId) {
            return [];
        }
        try {
            var payload = await requestJson("/api/ai/recommendations/" + encodeURIComponent(customerId) + "/");
            var recs = Array.isArray(payload) ? payload : (payload && Array.isArray(payload.recommendations) ? payload.recommendations : []);
            return recs.slice(0, 6);
        } catch (_err) {
            return [];
        }
    }

    function renderAIRecommendations(panel, grid, recs) {
        if (!panel || !grid) {
            return;
        }
        if (!recs || !recs.length) {
            panel.style.display = "none";
            return;
        }
        grid.innerHTML = recs.map(function (rec) {
            var name = escapeHtml(rec.product_name || rec.name || "Sản phẩm");
            var price = rec.unit_price || rec.price || 0;
            var ptype = escapeHtml(rec.product_type || "");
            var pid = rec.product_id || rec.id || "";
            var catId = String(rec.category_id || rec.category || "");
            var domain = CAT_ID_TO_DOMAIN[catId] || ptype || "Electronics";
            var href = pid ? "/customer-ui/product/" + encodeURIComponent(domain) + "/" + encodeURIComponent(pid) + "/" : "#";
            return (
                "<div class=\"ai-rec-card\">" +
                "  <p class=\"ai-rec-title\"><a href=\"" + href + "\">" + name + "</a></p>" +
                (price ? "  <p class=\"ai-rec-meta\">" + formatCurrency(price) + (ptype ? " · " + ptype : "") + "</p>" : "") +
                "</div>"
            );
        }).join("");
        panel.style.display = "";
    }

    async function logCustomerEvent(eventType, extraPayload) {
        var customerId = getSessionCustomerId();
        if (!customerId) {
            return;
        }

        var payload = {
            customer_id: customerId,
            event_type: eventType,
        };

        if (extraPayload && typeof extraPayload === "object") {
            payload = Object.assign(payload, extraPayload);
        }

        try {
            await requestJson("/api/events/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });
        } catch (error) {
            // Best-effort event logging.
        }
    }

    async function fetchProducts(category, filters) {
        var query = new URLSearchParams();
        var options = filters || {};

        if (category && category !== "all") {
            query.set("category", category);
        }
        if (options.keyword) {
            query.set("q", options.keyword);  // Changed from "name" to "q" for custom filter
        }
        if (options.brand) {
            query.set("brand", options.brand);
        }

        var queryString = query.toString();
        var url = "/api/products/" + (queryString ? "?" + queryString : "");
        var payload = await requestJson(url);
        var list = normalizePayload(payload);

        return list.map(function (item) {
            var createdTs = Date.parse(item.created_at || "");
            var details = item.details || {};
            return {
                id: item.id,
                name: item.name || "Sản phẩm chưa đặt tên",
                brand: item.brand || details.brand || "Không rõ thương hiệu",
                price: toNumber(item.price),
                stockQty: toNumber(item.stock_qty || item.stock),
                imageUrl: item.image_url || details.image_url || "",
                createdTs: Number.isFinite(createdTs) ? createdTs : 0,
                domain: CAT_ID_TO_DOMAIN[String(item.category || category)] || "Electronics",
                type: item.category || category || "unknown",
            };
        });
    }

    async function fetchProductDetail(domain, productId) {
        var payload = await requestJson("/api/products/" + encodeURIComponent(productId) + "/");
        return normalizeObject(payload) || null;
    }

    function sortProducts(list, mode) {
        var clone = list.slice();

        if (mode === "price-asc") {
            clone.sort(function (a, b) {
                return a.price - b.price;
            });
            return clone;
        }

        if (mode === "price-desc") {
            clone.sort(function (a, b) {
                return b.price - a.price;
            });
            return clone;
        }

        clone.sort(function (a, b) {
            if (b.createdTs !== a.createdTs) {
                return b.createdTs - a.createdTs;
            }
            return toNumber(b.id) - toNumber(a.id);
        });
        return clone;
    }

    function escapeHtml(value) {
        return String(value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/\"/g, "&quot;")
            .replace(/'/g, "&#39;");
    }

    function buildProductCard(item, showTypeChip) {
        var categoryChip = showTypeChip
            ? '<span class="product-chip">' + escapeHtml(TYPE_LABELS[item.type] || item.type) + "</span>"
            : "";

        var imageContent = item.imageUrl
            ? '<img src="' + escapeHtml(item.imageUrl) + '" alt="' + escapeHtml(item.name) + '">'
            : '<div class="product-fallback">' + escapeHtml((item.brand || "").slice(0, 2).toUpperCase() || "DK") + "</div>";

        var detailHref =
            "/customer-ui/product/" + encodeURIComponent(item.domain) + "/" + encodeURIComponent(item.id) + "/";

        return (
            '<article class="product-card">' +
            categoryChip +
            '<div class="product-image-wrap">' +
            imageContent +
            "</div>" +
            '<p class="product-brand">' +
            escapeHtml(item.brand) +
            "</p>" +
            '<h3 class="product-name">' +
            escapeHtml(item.name) +
            "</h3>" +
            '<p class="product-price">' +
            escapeHtml(formatCurrency(item.price)) +
            "</p>" +
            '<p class="product-meta">Tồn kho: ' +
            escapeHtml(item.stockQty) +
            "</p>" +
            '<div class="card-actions">' +
            '<a class="card-btn secondary" href="' +
            escapeHtml(detailHref) +
            '">Xem</a>' +
            '<button class="card-btn primary js-add-cart" type="button" data-id="' +
            escapeHtml(item.id) +
            '" data-name="' +
            escapeHtml(item.name) +
            '" data-brand="' +
            escapeHtml(item.brand) +
            '" data-price="' +
            escapeHtml(item.price) +
            '" data-domain="' +
            escapeHtml(item.domain) +
            '" data-type="' +
            escapeHtml(item.type) +
            '">Thêm vào giỏ</button>' +
            "</div>" +
            "</article>"
        );
    }

    function renderProductGrid(container, emptyElement, products, showTypeChip) {
        if (!container) {
            return;
        }

        if (!products.length) {
            container.innerHTML = "";
            showElement(emptyElement, true);
            return;
        }

        container.innerHTML = products
            .map(function (product) {
                return buildProductCard(product, showTypeChip);
            })
            .join("");

        showElement(emptyElement, false);
    }

    function setSessionUi() {
        var session = readSession();
        if (session) {
            if (els.sessionLabel) {
                els.sessionLabel.textContent = session.full_name || session.email;
            }
            if (els.authActionBtn) {
                els.authActionBtn.textContent = "Tài khoản";
            }
            if (els.logoutBtn) {
                els.logoutBtn.classList.remove("hidden");
            }
        } else {
            if (els.sessionLabel) {
                els.sessionLabel.textContent = "Khách";
            }
            if (els.authActionBtn) {
                els.authActionBtn.textContent = "Đăng nhập / Đăng ký";
            }
            if (els.logoutBtn) {
                els.logoutBtn.classList.add("hidden");
            }
        }
    }

    function switchAuthTab(tabName) {
        Array.prototype.forEach.call(els.authTabs || [], function (tabButton) {
            tabButton.classList.toggle("active", tabButton.dataset.authTab === tabName);
        });

        showElement(els.loginForm, tabName === "login");
        showElement(els.registerForm, tabName === "register");
        setAuthMessage("", true);
    }

    function openAuthModal(tabName) {
        if (!els.authModal) {
            return;
        }
        switchAuthTab(tabName || "login");
        els.authModal.classList.remove("hidden");
    }

    function closeAuthModal() {
        if (!els.authModal) {
            return;
        }
        els.authModal.classList.add("hidden");
        setAuthMessage("", true);
    }

    async function findCustomerByEmail(email) {
        var payload = await requestJson("/api/customers/");
        var customers = normalizePayload(payload);
        var target = email.trim().toLowerCase();

        return customers.find(function (customer) {
            return String(customer.email || "").trim().toLowerCase() === target;
        }) || null;
    }

    async function handleLogin(event) {
        event.preventDefault();
        if (!els.loginForm) {
            return;
        }

        var formData = new FormData(els.loginForm);
        var email = String(formData.get("email") || "").trim();
        var password = String(formData.get("password") || "").trim();

        if (!email) {
            setAuthMessage("Vui lòng nhập email.", false);
            return;
        }

        if (!password) {
            setAuthMessage("Vui lòng nhập mật khẩu.", false);
            return;
        }

        try {
            var customer = await findCustomerByEmail(email);
            if (!customer) {
                setAuthMessage("Không tìm thấy tài khoản. Vui lòng đăng ký trước.", false);
                return;
            }

            // TODO: Verify password (backend should handle this)
            // For now, we skip password verification

            writeSession({
                id: customer.id,
                full_name: customer.full_name,
                email: customer.email,
            });

            setSessionUi();
            closeAuthModal();
            showToast("Đăng nhập thành công.", true);
            await refreshCartBadge();

            if (state.pendingProduct) {
                var cachedProduct = state.pendingProduct;
                state.pendingProduct = null;
                await addProductToCart(cachedProduct);
            }

            if (state.page === "cart") {
                await loadCartPage();
            }
        } catch (error) {
            setAuthMessage(error.message || "Đăng nhập thất bại.", false);
        }
    }

    async function handleRegister(event) {
        event.preventDefault();
        if (!els.registerForm) {
            return;
        }

        var formData = new FormData(els.registerForm);
        var password = String(formData.get("password") || "").trim();

        var payload = {
            full_name: String(formData.get("full_name") || "").trim(),
            email: String(formData.get("email") || "").trim(),
            phone: String(formData.get("phone") || "").trim(),
            address: String(formData.get("address") || "").trim(),
            password: password, // Add password to payload
            loyalty_level: "basic",
            status: "active",
        };

        if (!payload.full_name || !payload.email || !payload.phone) {
            setAuthMessage("Họ tên, email và số điện thoại là bắt buộc.", false);
            return;
        }

        if (!password || password.length < 6) {
            setAuthMessage("Mật khẩu phải có ít nhất 6 ký tự.", false);
            return;
        }

        try {
            var response = await requestJson("/api/customers/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            var customer = normalizeObject(response) || {};
            writeSession({
                id: customer.id,
                full_name: customer.full_name || payload.full_name,
                email: customer.email || payload.email,
            });

            setSessionUi();
            closeAuthModal();
            showToast("Đăng ký thành công.", true);
            await refreshCartBadge();

            if (state.pendingProduct) {
                var product = state.pendingProduct;
                state.pendingProduct = null;
                await addProductToCart(product);
            }

            if (state.page === "cart") {
                await loadCartPage();
            }
        } catch (error) {
            setAuthMessage(error.message || "Đăng ký thất bại.", false);
        }
    }

    function hydrateProductFromButton(button) {
        return {
            id: toNumber(button.dataset.id),
            name: button.dataset.name || "",
            brand: button.dataset.brand || "",
            price: toNumber(button.dataset.price),
            domain: button.dataset.domain || "",
            type: button.dataset.type || "",
        };
    }

    async function addProductToCart(product) {
        var session = readSession();

        if (!session) {
            state.pendingProduct = product;
            openAuthModal("login");
            setAuthMessage("Vui lòng đăng nhập hoặc đăng ký trước khi thêm vào giỏ hàng.", false);
            return;
        }

        if (!session.id) {
            showToast("Phiên khách hàng không hợp lệ. Vui lòng đăng nhập lại.", false);
            clearSession();
            setSessionUi();
            return;
        }

        try {
            await requestJson("/api/cart/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    customer_id: session.id,
                    customer_name: session.full_name || "",
                    customer_email: session.email || "",
                    product_type: product.type,
                    product_id: product.id,
                    product_name: product.name,
                    brand: product.brand,
                    quantity: 1,
                    unit_price: product.price,
                }),
            });

            showToast("Đã thêm sản phẩm vào giỏ hàng.", true);
            await refreshCartBadge();

            // Show AI recommendations on search page after add-to-cart
            if (state.page === "search") {
                var cidCart = getSessionCustomerId();
                if (cidCart) {
                    var cartRecs = await fetchAIRecommendations(cidCart);
                    renderAIRecommendations(
                        document.getElementById("aiRecsPanel"),
                        document.getElementById("aiRecsGrid"),
                        cartRecs
                    );
                }
            }

            if (state.page === "cart") {
                await loadCartPage();
            }
        } catch (error) {
            showToast(error.message || "Thêm vào giỏ hàng thất bại.", false);
        }
    }

    async function refreshCartBadge() {
        if (!els.cartBadge) {
            return;
        }

        var session = readSession();
        if (!session || !session.id) {
            els.cartBadge.textContent = "0";
            return;
        }

        try {
            var payload = await requestJson("/api/cart/?customer_id=" + encodeURIComponent(session.id));
            var cart = normalizeObject(payload) || {};
            var items = Array.isArray(cart.items) ? cart.items : [];
            var quantity = items.reduce(function (sum, item) {
                return sum + toNumber(item.quantity);
            }, 0);
            els.cartBadge.textContent = String(quantity);
        } catch (error) {
            els.cartBadge.textContent = "0";
        }
    }

    function setDashboardSwitch(category) {
        if (!els.dashboardSwitch) {
            return;
        }

        var buttons = els.dashboardSwitch.querySelectorAll(".segment-btn");
        Array.prototype.forEach.call(buttons, function (button) {
            button.classList.toggle("active", button.dataset.category === category);
        });
    }

    async function loadDashboardProducts() {
        if (!els.dashboardGrid) {
            return;
        }

        try {
            var products = await fetchProducts(state.dashboardCategory, {});
            var sorted = sortProducts(products, "newest").slice(0, 20);

            renderProductGrid(els.dashboardGrid, els.dashboardEmpty, sorted, false);

            if (els.dashboardTitle) {
                els.dashboardTitle.textContent = "Sản phẩm " + CATEGORY_LABELS[state.dashboardCategory].toLowerCase() + " mới nhất";
            }

            if (els.dashboardViewAll) {
                els.dashboardViewAll.setAttribute("href", "/customer-ui/search/?category=" + encodeURIComponent(state.dashboardCategory));
            }
        } catch (error) {
            renderProductGrid(els.dashboardGrid, els.dashboardEmpty, [], false);
            showToast(error.message || "Không thể tải sản phẩm.", false);
        }
    }

    function readSearchParams() {
        var params = new URLSearchParams(window.location.search || "");
        var rawCategory = params.get("category") || "all";
        var rawSort = params.get("sort") || "relevant";

        state.search.keyword = (params.get("q") || "").trim();
        state.search.brand = (params.get("brand") || "").trim();
        state.search.category = DOMAINS.indexOf(rawCategory) >= 0 || rawCategory === "all" ? rawCategory : "all";
        state.search.sort = ["relevant", "newest", "price-asc", "price-desc"].indexOf(rawSort) >= 0 ? rawSort : "relevant";

        if (els.brandFilterInput) {
            els.brandFilterInput.value = state.search.brand;
        }

        if (els.topSearchInput && state.search.keyword) {
            els.topSearchInput.value = state.search.keyword;
        }
    }

    function syncSearchParamsToUrl() {
        var params = new URLSearchParams();

        if (state.search.keyword) {
            params.set("q", state.search.keyword);
        }
        if (state.search.category !== "all") {
            params.set("category", state.search.category);
        }
        if (state.search.sort !== "relevant") {
            params.set("sort", state.search.sort);
        }
        if (state.search.brand) {
            params.set("brand", state.search.brand);
        }

        var nextUrl = window.location.pathname;
        if (params.toString()) {
            nextUrl += "?" + params.toString();
        }

        window.history.replaceState({}, "", nextUrl);
    }

    function applySearchChipUi() {
        if (els.searchCategoryChips) {
            var categoryButtons = els.searchCategoryChips.querySelectorAll(".chip");
            Array.prototype.forEach.call(categoryButtons, function (button) {
                button.classList.toggle("active", button.dataset.category === state.search.category);
            });
        }

        if (els.searchSortChips) {
            var sortButtons = els.searchSortChips.querySelectorAll(".chip[data-sort]");
            Array.prototype.forEach.call(sortButtons, function (button) {
                button.classList.toggle("active", button.dataset.sort === state.search.sort);
            });
        }
    }

    async function loadSearchProducts() {
        if (!els.searchGrid) {
            return;
        }

        try {
            var merged = await fetchProducts(state.search.category, {
                keyword: state.search.keyword,
                brand: state.search.brand,
            });

            var mode = state.search.sort === "relevant" ? "newest" : state.search.sort;
            var sorted = sortProducts(merged, mode);

            renderProductGrid(els.searchGrid, els.searchEmpty, sorted, state.search.category === "all");

            if (els.searchTitle) {
                els.searchTitle.textContent = state.search.keyword ? "Kết quả tìm: " + state.search.keyword : "Tìm kiếm sản phẩm";
            }

            if (els.searchSummary) {
                var titleKeyword = state.search.keyword ? '"' + state.search.keyword + '"' : "toàn bộ sản phẩm";
                els.searchSummary.textContent =
                    sorted.length +
                    " sản phẩm phù hợp với " +
                    titleKeyword +
                    " trong danh mục " +
                    CATEGORY_LABELS[state.search.category].toLowerCase() +
                    ".";
            }

            await logCustomerEvent("search", {
                product_type: state.search.category !== "all" ? state.search.category : "",
                query_text: state.search.keyword,
                meta: {
                    category: state.search.category,
                    sort: state.search.sort,
                    result_count: sorted.length,
                },
            });

            // Show AI recommendations in the aside panel
            var cid = getSessionCustomerId();
            if (cid) {
                var aiRecs = await fetchAIRecommendations(cid);
                renderAIRecommendations(
                    document.getElementById("aiRecsPanel"),
                    document.getElementById("aiRecsGrid"),
                    aiRecs
                );
            }
        } catch (error) {
            renderProductGrid(els.searchGrid, els.searchEmpty, [], false);
            showToast(error.message || "Không thể tải kết quả tìm kiếm.", false);
        }
    }

    function renderCart(items) {
        if (!els.cartList) {
            return;
        }

        if (!items.length) {
            els.cartList.innerHTML = "";
            showElement(els.cartEmpty, true);
            showElement(els.cartSummaryBar, false);
            updateCartSummary(0, 0);
            return;
        }

        showElement(els.cartEmpty, false);
        showElement(els.cartSummaryBar, true);

        var subtotal = 0;
        var totalQty = 0;

        els.cartList.innerHTML = items
            .map(function (item) {
                var quantity = toNumber(item.quantity);
                var unitPrice = toNumber(item.unit_price);
                subtotal += quantity * unitPrice;
                totalQty += quantity;

                return (
                    '<article class="cart-item" data-item-id="' +
                    escapeHtml(item.id) +
                    '" data-quantity="' +
                    escapeHtml(quantity) +
                    '">' +
                    '<div class="cart-copy">' +
                    '<p class="cart-type">' +
                    escapeHtml(TYPE_LABELS[item.product_type] || item.product_type || "Sản phẩm") +
                    "</p>" +
                    '<h3 class="cart-name">' +
                    escapeHtml(item.product_name || "Sản phẩm chưa đặt tên") +
                    "</h3>" +
                    '<p class="cart-meta">Thương hiệu: ' +
                    escapeHtml(item.brand || "Không rõ") +
                    "</p>" +
                    '<p class="cart-price">' +
                    escapeHtml(formatCurrency(unitPrice)) +
                    "</p>" +
                    "</div>" +
                    '<div class="cart-control">' +
                    '<div class="qty-actions">' +
                    '<button class="qty-btn js-cart-minus" type="button">-</button>' +
                    '<span class="qty-value">' +
                    escapeHtml(quantity) +
                    "</span>" +
                    '<button class="qty-btn js-cart-plus" type="button">+</button>' +
                    "</div>" +
                    '<button class="remove-btn js-cart-remove" type="button">Xóa</button>' +
                    "</div>" +
                    "</article>"
                );
            })
            .join("");

        updateCartSummary(subtotal, totalQty);
    }

    async function loadCartPage() {
        if (!els.cartAuthGate || !els.cartContent) {
            return;
        }

        var session = readSession();
        if (!session || !session.id) {
            showElement(els.cartAuthGate, true);
            showElement(els.cartContent, false);
            showElement(els.cartSummaryBar, false);
            renderLatestPayment([]);
            renderLatestShipment([]);
            setCheckoutNotice("", true);
            if (els.cartCustomerLabel) {
                els.cartCustomerLabel.textContent = "Đăng nhập để xem giỏ hàng.";
            }
            return;
        }

        showElement(els.cartAuthGate, false);
        showElement(els.cartContent, true);

        if (els.cartCustomerLabel) {
            els.cartCustomerLabel.textContent = "Giỏ hàng của " + (session.full_name || session.email || "khách hàng") + ".";
        }

        try {
            var results = await Promise.allSettled([
                requestJson("/api/cart/?customer_id=" + encodeURIComponent(session.id)),
                fetchCustomerProfile(session.id),
                requestJson("/api/payments/?customer_id=" + encodeURIComponent(session.id) + "&limit=1"),
                requestJson("/api/shipments/?customer_id=" + encodeURIComponent(session.id) + "&limit=1"),
            ]);

            var cart = results[0].status === "fulfilled" ? normalizeObject(results[0].value) || {} : {};
            var items = Array.isArray(cart.items) ? cart.items : [];
            renderCart(items);

            if (results[1].status === "fulfilled") {
                populateCheckoutForm(results[1].value);
            }

            renderLatestPayment(results[2].status === "fulfilled" ? results[2].value : []);
            renderLatestShipment(results[3].status === "fulfilled" ? results[3].value : []);
        } catch (error) {
            renderCart([]);
            showToast(error.message || "Không thể tải giỏ hàng.", false);
        }
    }

    function buildCheckoutPayload(customerId) {
        var recipientName = els.checkoutRecipientName ? els.checkoutRecipientName.value.trim() : "";
        var phone = els.checkoutPhone ? els.checkoutPhone.value.trim() : "";
        var addressLine = els.checkoutAddressLine ? els.checkoutAddressLine.value.trim() : "";
        var city = els.checkoutCity ? els.checkoutCity.value.trim() : "";
        var district = els.checkoutDistrict ? els.checkoutDistrict.value.trim() : "";
        var shippingMethod = getShippingMethod();
        var needsDeliveryAddress = shippingMethod !== "pickup";

        if (!recipientName || !phone || (needsDeliveryAddress && (!addressLine || !city || !district))) {
            setCheckoutNotice("Vui lòng nhập đủ thông tin nhận hàng trước khi tiếp tục.", false);
            showToast("Vui lòng nhập đủ thông tin nhận hàng trước khi tiếp tục.", false);
            return null;
        }

        return {
            customer_id: customerId,
            recipient_name: recipientName,
            phone: phone,
            address_line: shippingMethod === "pickup" ? "Nhận tại cửa hàng dkstore" : addressLine,
            district: shippingMethod === "pickup" ? "" : district,
            city: shippingMethod === "pickup" ? "" : city,
            notes: els.checkoutNotes ? els.checkoutNotes.value.trim() : "",
            payment_method: getSelectedPaymentMethod(),
            shipping_method: shippingMethod,
        };
    }

    async function handleCheckout() {
        var session = readSession();
        if (!session || !session.id) {
            showToast("Vui lòng đăng nhập trước khi thanh toán.", false);
            openAuthModal("login");
            return;
        }

        if (!state.cartSummary.quantity) {
            showToast("Giỏ hàng đang trống.", false);
            return;
        }

        var payload = buildCheckoutPayload(session.id);
        if (!payload) {
            return;
        }

        try {
            setCheckoutBusy(true);
            setCheckoutNotice("Đang xử lý thanh toán và vận chuyển...", true);
            var response = await requestJson("/api/checkout/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            var data = normalizeObject(response) || {};
            var order = data.order || {};
            var payment = data.payment || {};
            var shipment = data.shipment || {};
            var summary = data.summary || {};

            await loadCartPage();
            await refreshCartBadge();

            renderLatestPayment({ data: [payment] });
            renderLatestShipment({ data: [shipment] });
            setCheckoutNotice(
                "Đơn #" + (order.id || "--") +
                " đã tạo thành công. Payment " + (payment.status || "--") +
                ", mã vận đơn " + (shipment.tracking_code || "--") + ", tổng thanh toán " + formatCurrency(summary.grand_total || 0) + ".",
                true
            );
            showToast("Đặt hàng thành công.", true);
        } catch (error) {
            setCheckoutNotice(error.message || "Checkout thất bại.", false);
            showToast(error.message || "Checkout thất bại.", false);
        } finally {
            setCheckoutBusy(false);
        }
    }

    async function updateCartItem(itemId, quantity) {
        var session = readSession();
        var cid = session ? session.id : 0;
        await requestJson("/api/cart/item/" + encodeURIComponent(itemId) + "/?customer_id=" + encodeURIComponent(cid), {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ quantity: quantity }),
        });
    }

    async function removeCartItem(itemId) {
        var session = readSession();
        var cid = session ? session.id : 0;
        await requestJson("/api/cart/item/" + encodeURIComponent(itemId) + "/?customer_id=" + encodeURIComponent(cid), {
            method: "DELETE",
        });
    }

    function renderVariantButtons(detail) {
        if (!els.detailVariantRow) {
            return;
        }

        var d = (detail.details && typeof detail.details === 'object') ? detail.details : detail;
        var variants = [];
        if (d.storage_gb) {
            variants.push(d.storage_gb + "GB");
        }
        if (d.ram_gb) {
            variants.push(d.ram_gb + "GB RAM");
        }
        if (d.size) {
            variants.push("Size " + d.size);
        }
        if (d.color) {
            variants.push(d.color);
        }

        if (!variants.length) {
            variants.push("Phiên bản mặc định");
        }

        els.detailVariantRow.innerHTML = variants
            .map(function (variant, index) {
                return '<button class="variant-btn ' + (index === 0 ? "active" : "") + '" type="button">' + escapeHtml(variant) + "</button>";
            })
            .join("");
    }

    function renderDetailSpecs(detail) {
        if (!els.detailSpecs) {
            return;
        }

        // Show fields from the nested `details` object, skip fields already shown in the UI
        var src = (detail.details && typeof detail.details === 'object') ? detail.details : detail;
        var skipKeys = { id: 1, name: 1, price: 1, stock: 1, stock_qty: 1, category: 1, image_url: 1 };

        var rows = Object.keys(src)
            .filter(function (key) { return !skipKeys[key]; })
            .map(function (key) {
                var raw = src[key];
                var value;
                if (raw === null || raw === undefined || raw === "") {
                    value = "--";
                } else if (typeof raw === 'object') {
                    value = JSON.stringify(raw);
                } else {
                    value = String(raw);
                }
                return (
                    '<div class="spec-item">' +
                    '<span class="spec-label">' + escapeHtml(toDisplayLabel(key)) + '</span>' +
                    '<span class="spec-value">' + escapeHtml(value) + '</span>' +
                    '</div>'
                );
            });

        els.detailSpecs.innerHTML = rows.length ? rows.join("") : '';
    }

    function bindDetailEvents() {
        if (!els.detailThumbs || !els.detailMainImage) {
            return;
        }

        els.detailThumbs.addEventListener("click", function (event) {
            var thumb = event.target.closest(".thumb-btn");
            if (!thumb) {
                return;
            }

            var nextImage = thumb.dataset.image || "";
            if (!nextImage) {
                return;
            }

            els.detailMainImage.src = nextImage;

            var buttons = els.detailThumbs.querySelectorAll(".thumb-btn");
            Array.prototype.forEach.call(buttons, function (btn) {
                btn.classList.toggle("active", btn === thumb);
            });
        });
    }

    async function loadDetailPage() {
        if (!els.detailRoot) {
            return;
        }

        var domain = els.detailRoot.dataset.domain;
        var productId = els.detailRoot.dataset.productId;

        if (!domain || !productId) {
            showElement(els.detailRoot, false);
            showElement(els.detailNotFound, true);
            return;
        }

        try {
            var detail = await fetchProductDetail(domain, productId);
            if (!detail || !detail.id) {
                throw new Error("Không tìm thấy sản phẩm");
            }

            var d = (detail.details && typeof detail.details === 'object') ? detail.details : {};
            var brand = d.brand || detail.brand || "Không rõ";
            var stockQty = detail.stock != null ? detail.stock : (d.stock != null ? d.stock : "--");

            showElement(els.detailRoot, true);
            showElement(els.detailNotFound, false);

            if (els.detailName) {
                els.detailName.textContent = detail.name || "Sản phẩm chưa đặt tên";
            }
            if (els.detailBrand) {
                els.detailBrand.textContent = "Thương hiệu: " + brand;
            }
            if (els.detailPrice) {
                els.detailPrice.textContent = formatCurrency(detail.price);
            }
            if (els.detailStatus) {
                var statusText = detail.status || (stockQty > 0 ? "Còn hàng" : "Hết hàng");
                els.detailStatus.textContent = "Trạng thái: " + statusText;
            }
            if (els.detailDescription) {
                els.detailDescription.textContent = detail.description || d.description || "Chưa có mô tả chi tiết cho sản phẩm này.";
            }
            if (els.detailMetaStock) {
                els.detailMetaStock.textContent = String(stockQty);
            }
            if (els.detailMetaCreated) {
                els.detailMetaCreated.textContent = formatDateTime(detail.created_at);
            }
            if (els.detailMetaUpdated) {
                els.detailMetaUpdated.textContent = formatDateTime(detail.updated_at);
            }

            var imageUrl = detail.image_url || d.image_url || "";
            if (imageUrl && els.detailMainImage && els.detailImageFallback) {
                els.detailMainImage.src = imageUrl;
                els.detailMainImage.classList.remove("hidden");
                els.detailImageFallback.classList.add("hidden");
            } else if (els.detailMainImage && els.detailImageFallback) {
                els.detailMainImage.classList.add("hidden");
                els.detailImageFallback.classList.remove("hidden");
                els.detailImageFallback.textContent = brand.slice(0, 2).toUpperCase();
            }

            if (els.detailThumbs) {
                if (imageUrl) {
                    var thumbs = [imageUrl, imageUrl, imageUrl, imageUrl];
                    els.detailThumbs.innerHTML = thumbs
                        .map(function (img, index) {
                            return '<button type="button" class="thumb-btn ' + (index === 0 ? "active" : "") + '" data-image="' + escapeHtml(img) + '"><img src="' + escapeHtml(img) + '" alt="Ảnh sản phẩm" /></button>';
                        })
                        .join("");
                } else {
                    els.detailThumbs.innerHTML = '<span class="soft-copy">Không có ảnh mô tả.</span>';
                }
            }

            renderVariantButtons(detail);
            renderDetailSpecs(detail);
            bindDetailEvents();

            if (els.detailAddCartBtn) {
                els.detailAddCartBtn.dataset.id = detail.id;
                els.detailAddCartBtn.dataset.name = detail.name || "";
                els.detailAddCartBtn.dataset.brand = detail.brand || "";
                els.detailAddCartBtn.dataset.price = toNumber(detail.price);
                els.detailAddCartBtn.dataset.domain = domain;
                els.detailAddCartBtn.dataset.type = detail.category || "unknown";
                els.detailAddCartBtn.classList.add("js-add-cart");
            }

            await logCustomerEvent("view", {
                product_type: detail.category || "",
                product_id: detail.id,
                unit_price: detail.price,
                meta: {
                    domain: domain,
                    brand: detail.brand || "",
                },
            });
        } catch (error) {
            showElement(els.detailRoot, false);
            showElement(els.detailNotFound, true);
            showToast(error.message || "Không thể tải chi tiết sản phẩm.", false);
        }
    }

    function bindGlobalEvents() {
        if (els.authActionBtn) {
            els.authActionBtn.addEventListener("click", function () {
                openAuthModal("login");
            });
        }

        if (els.logoutBtn) {
            els.logoutBtn.addEventListener("click", async function () {
                clearSession();
                state.pendingProduct = null;
                setSessionUi();
                await refreshCartBadge();
                showToast("Đã đăng xuất.", true);

                if (state.page === "cart") {
                    await loadCartPage();
                }
            });
        }

        if (els.authCloseBtn) {
            els.authCloseBtn.addEventListener("click", closeAuthModal);
        }

        if (els.authModal) {
            els.authModal.addEventListener("click", function (event) {
                if (event.target === els.authModal) {
                    closeAuthModal();
                }
            });
        }

        Array.prototype.forEach.call(els.authTabs || [], function (tabButton) {
            tabButton.addEventListener("click", function () {
                switchAuthTab(tabButton.dataset.authTab);
            });
        });

        if (els.loginForm) {
            els.loginForm.addEventListener("submit", handleLogin);
        }

        if (els.registerForm) {
            els.registerForm.addEventListener("submit", handleRegister);
        }

        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape") {
                closeAuthModal();
                closeOrdersDrawer();
            }
        });

        if (els.ordersBtn) {
            els.ordersBtn.addEventListener("click", openOrdersDrawer);
        }

        if (els.ordersCloseBtn) {
            els.ordersCloseBtn.addEventListener("click", closeOrdersDrawer);
        }

        if (els.ordersDrawer) {
            els.ordersDrawer.addEventListener("click", function (event) {
                if (event.target.classList.contains("orders-drawer-backdrop")) {
                    closeOrdersDrawer();
                }
            });
        }

        // accordion: toggle order item expand on order card click (event delegation)
        if (els.ordersList) {
            els.ordersList.addEventListener("click", function (e) {
                var btn = e.target.closest(".order-card-toggle");
                if (!btn) return;
                var card = btn.closest(".order-card");
                if (!card) return;
                var expand = card.querySelector(".order-items-expand");
                if (!expand) return;
                var isCollapsed = expand.classList.contains("order-items-collapsed");
                expand.classList.toggle("order-items-collapsed", !isCollapsed);
                btn.setAttribute("aria-expanded", String(isCollapsed));
                card.classList.toggle("order-card--open", isCollapsed);
            });
        }

        document.body.addEventListener("click", function (event) {
            var addBtn = event.target.closest(".js-add-cart");
            if (addBtn) {
                addProductToCart(hydrateProductFromButton(addBtn));
            }
        });
    }

    function bindDashboardEvents() {
        if (!els.dashboardSwitch) {
            return;
        }

        els.dashboardSwitch.addEventListener("click", function (event) {
            var button = event.target.closest(".segment-btn");
            if (!button) {
                return;
            }

            var category = button.dataset.category;
            if (!category || DOMAINS.indexOf(category) < 0) {
                return;
            }

            state.dashboardCategory = category;
            setDashboardSwitch(category);
            loadDashboardProducts();
        });
    }

    function bindSearchEvents() {
        if (els.searchCategoryChips) {
            els.searchCategoryChips.addEventListener("click", function (event) {
                var button = event.target.closest(".chip[data-category]");
                if (!button) {
                    return;
                }

                state.search.category = button.dataset.category;
                applySearchChipUi();
                syncSearchParamsToUrl();
                loadSearchProducts();
            });
        }

        if (els.searchSortChips) {
            els.searchSortChips.addEventListener("click", function (event) {
                var button = event.target.closest(".chip[data-sort]");
                if (!button) {
                    return;
                }

                state.search.sort = button.dataset.sort;
                applySearchChipUi();
                syncSearchParamsToUrl();
                loadSearchProducts();
            });
        }

        if (els.applyBrandFilterBtn) {
            els.applyBrandFilterBtn.addEventListener("click", function () {
                state.search.brand = (els.brandFilterInput ? els.brandFilterInput.value : "").trim();
                syncSearchParamsToUrl();
                loadSearchProducts();
            });
        }
    }

    function bindCartEvents() {
        if (els.cartAuthBtn) {
            els.cartAuthBtn.addEventListener("click", function () {
                openAuthModal("login");
            });
        }

        Array.prototype.forEach.call(els.deliveryModeInputs || [], function (input) {
            input.addEventListener("change", syncDeliveryModeUi);
        });

        if (els.shippingMethodSelect) {
            els.shippingMethodSelect.addEventListener("change", function () {
                updateCartSummary(state.cartSummary.subtotal, state.cartSummary.quantity);
            });
        }

        Array.prototype.forEach.call(els.paymentMethodInputs || [], function (input) {
            input.addEventListener("change", updateMethodCardUi);
        });

        if (els.checkoutBtn) {
            els.checkoutBtn.addEventListener("click", function () {
                if (!state.checkoutBusy) {
                    handleCheckout();
                }
            });
        }

        updateMethodCardUi();
        syncDeliveryModeUi();

        if (els.cartList) {
            els.cartList.addEventListener("click", async function (event) {
                var button = event.target.closest("button");
                if (!button) {
                    return;
                }

                var cartItem = button.closest(".cart-item");
                if (!cartItem) {
                    return;
                }

                var itemId = toNumber(cartItem.dataset.itemId);
                var quantity = toNumber(cartItem.dataset.quantity);
                if (!itemId || !quantity) {
                    return;
                }

                try {
                    if (button.classList.contains("js-cart-minus")) {
                        if (quantity <= 1) {
                            return;
                        }
                        await updateCartItem(itemId, quantity - 1);
                        await loadCartPage();
                        await refreshCartBadge();
                        return;
                    }

                    if (button.classList.contains("js-cart-plus")) {
                        await updateCartItem(itemId, quantity + 1);
                        await loadCartPage();
                        await refreshCartBadge();
                        return;
                    }

                    if (button.classList.contains("js-cart-remove")) {
                        await removeCartItem(itemId);
                        await loadCartPage();
                        await refreshCartBadge();
                    }
                } catch (error) {
                    showToast(error.message || "Thao tác giỏ hàng thất bại.", false);
                }
            });
        }
    }

    async function initPage() {
        bindElements();
        state.page = getPageKey();

        setSessionUi();
        bindGlobalEvents();
        await refreshCartBadge();

        if (state.page === "dashboard") {
            bindDashboardEvents();
            setDashboardSwitch(state.dashboardCategory);
            await loadDashboardProducts();
            return;
        }

        if (state.page === "search") {
            readSearchParams();
            bindSearchEvents();
            applySearchChipUi();
            await loadSearchProducts();
            return;
        }

        if (state.page === "cart") {
            bindCartEvents();
            await loadCartPage();
            return;
        }

        if (state.page === "detail") {
            await loadDetailPage();
        }
    }

    document.addEventListener("DOMContentLoaded", function () {
        initPage().catch(function () {
            showToast("Không thể khởi tạo trang khách hàng.", false);
        });
    });
})();




