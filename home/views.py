from django.shortcuts import render
from records.models import Genre, Record


def index(request):
    """Display the homepage with the latest record arrivals and genres."""

    # Retrieve the six most recently added active records.
    # Accesses the Record model manager.
    latest_records = Record.objects.filter(
        # Filter only active records. Order by creation date descending. -pk
        # used as a secondary ordering field because in rare cases
        # multiple records may have the same creation timestamp.
        is_active=True
    ).order_by('-created_on', '-pk')[:6]

    # Retrieve all genres ordered alphabetically by their friendly names.
    genres = Genre.objects.all().order_by('friendly_name')

    # Prepare the context dictionary to pass to the template.
    context = {
        'latest_records': latest_records,
        'genres': genres,
    }

    # Render the homepage template with the latest records and genres.
    return render(request, 'home/index.html', context)