from django.shortcuts import render


def index(request):
    """A view to return the homepage."""
    # Render the homepage template, passing the request object.
    return render(request, 'home/index.html')