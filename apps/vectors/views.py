from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from pgvector.django import L2Distance
from .models import VectorEntry


class VectorInsertView(APIView):
    def post(self, request):
        business_id = request.data.get("business_id")
        vectors = request.data.get("vectors", [])

        if not business_id or not vectors:
            return Response(
                {"error": "business_id and vectors are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        created = []
        updated = []

        for v in vectors:
            obj, is_created = VectorEntry.objects.update_or_create(
                business_id=business_id,
                vector_id=v["id"],
                defaults={
                    "embedding": v["embedding"],
                    "metadata": v.get("metadata", {})
                }
            )

            data = {
                "id": str(obj.id),
                "vector_id": obj.vector_id,
                "metadata": obj.metadata
            }

            if is_created:
                created.append(data)
            else:
                updated.append(data)

        return Response(
            {
                "message": "Vectors processed successfully.",
                "created_count": len(created),
                "updated_count": len(updated),
                "created": created,
                "updated": updated
            },
            status=status.HTTP_200_OK
        )


class VectorQueryView(APIView):
    def post(self, request):
        business_id = request.data.get("business_id")
        query_vector = request.data.get("query_vector")
        top_k = int(request.data.get("top_k", 5))

        if not business_id or not query_vector:
            return Response(
                {"error": "business_id and query_vector required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        qs = (
            VectorEntry.objects
            .filter(business_id=business_id)
            .annotate(distance=L2Distance("embedding", query_vector))
            .order_by("distance")[:top_k]
        )

        results = []
        for row in qs:
            score = float(1 / (1 + row.distance))
            results.append({
                "vector_id": row.vector_id,
                "score": score,
                "metadata": row.metadata
            })

        return Response(
            {
                "message": "Query executed successfully.",
                "results_count": len(results),
                "results": results
            },
            status=status.HTTP_200_OK
        )

