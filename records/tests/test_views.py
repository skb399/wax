from django.test import TestCase
from django.urls import reverse
from records.models import Genre, Record


class TestRecordCatalogue(TestCase):
    """Tests for the record catalogue functionality."""

    def setUp(self):
        """Set up test data for the record catalogue tests."""

        # Create a genre for the test records.
        self.genre = Genre.objects.create(
            name="techno",
            friendly_name="Techno"
        )

        # Create an active record for the test.
        self.active_record = Record.objects.create(
            title="Active Record",
            slug="test-artist-active-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=5,
            is_active=True
        )

        # Create an inactive record for the test.
        self.inactive_record = Record.objects.create(
            title="Inactive Record",
            slug="test-artist-inactive-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=5,
            is_active=False
        )


    def test_catalogue_returns_200(self):
        """Test that the catalogue view returns a 200 status code."""
        # Arrange: Get the URL for the catalogue view.
        url = reverse('records')
        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)
        # Assert: The response status code should be 200.
        self.assertEqual(response.status_code, 200)

    def test_catalogue_includes_active_records(self):
        """Test that the catalogue view only shows active records."""
        # Arrange: Get the URL for the catalogue view.
        url = reverse('records')
        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)
        # Assert: The response should contain the active record title.
        self.assertContains(response, self.active_record.title)

    def test_catalogue_excludes_inactive_records(self):
        """Test that the catalogue view excludes inactive records."""
        # Arrange: Get the URL for the catalogue view.
        url = reverse('records')
        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)
        # Assert: The response should not contain the inactive record title.
        self.assertNotContains(response, self.inactive_record.title)

    def test_catalogue_orders_records_alphabetically(self):
        """Test that the catalogue view orders records alphabetically by
        artist and then by title."""
        # Arrange: Create another active record with a title that comes after
        # the existing one alphabetically.
        self.another_active_record = Record.objects.create(
                    title="Z Record",
                    slug="test-artist-another-active-record",
                    artist="Another Artist",
                    genre=self.genre,
                    price=10.00,
                    stock=5,
                    is_active=True
                )

        self.third_active_record = Record.objects.create(
            title="A New Record",
            slug="test-artist-a-new-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=5,
            is_active=True
            )
        # Arrange: Get the URL for the catalogue view.
        url = reverse('records')
        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)
        # Assert: Records are ordered alphabetically by artist,
        # then by title.
        records = response.context['records']

        self.assertEqual(records[0], self.another_active_record)
        self.assertEqual(records[1], self.third_active_record)
        self.assertEqual(records[2], self.active_record)

    def test_catalogue_displays_empty_state(self):
        """Test that the catalogue displays an empty state when no
        active records are available."""

        # Arrange: Deactivate the active record.
        self.active_record.is_active = False
        self.active_record.save()

        # Arrange: Get the URL for the catalogue view.
        url = reverse('records')

        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)

        # Assert: The response should contain the empty state message.
        self.assertContains(response, "No records available at the moment.")