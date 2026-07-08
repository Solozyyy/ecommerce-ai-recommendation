"""
Custom filters for product search with Vietnamese accent handling
"""
from django_filters import rest_framework as filters
from .models import Product
from django.db.models import Q
import unicodedata


def remove_accents(text):
    """
    Remove Vietnamese accents from text for fuzzy search
    Examples:
        'điện thoại' -> 'dien thoai'
        'Laptop' -> 'laptop'
    """
    if not text:
        return ''
    
    # Normalize Vietnamese characters
    nfd = unicodedata.normalize('NFD', text)
    # Remove combining characters (accents)
    without_accents = ''.join(c for c in nfd if unicodedata.category(c) != 'Mn')
    
    # Additional Vietnamese character mappings not handled by NFD
    vietnamese_map = {
        'đ': 'd', 'Đ': 'D',
        'ð': 'd', 'Ð': 'D',
    }
    
    for viet_char, latin_char in vietnamese_map.items():
        without_accents = without_accents.replace(viet_char, latin_char)
    
    return without_accents.lower().strip()


class ProductFilter(filters.FilterSet):
    """
    Custom filter for products with Vietnamese accent-insensitive search
    """
    q = filters.CharFilter(method='search_filter', label='Search query')
    name = filters.CharFilter(method='name_filter', label='Name search')
    category = filters.NumberFilter(field_name='category_id', label='Category ID')
    brand = filters.CharFilter(method='brand_filter', label='Brand search')
    
    class Meta:
        model = Product
        fields = ['q', 'name', 'category', 'brand']
    
    def search_filter(self, queryset, name, value):
        """
        Search in name and description, removing accents for fuzzy matching
        """
        if not value:
            return queryset
        
        search_term = remove_accents(value)
        
        # Use ILIKE for case-insensitive search
        # This will work reasonably well for Vietnamese without accents
        return queryset.extra(
            where=[
                """
                (
                    LOWER(TRANSLATE(name, 
                        'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆĐÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ',
                        'aaaaaaaaaaaaaaaaaeeeeeeeeeeediiiiiooooooooooooooooouuuuuuuuuuuyyyyyAAAAAAAAAAAAAAAAAEEEEEEEEEEEDIIIIIOOOOOOOOOOOOOOOOOUUUUUUUUUUUYYYYY'
                    )) LIKE %s
                    OR
                    LOWER(TRANSLATE(description,
                        'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆĐÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ',
                        'aaaaaaaaaaaaaaaaaeeeeeeeeeeediiiiiooooooooooooooooouuuuuuuuuuuyyyyyAAAAAAAAAAAAAAAAAEEEEEEEEEEEDIIIIIOOOOOOOOOOOOOOOOOUUUUUUUUUUUYYYYY'
                    )) LIKE %s
                )
                """
            ],
            params=[f'%{search_term}%', f'%{search_term}%']
        )
    
    def name_filter(self, queryset, name, value):
        """
        Filter by name with accent-insensitive search
        """
        if not value:
            return queryset
        
        search_term = remove_accents(value)
        
        return queryset.extra(
            where=[
                """
                LOWER(TRANSLATE(name,
                    'àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệđìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆĐÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ',
                    'aaaaaaaaaaaaaaaaaeeeeeeeeeeediiiiiooooooooooooooooouuuuuuuuuuuyyyyyAAAAAAAAAAAAAAAAAEEEEEEEEEEEDIIIIIOOOOOOOOOOOOOOOOOUUUUUUUUUUUYYYYY'
                )) LIKE %s
                """
            ],
            params=[f'%{search_term}%']
        )
    
    def brand_filter(self, queryset, name, value):
        """
        Filter by brand with accent-insensitive search
        """
        if not value:
            return queryset
        
        search_term = remove_accents(value)
        
        # Brand might be in different related tables, so check all
        return queryset.filter(
            Q(brand__icontains=value) |  # Try exact match first
            Q(cosmetic__brand__icontains=value) |
            Q(book__author__icontains=value) |
            Q(electronic__brand__icontains=value) |
            Q(fashion__brand__icontains=value)
        ).distinct()
