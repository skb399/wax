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

    def test_invalid_quantities_are_rejected(self):
        """Test that invalid quantities cannot be added to the bag."""

        # Arrange: Get the URL for adding the record to the bag.
        url = reverse('add_to_bag', args=[self.record.id])

        # Loop through different types of invalid quantities:
        # zero, negative numbers, text and empty input.
        for quantity in [0, -1, 'abc', '']:

            # Use subTest to test each invalid quantity separately,
            # rather than stopping at the first failure.
            with self.subTest(quantity=quantity):

                # Act: Attempt to add the record using an invalid quantity.
                response = self.client.post(
                    url, {'quantity': quantity}
                )

                # Retrieve the shopping bag from the session.
                # Return an empty dictionary if the bag does not exist.
                bag = self.client.session.get('bag', {})

                # Assert: The customer should be redirected rather
                # than encountering a server error.
                self.assertEqual(response.status_code, 302)

                # Assert: The record should not have been added.
                self.assertNotIn(str(self.record.id), bag)

    def test_quantity_bigger_than_available_stock_is_rejected(self):
        """Test that customers cannot add more than available stock."""

        # Arrange: Generate the URL for adding the test record.
        # The record created in setUp has five copies in stock.
        url = reverse('add_to_bag', args=[self.record.id])

        # Act: Try to add six copies when only five are available.
        self.client.post(url, {'quantity': 6})

        # Get the current shopping bag from the session.
        bag = self.client.session.get('bag', {})

        # Assert: check that the record is not added because the
        # requested quantity is more than the available stock.
        self.assertNotIn(str(self.record.id), bag)


    def test_combined_quantity_cannot_be_more_than_available_stock(self):
        """Test that additional quantities cannot exceed stock."""

        # Arrange: Generate the URL for adding the test record.
        url = reverse('add_to_bag', args=[self.record.id])

        # Add three copies of the record to the shopping bag.
        self.client.post(url, {'quantity': 3})

        # Act: Try to add another three copies.
        # This would result in six copies when only five are available.
        self.client.post(url, {'quantity': 3})

        # Get the updated shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the original quantity of three remains
        # unchanged because the additional quantity is more than the available
        # stock, so it was not added to the bag.
        self.assertEqual(bag[str(self.record.id)], 3)

    def test_inactive_record_cannot_be_added_to_bag(self):
        """Test that inactive records cannot be added to the bag."""

        # Arrange: Set the test record as inactive before trying to add it to
        # the bag.
        self.record.is_active = False
        # and save the change to the test database.
        self.record.save()

        # Generate the URL for adding the now inactive record.
        url = reverse('add_to_bag', args=[self.record.id])

        # Act: Attempt to add one copy of the inactive record.
        response = self.client.post(url, {'quantity': 1})

        # Assert: The inactive record should be treated as
        # unavailable and return a 404 response.
        self.assertEqual(response.status_code, 404)

        # Get the shopping bag from the session.
        bag = self.client.session.get('bag', {})

        # Assert: Check that the inactive record has not been added to the bag.
        self.assertNotIn(str(self.record.id), bag)

    def test_nonexistent_record_cannot_be_added(self):
        """Test that adding a nonexistent record returns a 404."""

        # Arrange: Generate an Add to Bag URL using a record ID
        # that does not exist in the test database.
        url = reverse('add_to_bag', args=[456465456])

        # Act: Attempt to add one copy of the nonexistent record.
        response = self.client.post(url, {'quantity': 1})

        # Assert: The request should return a 404 response
        # because the requested record does not exist.
        self.assertEqual(response.status_code, 404)

        # Get the shopping bag from the session.
        bag = self.client.session.get('bag', {})

        # Assert: The nonexistent record ID should not be
        # stored in the shopping bag.
        self.assertNotIn('456465456', bag)

