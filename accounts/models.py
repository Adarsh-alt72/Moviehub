from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Movie(models.Model):
    CONTENT_TYPES = [
        ('movie', 'Movie'),
        ('tv_show', 'TV Show'),
    ]

    content_type = models.CharField(
        max_length=20,
        choices=CONTENT_TYPES,
        default='movie'
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    poster = models.CharField(max_length=300)
    backdrop = models.CharField(max_length=300, blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    release_year = models.IntegerField()
    genre = models.CharField(max_length=100)
    trailer_url = models.URLField(blank=True)

    trailer_url = models.URLField(blank=True)

    video_file = models.FileField(
    upload_to='movies/',
    blank=True,
    null=True
)

def __str__(self):
    return self.title

    def __str__(self):
        return self.title

from django.contrib.auth.models import User

class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.movie.title}"


class Review(models.Model):

    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    rating = models.IntegerField(
        choices=RATING_CHOICES
    )

    comment = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.movie.title} ({self.rating}/5)"


