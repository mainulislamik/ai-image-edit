from rest_framework import serializers
from .models import DatasetItem, TrainingJob, InferenceTask

class DatasetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = DatasetItem
        fields = ["id", "instruction", "source_path", "target_path", "split", "created_at"]

class TrainingJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingJob
        fields = ["id", "status", "lora_path", "logs_path", "created_at"]

class InferenceTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = InferenceTask
        fields = ["id", "status", "output_path", "created_at"]
