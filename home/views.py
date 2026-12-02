from django.shortcuts import render
from records.models import Record


def index(request):
    """Display the homepage with the latest record arrivals."""

    # Retrieve the six most recently added active records.
    # Accesses the Record model manager.
    latest_records = Record.objects.filter(
        # Filter only active records. Order by creation date descending. -pk
        # used as a secondary ordering field because in rare cases
        # multiple records may have the same creation timestamp.
        is_active=True
    ).order_by('-created_on', '-pk')[:6]
    # Prepare the context dictionary to pass to the template.
    context = {
        'latest_records': latest_records,
    }
    # Render the homepage template with the context containing the latest
    # records.
    return render(request, 'home/index.html', context)