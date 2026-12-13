from django.test import TestCase
from django.urls import reverse

from records.models import Genre, Record


class TestAddToBag(TestCase):
    """Test adding records to the shopping bag."""

    def setUp(self):
        """Create a genre and record for testing."""
        # Create a genre for testing.
        self.genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        # Create a record for testing.
        self.record = Record.objects.create(
            title='Underground Sounds',
            artist='Jeff Mills',
            slug='jeff-mills-underground-sounds',
            genre=self.genre,
            price=15.00,
            stock=5,
            is_active=True
        )

    def test_add_record_to_empty_bag(self):
        """Test adding a record to an empty shopping bag."""

        # Arrange: Get the URL for adding the record to the bag.
        url = reverse('add_to_bag', args=[self.record.id])

        # Act: Add the record to the bag.
        self.client.post(url, {'quantity': 1})

        # Assert: Check that the record was added with the correct quantity.
        bag = self.client.session['bag']
        self.assertEqual(bag[str(self.record.id)], 1)

    def test_add_existing_record_increases_quantity(self):
        """Test that adding an existing record increases its quantity."""

        # Arrange: Get the URL for adding the record to the bag.
        url = reverse('add_to_bag', args=[self.record.id])

        # Act: Add the record to the bag twice with different quantities.
        self.client.post(url, {'quantity': 1})
        self.client.post(url, {'quantity': 2})

        # Assert: Check that the quantity of the existing record was updated
        # correctly.
        bag = self.client.session['bag']
        self.assertEqual(bag[str(self.record.id)], 3)