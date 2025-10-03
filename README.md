# AI Competition Platform (Mini Kaggle)

Dự án này mô phỏng một nền tảng thi AI (như Kaggle) chạy **local** bằng Docker.  
Người chơi có thể nộp file kết quả (CSV) — hệ thống sẽ lưu file, enqueue job, worker tải file xuống so sánh với ground-truth (`labels.csv`) và chấm điểm.

---

## Kiến trúc chính

- **FastAPI (backend)**: API để tạo submission, nhận thông báo hoàn tất, hiển thị kết quả.  
- **MinIO (S3-like)**: lưu trữ các file submission.  
- **Redis**: message broker cho Celery.  
- **Celery (worker)**: xử lý chấm điểm bất đồng bộ.  
- **PostgreSQL**: lưu metadata (có sẵn file cấu hình, có thể mở rộng lưu điểm/leaderboard).  
- **Sample data**: `sample_data/labels.csv`, `sample_data/sample_submission.csv`, `sample_data/submission.csv`.

---

## Yêu cầu

- Docker Desktop (với WSL2 recommended)  
- `mc` (MinIO client) — dùng để upload/test dễ dàng  
- PowerShell / bash  
- Python (nếu muốn chạy backend local dev mode)  

---

## Cách chạy (quickstart)

### 1. Khởi động toàn bộ hệ thống
```bash
docker compose up --build
```
- Backend: http://localhost:8000  
- MinIO Console: http://localhost:9001 (user/pass: `minioadmin/minioadmin`)  

### 2. Cấu hình MinIO client (1 lần)
```bash
mc alias set local http://localhost:9000 minioadmin minioadmin
mc ls local            # kiểm tra kết nối
mc mb local/ai-competition   # tạo bucket (nếu chưa có)
```

---

## Luồng submit (Public Test)

### A. Tạo submission
```powershell
$res = Invoke-RestMethod -Uri "http://localhost:8000/api/submit-file?team_id=1&challenge_id=1" -Method POST
$res
# Trả về: submission_id, upload_url, s3_key
```

### B. Upload file submission.csv
Cách an toàn (dùng `mc`):
```powershell
mc cp sample_data\submission.csv local/ai-competition/submissions/1/1/<submission_id>.csv
```

### C. Hoàn tất submission (enqueue job)
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/submissions/$($res.submission_id)/complete" -Method POST
```

### D. Kiểm tra worker log
```bash
docker compose logs -f worker
```
Kết quả:
```
[Worker] Submission <id> scored: 0.8000
```

---

## Format file CSV

### labels.csv (ground-truth, worker dùng)
```csv
id,label_true
1,0
2,1
3,0
4,1
```

### sample_submission.csv (file mẫu cho user)
```csv
id,label_pred
1,
2,
3,
4,
```

### submission.csv (file người chơi nộp)
```csv
id,label_pred
1,0
2,1
3,0
4,1
```

---

## Lỗi thường gặp

- **`SignatureDoesNotMatch` khi upload**  
  → Dùng `mc cp` hoặc `curl`, không dùng `Invoke-RestMethod PUT`.  

- **Backend trả URL với host `minio:9000`**  
  → Trong `.env`, để `S3_ENDPOINT=http://minio:9000` (cho backend/worker), nhưng khi trả về client thì map sang `http://localhost:9000`.
