from django.urls import path
from . import views

urlpatterns = [
    path('', views.BookListView.as_view(), name='book_list'),
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('book/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('book/<int:book_pk>/review/add/', views.ReviewCreateView.as_view(), name='add_review'),
    path('review/<int:pk>/update/', views.ReviewUpdateView.as_view(), name='update_review'),
    path('review/<int:pk>/delete/', views.ReviewDeleteView.as_view(), name='delete_review'),
    path('signup/', views.signup, name='signup'),
]