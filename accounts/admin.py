from django.contrib import admin
from .models import Movie,Review

# Register your models here.

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
 list_display = (
    'title',
    'content_type',
    'release_year',
    'is_featured',
    'video_file',
                 )    
 list_filter = ('content_type', 'is_featured', 'release_year')
 search_fields = ('title',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'movie__title', 'comment')
