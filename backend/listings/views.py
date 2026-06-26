import json
import os
import time
import uuid
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.db.models import Count, Q
from django.http import StreamingHttpResponse
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.renderers import BaseRenderer
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from partnerships.models import AgentBranchAccess, AgentOwnerPartnership, PartnershipStatus

from .models import Category, Listing, ListingStatus
from .serializers import (
    AgentBookingListingSerializer,
    CategorySerializer,
    ListingCreateSerializer,
    ListingDetailSerializer,
    ListingListItemSerializer,
    ListingUpdateSerializer,
)


def _owner_profile(request):
    if not hasattr(request.user, 'owner_profile'):
        raise PermissionDenied('Доступ только для роли владельца')
    return request.user.owner_profile


def _agent_profile(request):
    if not hasattr(request.user, 'agent_profile'):
        raise PermissionDenied('Доступ только для роли агента')
    return request.user.agent_profile


def _agent_listing_queryset(request):
    agent = _agent_profile(request)
    # Для страницы бронирований агента показываем только живые публичные объекты.
    base_queryset = Listing.objects.filter(status=ListingStatus.PUBLISHED)

    approved_partnerships = AgentOwnerPartnership.objects.filter(
        agent=agent,
        status=PartnershipStatus.APPROVED,
    )

    owner_ids = list(approved_partnerships.values_list('owner_id', flat=True).distinct())
    if not owner_ids:
        # В текущем MVP у части агентов еще нет связей партнерств в БД.
        # Чтобы список не был пустым, отдаем опубликованные объявления.
        return base_queryset

    branch_ids = list(
        AgentBranchAccess.objects.filter(partnership__in=approved_partnerships)
        .values_list('branch_id', flat=True)
        .distinct()
    )

    queryset = base_queryset.filter(owner_id__in=owner_ids)
    if branch_ids:
        queryset = queryset.filter(branch_id__in=branch_ids)
    return queryset


def _upload_progress_key(user_id: int, upload_id: str) -> str:
    return f'listing_upload_progress_{user_id}_{upload_id}'


class ServerSentEventsRenderer(BaseRenderer):
    media_type = 'text/event-stream'
    format = 'event-stream'
    charset = None

    def render(self, data, accepted_media_type=None, renderer_context=None):
        if data is None:
            return b''
        if isinstance(data, (bytes, bytearray)):
            return bytes(data)
        if isinstance(data, str):
            return data.encode('utf-8')
        return json.dumps(data, ensure_ascii=False).encode('utf-8')


class OwnerCategoryListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _owner_profile(request)
        queryset = Category.objects.filter(is_active=True).order_by('name')
        serializer = CategorySerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        _owner_profile(request)
        serializer = CategorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class OwnerListingListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        owner = _owner_profile(request)
        now = timezone.now()
        queryset = (
            Listing.objects.filter(owner=owner)
            .select_related('branch', 'category')
            .annotate(
                active_orders_count=Count(
                    'deals',
                    filter=(
                        Q(deals__status__in=['confirmed', 'active'])
                        & Q(deals__end_at__gt=now)
                    ),
                    distinct=True,
                ),
                pending_orders_count=Count(
                    'deals',
                    filter=Q(deals__status='pending'),
                    distinct=True,
                ),
            )
            .order_by('-created_at')
        )
        serializer = ListingListItemSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class OwnerListingCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        owner = _owner_profile(request)
        serializer = ListingCreateSerializer(data=request.data, context={'owner': owner})
        serializer.is_valid(raise_exception=True)
        listing = serializer.save()
        return Response(
            {
                'id': listing.id,
                'message': 'Объявление создано',
            },
            status=201,
        )


class AgentBookingListingListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = (
            _agent_listing_queryset(request)
            .select_related('branch', 'category')
            .order_by('-created_at')
        )
        serializer = AgentBookingListingSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)


class OwnerListingDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get_owner_listing(self, request, listing_slug: str):
        owner = _owner_profile(request)
        try:
            return Listing.objects.select_related('branch', 'category').get(slug=listing_slug, owner=owner)
        except Listing.DoesNotExist:
            if listing_slug.isdigit():
                try:
                    return Listing.objects.select_related('branch', 'category').get(pk=int(listing_slug), owner=owner)
                except Listing.DoesNotExist as exc:
                    raise NotFound('Объявление не найдено') from exc
            raise NotFound('Объявление не найдено')

    def get(self, request, listing_slug: str):
        listing = self._get_owner_listing(request, listing_slug)
        serializer = ListingDetailSerializer(listing, context={'request': request})
        return Response(serializer.data)

    def put(self, request, listing_slug: str):
        listing = self._get_owner_listing(request, listing_slug)
        owner = _owner_profile(request)
        serializer = ListingUpdateSerializer(instance=listing, data=request.data, context={'owner': owner})
        serializer.is_valid(raise_exception=True)
        updated = serializer.save()
        return Response(
            {
                'id': updated.id,
                'slug': updated.slug,
                'message': 'Объявление обновлено',
            }
        )

    def delete(self, request, listing_slug: str):
        listing = self._get_owner_listing(request, listing_slug)
        listing.delete()
        return Response(status=204)


class ListingImageUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        _owner_profile(request)
        upload_file = request.FILES.get('file')
        upload_id = request.data.get('upload_id')
        bucket = request.data.get('bucket', 'preview')

        if not upload_file:
            return Response({'detail': 'Файл не передан'}, status=400)
        if not upload_id:
            return Response({'detail': 'upload_id обязателен'}, status=400)
        if bucket not in ('preview', 'detail'):
            return Response({'detail': 'Некорректный bucket'}, status=400)

        progress_key = _upload_progress_key(request.user.id, upload_id)
        cache.set(progress_key, {'percent': 1, 'state': 'uploading'}, timeout=300)

        ext = Path(upload_file.name).suffix.lower() or '.jpg'
        file_name = f'{uuid.uuid4().hex}{ext}'
        relative_dir = Path('listings') / 'uploads' / str(request.user.id) / bucket
        absolute_dir = Path(settings.MEDIA_ROOT) / relative_dir
        absolute_dir.mkdir(parents=True, exist_ok=True)
        absolute_path = absolute_dir / file_name

        total_size = upload_file.size or 1
        written = 0
        write_chunk_size = 32 * 1024
        write_tick_delay = 0.003

        try:
            with absolute_path.open('wb+') as destination:
                for chunk in upload_file.chunks():
                    for index in range(0, len(chunk), write_chunk_size):
                        part = chunk[index:index + write_chunk_size]
                        destination.write(part)
                        written += len(part)
                        percent = max(1, min(99, int((written / total_size) * 100)))
                        cache.set(progress_key, {'percent': percent, 'state': 'uploading'}, timeout=300)
                        time.sleep(write_tick_delay)

            relative_path = (relative_dir / file_name).as_posix()
            file_url = f'{settings.MEDIA_URL}{relative_path}'
            payload = {'percent': 100, 'state': 'done', 'url': file_url, 'name': upload_file.name}
            cache.set(progress_key, payload, timeout=300)
            return Response({'url': file_url, 'name': upload_file.name, 'upload_id': upload_id})
        except Exception:
            cache.set(progress_key, {'percent': 0, 'state': 'error'}, timeout=60)
            if absolute_path.exists():
                os.remove(absolute_path)
            return Response({'detail': 'Не удалось сохранить файл'}, status=500)


class ListingUploadProgressSSEView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    renderer_classes = [ServerSentEventsRenderer]

    def _authenticate_by_query_token(self, request):
        token = request.query_params.get('token')
        if not token:
            raise PermissionDenied('Отсутствует токен')

        auth = JWTAuthentication()
        validated_token = auth.get_validated_token(token)
        user = auth.get_user(validated_token)
        if not hasattr(user, 'owner_profile'):
            raise PermissionDenied('Доступ только для роли владельца')
        return user

    def get(self, request, upload_id: str):
        user = self._authenticate_by_query_token(request)
        progress_key = _upload_progress_key(user.id, upload_id)

        def event_stream():
            started_at = time.monotonic()
            while True:
                payload = cache.get(progress_key) or {'percent': 0, 'state': 'waiting'}
                yield f'data: {json.dumps(payload, ensure_ascii=False)}\n\n'

                if payload.get('state') in ('done', 'error'):
                    break
                if time.monotonic() - started_at > 180:
                    yield 'data: {"percent": 0, "state": "error"}\n\n'
                    break
                time.sleep(0.05)

        response = StreamingHttpResponse(event_stream(), content_type='text/event-stream')
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response
