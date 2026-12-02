from rest_framework import generics, permissions

from .models import Review
from .permissions import IsAuthorOrReadOnly
from .serializers import ReviewSerializer


class ReviewListCreateView(generics.ListCreateAPIView):
    queryset = Review.objects.all().order_by('-created_at')
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ['cafe', 'user']

    def perform_create(self, serializer):
        review = serializer.save(user=self.request.user)
        review.cafe.update_rating()


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]

    def perform_update(self, serializer):
        old_cafe = serializer.instance.cafe
        review = serializer.save()
        review.cafe.update_rating()
        if old_cafe.pk != review.cafe.pk:
            old_cafe.update_rating()

    def perform_destroy(self, instance):
        cafe = instance.cafe
        instance.delete()
        cafe.update_rating()
