import logging
from json import JSONDecodeError

from google.genai import errors
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from v1.rag import services
from v1.serializers.rag_serializer import AskSerializer


logger = logging.getLogger(__name__)


class RagAskView(APIView):
    # Open for local learning. Add real authentication before exposing it publicly.
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        s = AskSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        try:
            result = services.answer(
                s.validated_data["question"],
                s.validated_data["top_k"],
                previous_question=s.validated_data["previous_question"],
                previous_product_id=s.validated_data.get("previous_product_id"),
            )
        except errors.APIError as e:
            logger.warning("Gemini API request failed with status %s", e.code)
            return Response({"detail": f"Gemini error {e.code}"}, status=502)
        except (JSONDecodeError, services.InvalidProductSelection):
            logger.warning("Gemini returned an invalid product selection")
            return Response({"detail": "Invalid product selection from Gemini", "code": "invalid_selection"}, status=502)
        return Response(result)


class RagSearchView(APIView):
    """Retrieval only, no LLM. Useful for checking chunk quality."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        q = request.query_params.get("q", "")
        if len(q) < 3:
            return Response({"detail": "q must be at least 3 characters"}, status=400)
        try:
            return Response({"results": services.retrieve(q)})
        except errors.APIError as e:
            return Response({"detail": f"Gemini error {e.code}"}, status=502)
