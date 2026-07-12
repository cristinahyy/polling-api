from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Poll
from .permissions import IsOwnerOrManagerOrReadOnly, IsOwnerOrManager
from .serializers import PollSerializer, PollResultsSerializer, VoteSerializer

# GET: public list of polls. POST: create a poll (authenticated only)
class PollListCreateView(generics.ListCreateAPIView):
    queryset = Poll.objects.all().order_by("-created_at")
    serializer_class = PollSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

# GET: public detail. PUT/PATCH/DELETE: owner or manager
class PollDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Poll.objects.all()
    serializer_class = PollSerializer
    permission_classes = [IsOwnerOrManagerOrReadOnly]

# POST /polls/<id>/vote/ — register the authenticated user's vote
class VoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        poll = get_object_or_404(Poll, pk=pk)
        serializer = VoteSerializer(
            data=request.data,
            context={"request": request, "poll": poll},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user, poll=poll)
        return Response(
            {"detail": "Voto registrato con successo."},
            status=status.HTTP_201_CREATED,
        )

# GET /polls/<id>/results/ — public results with vote counts
class PollResultsView(generics.RetrieveAPIView):
    queryset = Poll.objects.all()
    serializer_class = PollResultsSerializer
    permission_classes = [permissions.AllowAny]

# POST /polls/<id>/close/ — close (or reopen) a poll
class PollCloseView(APIView):
    permission_classes = [IsOwnerOrManager]

    def post(self, request, pk):
        poll = get_object_or_404(Poll, pk=pk)
        # object permissions are not auto-checked in hand-written APIViews
        self.check_object_permissions(request, poll)
        poll.is_closed = not poll.is_closed
        poll.save()
        state = "chiuso" if poll.is_closed else "riaperto"
        return Response({"detail": f"Sondaggio {state}.", "is_closed": poll.is_closed})
