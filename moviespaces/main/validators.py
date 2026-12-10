from django import forms

IMAGE_MAX_MB = 5


def check_image_size(image):
    """Stop images bigger than IMAGE_MAX_MB. Only a new upload has content_type
    (on the edit pages, no new file = the old image, which is fine)."""
    if image and hasattr(image, "content_type") and image.size > IMAGE_MAX_MB * 1024 * 1024:
        raise forms.ValidationError(f"The image is too big (max {IMAGE_MAX_MB} MB).")
    return image
