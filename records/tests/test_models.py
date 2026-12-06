from django.test import TestCase
from records.models import Genre, Record
# Import IntegrityError to test database constraints.
from django.db import IntegrityError
from django.db.models import ProtectedError
# Import datetime to test the created_on field of records.
import datetime

#-----------------------------------------------------------------------------
# GENRE MODEL TESTS
#-----------------------------------------------------------------------------
class GenreModelTest(TestCase):
    """Tests for the Genre model."""

    def test_genre_string_representation(self):
        """Test that a genre displays its friendly name."""
        # Arrange: Create a genre instance with a name and friendly name.
        genre = Genre.objects.create(
            name='deep-house',
            friendly_name='Deep House'
        )
        # Act: Convert the genre instance to a string.
        # Assert: that the string representation matches the friendly name.
        self.assertEqual(str(genre), 'Deep House')

    def test_genre_name_must_be_unique(self):
        """Test that two genres cannot have the same name."""
        # Arrange: Create the first genre with a unique name.
        Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act & Assert: Attempt to create a second genre with the same name
        # should raise an IntegrityError.
        with self.assertRaises(IntegrityError):
            Genre.objects.create(
                name='techno',
                friendly_name='Techno Music'
            )

    def test_genre_friendly_name_must_be_unique(self):
        """Test that two genres cannot have the same friendly name."""
        # Arrange: Create the first genre with a unique friendly name.
        Genre.objects.create(
            name='deep-house',
            friendly_name='Deep House'
        )

        # Act & Assert: Attempt to create a second genre with the same
        # friendly name should raise an IntegrityError.
        with self.assertRaises(IntegrityError):
            Genre.objects.create(
                name='deep-house-2',
                friendly_name='Deep House'
            )

