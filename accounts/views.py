# from django.shortcuts import render

# # Create your views here.


# def login_view(request):
#     return render(request, 'accounts/login.html')

from django.shortcuts import render,redirect,get_object_or_404
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Movie, Watchlist, Review
from .forms import ReviewForm
from django.db.models import Avg

def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == "POST":

        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        else:
            messages.error(request, "Invalid email or password.")

    return render(request, 'accounts/login.html')



def signup_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == "POST":

        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not email or not password:
            messages.error(request, "All fields are required.")

        elif User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")

        elif password != confirm_password:
            messages.error(request, "Passwords do not match.")

        elif len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")

        else:
            User.objects.create_user(
                username=email,
                email=email,
                password=password
            )

            messages.success(request, "Account created successfully!")
            return redirect('login')

    return render(request, 'accounts/signup.html')







@login_required(login_url='login')
def home_view(request):

    search_query = request.GET.get('q', '').strip()

    all_content = Movie.objects.all()

    if search_query:
        all_content = all_content.filter(
            title__icontains=search_query
        )

    # Separate movies and TV shows
    movies = all_content.filter(content_type='movie')
    tv_shows = all_content.filter(content_type='tv_show')

    # Featured movie for homepage banner
    featured_movies = all_content.filter(is_featured=True)    # Create genre categories
    categories = {}

    for movie in movies:
        genres = movie.genre.split(',')

        for genre in genres:
            genre = genre.strip()

            if genre:
                if genre not in categories:
                    categories[genre] = []

                categories[genre].append(movie)
    print("TOTAL CONTENT:", all_content.count())

    print("CONTENT TYPES:", list(
    all_content.values_list('content_type', flat=True).distinct()))

    print("MOVIE COUNT:", all_content.filter(content_type='movie').count())

    return render(request, 'accounts/home.html', {
        'movies': movies,
        'tv_shows': tv_shows,
        'categories': categories,
        'search_query': search_query,
        'featured_movies': featured_movies    })





@login_required(login_url='login')
def movie_detail(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    reviews = Review.objects.filter(movie=movie).select_related('user').order_by('-created_at')

    average_rating = reviews.aggregate(
        average=Avg('rating')
    )['average']

    review_count = reviews.count()

    user_review = reviews.filter(user=request.user).first()

    if request.method == 'POST':
        review_form = ReviewForm(request.POST)

        if review_form.is_valid():
            if user_review:
                review = user_review
                review.rating = review_form.cleaned_data['rating']
                review.comment = review_form.cleaned_data['comment']
                review.save()
                messages.success(request, 'Your review has been updated!')
            else:
                review = review_form.save(commit=False)
                review.user = request.user
                review.movie = movie
                review.save()
                messages.success(request, 'Your review has been submitted!')

            return redirect('movie_detail', movie_id=movie.id)

    else:
        if user_review:
            review_form = ReviewForm(instance=user_review)
        else:
            review_form = ReviewForm()

    return render(request, 'accounts/movie_detail.html', {
        'movie': movie,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_count': review_count,
        'user_review': user_review,
        'review_form': review_form,
    })


@login_required(login_url='login')
def play_movie(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    return render(request, 'accounts/player.html', {
        'movie': movie
    })

def logout_view(request):

    if request.method == "POST":
        logout(request)
        return redirect('login')

    return redirect('home')

@login_required(login_url='login')
def add_to_watchlist(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    Watchlist.objects.get_or_create(
        user=request.user,
        movie=movie
    )

    return redirect('my_list')

@login_required(login_url='login')
def my_list(request):
    watchlist = Watchlist.objects.filter(user=request.user)

    return render(request, 'accounts/my_list.html', {
        'watchlist': watchlist
    })

@login_required(login_url='login')
def remove_from_watchlist(request, movie_id):
    Watchlist.objects.filter(
        user=request.user,
        movie_id=movie_id
    ).delete()

    return redirect('my_list')