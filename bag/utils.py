def get_quantity(request):
    """Get the submitted quantity and convert it into an integer."""

    # Try to convert the submitted quantity into an integer.
    try:
        return int(request.POST.get('quantity'))

    # If the quantity is invalid or missing, return None.
    except (ValueError, TypeError):
        return None