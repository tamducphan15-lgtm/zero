import os

# openpyxl kéo theo numpy, và numpy giữ chỗ 32 MB cho mỗi nhân của máy: 640 MB ở máy 20 nhân, trong khi Zero không tính gì cần tới. Phải đặt trước khi numpy được gọi.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
