from .models import User, EmailVerification
from .serializers import RegistrationSerializer, ChangePasswordSerializer, ForgotPasswordSerializer, ResetPasswordSerializer, LoginSerializer, ViewUserSerializer, EmailTokenObtainPairSerializer
from rest_framework.views import APIView
from rest_framework import status
from rest_framework. response import Response
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from rest_framework_simplejwt.views import TokenRefreshView, TokenObtainPairView
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from .emails import send_verification_mail
from drf_spectacular.utils import extend_schema, OpenApiResponse

# create a class for user registration
class RegistrationView(APIView):
    permission_classes = [AllowAny]
    @extend_schema(
        request=RegistrationSerializer,
        responses={200: RegistrationSerializer},
        description="Register a user"
    )
    def post(self, request):
        data = request.data
        serializer = RegistrationSerializer(data=data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    user = serializer.save()
                    code = EmailVerification.objects.create(user=user)
                    send_verification_mail(user, code.otp)
                    return Response({"status" : "success", "message" : serializer.data}, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"status" : "error", "message" : str(e)})
        return Response({"status" : "error", "message" : serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

# allow only admins and authenticated users to view all users
class AllUserView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]
    def get(self, request):
        users = User.objects.all()
        serializer =ViewUserSerializer(users, many=True)
        return Response({"status" : "success", "message" : serializer.data}, status=status.HTTP_200_OK)

# show the data of the single user
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        serializer = ViewUserSerializer(user)
        return Response({"status" : "success", "message" : serializer.data}, status=status.HTTP_200_OK)

# create a class to verify the user otp 
class VerifyOTPView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        data = request.data 
        email = data.get('email')
        otp = data.get("otp")
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"status" : "error", "message" : "User does not exist"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            email_otp = EmailVerification.objects.get(user=user)
        except EmailVerification.DoesNotExist:
            return Response({"status" : "error", "message" : "Verification details not Found"}, status=status.HTTP_400_BAD_REQUEST)

        # check the time 
        if timezone.now() > email_otp.expires_at:
            return Response({"status" : "error", "message" : "OTP Expired"}, status=status.HTTP_400_BAD_REQUEST)
        # check if otp match
        if(str(otp) != str(email_otp.otp)):
            return Response({"status" : "error", "message" : "Wrong OTP Try again"}, status=status.HTTP_400_BAD_REQUEST)

        user.is_verified = True
        user.save()
        return Response({"status" : "success", "message" : "User verification is successful"}, status=status.HTTP_200_OK)    

#create the login view 
class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = EmailTokenObtainPairSerializer
    @extend_schema(
        summary='User Login',
        description="""
            Authenticate a user using email and password.
            Requirements:
            - User email must exist.
            - User must have verified their email.
            - On successful login, JWT access and refresh tokens are stored
            in secure HttpOnly cookies.
        """,
        responses={
            200: OpenApiResponse(
                "Login successful"
            ),
            400: OpenApiResponse(
                "User Email has not been verified"
            ),
            403:OpenApiResponse(
                "Invalid Email or Password"
            )
        },
    )
    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({"message" : "Invalid"}, status=status.HTTP_403_FORBIDDEN)
        user = serializer.validated_data['user']
        if not user.is_verified: 
            return Response({"message" :"You must be verfied first"}, status=status.HTTP_400_BAD_REQUEST)
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            access_token = response.data.get("access")
            refresh_token = response.data.get("refresh")
            response = Response({
                "message" : "Login Successful"
            }, status=status.HTTP_200_OK)

            response.set_cookie(
                key="access",
                value=access_token,
                httponly=True,
                secure=False,
                samesite='Lax'
            )
                    
            response.set_cookie(
                key="refresh",
                value=refresh_token,
                httponly=True,
                secure=False,
                samesite='Lax'
            )
            
            return response
        return Response({"message" : "Login Failed"}, status=status.HTTP_400_BAD_REQUEST)

# crete the refresh token view 
class RefreshTokenView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        refresh_token = request.COOKIES.get("refresh")
        if not refresh_token:
            return Response({"message" : "Refresh Token not found"}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = self.get_serializer(data={'refresh' : refresh_token})
        try:
            serializer.is_valid(raise_exception=True)
        except Exception:
            return Response({"message" : "Invalid Refresh Token"}, status=status.HTTP_401_UNAUTHORIZED)
        
        access_token = serializer.validated_data['access']
        response = Response({"message" : "Access token has been refreshed Successfully"}, status=status.HTTP_200_OK)

        response.set_cookie(
            key='access',
            value=access_token,
            httponly=True,
            secure=False,
            samesite="Lax"
        )
        return response

# create a class for password change
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        data = request.data
        serializer = ChangePasswordSerializer(data=data, context={"request":request})
        if serializer.is_valid():
            serializer.save()
            return Response({"status" : "success", "message" : "Password Reset is successfull"}, status=status.HTTP_200_OK)
        return Response({"status" : "error", "message": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


# create a class to get the otp for password
class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        data = request.data
        serializer = ForgotPasswordSerializer(data=data, context={"request" : request})
        if serializer.is_valid():
            serializer.save()
            return Response({"status" : "success", "message" : "Email Sent successfully"}, status=status.HTTP_200_OK)
        return Response({"status": "error", "message" : serializer.errors}, status=status.HTTP_400_BAD_REQUEST) 

# create a class to reset the password
class ResetPasswordView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        serializer= ResetPasswordSerializer(data=request.data, context={"request" : request})
        if serializer.is_valid():
            serializer.save()
            return Response({"status": "success", "message" : "password reset successfull"},status=status.HTTP_200_OK)
        return Response({"status" : "error", "message" : serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


# create the logout view 
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, *args, **kwargs):
        refresh_token = request.COOKIES.get("refresh")
        if not refresh_token:
            return Response({"message" : "You have to login first"}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return Response({"message" : "Error logging out try again"}, status=status.HTTP_400_BAD_REQUEST)
        
        response =  Response({'message' : "Logout Successful"}, status=status.HTTP_200_OK)
        response.delete_cookie('refresh', path='/', samesite='Lax')
        response.delete_cookie("access", path='/', samesite='Lax')

        return response