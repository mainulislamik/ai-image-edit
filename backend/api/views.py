import os
import uuid
from django.conf import settings
from django.http import JsonResponse
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from PIL import Image, ImageEnhance, ImageFilter
from .models import DatasetItem, TrainingJob, InferenceTask
from .serializers import DatasetItemSerializer, TrainingJobSerializer, InferenceTaskSerializer

def _save_uploaded(file_obj, subdir):
    out_dir = os.path.join(settings.MEDIA_ROOT, subdir)
    os.makedirs(out_dir, exist_ok=True)
    fname = f"{uuid.uuid4().hex}.png"
    out_path = os.path.join(out_dir, fname)
    with open(out_path, "wb") as f:
        for chunk in file_obj.chunks():
            f.write(chunk)
    return out_path

@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def create_dataset_item(request):
    instruction = request.data.get("instruction", "")
    split = request.data.get("split", "train")
    source = request.FILES.get("source")
    target = request.FILES.get("target")
    if not instruction or not source:
        return JsonResponse({"error": "instruction and source are required"}, status=400)
    source_path = _save_uploaded(source, "dataset/source")
    target_path = ""
    if target:
        target_path = _save_uploaded(target, "dataset/target")
    item = DatasetItem.objects.create(
        instruction=instruction,
        source_path=source_path,
        target_path=target_path,
        split=split,
    )
    return JsonResponse(DatasetItemSerializer(item).data)

@api_view(["POST"])
def start_training(request):
    job = TrainingJob.objects.create(status="pending")
    return JsonResponse(TrainingJobSerializer(job).data)

def _apply_simple_edit(img, instruction):
    text = instruction.lower()
    if "grayscale" in text or "black and white" in text:
        return img.convert("L").convert("RGB")
    if "blur" in text:
        return img.filter(ImageFilter.GaussianBlur(radius=2))
    if "sharpen" in text:
        return img.filter(ImageFilter.UnsharpMask(radius=2, percent=150))
    if "brightness" in text:
        factor = 1.2 if "increase" in text or "+" in text else 0.8
        return ImageEnhance.Brightness(img).enhance(factor)
    if "contrast" in text:
        factor = 1.2 if "increase" in text or "+" in text else 0.9
        return ImageEnhance.Contrast(img).enhance(factor)
    if "smooth" in text or "skin" in text:
        return img.filter(ImageFilter.SMOOTH_MORE)
    return img

@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def infer_image(request):
    instruction = request.data.get("instruction", "")
    raw = request.FILES.get("raw_image")
    if not instruction or not raw:
        return JsonResponse({"error": "instruction and raw_image are required"}, status=400)
    in_path = _save_uploaded(raw, "infer/input")
    img = Image.open(in_path).convert("RGB")
    edited = _apply_simple_edit(img, instruction)
    out_dir = os.path.join(settings.MEDIA_ROOT, "infer/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{uuid.uuid4().hex}.png")
    edited.save(out_path)
    task = InferenceTask.objects.create(status="done", output_path=out_path)
    data = InferenceTaskSerializer(task).data
    data["output_url"] = request.build_absolute_uri(settings.MEDIA_URL + "infer/output/" + os.path.basename(out_path))
    return JsonResponse(data)

@api_view(["GET"])
def task_status(request, task_id):
    try:
        t = InferenceTask.objects.get(id=task_id)
    except InferenceTask.DoesNotExist:
        return JsonResponse({"error": "not_found"}, status=404)
    return JsonResponse(InferenceTaskSerializer(t).data)
