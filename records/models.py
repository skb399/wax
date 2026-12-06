from django.db import models
import uuid

def generate_sku():
    """Generate a unique SKU for a record."""
    # The SKU is prefixed with "WAX-" followed by a unique 12-character
    # hexadecimal string.
    return f'WAX-{uuid.uuid4().hex[:12].upper()}'

# Create your models here.
class Genre(models.Model):
    # A unique genre name that is internal so the user cannot see it, such as "Rock"
    name = models.CharField(max_length=100, unique=True)

    # The name that is displayed to the user such as "Rock & Roll"
    friendly_name = models.CharField(max_length=100, unique=True)

    # String readable representation of the genre name in Django admin.
    def __str__(self):
        return self.friendly_name


class Record(models.Model):

    # Automatically generates a SKU when a record is created.
    sku = models.CharField(
        max_length=50,
        unique=True,
        # the generate_sku function is passed as the default value, ensuring
        # each record gets a unique SKU automatically. If the function was
        # executed here, it would generate a single SKU at the time of model
        # being defined meaning that every record would have the same SKU.
        default=generate_sku,
        editable=False
    )
    title = models.CharField(max_length=200)

    # This allows readable URLs for each record based on its title and artist,
    # e.g., "/records/jeff-mills-the-bells/"
    slug = models.SlugField(max_length=200, unique=True)
    artist = models.CharField(max_length=200)


    # This is the genre of the record, and links the record to the Genre model.
    genre = models.ForeignKey(
        Genre,
        # if the genre is deleted, the record is not deleted as well.
        on_delete=models.PROTECT,
        # the related_name allows the app to access records of a genre using
        # genre.records
        related_name='records'
    )
    label = models.CharField(max_length=200)
    format = models.CharField(max_length=50)
    description = models.TextField()

    tracklist = models.TextField(blank=True)

    # Decimal values have been used for the price to represent currency values.
    price = models.DecimalField(max_digits=6, decimal_places=2)

    # Positive integer field for stock ensures that the number of records in
    # stock cannot be negative.
    stock = models.PositiveIntegerField(default=0)

    # Image field for the record's cover image, allows blank and null values in
    # case a record doesn't have an image. The values will be used to call the
    # image from Amazon AWS S3.
    image = models.ImageField(
        upload_to='records/',
        blank=True,
        null=True
    )
    # Automatically records the date and time the record was added.
    created_on = models.DateTimeField(auto_now_add=True)
    # Indicates whether the record is active and should be displayed to users.
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.artist} - {self.title}'
