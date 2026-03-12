from django.urls import path, include

urlpatterns = [
    path('api/recommendations/', include('recommendations.urls')),
]
