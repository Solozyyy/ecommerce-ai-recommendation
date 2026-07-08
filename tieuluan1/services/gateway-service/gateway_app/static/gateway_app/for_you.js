(function () {
    "use strict";

    var SESSION_KEY = "customer_ui_session_v1";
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

    var els = {
        forYouTitle: document.getElementById("forYouTitle"),
        forYouSubtitle: document.getElementById("forYouSubtitle"),
        forYouLoading: document.getElementById("forYouLoading"),
        forYouContent: document.getElementById("forYouContent"),
        forYouGrid: document.getElementById("forYouGrid"),
        forYouEmpty: document.getElementById("forYouEmpty"),
        forYouGuestMessage: document.getElementById("forYouGuestMessage")
    };

    function readSession() {
        try {
            return JSON.parse(localStorage.getItem(SESSION_KEY) || "null");
        } catch (error) {
            return null;
        }
    }

    function toNumber(value) {
        var parsed = Number(value);
        return Number.isFinite(parsed) ? parsed : 0;
    }

    function formatCurrency(value) {
        var numeric = toNumber(value);
        return new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 0 }).format(numeric) + " ₫";
    }

    function escapeHtml(text) {
        var div = document.createElement("div");
        div.textContent = String(text);
        return div.innerHTML;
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

    function buildProductCard(product) {
        var name = escapeHtml(product.name || product.product_name || "Sản phẩm");
        var brand = escapeHtml(product.brand || product.brand_name || "");
        var price = toNumber(product.price || product.unit_price || 0);
        var stock = toNumber(product.stock_qty || product.stock || 0);
        var imageUrl = product.image_url || "";
        var catId = String(product.category_id || product.category || "1");
        var domain = CAT_ID_TO_DOMAIN[catId] || "Electronics";
        var productId = product.product_id || product.id;

        var brandInitials = brand ? brand.slice(0, 2).toUpperCase() : "DK";

        var imageContent = imageUrl
            ? '<img src="' + escapeHtml(imageUrl) + '" alt="' + name + '">'
            : '<div class="product-fallback">' + brandInitials + '</div>';

        var detailHref = "/customer-ui/product/" + encodeURIComponent(domain) + "/" + encodeURIComponent(productId) + "/";

        return (
            '<article class="product-card">' +
            '<div class="product-image-wrap">' + imageContent + '</div>' +
            '<p class="product-brand">' + brand + '</p>' +
            '<h3 class="product-name">' + name + '</h3>' +
            '<p class="product-price">' + formatCurrency(price) + '</p>' +
            '<p class="product-meta">Tồn kho: ' + stock + '</p>' +
            '<div class="card-actions">' +
            '  <a class="card-btn secondary" href="' + detailHref + '">Xem</a>' +
            '  <button class="card-btn primary js-add-cart" type="button" ' +
            '    data-id="' + productId + '" ' +
            '    data-name="' + escapeHtml(name) + '" ' +
            '    data-brand="' + escapeHtml(brand) + '" ' +
            '    data-price="' + price + '" ' +
            '    data-domain="' + escapeHtml(domain) + '" ' +
            '    data-type="' + catId + '">' +
            '    Thêm vào giỏ' +
            '  </button>' +
            '</div>' +
            '</article>'
        );
    }

    function showElement(element, visible) {
        if (!element) {
            return;
        }
        element.style.display = visible ? "" : "none";
    }

    function showLoading(show) {
        showElement(els.forYouLoading, show);
        showElement(els.forYouContent, !show);
    }

    function renderProducts(products) {
        if (!products || !products.length) {
            els.forYouGrid.innerHTML = "";
            els.forYouEmpty.classList.remove("hidden");
            return;
        }

        els.forYouEmpty.classList.add("hidden");
        els.forYouGrid.innerHTML = products.map(buildProductCard).join("");

        // Attach click handlers to "Add to Cart" buttons
        attachAddToCartHandlers();
    }

    function attachAddToCartHandlers() {
        var buttons = els.forYouGrid.querySelectorAll('.js-add-cart');
        Array.prototype.forEach.call(buttons, function (btn) {
            btn.addEventListener('click', handleAddToCart);
        });
    }

    function handleAddToCart(event) {
        var btn = event.currentTarget;
        var session = readSession();

        if (!session || !session.id) {
            alert("Vui lòng đăng nhập để thêm sản phẩm vào giỏ hàng");
            return;
        }

        var productId = btn.getAttribute('data-id');
        var productName = btn.getAttribute('data-name');

        btn.disabled = true;
        var originalText = btn.textContent;
        btn.textContent = "Đang thêm...";

        requestJson("/api/cart/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                customer_id: session.id,
                product_id: productId,
                quantity: 1
            })
        }).then(function () {
            btn.textContent = "Đã thêm! ✓";

            setTimeout(function () {
                btn.disabled = false;
                btn.textContent = originalText;
            }, 2000);

            // Update cart badge if available
            if (typeof updateCartBadge === 'function') {
                updateCartBadge();
            }
        }).catch(function (error) {
            btn.disabled = false;
            btn.textContent = originalText;
            alert("Không thể thêm vào giỏ hàng: " + error.message);
        });
    }

    async function loadRecommendations() {
        showLoading(true);

        var session = readSession();
        var customerId = session && session.id ? toNumber(session.id) : 0;

        try {
            // Call AI service recommendation endpoint
            var payload = await requestJson("/api/ai/recommend", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_id: customerId,
                    limit: 20
                })
            });

            showLoading(false);

            // Check if user is guest (customerId === 0)
            if (customerId === 0) {
                showElement(els.forYouGuestMessage, true);
                if (els.forYouSubtitle) {
                    els.forYouSubtitle.textContent = "Khám phá các sản phẩm phổ biến";
                }
            } else {
                showElement(els.forYouGuestMessage, false);
                if (els.forYouSubtitle) {
                    els.forYouSubtitle.textContent = "Những sản phẩm được chọn riêng cho bạn";
                }
            }

            // Extract products from response
            var products = [];
            if (Array.isArray(payload)) {
                products = payload;
            } else if (payload && Array.isArray(payload.recommendations)) {
                products = payload.recommendations;
            } else if (payload && Array.isArray(payload.products)) {
                products = payload.products;
            } else if (payload && payload.data && Array.isArray(payload.data)) {
                products = payload.data;
            }

            renderProducts(products);

        } catch (error) {
            console.error("Failed to load recommendations:", error);
            showLoading(false);
            showElement(els.forYouGuestMessage, false);

            // Show empty state with error
            els.forYouGrid.innerHTML = "";
            els.forYouEmpty.classList.remove("hidden");
            if (els.forYouEmpty) {
                els.forYouEmpty.textContent = "Không thể tải gợi ý sản phẩm. Vui lòng thử lại sau.";
            }
        }
    }

    // Initialize on page load
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", loadRecommendations);
    } else {
        loadRecommendations();
    }
})();
