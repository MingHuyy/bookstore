from django.urls import path, include

urlpatterns = [
    path('api/managers/', include('managers.urls')),
]