class TestAdjustBag(TestCase):
    """Test adjusting record quantities in the shopping bag."""

    def setUp(self):
        """Create a genre, record and shopping bag for testing."""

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

        # Add two copies of the record to the shopping bag.
        url = reverse('add_to_bag', args=[self.record.id])
        self.client.post(url, {'quantity': 2})

    def test_increase_record_quantity(self):
        """Test increasing the quantity of a record in the bag."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Increase the quantity from two to four.
        self.client.post(url, {'quantity': 4})

        # Get the updated shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the quantity has been replaced
        # with the requested quantity instead of being added to it like in
        # the add_to_bag view.
        self.assertEqual(bag[str(self.record.id)], 4)

    def test_decrease_record_quantity(self):
        """Test decreasing the quantity of a record in the bag."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Decrease the quantity from two to one.
        self.client.post(url, {'quantity': 1})

        # Get the updated shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the record quantity has been
        # reduced to one.
        self.assertEqual(bag[str(self.record.id)], 1)

    def test_zero_quantity_removes_record(self):
        """Test that setting the quantity to zero removes the record."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Set the record quantity to zero.
        self.client.post(url, {'quantity': 0})

        # Get the updated shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the record has been removed
        # from the shopping bag.
        self.assertNotIn(str(self.record.id), bag)

    def test_removing_record_does_not_affect_other_records(self):
        """Test that other records remain when a record is removed."""

        # Arrange: Create a second record for testing.
        second_record = Record.objects.create(
            title='Waveform Transmission',
            artist='Jeff Mills',
            slug='waveform-transmission',
            genre=self.genre,
            price=20.00,
            stock=5,
            is_active=True
        )

        # Add three copies of the second record to the bag.
        add_url = reverse('add_to_bag', args=[second_record.id])
        self.client.post(add_url, {'quantity': 3})

        # Get the URL for adjusting the original record.
        adjust_url = reverse('adjust_bag', args=[self.record.id])

        # Act: Remove the original record by setting its quantity to zero.
        self.client.post(adjust_url, {'quantity': 0})

        # Get the updated shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the original record has been removed.
        self.assertNotIn(str(self.record.id), bag)

        # Assert: Check that the second record remains unchanged.
        self.assertEqual(bag[str(second_record.id)], 3)

    def test_invalid_adjusted_quantities_are_rejected(self):
        """Test that invalid quantities cannot update the bag."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Loop through different types of invalid quantities such as negative
        # numbers, non-numeric strings, and empty strings.
        for quantity in [-1, 'abc', '']:

            # Arrange: Set the initial quantity of the record to 2 in the bag.
            with self.subTest(quantity=quantity):

                # Act: Try to update the record using an invalid quantity.
                response = self.client.post(
                    url, {'quantity': quantity}
                )

                # Get the shopping bag from the session.
                bag = self.client.session['bag']

                # Assert: Check that the customer is redirected
                # rather than encountering a server error.
                self.assertEqual(response.status_code, 302)

                # Check that the original quantity is unchanged.
                self.assertEqual(bag[str(self.record.id)], 2)

    def test_missing_quantity_is_rejected(self):
        """Test that a missing quantity cannot update the bag."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Submit the request without a quantity.
        response = self.client.post(url, {})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the customer is redirected.
        self.assertEqual(response.status_code, 302)

        # Assert: Check that the original quantity remains unchanged in the
        # bag.
        self.assertEqual(bag[str(self.record.id)], 2)

    def test_adjusted_quantity_cannot_exceed_stock(self):
        """Test that adjusted quantities cannot exceed stock."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Try to update the quantity to six when only
        # five copies are available.
        response = self.client.post(url, {'quantity': 6})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the customer is redirected.
        self.assertEqual(response.status_code, 302)

        # Assert: Check that the original quantity remains unchanged in the
        # bag.
        self.assertEqual(bag[str(self.record.id)], 2)

    def test_adjusted_quantity_can_equal_stock(self):
        """Test that an adjusted quantity can be the same as available
        stock."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Update the quantity to five, matching available stock.
        self.client.post(url, {'quantity': 5})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the bag contains the requested quantity.
        self.assertEqual(bag[str(self.record.id)], 5)

    def test_inactive_record_cannot_be_adjusted(self):
        """Test that inactive records cannot be adjusted."""

        # Arrange: Set the existing record to inactive.
        self.record.is_active = False
        # Save the changes to the record to the database.
        self.record.save()

        # Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Try to adjust the quantity of the inactive record.
        response = self.client.post(url, {'quantity': 3})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the response returns a 404.
        self.assertEqual(response.status_code, 404)

        # Assert: Check that the original quantity remains unchanged.
        self.assertEqual(bag[str(self.record.id)], 2)

    def test_nonexistent_record_cannot_be_adjusted(self):
        """Test that nonexistent records cannot be adjusted."""

        # Arrange: Get the URL using a nonexistent record ID.
        record_id = 456465456
        url = reverse('adjust_bag', args=[record_id])

        # Act: Try to adjust the nonexistent record.
        response = self.client.post(url, {'quantity': 3})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the response returns a 404.
        self.assertEqual(response.status_code, 404)

        # Assert: Check that the record has not been added to the bag.
        self.assertNotIn(str(record_id), bag)

    def test_record_not_in_bag_cannot_be_adjusted(self):
        """Test that adjustment cannot add new records to the bag."""

        # Arrange: Create a second record for testing.
        second_record = Record.objects.create(
            title='Waveform Transmission',
            artist='Jeff Mills',
            slug='waveform-transmission',
            genre=self.genre,
            price=20.00,
            stock=5,
            is_active=True
        )

        # Get the URL for adjusting the second record.
        url = reverse('adjust_bag', args=[second_record.id])

        # Act: Try to adjust a record that is not in the bag.
        response = self.client.post(url, {'quantity': 3})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the customer is redirected. 302 code indicates a
        # redirect.
        self.assertEqual(response.status_code, 302)

        # Assert: Check that the second record has not been added.
        self.assertNotIn(str(second_record.id), bag)

        # Assert: Check that the original record remains unchanged.
        self.assertEqual(bag[str(self.record.id)], 2)

    def test_deleted_record_can_be_removed_from_bag(self):
        """Test that deleted records can be removed from the bag."""

        # Arrange: Store the record ID before deleting the record.
        record_id = self.record.id
        # Arrange: Delete the record from the database.
        self.record.delete()

        # Get the URL for adjusting the deleted record.
        url = reverse('adjust_bag', args=[record_id])

        # Act: Try to remove the deleted record from the bag.
        response = self.client.post(url, {'quantity': 0})

        # Get the shopping bag from the session.
        bag = self.client.session['bag']

        # Assert: Check that the customer is redirected.
        self.assertEqual(response.status_code, 302)

        # Assert: Check that the deleted record has been removed.
        self.assertNotIn(str(record_id), bag)


    def test_quantity_adjustment_displays_success_message(self):
        """Test that updating a quantity displays a success message."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Update the quantity and follow the redirect.
        response = self.client.post(
            # follow=True ensures that the client follows the redirect after
            # posting and retrieves the rendered shopping bag page, as django
            # usually returns 302 redirect after a successful POST. This allows
            # to test if the message is included in the rendered html page.
            url, {'quantity': 4}, follow=True
        )

        # Assert: Check that the success message is displayed.
        self.assertContains(
            response,
            'Underground Sounds quantity updated to 4.'
        )

    def test_record_removal_displays_success_message(self):
        """Test that removing a record displays a success message."""

        # Arrange: Get the URL for adjusting the record quantity.
        url = reverse('adjust_bag', args=[self.record.id])

        # Act: Remove the record and follow the redirect.
        response = self.client.post(
            url, {'quantity': 0}, follow=True
        )

        # Assert: Check that the success message is displayed.
        self.assertContains(
            response,
            'Record removed from the shopping bag.'
        )

    def test_removing_record_not_in_bag_displays_error(self):
        """Test that removing a record not in the bag displays an error."""

        # Arrange: Create a record that is not in the shopping bag.
        second_record = Record.objects.create(
            title='Waveform Transmission',
            artist='Jeff Mills',
            slug='waveform-transmission',
            genre=self.genre,
            price=20.00,
            stock=5,
            is_active=True
        )

        # Get the URL for adjusting the quantity of the second record.
        url = reverse('adjust_bag', args=[second_record.id])

        # Act: Attempt to remove the record and follow the redirect.
        response = self.client.post(
            url, {'quantity': 0}, follow=True
        )

        # Assert: Check that the correct error message is displayed.
        self.assertContains(
            response,
            'This record is not in your shopping bag.'
        )

        # Check that a misleading success message is not displayed.
        self.assertNotContains(
            response,
            'Record removed from the shopping bag.'
        )

        # Check that the existing record remains unchanged.
        self.assertEqual(
            self.client.session['bag'][str(self.record.id)], 2
        )