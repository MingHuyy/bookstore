from django.urls import path, include

urlpatterns = [
    path('api/categories/', include('catalog.urls')),
]
