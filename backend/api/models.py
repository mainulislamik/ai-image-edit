from django.db import models

class DatasetItem(models.Model):
    instruction = models.TextField()
    source_path = models.CharField(max_length=512)
    target_path = models.CharField(max_length=512, blank=True)
    split = models.CharField(max_length=16, default="train")
    created_at = models.DateTimeField(auto_now_add=True)

class TrainingJob(models.Model):
    status = models.CharField(max_length=32, default="pending")
    lora_path = models.CharField(max_length=512, blank=True)
    logs_path = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class InferenceTask(models.Model):
    status = models.CharField(max_length=32, default="queued")
    output_path = models.CharField(max_length=512, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
