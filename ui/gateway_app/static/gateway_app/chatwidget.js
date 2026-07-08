(function () {
    "use strict";

    var state = {
        open: false,
        typing: false,
        messages: [],
        isConnected: false,
        pendingUserMessage: null,
        sessionId: null,
    };

    function qs(sel) {
        return document.querySelector(sel);
    }

    function $id(id) {
        return document.getElementById(id);
    }

    function createNode(tag, attrs) {
        var el = document.createElement(tag);
        if (attrs) {
            Object.keys(attrs).forEach(function (k) {
                if (k === "text") {
                    el.textContent = attrs[k];
                    return;
                }
                if (k === "html") {
                    el.innerHTML = attrs[k];
                    return;
                }
                el.setAttribute(k, attrs[k]);
            });
        }
        return el;
    }

    function openWidget() {
        var widget = qs('.chat-widget');
        if (!widget) {
            return;
        }
        widget.classList.remove('hidden');
        state.open = true;
    }

    function closeWidget() {
        var widget = qs('.chat-widget');
        if (!widget) {
            return;
        }
        widget.classList.add('hidden');
        state.open = false;
    }

    function toggleFabAndWidget() {
        var fab = qs('.chat-fab');
        var widget = qs('.chat-widget');
        if (!fab || !widget) {
            return;
        }

        if (widget.classList.contains('hidden')) {
            openWidget();
            fab.classList.add('hidden');
        } else {
            closeWidget();
            fab.classList.remove('hidden');
        }
    }

    function addMessage(message, from, products) {
        state.messages.push({ from: from || 'bot', text: message, ts: Date.now(), products: products || null });
        renderMessages();
    }

    function formatPrice(price) {
        return new Intl.NumberFormat('vi-VN', { style: 'currency', currency: 'VND' }).format(price);
    }

    function getCategorySlug(category) {
        var slugMap = {
            'Electronics': 'dien-tu',
            'Books': 'sach',
            'Cosmetics': 'my-pham',
            'Fashion': 'thoi-trang',
            'Home & Kitchen': 'nha-cua',
            'Sports': 'the-thao',
            'Toys': 'do-choi',
            'Food': 'thuc-pham',
            'Health Care': 'suc-khoe',
            'Office Supplies': 'van-phong'
        };
        return slugMap[category] || 'dien-tu';
    }

    function renderProductCard(product) {
        var card = createNode('div', { 'class': 'chat-product-card' });
        var categorySlug = getCategorySlug(product.category);
        var productUrl = '/customer-ui/product/' + categorySlug + '/' + product.product_id + '/';

        var img = createNode('div', { 'class': 'chat-product-img', 'text': product.category.substring(0, 2).toUpperCase() });
        var info = createNode('div', { 'class': 'chat-product-info' });
        var name = createNode('div', { 'class': 'chat-product-name', 'text': product.name });
        var price = createNode('div', { 'class': 'chat-product-price', 'text': formatPrice(product.price) });
        var btn = createNode('a', { 'class': 'chat-product-btn', 'href': productUrl, 'text': 'Xem chi tiết' });

        info.appendChild(name);
        info.appendChild(price);
        card.appendChild(img);
        card.appendChild(info);
        card.appendChild(btn);

        return card;
    }

    function renderMessages() {
        var list = qs('.chat-messages');
        if (!list) return;
        list.innerHTML = '';

        state.messages.forEach(function (m) {
            var row = createNode('div', { 'class': 'chat-msg ' + (m.from === 'user' ? 'user' : 'bot') });
            var sender = createNode('div', { 'class': 'chat-msg-sender', 'text': m.from === 'user' ? 'Bạn' : 'AI' });
            var bubble = createNode('div', { 'class': 'chat-bubble', 'text': m.text });
            var time = createNode('div', { 'class': 'chat-msg-time', 'text': new Date(m.ts).toLocaleTimeString() });

            row.appendChild(sender);
            row.appendChild(bubble);

            // Add product cards if available
            if (m.products && m.products.length > 0) {
                var productsContainer = createNode('div', { 'class': 'chat-products' });
                m.products.slice(0, 3).forEach(function (product) {
                    productsContainer.appendChild(renderProductCard(product));
                });
                row.appendChild(productsContainer);
            }

            row.appendChild(time);
            list.appendChild(row);
        });

        // scroll to bottom
        list.scrollTop = list.scrollHeight;
    }

    async function sendMessageToServer(text) {
        var input = qs('.chat-input-area input');
        if (!input) return;

        addMessage(text, 'user');
        input.value = '';
        state.typing = true;
        updateSendButton();

        try {
            var requestBody = { message: text };
            // Include session_id if we have one
            if (state.sessionId) {
                requestBody.session_id = state.sessionId;
            }

            var resp = await fetch('/api/ai/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(requestBody)
            });
            var payload = await resp.json();
            if (!resp.ok) throw new Error(payload.error || payload.message || 'Lỗi AI');

            // Store session_id from response
            if (payload.session_id) {
                state.sessionId = payload.session_id;
            }

            addMessage(payload.response || 'Xin lỗi, tôi không hiểu', 'bot', payload.products);
        } catch (err) {
            addMessage('Lỗi: ' + (err.message || 'Không thể kết nối'), 'bot');
        } finally {
            state.typing = false;
            updateSendButton();
        }
    }

    function updateSendButton() {
        var btn = qs('.chat-send-btn');
        if (!btn) return;
        btn.disabled = state.typing;
    }

    function handleSendClick() {
        var input = qs('.chat-input-area input');
        if (!input) return;
        var text = input.value.trim();
        if (!text) return;
        sendMessageToServer(text);
    }

    function handleKeydown(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            var input = qs('.chat-input-area input');
            if (document.activeElement === input) {
                e.preventDefault();
                handleSendClick();
            }
        }
    }

    function initChatWidget() {
        var fab = qs('.chat-fab');
        var toggle = qs('.chat-toggle');
        var sendBtn = qs('.chat-send-btn');
        var closeBtn = qs('#chatCloseBtn');  // Fixed: use ID instead of data-action

        if (fab) fab.addEventListener('click', toggleFabAndWidget);
        if (toggle) toggle.addEventListener('click', toggleFabAndWidget);
        if (sendBtn) sendBtn.addEventListener('click', handleSendClick);
        if (closeBtn) closeBtn.addEventListener('click', function () { closeWidget(); var fab = qs('.chat-fab'); if (fab) fab.classList.remove('hidden'); });

        document.addEventListener('keydown', handleKeydown);
    }

    document.addEventListener('DOMContentLoaded', function () {
        initChatWidget();
    });
})();