#-----------------------------------------------------------------------------
# RECORD MODEL TESTS
#-----------------------------------------------------------------------------
class RecordModelTest(TestCase):
    """Tests for the Record model."""

    def test_record_string_representation(self):
        """Test that a record displays its artist and title."""

        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='deep-house',
            friendly_name='Deep House'
        )

        # Act: Create a record associated with the genre.
        record = Record.objects.create(
            sku='WAX-0001',
            title='Atmosphere',
            slug='kerri-chandler-atmosphere',
            artist='Kerri Chandler',
            genre=genre,
            label='Madhouse Records',
            format='12-inch',
            description='Deep house vinyl record.',
            price='14.99',
            stock=5
        )

        # Assert: that the string representation of the record is correct.
        self.assertEqual(
            str(record),
            'Kerri Chandler - Atmosphere'
        )

    def test_record_default_values(self):
        """Test that new records have the correct default values."""

        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        # Act: Create a record without specifying stock or is_active.
        # This allows us to test the default values.
        record = Record.objects.create(
            sku='WAX-0002',
            title='Test Record',
            slug='test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='A test vinyl record.',
            price='12.99'
        )
        # Assert: that the default values for stock and is_active are correct.
        self.assertEqual(record.stock, 0)
        self.assertTrue(record.is_active)

    def test_record_sku_must_be_unique(self):
        """Test that two records cannot have the same SKU."""
        # This test creates two different records with the same SKU. Because
        # sku has unique=True, the database should reject the second record

        # Arrange: Create a genre to associate with the records.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create the first record with a specific SKU.
        Record.objects.create(
            sku='WAX-0001',
            title='First Record',
            slug='first-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='First test record.',
            price='14.99'
        )
        # Assert: that creating a second record with the same SKU raises an
        # IntegrityError.
        with self.assertRaises(IntegrityError):
            Record.objects.create(
                sku='WAX-0001',
                title='Second Record',
                slug='second-record',
                artist='Another Artist',
                genre=genre,
                label='Another Label',
                format='12-inch',
                description='Second test record.',
                price='16.99'
            )

    def test_record_slug_must_be_unique(self):
        """Test that two records cannot have the same slug."""
        # Arrange: Create a genre to associate with the records.
        genre = Genre.objects.create(
            name='house',
            friendly_name='House'
        )

        # Act: Create the first record with a specific slug.
        Record.objects.create(
            sku='WAX-0001',
            title='First Record',
            slug='duplicate-slug',
            artist='First Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='First test record.',
            price='14.99'
        )

        # Assert: that creating a second record with the same slug raises
        # an IntegrityError.
        with self.assertRaises(IntegrityError):
            Record.objects.create(
                sku='WAX-0002',
                title='Second Record',
                slug='duplicate-slug',
                artist='Second Artist',
                genre=genre,
                label='Test Label',
                format='12-inch',
                description='Second test record.',
                price='16.99'
            )
    def test_genre_cannot_be_deleted_if_associated_with_record(self):
        """Test that a genre cannot be deleted if it is associated with a
        record."""
        # Arrange: Create a genre and a record associated with it.
        genre = Genre.objects.create(
            name='deep-house',
            friendly_name='Deep House'
        )
        record = Record.objects.create(
            sku='WAX-0001',
            title='Atmosphere',
            slug='kerri-chandler-atmosphere',
            artist='Kerri Chandler',
            # Associate the record with the created genre.
            genre=genre,
            label='Madhouse Records',
            format='12-inch',
            description='Deep house vinyl record.',
            price='14.99',
            stock=5
        )

        # Act & Assert: Attempting to delete the genre should raise a
        # ProtectedError.
        with self.assertRaises(ProtectedError):
            genre.delete()


    def test_record_stock_cannot_be_negative(self):
        """Test that a record's stock cannot be negative."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='house',
            friendly_name='House'
        )

        # Act & Assert: Attempting to create a record with negative stock
        # should raise an IntegrityError.
        with self.assertRaises(IntegrityError):
            Record.objects.create(
                sku='WAX-0001',
                title='Negative Stock Record',
                slug='negative-stock-record',
                artist='Test Artist',
                genre=genre,
                label='Test Label',
                format='12-inch',
                description='Record with negative stock.',
                price='14.99',
                stock=-5
            )

    def test_record_created_on_is_automatically_set(self):
        """Test that the created_on field is automatically set when a record
        is created."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create a record.
        record = Record.objects.create(
            sku='WAX-0001',
            title='Automatic Date Record',
            slug='automatic-date-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test created_on field.',
            price='14.99',
            stock=5
        )

        # Assert: The created_on field should be automatically set.
        # Confirms that a timestamp has been assigned.
        self.assertIsNotNone(record.created_on)
        # Confirms that the value is a datetime object.
        self.assertIsInstance(record.created_on, datetime.datetime)

    def test_record_created_on_does_not_change_on_update(self):
        """Test that the created_on field does not change when a record is
        updated."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        # Arrange: Create a record to test the created_on field on update.
        record = Record.objects.create(
            sku='WAX-0002',
            title='Update Test Record',
            slug='update-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test created_on field on update.',
            price='14.99',
            stock=5
        )
        # Store the original created_on value for comparison after update.
        original_created_on = record.created_on

        # Act: Update the record.
        record.title = 'Updated Title'
        record.save()
        # Refresh the record from the database to get the latest values, rather
        # than relying on the values held in the python object memory.
        record.refresh_from_db()

        # Assert: The created_on field should be equal to the original value
        # after the update.
        self.assertEqual(record.created_on, original_created_on)

    def test_sku_is_generated_automatically(self):
        """Test that the SKU is generated automatically if not provided."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create a record without specifying the SKU.
        record = Record.objects.create(
            title='Automatic SKU Record',
            slug='automatic-sku-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test automatic SKU generation.',
            price='14.99',
            stock=5
        )

        # Assert: Check that the SKU contains a value, rejecting both None
        # and an empty string
        self.assertTrue(record.sku)

    def test_generated_sku_format(self):
        """Test that the automatically generated SKU follows the expected format."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create a record without specifying the SKU.
        record = Record.objects.create(
            title='Format Test Record',
            slug='format-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test SKU format.',
            price='14.99',
            stock=5
        )

        # Assert: The SKU should start with 'WAX-' and be followed by 12
        # hexadecimal characters.
        self.assertRegex(record.sku, r'^WAX-[0-9A-F]{12}$')

    def test_generated_skus_are_different(self):
        """Test that automatically generated SKUs are different."""
        # Arrange: Create a genre to associate with the records.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create two records without specifying the SKU.
        record1 = Record.objects.create(
            title='Record 1',
            slug='record-1',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='First record to test SKU uniqueness.',
            price='14.99',
            stock=5
        )

        record2 = Record.objects.create(
            title='Record 2',
            slug='record-2',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Second record to test SKU uniqueness.',
            price='14.99',
            stock=5
        )

        # Assert: The SKUs of the two records should be different.
        self.assertNotEqual(record1.sku, record2.sku)

    def test_sku_is_unchanged_on_update(self):
        """Test that the SKU remains unchanged when a record is updated."""
        # Arrange: Create a genre and a record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        record = Record.objects.create(
            title='Update Test Record',
            slug='update-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test SKU immutability.',
            price='14.99',
            stock=5
        )
        original_sku = record.sku

        # Act: Update the record's price and save.
        record.price = '19.99'
        record.save()
        # Refresh the record instance from the database to get
        # the latest values, instead of using the cached instance.
        record.refresh_from_db()

        # Assert: The SKU should remain unchanged.
        self.assertEqual(record.sku, original_sku)

    def test_tracklist_is_saved(self):
        """
        Test that a multiline tracklist is saved correctly.
        """
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )
        # Define a multiline tracklist for the record. Using \n to separate
        # tracks to test that breaklines are preserved.
        tracklist = "Track 1\nTrack 2\nTrack 3"

        # Act: Create a record with the tracklist.
        record = Record.objects.create(
            title='Tracklist Test Record',
            slug='tracklist-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test tracklist saving.',
            price='14.99',
            stock=5,
            tracklist=tracklist
        )

        # Refresh the record instance from the database to get the latest
        # values.
        record.refresh_from_db()

        # Assert: The tracklist should be saved correctly.
        self.assertEqual(record.tracklist, tracklist)

    def test_tracklist_is_optional(self):
        """Test that a record can be created without a tracklist."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Act: Create a record without a tracklist.
        record = Record.objects.create(
            title='Optional Tracklist Test Record',
            slug='optional-tracklist-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test optional tracklist.',
            price='14.99',
            stock=5
        )

        # Refresh the record instance from the database to get the latest values.
        record.refresh_from_db()

        # Assert: The tracklist should be empty.
        self.assertEqual(record.tracklist, '')

    def test_tracklist_can_be_updated(self):
        """Test that an existing tracklist can be updated."""
        # Arrange: Create a genre to associate with the record.
        genre = Genre.objects.create(
            name='techno',
            friendly_name='Techno'
        )

        # Create a record with an initial tracklist.
        record = Record.objects.create(
            title='Update Tracklist Test Record',
            slug='update-tracklist-test-record',
            artist='Test Artist',
            genre=genre,
            label='Test Label',
            format='12-inch',
            description='Record to test updating tracklist.',
            price='14.99',
            stock=5,
            tracklist="Initial Track 1\nInitial Track 2"
        )

        # Act: Update the tracklist and save.
        new_tracklist = "Updated Track 1\nUpdated Track 2\nUpdated Track 3"
        record.tracklist = new_tracklist
        # Save the updated record to the database.
        record.save()
        # Refresh the record instance from the database to get the latest
        # values.
        record.refresh_from_db()

        # Assert: The tracklist should be updated correctly.
        self.assertEqual(record.tracklist, new_tracklist)