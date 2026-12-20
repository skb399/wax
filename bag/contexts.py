from decimal import Decimal

from django.conf import settings

from records.models import Record


def bag_contents(request):
    """Calculate and return the shopping bag contents."""
    # This context processor loops through the shopping bag, gets each record
    # from the database and calculates the totals.

    # Create an empty list to store the shopping bag items.
    bag_items = []

    # Set the initial total and record count to zero.
    # Decimal is used instead of floats as the app is dealing with money,
    # so accurate calculations are required
    total = Decimal('0.00')
    record_count = 0

    # Get the existing shopping bag from the session or
    # return an empty dictionary if there is no bag.
    bag = request.session.get('bag', {})

    # Loop through each record and its quantity in the bag.
    for record_id, quantity in bag.items():

        # Try to get the corresponding record from the database,
        # ensuring that the record exists by its primary key and is active.
        try:
            record = Record.objects.get(pk=record_id, is_active=True)

        # "except" catches the exception if the record does not exist.
        # If the record has been deleted or is inactive,
        # skip it and continue processing the remaining records.
        except Record.DoesNotExist:
            # continue skips this record and moves to the next one in the loop.
            continue

        # Calculate the subtotal for the record.
        subtotal = record.price * quantity

        # Add the subtotal to the overall shopping bag total.
        total += subtotal

        # Increase the record count by the quantity.
        record_count += quantity

        # Add the record and its details to the bag items list.
        bag_items.append({
            'item_id': record_id,
            'quantity': quantity,
            'record': record,
            'subtotal': subtotal,
        })

    # If the shopping bag is empty or the total meets the free
    # delivery threshold, no delivery charge is applied.
    if record_count == 0 or total >= settings.FREE_DELIVERY_THRESHOLD:
        delivery = Decimal('0.00')

    # Otherwise, apply the standard delivery charge.
    else:
        delivery = settings.STANDARD_DELIVERY_CHARGE

    # Calculate the grand total by adding the delivery charge
    # to the overall shopping bag total.
    grand_total = total + delivery

    # Create a context dictionary containing the shopping bag
    # items, total cost, record count, delivery charge and grand total.
    context = {
        'bag_items': bag_items,
        'total': total,
        'record_count': record_count,
        'delivery': delivery,
        'grand_total': grand_total,
    }

    return context