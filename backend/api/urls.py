from django.urls import path
from .views import create_dataset_item, start_training, infer_image, task_status

urlpatterns = [
    path("dataset/items", create_dataset_item),
    path("train", start_training),
    path("infer", infer_image),
    path("tasks/<int:task_id>", task_status),
]
