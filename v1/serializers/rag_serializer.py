from rest_framework import serializers



class AskSerializer(serializers.Serializer):
    question = serializers.CharField(min_length=3, max_length=1000)
    previous_question = serializers.CharField(max_length=1000, default="", allow_blank=True)
    previous_product_id = serializers.IntegerField(min_value=1, required=False)
    top_k = serializers.IntegerField(min_value=1, max_value=10, default=4)
