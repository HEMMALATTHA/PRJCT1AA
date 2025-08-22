from django.contrib import admin

# Register your models here.
from .models import Author, Category, Book, Review, UserProfile
from django.core.mail import send_mail

# Custom admin action
def send_approval_email(modeladmin, request, queryset):
    for review in queryset:
        if review.user.email:
            send_mail(
                'Your Review Has Been Approved!',
                f'Hello {review.user.username},\n\nYour review for "{review.book.title}" has been approved by our staff and is now visible on the website.\n\nThank you for your contribution!',
                'noreply@bookstore.com',
                [review.user.email],
                fail_silently=False,
            )
    modeladmin.message_user(request, f"{queryset.count()} reviews have been approved and email notifications sent.")
send_approval_email.short_description = "Send email notification for approved reviews"

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'publication_date']
    search_fields = ['title', 'author__name']
    list_filter = ['author', 'categories']
    
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['book__title', 'user__username', 'comment']
    actions = [send_approval_email]

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user']