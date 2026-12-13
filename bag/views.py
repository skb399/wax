from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

# Create your views here.

def view_bag(request):
    """Display the shopping bag page."""
    # Render the shopping bag page template.
    return render(request, 'bag/bag.html')

# require_post decorator ensures that the bag can only be updated via POST
# requests.
@require_POST
def add_to_bag(request, record_id):
    """Add a specified quantity of a record to the shopping bag."""

    # Retrieve the submitted quantity.
    quantity = int(request.POST.get('quantity'))

    # Retrieve the existing bag or create an empty dictionary.
    bag = request.session.get('bag', {})

    # Convert the record ID to a string for session storage.
    record_id = str(record_id)

    # Increase the quantity if the record is already in the bag.
    if record_id in bag:
        bag[record_id] += quantity
    # Otherwise, add the record to the bag with the specified quantity.
    else:
        bag[record_id] = quantity

    # Save the updated bag to the session.
    request.session['bag'] = bag
    # Redirect the user to the shopping bag page after updating the bag.
    return redirect('view_bag')