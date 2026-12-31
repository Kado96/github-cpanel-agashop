from .dependancies import *
from ..serializers.ProductSerializer import ProductMediaSerializer
from ..models import ProductMedia
from django.core.files.base import ContentFile
from django.db import IntegrityError
from hashlib import sha256
from io import BytesIO
from PIL import Image

class MediaViewSet(viewsets.ModelViewSet):
    queryset = ProductMedia.objects.all().order_by('-created_at', '-id')
    serializer_class = ProductMediaSerializer
    permission_classes = [IsAuthenticated]

    MAX_IMAGE_BYTES = 8 * 1024 * 1024

    def create(self, request, *args, **kwargs):
        uploaded = request.FILES.get('file')
        if uploaded is None:
            return Response({'detail': 'Le champ file est obligatoire.'}, status=status.HTTP_400_BAD_REQUEST)
        if uploaded.size > self.MAX_IMAGE_BYTES:
            return Response({'detail': 'Image trop volumineuse (8 Mo maximum).'}, status=status.HTTP_400_BAD_REQUEST)

        raw = uploaded.read()
        digest = sha256(raw).hexdigest()
        existing = ProductMedia.objects.filter(sha256=digest).first()
        if existing:
            return Response(self.get_serializer(existing).data, status=status.HTTP_200_OK)

        try:
            image = Image.open(BytesIO(raw))
            image.verify()
            width, height = image.size
            mime_type = Image.MIME.get(image.format, uploaded.content_type or 'application/octet-stream')
        except Exception:
            return Response({'detail': 'Le fichier n’est pas une image valide.'}, status=status.HTTP_400_BAD_REQUEST)

        media = ProductMedia(
            name=(request.data.get('name') or uploaded.name.rsplit('.', 1)[0])[:100],
            sha256=digest,
            mime_type=mime_type,
            size_bytes=len(raw),
            width=width,
            height=height,
        )
        try:
            media.file.save(uploaded.name, ContentFile(raw), save=False)
            media.save()
        except IntegrityError:
            # Une requête concurrente a créé le même hash : ne pas laisser
            # l'objet fichier temporaire devenir un doublon orphelin.
            if media.file:
                media.file.delete(save=False)
            media = ProductMedia.objects.get(sha256=digest)
        return Response(self.get_serializer(media).data, status=status.HTTP_201_CREATED)

    def get_queryset(self):
        queryset = ProductMedia.objects.all().order_by('-created_at', '-id')
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)
        return queryset
