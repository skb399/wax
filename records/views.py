from django.shortcuts import render

# Create your views here.

from django.shortcuts import render
from .models import Record


def all_records(request):
    """Display all active records in the catalogue."""
    # Query the database for all active records, ordered by artist and title.
    records = Record.objects.filter(
        # Only include records that are marked as active.
        is_active=True
        # order the results by artist and title.
    ).order_by('artist', 'title')
    # Prepare the context dictionary for the template.
    context = {
        'records': records,
    }
    # Render the template with the context dictionary.
    return render(request, 'records/records.html', context)