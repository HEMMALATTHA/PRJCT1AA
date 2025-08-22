from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.db.models import Q
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponseRedirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.mail import send_mail
from .models import Book, Author, Category, Review
from .forms import ReviewForm

def home(request):
    """
    A simple function-based view for the home page.
    """
    return render(request, 'books/home.html')

def about(request):
    """
    A simple function-based view for the about page.
    """
    return render(request, 'books/about.html')

class BookListView(ListView):
    """
    Class-based view to display a list of books with pagination, search, and filtering.
    """
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        category_name = self.request.GET.get('category')
        author_name = self.request.GET.get('author')

        if query:
            # Use Q objects for OR queries
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(author__name__icontains=query) |
                Q(description__icontains=query)
            ).distinct()

        if category_name:
            queryset = queryset.filter(categories__name=category_name)
        
        if author_name:
            queryset = queryset.filter(author__name=author_name)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['authors'] = Author.objects.all()
        context['query'] = self.request.GET.get('q', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['selected_author'] = self.request.GET.get('author', '')
        return context

class BookDetailView(DetailView):
    """
    Class-based view for a single book's details.
    Uses get_object_or_404() implicitly.
    """
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()
        context['reviews'] = book.review_set.all()
        context['form'] = ReviewForm()
        return context

class ReviewCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """
    Class-based view for creating a new review.
    Requires user to be logged in.
    """
    model = Review
    form_class = ReviewForm
    template_name = 'books/review_form.html'
    success_message = "Your review was submitted successfully!"

    def form_valid(self, form):
        book = get_object_or_404(Book, pk=self.kwargs['book_pk'])
        form.instance.book = book
        form.instance.user = self.request.user
        messages.success(self.request, "Your review has been successfully submitted.")
        return super().form_valid(form)

    def get_success_url(self):
        book = get_object_or_404(Book, pk=self.kwargs['book_pk'])
        return reverse_lazy('book_detail', kwargs={'pk': book.pk})

class ReviewUpdateView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView):
    """
    Class-based view to update an existing review.
    User can only update their own review.
    """
    model = Review
    form_class = ReviewForm
    template_name = 'books/review_form.html'
    success_message = "Your review has been updated."

    def test_func(self):
        review = self.get_object()
        return self.request.user == review.user

    def get_success_url(self):
        review = self.get_object()
        return reverse_lazy('book_detail', kwargs={'pk': review.book.pk})

class ReviewDeleteView(LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView):
    """
    Class-based view to delete an existing review.
    User can only delete their own review.
    """
    model = Review
    template_name = 'books/review_confirm_delete.html'
    success_message = "Your review has been deleted."

    def test_func(self):
        review = self.get_object()
        return self.request.user == review.user

    def get_success_url(self):
        review = self.get_object()
        return reverse_lazy('book_detail', kwargs={'pk': review.book.pk})

def signup(request):
    """
    Function-based view for user registration.
    """
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return HttpResponseRedirect(reverse_lazy('book_list'))
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})