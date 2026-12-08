from django.contrib import admin
from django.core.exceptions import ValidationError

from .forms import GalleryForm, MovieForm
from .models import Movie, MovieImage, Review


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    form = MovieForm
    list_display = ('title', 'release_year', 'category', 'age_rating')
    search_fields = ('title',)
    list_filter = ('category', 'age_rating')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    readonly_fields = ('author',)
    list_display = ('movie', 'author', 'score', 'text', 'created_at')
    list_filter = ('is_abusive', 'score')
    search_fields = ('movie__title', 'text')
    autocomplete_fields = ('movie',)


    def get_queryset(self, request):
        reviews = super().get_queryset(request)
        if request.user.has_perm('movies.delete_review') and not request.user.has_perm('movies.change_review'):
            return reviews.filter(is_abusive=True)
        return reviews

    def has_delete_permission(self, request, obj=None):
        if obj is not None and not (request.user.is_superuser or obj.is_abusive):
            return False
        return super().has_delete_permission(request, obj)

    def get_actions(self, request):
        actions = super().get_actions(request)
        if not request.user.is_superuser:
            actions.pop('delete_selected', None)
        return actions

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)


class AdminGalleryForm(GalleryForm):
    class Meta(GalleryForm.Meta):
        fields = ('movie', 'image')

    def clean_movie(self):
        movie = self.cleaned_data['movie']
        if movie.images.exclude(pk=self.instance.pk).count() >= 4:
            raise ValidationError('Gallery full. Remove an image to add another.')
        return movie


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    form = AdminGalleryForm
    list_display = ('movie', 'image')
    search_fields = ('movie__title',)
    autocomplete_fields = ('movie',)

    def has_add_permission(self, request):
        return request.user.has_perm('movies.change_movie') and super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        return request.user.has_perm('movies.change_movie') and super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return request.user.has_perm('movies.change_movie') and super().has_delete_permission(request, obj)
