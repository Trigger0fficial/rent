import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Branch
from .serializers import BranchSerializer


def _require_owner_profile(request):
    if not hasattr(request.user, 'owner_profile'):
        raise PermissionDenied('Доступ только для роли владельца')
    return request.user.owner_profile


def _require_agent_profile(request):
    if not hasattr(request.user, 'agent_profile'):
        raise PermissionDenied('Доступ только для роли агента')
    return request.user.agent_profile


def _search_nominatim(query: str):
    query_string = urlencode({
        "q": query,
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": 7,
        "accept-language": "ru",
    })
    url = f'https://nominatim.openstreetmap.org/search?{query_string}'

    req = Request(url, headers={'User-Agent': 'RentPlatform/1.0'})
    with urlopen(req, timeout=10) as response:
        payload = json.loads(response.read().decode('utf-8'))

    return [
        {
            'display_name': item.get('display_name', ''),
            'lat': item.get('lat', ''),
            'lon': item.get('lon', ''),
        }
        for item in payload
    ]


def _reverse_nominatim(lat: str, lon: str):
    query_string = urlencode({
        "lat": lat,
        "lon": lon,
        "format": "jsonv2",
        "zoom": 18,
        "addressdetails": 1,
        "accept-language": "ru",
    })
    url = f'https://nominatim.openstreetmap.org/reverse?{query_string}'

    req = Request(url, headers={'User-Agent': 'RentPlatform/1.0'})
    with urlopen(req, timeout=10) as response:
        payload = json.loads(response.read().decode('utf-8'))

    return {
        'display_name': payload.get('display_name', ''),
        'lat': payload.get('lat', lat),
        'lon': payload.get('lon', lon),
    }


class OwnerBranchListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        owner = _require_owner_profile(request)
        queryset = Branch.objects.filter(owner=owner).order_by('-created_at')
        serializer = BranchSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        owner = _require_owner_profile(request)
        serializer = BranchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=owner)
        return Response(serializer.data, status=201)


class OwnerGeoSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _require_owner_profile(request)
        query = request.query_params.get('q', '').strip()
        if len(query) < 3:
            return Response([])

        try:
            return Response(_search_nominatim(query))
        except Exception:
            return Response({'detail': 'Сервис геопоиска временно недоступен'}, status=502)

class AgentGeoSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _require_agent_profile(request)
        query = request.query_params.get('q', '').strip()
        if len(query) < 3:
            return Response([])

        try:
            return Response(_search_nominatim(query))
        except Exception:
            return Response({'detail': 'Сервис геопоиска временно недоступен'}, status=502)


class OwnerGeoReverseView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _require_owner_profile(request)
        lat = request.query_params.get('lat', '').strip()
        lon = request.query_params.get('lon', '').strip()
        if not lat or not lon:
            return Response({'detail': 'lat и lon обязательны'}, status=400)

        try:
            return Response(_reverse_nominatim(lat, lon))
        except Exception:
            return Response({'detail': 'Сервис геопоиска временно недоступен'}, status=502)


class AgentGeoReverseView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        _require_agent_profile(request)
        lat = request.query_params.get('lat', '').strip()
        lon = request.query_params.get('lon', '').strip()
        if not lat or not lon:
            return Response({'detail': 'lat и lon обязательны'}, status=400)

        try:
            return Response(_reverse_nominatim(lat, lon))
        except Exception:
            return Response({'detail': 'Сервис геопоиска временно недоступен'}, status=502)
