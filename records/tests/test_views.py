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

class TestRecordDetail(TestCase):
    """Tests for the record detail functionality."""

    def setUp(self):
        """Set up test data for the record detail tests."""

        self.genre = Genre.objects.create(
            name="test-genre",
            friendly_name="Test Genre"
        )

        self.active_record = Record.objects.create(
            title="Test Record",
            slug="test-artist-test-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=5,
            is_active=True
        )

        self.inactive_record = Record.objects.create(
            title="Inactive Record",
            slug="test-artist-inactive-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=5,
            is_active=False
        )

        self.out_of_stock_record = Record.objects.create(
            title="Out of Stock Record",
            slug="test-artist-out-of-stock-record",
            artist="Test Artist",
            genre=self.genre,
            price=10.00,
            stock=0,
            is_active=True
        )
    def test_record_detail_returns_200(self):
        """Test that the record detail view returns a 200 status code for
        an active record."""

        # Arrange: Get the URL for the record detail view.
        url = reverse('record_detail', args=[self.active_record.slug])

        # Act: Make a GET request to the record detail view.
        response = self.client.get(url)

        # Assert: The response should have a 200 status code.
        self.assertEqual(response.status_code, 200)

    def test_record_detail_invalid_slug_returns_404(self):
        """Test that the record detail view returns a 404 status code for
        an invalid slug."""

        # Arrange: Get the URL for the record detail view with an invalid slug.
        url = reverse('record_detail', args=['invalid-slug'])

        # Act: Make a GET request to the record detail view.
        response = self.client.get(url)

        # Assert: The response should have a 404 status code.
        self.assertEqual(response.status_code, 404)

    def test_inactive_record_returns_404(self):
        """Test that the record detail view returns a 404 status code for
        an inactive record."""

        # Arrange: Get the URL for the record detail view with an inactive record.
        url = reverse('record_detail', args=[self.inactive_record.slug])

        # Act: Make a GET request to the record detail view.
        response = self.client.get(url)

        # Assert: The response should have a 404 status code.
        self.assertEqual(response.status_code, 404)

    def test_record_detail_displays_in_stock(self):
        """Test that the record detail view displays the correct
        stock availability and quantity."""

        # Arrange: Get the URL for the record detail view with an active
        # record.
        url = reverse('record_detail', args=[self.active_record.slug])

        # Act: Make a GET request to the record detail view.
        response = self.client.get(url)

        # Assert: The response should display the correct stock quantity.
        self.assertContains(response, 'In stock: 5')

    def test_record_detail_displays_out_of_stock(self):
        """Test that the record detail view displays an out-of-stock
        message when the record is out of stock."""

        # Arrange: Get the URL for the record detail view with an out-of-stock
        # record.
        url = reverse('record_detail', args=[self.out_of_stock_record.slug])

        # Act: Make a GET request to the record detail view.
        response = self.client.get(url)

        # Assert: The response should contain the out-of-stock message.
        self.assertContains(response, 'Out of stock')

    def test_record_card_links_to_detail_page(self):
        """Test that the record card links to the correct record detail
        page."""

        # Arrange: Get the catalogue URL and expected detail URL.
        url = reverse('records')
        detail_url = reverse(
            'record_detail', args=[self.active_record.slug]
        )

        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)

        # Assert: The record card should link to the correct detail page.
        self.assertContains(response, f'href="{detail_url}"')

