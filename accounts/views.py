from django.shortcuts import render
from .serializers import RegisterUser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from rest_framework import viewsets, permissions
from .models import Profile
from .serializers import ProfileSerializer
from course.permission import IsOwnerOrAdmin 
# Create your views here.

class Register(CreateAPIView):
    serializer_class=RegisterUser
    permission_classes=[AllowAny]

class Logout(APIView):
    permission_classes=[IsAuthenticated]

    def post(self,request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"detail": "Logout successful"},
            )
        except Exception:
            return Response(
                {"detail": "Invalid token"},
            ) 
        


class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]

    def get_queryset(self):
        if self.action == 'list':
            return Profile.objects.filter(user=self.request.user)
        return Profile.objects.all()

    def perform_update(self, serializer):
        serializer.save(user=self.request.user)


