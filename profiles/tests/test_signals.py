from django.test import TestCase
from django.contrib.auth import get_user_model
from profiles.models import UserProfile

User = get_user_model()


class UserProfileSignalTest(TestCase):
    """Tests for automatic user profile creation."""

    def test_profile_created_when_user_created(self):
        """Test that creating a user automatically creates a profile."""
        # Arrange & Act: Create a new user.
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='testpassword'
        )

        # Assert: Check that the associated profile exists.
        self.assertTrue(
            UserProfile.objects.filter(user=user).exists()
        )

    def test_updating_user_does_not_create_duplicate_profile(self):
        """Test that updating a user does not create another profile."""
        # Arrange: Create a new user.
        user = User.objects.create_user(
            username='testuser2',
            email='testuser2@example.com',
            password='testpassword'
        )
        # Act: Update the user's email.
        user.email = 'newemail@example.com'
        # When user.save() is called, Django sends another post_save signal.
        # However, because the user already exists, created is False,
        # so the profile creation code inside the if created block is skipped.
        user.save()

        # Assert: Check that only one profile exists for the user.
        self.assertEqual(UserProfile.objects.filter(user=user).count(), 1)