class TestRecordSearchAndFilter(TestCase):
    """Tests for catalogue search and genre filtering functionality."""

    def setUp(self):
        """Set up test data for search and filtering tests."""
        # Create techno genre for testing search and filtering.
        self.techno = Genre.objects.create(
            name="techno",
            friendly_name="Techno"
        )
        # Create a house genre for testing search and filtering.
        self.house = Genre.objects.create(
            name="house",
            friendly_name="House"
        )
        # Create a techno record for testing search and filtering.
        self.techno_record = Record.objects.create(
            title="Underground Sounds",
            slug="jeff-mills-underground-sounds",
            artist="Jeff Mills",
            genre=self.techno,
            price=15.00,
            stock=5,
            is_active=True
        )
        # Create a house record for testing search and filtering.
        self.house_record = Record.objects.create(
            title="Deep Grooves",
            slug="larry-heard-deep-grooves",
            artist="Larry Heard",
            genre=self.house,
            price=12.00,
            stock=5,
            is_active=True
        )

    def test_search_by_artist(self):
        """Test that searching by artist returns matching records."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for Jeff Mills.
        response = self.client.get(url, {'q': 'Jeff Mills'})

        # Assert: Only the matching record should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [self.techno_record])

    def test_search_by_title(self):
        """Test that searching by title returns matching records."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for "Deep Grooves".
        response = self.client.get(url, {'q': 'Deep Grooves'})

        # Assert: Only the matching record should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [self.house_record])

    def test_filter_by_genre(self):
        """Test that filtering by genre returns matching records."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Filter by techno genre.
        response = self.client.get(url, {'genre': 'techno'})

        # Assert: Only the matching record should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [self.techno_record])

    def test_search_is_case_insensitive_and_partial(self):
        """Test that searching supports case-insensitive partial matches."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search using a lowercase artist name that is lowercase and
        # incomplete artist name.
        response = self.client.get(url, {'q': 'mills'})

        # Assert: Only the matching record should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [self.techno_record])

    def test_search_strips_whitespace(self):
        """Test that surrounding whitespace is removed from search queries."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search with artist name surrounded by whitespace at beginning
        # and end.
        response = self.client.get(url, {'q': '  Jeff Mills  '})

        # Assert: Only the matching record should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [self.techno_record])

    def test_search_and_genre_filter_combined(self):
        """Test that search and genre filtering work together."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for a record within a different genre.
        response = self.client.get(
            url, {'q': 'Jeff Mills', 'genre': 'house'}
        )

        # Assert: No records should match both conditions.
        records = response.context['records']
        # Assert: The query should return an empty list since no record
        # matches both the search and genre filter.
        self.assertQuerySetEqual(records, [])

    def test_search_excludes_inactive_records(self):
        """Test that inactive records are excluded from search results."""

        # Arrange: Make the techno record inactive.
        self.techno_record.is_active = False
        # Save the change to the database.
        self.techno_record.save()
        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for the inactive record's artist.
        response = self.client.get(url, {'q': 'Jeff Mills'})

        # Assert: No records should be returned.
        records = response.context['records']
        self.assertQuerySetEqual(records, [])

    def test_search_displays_no_results_message(self):
        """Test that an unsuccessful search displays a no-results message."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for a record that does not exist.
        response = self.client.get(url, {'q': 'Nonexistent Record'})

        # Assert: The custom no-results message should be displayed.
        self.assertContains(response, "No matches for your query.")

    def test_catalogue_provides_genres_alphabetically(self):
        """Test that the catalogue provides genres in alphabetical order."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)

        # Assert: Genres should be ordered by friendly name.
        genres = response.context['genres']
        self.assertQuerySetEqual(
            genres, [self.house, self.techno]
        )

    def test_catalogue_displays_genre_options(self):
        """Test that the catalogue displays the available genre options."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)

        # Assert: The available genres should appear as dropdown options.
        self.assertContains(
            response,
            '<option value="techno">Techno</option>',
            # using html=True allows django to correctly match the HTML
            # content without worrying about whitespace or formatting.
            html=True
        )
        self.assertContains(
            response,
            '<option value="house">House</option>',
            html=True
        )

    def test_catalogue_retains_selected_genre(self):
        """Test that the selected genre is kept in the dropdown after
        filtering."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Filter the catalogue by techno.
        response = self.client.get(url, {'genre': 'techno'})

        # Assert: Techno should remain selected in the dropdown.
        self.assertContains(
            response,
            '<option value="techno" selected>Techno</option>',
            html=True
        )

    def test_catalogue_displays_search_input(self):
        """Test that the catalogue displays a search input."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Make a GET request to the catalogue view.
        response = self.client.get(url)

        # Assert: The search input should have the name attribute "q".
        # This ensures the search term can be submitted using the
        # query parameter expected by the catalogue view.
        self.assertContains(response, 'name="q"')

    def test_catalogue_keeps_search_query(self):
        """Test that the search query is kept after submission."""

        # Arrange: Get the catalogue URL.
        url = reverse('records')

        # Act: Search for records by Jeff Mills.
        response = self.client.get(url, {'q': 'Jeff Mills'})

        # Assert: The search input should keep the submitted query.
        self.assertContains(response, 'value="Jeff Mills"')