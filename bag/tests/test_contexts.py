from decimal import Decimal

from django.test import TestCase, RequestFactory

from records.models import Genre, Record
from bag.contexts import bag_contents


class TestBagContents(TestCase):
    """Test the shopping bag context processor."""

    def setUp(self):
        """Create records and a request for testing."""
        # Use Django's RequestFactory to test the shopping bag context
        # processor in isolation without relying on views or URL routing.
        self.factory = RequestFactory()

        # Create a request object using the factory.
        self.request = self.factory.get('/')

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
            price=Decimal('15.00'),
            stock=5,
            is_active=True
        )
        # Create a second record for testing.
        self.second_record = Record.objects.create(
            title='Waveform Transmission',
            artist='Jeff Mills',
            slug='waveform-transmission',
            genre=self.genre,
            price=Decimal('20.00'),
            stock=5,
            is_active=True
        )

    def test_empty_bag(self):
        """Test that an empty bag returns zero totals."""

        # Arrange: create an empty session.
        self.request.session = {}

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the bag is empty and totals are zero.
        self.assertEqual(context['bag_items'], [])
        self.assertEqual(context['record_count'], 0)
        self.assertEqual(context['total'], Decimal('0.00'))

    def test_bag_contains_single_record(self):
        """Test that a single record is returned correctly."""

        # Arrange: add one record to the session.
        self.request.session = {
            'bag': {str(self.record.id): 1}
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check the record, quantity and total.
        self.assertEqual(len(context['bag_items']), 1)
        # Check that the correct record is returned.
        self.assertEqual(
            context['bag_items'][0]['record'], self.record
        )
        # Check that the record count and total are correct.
        self.assertEqual(context['bag_items'][0]['quantity'], 1)
        self.assertEqual(context['record_count'], 1)
        self.assertEqual(context['total'], Decimal('15.00'))

    def test_multiple_copies_calculate_correct_subtotal(self):
        """Test the subtotal when multiple copies are added."""

        # Arrange: add three copies of the same record.
        self.request.session = {
            'bag': {str(self.record.id): 3}
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check the subtotal, record count and total.
        self.assertEqual(
            context['bag_items'][0]['subtotal'],
            Decimal('45.00')
        )
        self.assertEqual(context['record_count'], 3)
        self.assertEqual(context['total'], Decimal('45.00'))

    def test_multiple_records_calculate_correct_total(self):
        """Test the combined total of different records."""

        # Arrange: add two copies of the first record
        # and three copies of the second record.
        self.request.session = {
            'bag': {
                str(self.record.id): 2,
                str(self.second_record.id): 3
            }
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that there are two different records in the bag.
        self.assertEqual(len(context['bag_items']), 2)

        # Assert: check that the subtotal for each record is correct.
        self.assertEqual(
            context['bag_items'][0]['subtotal'], Decimal('30.00')
        )
        self.assertEqual(
            context['bag_items'][1]['subtotal'], Decimal('60.00')
        )

        # Assert: check that the total quantity and combined cost are correct.
        self.assertEqual(context['record_count'], 5)
        self.assertEqual(context['total'], Decimal('90.00'))

    def test_deleted_record_is_excluded_from_bag(self):
        """Test that deleted records are excluded from the bag."""

        # Arrange: add a record to the shopping bag session.
        self.request.session = {
            'bag': {str(self.record.id): 2}
        }

        # Delete the record from the database after it has
        # been added to the shopping bag.
        self.record.delete()

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the deleted record is excluded from the bag.
        self.assertEqual(context['bag_items'], [])
        # Assert: check that the total quantity is zero.
        self.assertEqual(context['record_count'], 0)
        # Assert: check that the total cost is zero.
        self.assertEqual(context['total'], Decimal('0.00'))

    def test_inactive_record_is_excluded_from_bag(self):
        """Test that inactive records are excluded from the bag."""

        # Arrange: add a record to the shopping bag session.
        self.request.session = {
            'bag': {str(self.record.id): 2}
        }

        # Set the record as inactive after it has been
        # added to the shopping bag.
        self.record.is_active = False
        # Save the updated record to the database.
        self.record.save()

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the inactive record is excluded
        self.assertEqual(context['bag_items'], [])
        # Assert: check that the total quantity is zero.
        self.assertEqual(context['record_count'], 0)
        # Assert: check that the total cost is zero.
        self.assertEqual(context['total'], Decimal('0.00'))

    def test_available_records_are_kept_in_bag(self):
        """Test that available records remain in the bag."""

        # Arrange: add two different records with different IDs and quantities
        # to the shopping bag.
        self.request.session = {
            'bag': {
                str(self.record.id): 2,
                str(self.second_record.id): 3
            }
        }

        # Delete the second record from the database.
        self.second_record.delete()

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the quantity of the remaining record is correct.
        self.assertEqual(context['bag_items'][0]['quantity'], 2)

        # Assert: check that the subtotal of the remaining record is correct.
        self.assertEqual(
            context['bag_items'][0]['subtotal'], Decimal('30.00')
        )

        # Assert: check that the total quantity of records in the bag is
        # correct.
        self.assertEqual(context['record_count'], 2)

        # Assert: check that the overall total is correct.
        self.assertEqual(context['total'], Decimal('30.00'))

    def test_empty_bag_has_no_delivery_charge(self):
        """Test that an empty shopping bag has no delivery charge."""

        # Arrange: create an empty shopping bag.
        self.request.session = {}

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that no delivery charge is applied.
        self.assertEqual(context['delivery'], Decimal('0.00'))

    def test_delivery_charge_below_threshold(self):
        """Test that delivery is charged on orders below £50."""

        # Arrange: add one record costing £15 to the shopping bag.
        self.request.session = {
            'bag': {str(self.record.id): 1}
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the correct delivery charge is applied.
        self.assertEqual(context['delivery'], Decimal('4.99'))

    def test_free_delivery_at_threshold(self):
        """Test that delivery is free when the bag total is £50."""

        # Arrange: add two £15 records and one £20 record
        # to the shopping bag, bringing the total to £50.
        self.request.session = {
            'bag': {
                str(self.record.id): 2,
                str(self.second_record.id): 1
            }
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that no delivery charge is applied.
        self.assertEqual(context['delivery'], Decimal('0.00'))

    def test_free_delivery_above_threshold(self):
        """Test that delivery is free on orders above £50."""

        # Arrange: add four copies of a £15 record to the
        # shopping bag, bringing the total to £60.
        self.request.session = {
            'bag': {str(self.record.id): 4}
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that no delivery charge is applied.
        self.assertEqual(context['delivery'], Decimal('0.00'))

    def test_grand_total_includes_delivery(self):
        """Test that the grand total includes the delivery charge."""

        # Arrange: add two copies of a £15 record to the
        # shopping bag, bringing the total to £30.
        self.request.session = {
            'bag': {str(self.record.id): 2}
        }

        # Act: get the shopping bag contents.
        context = bag_contents(self.request)

        # Assert: check that the grand total includes the £4.99
        # delivery charge.
        self.assertEqual(context['grand_total'], Decimal('34.99'))