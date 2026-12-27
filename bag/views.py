from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from records.models import Record
from .utils import get_quantity

# Create your views here.

def view_bag(request):
    """Display the shopping bag page."""

    # Render the shopping bag page template.
    return render(request, 'bag/bag.html')

# require_POST decorator ensures that the bag can only be updated via POST
# requests.
@require_POST
def add_to_bag(request, record_id):
    """Add a specified quantity of a record to the shopping bag."""

    # Get the requested record from the database.
    # Return a 404 if the record does not exist or is inactive.
    record = get_object_or_404(
        Record, pk=record_id, is_active=True
    )

    # Get the submitted quantity and try to convert it to an integer.
    try:
        # Get the submitted quantity using the helper function.
        quantity = get_quantity(request)

        # If the quantity is invalid or missing, display an error message
        # and redirect the customer back to the shopping bag.
        if quantity is None:
            messages.error(request, 'Please enter a valid quantity.')
            return redirect('view_bag')

    # If the quantity is invalid (ValueError) or missing (TypeError), display
    # an error message
    except (ValueError, TypeError):
        messages.error(request, 'Please enter a valid quantity.')
        # and redirect the customer to the shopping bag.
        return redirect('view_bag')

    # Check that the customer is adding at least one copy.
    if quantity < 1:
        # Display an error message if the quantity is less than one.
        messages.error(request, 'Quantity must be at least one.')
        # Redirect the customer to the shopping bag page.
        return redirect('view_bag')

    # Get the existing shopping bag or create an empty dictionary.
    bag = request.session.get('bag', {})

    # Convert the record ID to a string to be used as a key in the session
    # dictionary.
    record_id = str(record_id)

    # Calculate the new quantity by adding the submitted quantity
    # to the quantity already in the bag, if there is one. If there is no
    # existing quantity, it defaults to zero.
    new_quantity = bag.get(record_id, 0) + quantity

    # If the new quantity exceeds the available stock, display an error message
    if new_quantity > record.stock:
        messages.error(
            request,
            'Sorry, we don\'t have that many copies available.'
        )
        # Redirect the customer to the shopping bag page without updating the
        # bag.
        return redirect('view_bag')

    # If the new quantity is valid, add the record to the bag or update its
    # existing quantity.
    bag[record_id] = new_quantity

    # Save the updated shopping bag to the session.
    request.session['bag'] = bag

    # If the quantity added is one, display a singular success message.
    if quantity == 1:
        messages.success(
            request,
            f'{record.title} added to the shopping bag.'
        )
    # Otherwise, display a plural success message.
    else:
        messages.success(
            request,
            f'{quantity} copies of {record.title} '
            'added to the shopping bag.'
        )

    # Redirect the customer to the shopping bag page after adding the record.
    return redirect('view_bag')

# require_POST decorator ensures that this view only handles POST requests.
@require_POST
# This view handles adjusting the quantity of a record in the shopping bag, and
# has been adapted from the add_to_bag view logic.
def adjust_bag(request, record_id):
    """Adjust the quantity of a record in the shopping bag."""

    # Try to convert the submitted quantity into an integer.
    try:
        # Get the submitted quantity using the helper function.
        quantity = get_quantity(request)

        # If the quantity is invalid or missing, display an error message
        # and redirect the customer back to the shopping bag.
        if quantity is None:
            messages.error(request, 'Please enter a valid quantity.')
            return redirect('view_bag')

    # If the quantity is invalid or missing,
    except (ValueError, TypeError):
        # display an error message
        messages.error(request, 'Please enter a valid quantity.')
        # redirect the customer back to the shopping bag page.
        return redirect('view_bag')

    # Check that the requested quantity is not negative (is less than zero).
    # If the quantity is negative,
    if quantity < 0:
        # display an error message,
        messages.error(request, 'Quantity cannot be negative.')
        # and redirect the customer back to the shopping bag page.
        return redirect('view_bag')

        # Get the existing shopping bag from the session.
    bag = request.session.get('bag', {})

    # Convert the record ID to a string for use as a session key.
    record_id = str(record_id)

    # If the requested quantity is zero,
    if quantity == 0:
        # then remove it from the shopping bag. .pop() is used to remove the
        # record corresponding to the record_id key if it exists. If the id
        # does not exist, python returns None, instead of raising an error.
        bag.pop(record_id, None)

    # Otherwise, validate and update the requested quantity.
    else:
        # Get the corresponding active record from the database.
        # Return a 404 if the record does not exist or is inactive.
        record = get_object_or_404(
            Record, pk=record_id, is_active=True
        )

        # Check that the record already exists in the shopping bag.
        if record_id not in bag:
            # If the record is not in the bag, display an error message,
            messages.error(
                request, 'This record is not in your shopping bag.'
            )
            # and redirect the customer back to the shopping bag page.
            return redirect('view_bag')

        # Check that the requested quantity does not exceed
        # available stock.
        if quantity > record.stock:
            # If the requested quantity exceeds available stock, display an
            # error message,
            messages.error(
                request,
                'The requested quantity is more than the available stock.'
            )
            # and redirect the customer back to the shopping bag page.
            return redirect('view_bag')

        # Replace the existing quantity with the requested quantity.
        bag[record_id] = quantity

    # Save the updated shopping bag to the session.
    request.session['bag'] = bag

    # Redirect the customer back to the shopping bag.
    return redirect('view_bag')