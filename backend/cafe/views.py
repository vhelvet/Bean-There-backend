from rest_framework import viewsets, filters, permissions
from django_filters.rest_framework import DjangoFilterBackend
from .models import Cafe
from .serializers import CafeSerializer
from .filters import CafeFilter


class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or bool(request.user and request.user.is_staff)


class CafeViewSet(viewsets.ModelViewSet):
    """Cafés are public to read; only staff can create, edit or delete them."""
    queryset = Cafe.objects.all()
    serializer_class = CafeSerializer
    permission_classes = [IsStaffOrReadOnly]

    # Enable search and filtering
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CafeFilter  #filter 
    search_fields = ['name', 'about', 'menu', 'address', 'services', 'opening_hours']  # Allow text search
    ordering_fields = ['name']  # Enable ordering by name
        