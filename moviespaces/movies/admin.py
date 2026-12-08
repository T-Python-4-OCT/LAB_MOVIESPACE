from django.contrib import admin

from movies.models import Movie, MovieImage, Review


class MovieImageInline(admin.TabularInline):
    model = MovieImage
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_year", "category", "age_rating"]
    list_filter = ["category", "age_rating"]
    search_fields = ["title"]
    filter_horizontal = ["cast"]
    inlines = [MovieImageInline, ReviewInline]

    def save_formset(self, request, form, formset, change):
        """Attribute reviews created in the admin inline to the current staff user."""
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, Review) and instance.user_id is None:
                instance.user = request.user
            instance.save()
        for deleted in formset.deleted_objects:
            deleted.delete()
        formset.save_m2m()


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["movie", "user", "score", "created_at"]

    def save_model(self, request, obj, form, change):
        if obj.user_id is None:
            obj.user = request.user
        super().save_model(request, obj, form, change)
    list_filter = ["score"]


@admin.register(MovieImage)
class MovieImageAdmin(admin.ModelAdmin):
    list_display = ["movie", "image"]
    list_filter = ["movie"]
