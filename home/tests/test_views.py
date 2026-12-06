from django.template import response
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from records.models import Genre, Record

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

class TestLatestArrivals(TestCase):
    """Tests for the Latest Arrivals homepage section."""

    def setUp(self):
        """Create test data for the Latest Arrivals tests."""
        # Arrange: Create a test genre for the record.
        self.genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        # Arrange: Create a test record for the Latest Arrivals section.
        self.record = Record.objects.create(
        title='Test Record',
        artist='Test Artist',
        genre=self.genre,
        price='19.99',
        is_active=True
        )

    def test_latest_arrivals_includes_active_records(self):
        """Test that the Latest Arrivals section includes active records."""
        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))
        # Assert: Check that the active record is included.
        self.assertIn(self.record, response.context['latest_records'])

    def test_latest_arrivals_excludes_inactive_records(self):
        """Test that the Latest Arrivals section excludes inactive records."""
        # Arrange: Mark the test record as inactive.
        self.record.is_active = False
        self.record.save()

        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that the inactive record is excluded.
        self.assertNotIn(self.record, response.context['latest_records'])

    def test_latest_arrivals_orders_records_by_creation_date(self):
        """Test that the Latest Arrivals section orders records by creation date."""
        # Arrange: Create a newer record.
        newer_record = Record.objects.create(
            title='Newer Record',
            slug='newer-artist-newer-record',
            artist='Newer Artist',
            genre=self.genre,
            price='9.99',
            is_active=True
        )

        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that the newest record appears first.
        latest_records = response.context['latest_records']
        self.assertEqual(latest_records[0], newer_record)
        self.assertEqual(latest_records[1], self.record)

    def test_latest_arrivals_limits_records_to_six(self):
        """Test that the Latest Arrivals section limits records to six."""
        # Arrange: Create additional records to exceed the limit of six.
        for i in range(6):
            Record.objects.create(
                title=f'Extra Record {i}',
                slug=f'extra-artist-extra-record-{i}',
                artist='Extra Artist',
                genre=self.genre,
                price='9.99',
                is_active=True
            )

        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that only six records are included.
        latest_records = response.context['latest_records']
        self.assertEqual(len(latest_records), 6)

    def test_latest_arrivals_displays_empty_state(self):
        """Test that the Latest Arrivals section displays an empty state when
        no records are available."""
        # Arrange: Delete all records.
        Record.objects.all().delete()

        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that the empty state message is displayed.
        self.assertContains(response, 'No new arrivals at the moment.')

    def test_latest_arrivals_displays_artwork_placeholder(self):
        """Test that the Latest Arrivals section displays an artwork
        placeholder when no artwork is available."""

        # Act: Make a GET request to the homepage URL.
        response = self.client.get(reverse('home'))

        # Assert: Check that the artwork placeholder is displayed.
        self.assertContains(response, 'No artwork available')