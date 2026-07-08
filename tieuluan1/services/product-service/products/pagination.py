from rest_framework.pagination import PageNumberPagination


class CustomPageNumberPagination(PageNumberPagination):
    """
    Custom pagination that allows client to override page_size
    with query parameter ?page_size=X
    """
    page_size = 20  # Default
    page_size_query_param = 'page_size'  # Allow client to override
    max_page_size = 1000  # Maximum allowed
