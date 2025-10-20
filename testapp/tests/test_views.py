from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import time

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.client.force_authenticate(user=self.user)  # Authenticate the user

    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        
    def test_post_endpoint_add(self):
        data = {'operation': 'add', 'num1': 10, 'num2': 20}
        start_time = time.time()
        response = self.client.post(self.calculate_url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 30.0)
        self.assertLess(response_time, 1)  # Check performance budget
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_multiply(self):
        data = {'operation': 'multiply', 'num1': 5, 'num2': 7}
        start_time = time.time()
        response = self.client.post(self.calculate_url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 35.0)
        self.assertLess(response_time, 1)  # Check performance budget
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_endpoint_division_by_zero(self):
        data = {'operation': 'divide', 'num1': 10, 'num2': 0}
        start_time = time.time()
        response = self.client.post(self.calculate_url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Division by zero is not allowed.", response.data['error'])
        self.assertLess(response_time, 1)  # Check performance budget
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_missing_parameters(self):
        data = {'operation': 'add', 'num1': 10}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Missing parameters.", response.data['error'])

    def test_post_endpoint_invalid_operation(self):
        data = {'operation': 'exponentiate', 'num1': 2, 'num2': 3}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid operation.", response.data['error'])

    def test_post_endpoint_clear(self):
        data = {'operation': 'clear'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertIn("Calculator cleared.", response.data['message'])
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_endpoint_request_timeout_exceeded(self):


        data = {'operation': 'add', 'num1': 10, 'num2': 20}


        start_time = time.time()
        response = self.client.post(self.calculate_url, data, format='json')
        end_time = time.time()
        response_time = end_time - start_time

        self.assertGreater(response_time, 1) # This confirms it would have timed out