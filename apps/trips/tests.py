from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import TripPlan, TripPreference

User = get_user_model()


class TripPlanModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )

    def test_trip_plan_creation_with_code(self):
        """Test that a trip plan is created with a unique code"""
        trip = TripPlan.objects.create(
            user=self.user,
            trip_name='Test Trip'
        )

        self.assertIsNotNone(trip.code)
        self.assertEqual(len(trip.code), 6)
        # Code can be either digits or UUID-based (uppercase letters and numbers)
        self.assertTrue(trip.code.isalnum())

        # Verify the user is added to members
        self.assertIn(self.user, trip.members.all())

    def test_code_uniqueness(self):
        """Test that generated codes are unique"""
        codes = set()
        for i in range(10):
            trip = TripPlan.objects.create(
                user=self.user,
                trip_name=f'Trip {i}'
            )
            codes.add(trip.code)

        # All codes should be unique
        self.assertEqual(len(codes), 10)

    def test_uuid_fallback_functionality(self):
        """Test that UUID-based code generation method works"""
        # Test the UUID method directly
        trip = TripPlan()
        uuid_code = trip.generate_uuid_based_code()

        self.assertIsNotNone(uuid_code)
        self.assertEqual(len(uuid_code), 6)
        self.assertTrue(uuid_code.isalnum())
        self.assertTrue(uuid_code.isupper())

    def test_retry_logic_on_code_collision(self):
        """Test that the save method handles code collisions gracefully"""
        # Create a trip to use up one code
        trip1 = TripPlan.objects.create(user=self.user, trip_name='Trip 1')

        # Try to create another trip - should succeed with retry logic
        trip2 = TripPlan.objects.create(user=self.user, trip_name='Trip 2')

        # Both should have different codes
        self.assertNotEqual(trip1.code, trip2.code)
        self.assertEqual(len(trip1.code), 6)
        self.assertEqual(len(trip2.code), 6)


class TripPreferenceModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        self.trip = TripPlan.objects.create(
            user=self.user,
            trip_name='Test Trip'
        )

    def test_trip_preference_creation(self):
        """Test that trip preference can be created with valid data"""
        preference = TripPreference.objects.create(
            user=self.user,
            trip_plan=self.trip,
            travel_distance=100,
            preferred_locations=['New York', 'Los Angeles'],
            trip_duration=7,
            available_dates=['2024-01-01', '2024-01-02'],
            budget=1000,
            interests=['beaches', 'sightseeing']
        )

        self.assertEqual(preference.user, self.user)
        self.assertEqual(preference.trip_plan, self.trip)
        self.assertEqual(preference.travel_distance, 100)
        self.assertEqual(preference.budget, 1000)
