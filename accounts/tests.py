from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from .models import User, EmailVerification, PasswordForget

# Create your tests here
class AccountsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.register_user = reverse("register_view")
        self.login_user = reverse("login_view")
        self.verify_otp = reverse("verify_otp")
        self.refresh_token = reverse("refresh_token")
        self.change_password = reverse("change_password")
        self.forgot_password = reverse("forgot_password")
        self.reset_password = reverse("reset_password")

        self.create_account = {
            "username" : "deeja",
            "first_name" : "khadija",
            "last_name" : "goni",
            "email" : "khadijaismail@gmail.com",
            "password" : "StrongPassword123",
        }
        self.user = User.objects.create(**self.create_account)
        self.user.set_password("StrongPassword123")
        self.user.is_verified = True
        self.user.save()
        EmailVerification.objects.create(user=self.user, otp='123456')
        PasswordForget.objects.create(user=self.user, otp="345678")
        
    def test_register_user(self):
        response = self.client.post(self.register_user, data={"username" : "maryam", "first_name" : "habiba", "last_name" : "kabir", "email":'habiba@gmail.com', "password" : "StrongPassword", "confirm_password" : "StrongPassword"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertTrue(data['message']['username'] == "maryam")

    def test_verify_otp_user(self):
        response = self.client.post(self.verify_otp, data={"email" : "khadijaismail@gmail.com", "otp" : "123456"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_verified)

    def test_incorrect_verfication(self):
        response = self.client.post(self.verify_otp, data={"email" : "khadijakabir@gmail.com", "otp" : "356789"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_incorrect_user_login(self):
        response = self.client.post(self.login_user, data={"email" : "khadijaismail@gmail.com", "password" : "StrongPass6789"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_login_user(self):
        response = self.client.post(self.login_user, data={"email" : "khadijaismail@gmail.com", "password" : "StrongPassword123"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.cookies["access"])
        self.assertTrue(response.cookies['refresh'])

    def test_change_password(self):
        self.client.force_authenticate(user=self.user)
        response= self.client.post(self.change_password, data={"old_password" : "StrongPassword123", "new_password" : "NewStrongPassword123"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(response.json()['message'], "Password Reset is successfull")
        self.assertTrue(self.user.check_password("NewStrongPassword123"))

    def test_forgot_password(self):
        response = self.client.post(self.forgot_password, data={"email" : "khadijaismail@gmail.com"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['message'], "Email Sent successfully")

    def test_forgot_password_incorrect(self):
        response = self.client.post(self.forgot_password, data={"email" : "ismail@gmail.com"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reset_password(self):
        response = self.client.post(self.reset_password, data={"email" : "khadijaismail@gmail.com", "otp" : "345678", "password" : "NewStrongPassword123"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['message'], "password reset successfull")
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewStrongPassword123"))