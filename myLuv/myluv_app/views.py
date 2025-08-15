from django.shortcuts import render, HttpResponse
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth import authenticate
from .serializers import *
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterUserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": "User Registered Successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        
class LoginView(APIView):
    def post(self, request):
        try:
            serializer = LoginUserSerializer(data=request.data)
            if serializer.is_valid():
                email = serializer.validated_data['email']
                password = serializer.validated_data['password']
                user = authenticate(email=email, password=password)
                if user:
                    tokens = get_tokens_for_user(user)
                    return Response({"success": {"message": "User Logged In Successfully", "user": user.id, "tokens": tokens}}, status=status.HTTP_200_OK)
                return Response({"error": {"message": "Data not found"}}, status=status.HTTP_401_UNAUTHORIZED)             

        except Exception as e:
            return Response({"error": {"message": str(e)}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.query_params.get("id")
        if not user_id:
            return Response({"error": {"message": "User ID is required in query params"}}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"error": {"message": "User not found"}}, status=status.HTTP_404_NOT_FOUND)

        serializer = UserProfileSerializer(user)
        return Response({"success": {"message": "Profile Data Fetched Successfully", "data": serializer.data}}, status=status.HTTP_200_OK)


    def put(self, request):
        user_id = request.data.get("id")
        if not user_id:
            return Response({"error": {"message": "User ID is required in body"}}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({"error": {"message": "User not found"}}, status=status.HTTP_404_NOT_FOUND)

        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"success": {"message": "Profile updated successfully"}}, status=status.HTTP_200_OK)
        return Response({"error": {"message": serializer.errors}}, status=status.HTTP_400_BAD_REQUEST)

