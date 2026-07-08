// Product field definitions by category
// Based on database models in product-service/products/models.py

const PRODUCT_FIELDS = {
    'electronics': {
        name: 'Electronics',
        categoryId: 1,
        typeSlug: 'electronic',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'model', label: 'Model', type: 'text', required: false },
            { name: 'warranty', label: 'Bảo hành (tháng)', type: 'number', required: false },
            { name: 'power', label: 'Công suất (VD: 65W)', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Bảo hành', 'Model']
    },

    'books': {
        name: 'Books',
        categoryId: 2,
        typeSlug: 'book',
        specificFields: [
            { name: 'author', label: 'Tác giả', type: 'text', required: false },
            { name: 'publisher', label: 'Nhà xuất bản', type: 'text', required: false },
            { name: 'isbn', label: 'ISBN', type: 'text', required: false, maxLength: 20 },
            { name: 'page', label: 'Số trang', type: 'number', required: false },
            { name: 'language', label: 'Ngôn ngữ', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Tác giả', 'Giá (VND)', 'Tồn kho', 'Nhà XB', 'Trang']
    },

    'cosmetics': {
        name: 'Cosmetics',
        categoryId: 3,
        typeSlug: 'cosmetic',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'skin_type', label: 'Loại da', type: 'text', required: false },
            { name: 'expiry_date', label: 'Ngày hết hạn', type: 'date', required: false },
            { name: 'origin', label: 'Xuất xứ', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Loại da', 'Xuất xứ']
    },

    'fashion': {
        name: 'Fashion',
        categoryId: 4,
        typeSlug: 'fashion',
        specificFields: [
            { name: 'size', label: 'Size', type: 'text', required: false, maxLength: 10 },
            { name: 'color', label: 'Màu sắc', type: 'text', required: false },
            { name: 'material', label: 'Chất liệu', type: 'text', required: false },
            { name: 'gender', label: 'Giới tính', type: 'select', required: false, options: ['Nam', 'Nữ', 'Unisex'] }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Size', 'Giá (VND)', 'Tồn kho', 'Màu', 'Chất liệu']
    },

    'home_kitchen': {
        name: 'Home & Kitchen',
        categoryId: 5,
        typeSlug: 'home_kitchen',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'material', label: 'Chất liệu', type: 'text', required: false },
            { name: 'capacity', label: 'Dung tích (VD: 1.8L)', type: 'text', required: false },
            { name: 'warranty', label: 'Bảo hành (tháng)', type: 'number', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Dung tích', 'BH']
    },

    'sports': {
        name: 'Sports',
        categoryId: 6,
        typeSlug: 'sports',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'size', label: 'Size', type: 'text', required: false },
            { name: 'weight', label: 'Trọng lượng', type: 'text', required: false },
            { name: 'sport_type', label: 'Loại thể thao', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Size', 'Loại']
    },

    'toys': {
        name: 'Toys',
        categoryId: 7,
        typeSlug: 'toys',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'age_range', label: 'Độ tuổi (VD: 3-5 years)', type: 'text', required: false },
            { name: 'material', label: 'Chất liệu', type: 'text', required: false },
            { name: 'player_count', label: 'Số người chơi', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Độ tuổi', 'Chất liệu']
    },

    'food': {
        name: 'Food',
        categoryId: 8,
        typeSlug: 'food',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'weight', label: 'Khối lượng (VD: 500g)', type: 'text', required: false },
            { name: 'expiry_date', label: 'Ngày hết hạn', type: 'date', required: false },
            { name: 'origin', label: 'Xuất xứ', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'KL', 'Xuất xứ']
    },

    'health_care': {
        name: 'Health Care',
        categoryId: 9,
        typeSlug: 'health_care',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'ingredient', label: 'Thành phần', type: 'textarea', required: false },
            { name: 'expiry_date', label: 'Ngày hết hạn', type: 'date', required: false },
            { name: 'usage', label: 'Cách dùng', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Cách dùng', 'HSD']
    },

    'office': {
        name: 'Office',
        categoryId: 10,
        typeSlug: 'office',
        specificFields: [
            { name: 'brand', label: 'Brand', type: 'text', required: false },
            { name: 'material', label: 'Chất liệu', type: 'text', required: false },
            { name: 'color', label: 'Màu sắc', type: 'text', required: false },
            { name: 'size', label: 'Kích thước', type: 'text', required: false }
        ],
        tableColumns: ['ID', 'Tên sản phẩm', 'Brand', 'Giá (VND)', 'Tồn kho', 'Màu', 'Size']
    }
};
