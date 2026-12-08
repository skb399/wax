from django.shortcuts import render
from django.shortcuts import render
from .models import Record
from django.shortcuts import render, get_object_or_404

# Create your views here.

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

def record_detail(request, slug):
    """Display the details of an individual active record."""
    # Retrieve the active record by slug or return a 404 if not found.
    # Including is_active=True ensures only active records are retrieved for
    # the user.
    record = get_object_or_404(Record, slug=slug, is_active=True)
    # Prepare the context dictionary for the template.
    context = {
        'record': record,
    }
    # Render the template with the context dictionary.
    return render(request, 'records/record_detail.html', context)