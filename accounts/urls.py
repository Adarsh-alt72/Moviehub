# from django.urls import path
# from . import views

# urlpatterns = [
#     path('', views.login_view, name='login'),
# ]

from django.urls import path
from . import views

urlpatterns = [

    path('', views.login_view, name='login'),

    path('signup/', views.signup_view, name='signup'),

    path('home/', views.home_view, name='home'),

    path('logout/', views.logout_view, name='logout'),
    
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),

    path('movie/<int:movie_id>/play/',views.play_movie,name='play_movie'),

    path('add-to-list/<int:movie_id>/', views.add_to_watchlist, name='add_to_watchlist'),

    path('my-list/', views.my_list, name='my_list'),

    path(
    'remove-from-list/<int:movie_id>/',
     views.remove_from_watchlist,
     name='remove_from_watchlist'
),
]