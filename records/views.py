from django.shortcuts import render
from django.shortcuts import render
from .models import Genre, Record
from django.shortcuts import render, get_object_or_404
from django.db.models import Q

# Create your views here.

def all_records(request):
    """Display all active records in the catalogue."""

    # Query the database for all active records, ordered by artist and title.
    records = Record.objects.filter(
        is_active=True
    ).order_by('artist', 'title')

    # Retrieve the search query and remove surrounding whitespace.
    query = request.GET.get('q', '').strip()
    # Retrieve the genre filter and remove surrounding whitespace.
    genre = request.GET.get('genre', '').strip()

    # If a search query is provided, filter the records accordingly.
    if query:
        # Filter the records based on the search query.
        records = records.filter(
            # Check if the artist contains the search query.
            Q(artist__icontains=query) |
            # Check if the title contains the search query.
            Q(title__icontains=query)
        )

    if genre:
        # Filter the records by the associated genre name.
        records = records.filter(genre__name=genre)

    # Retrieve all genres ordered alphabetically by friendly name.
    genres = Genre.objects.all().order_by('friendly_name')

    # Prepare the context dictionary for the template.
    context = {
        'records': records,
        'search_term': query,
        'selected_genre': genre,
        'genres': genres,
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