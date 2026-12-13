from django.shortcuts import render

# Create your views here.

def view_bag(request):
    """Display the shopping bag page."""
    # Render the shopping bag page template.
    return render(request, 'bag/bag.html')