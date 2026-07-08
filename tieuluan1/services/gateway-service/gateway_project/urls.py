from django.urls import path, include

urlpatterns = [
    path('', include('gateway_app.urls')),
]
