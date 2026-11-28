from django.test import TestCase
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from profiles.models import UserProfile

User = get_user_model()

class UserProfileModelTest(TestCase):
    """Tests for the UserProfile model."""

    def test_userprofile_string_representation(self):
        """Test that a user profile displays the associated username."""
        # Arrange: Create a user to associate with the profile.
        user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='testpassword'
        )
        # Act: Retrieve the profile associated with the created user.
        profile = user.userprofile
        # Assert: that the string representation of the profile matches the username.
        self.assertEqual(str(profile), 'testuser')

    def test_user_cannot_have_multiple_profiles(self):
        """Test that a user cannot have more than one profile."""
        # Arrange: Create a user to associate with the profile. Creating the
        # user will trigger the signal to automatically create a UserProfile.
        user = User.objects.create_user(
            username='testuser2',
            email='testuser2@example.com',
            password='testpassword'
        )
        # Act & Assert: Attempting to create a second profile for the same user
        # should raise an IntegrityError. This confirms the uniqueness
        # constraint on the user field of the UserProfile model which is
        # determined by the OneToOneField relationship.
        with self.assertRaises(IntegrityError):
            UserProfile.objects.create(user=user)

    def test_default_delivery_fields_are_empty(self):
        """Test that default delivery fields are initially empty."""
        # Arrange: Create a user to associate with the profile.
        user = User.objects.create_user(
            username='testuser3',
            email='testuser3@example.com',
            password='testpassword'
        )
        # Act: Retrieve the profile associated with the created user.
        profile = user.userprofile
        # Assert: Check that the default delivery fields are empty.
        self.assertEqual(profile.default_phone_number, '')
        self.assertEqual(profile.default_street_address1, '')
        self.assertEqual(profile.default_street_address2, '')
        self.assertEqual(profile.default_town_or_city, '')
        self.assertEqual(profile.default_county, '')
        self.assertEqual(profile.default_postcode, '')
        self.assertEqual(str(profile.default_country), '')

    def test_profile_deleted_when_user_deleted(self):
        """Test that deleting a user also deletes their profile."""
        # Arrange: Create a user and store their profile's primary key.
        user = User.objects.create_user(
            username='testuser4',
            email='testuser4@example.com',
            password='testpassword'
        )
        # Act: Store the primary key of the user's profile before
        # deleting the user.
        profile_pk = user.userprofile.pk

        # Act: Delete the user.
        user.delete()

        # Assert: Check that the associated profile no longer exists.
        self.assertFalse(
            UserProfile.objects.filter(pk=profile_pk).exists()
        )