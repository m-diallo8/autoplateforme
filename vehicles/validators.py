import os
from django.core.exceptions import ValidationError


# Extensions et types MIME autorisés
ALLOWED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.webp']
ALLOWED_IMAGE_MIME_TYPES  = ['image/jpeg', 'image/png', 'image/webp']
MAX_IMAGE_SIZE_MB         = 5


def validate_image_file(file):
    """
    Valide une image uploadée :
    - Extension autorisée
    - Taille maximale
    - Type MIME basique
    """
    if not file:
        return

    # Vérifier l'extension
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Extension non autorisée : {ext}. "
            f"Utilisez : {', '.join(ALLOWED_IMAGE_EXTENSIONS)}"
        )

    # Vérifier la taille
    max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024
    if file.size > max_size:
        raise ValidationError(
            f"L'image est trop volumineuse ({file.size // (1024*1024)} Mo). "
            f"Maximum autorisé : {MAX_IMAGE_SIZE_MB} Mo."
        )

    # Vérification basique du contenu (magic bytes)
    header = file.read(12)
    file.seek(0)
    if not _is_valid_image_header(header):
        raise ValidationError("Le fichier ne semble pas être une image valide.")


def _is_valid_image_header(header):
    """Vérifie les magic bytes pour JPEG, PNG, WebP."""
    return (
        header[:3]  == b'\xff\xd8\xff'          or  # JPEG
        header[:8]  == b'\x89PNG\r\n\x1a\n'     or  # PNG
        header[8:12] == b'WEBP'                      # WebP
    )