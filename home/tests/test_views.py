from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class TestHomeViews(TestCase):

    def test_homepage_returns_200(self):
        """Test that the homepage loads successfully."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))
        # Assert: Check that the response status code is 200.
        self.assertEqual(response.status_code, 200)

    def test_homepage_uses_correct_template(self):
        """Test that the homepage uses the correct template."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))
        # Assert: Check that the correct template is used.
        self.assertTemplateUsed(response, 'home/index.html')

    def test_homepage_displays_hero_heading(self):
        """Test that the homepage displays the hero heading."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))
        # Assert: Check that the hero heading is displayed.
        self.assertContains(response, 'Underground Electronic Music')

    def test_homepage_displays_browse_records_button(self):
        """Test that the homepage displays the browse records CTA."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))
        # Assert: Check that the browse records CTA is displayed.
        self.assertContains(response, 'Browse Records')


class TestNavigation(TestCase):

    def setUp(self):
        """Create a test user for navigation tests."""
        # Arrange: Create a test user.
        self.user = User.objects.create_user(
            username='testuser',
            password='TestPassword123!'
        )

    def test_unauthenticated_navigation(self):
        """Test navigation links for unauthenticated visitors."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that guest links are displayed
        # and authenticated links are hidden.
        self.assertContains(response, 'Log In')
        self.assertContains(response, 'Register')
        self.assertNotContains(response, 'Log Out')

    def test_authenticated_navigation(self):
        """Test navigation links for authenticated users."""
        # Arrange: Log in the test user.
        self.client.force_login(self.user)
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that authenticated links are displayed
        # and guest links are hidden.
        self.assertContains(response, 'Account')
        self.assertContains(response, 'Log Out')
        self.assertNotContains(response, 'Register')
        self.assertNotContains(response, 'Log In')