from django.urls import path,include
from rest_framework_simplejwt.views import(
    TokenObtainPairView, TokenRefreshView
)
from .views import Register, Logout, ProfileViewSet
from rest_framework.routers import DefaultRouter
router = DefaultRouter()
router.register(r'profile', ProfileViewSet, basename='profile')

urlpatterns=[
    path('register', Register.as_view()),
    path('login', TokenObtainPairView.as_view()),
    path('token/refresh',TokenRefreshView.as_view()),
    path('logout', Logout.as_view()),
    path('', include(router.urls)),
]