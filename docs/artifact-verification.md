# Kiểm chứng artifact — QuickBite user-service

## Run dùng cho tài liệu và ảnh minh chứng

Đây là **implementation run trước final submission commit**. Sau push commit tài liệu/evidence, final HEAD sẽ có run mới; run URL và artifact metadata cuối được công bố trong Release notes và báo cáo bàn giao, không tạo vòng lặp commit chỉ để chụp lại ảnh.

- Workflow: `User Service CI`; job: `build_job`.
- Run ID: **51779573292**.
- URL: https://github.com/ng-trng-phcc/md05_ss07_bai_02/actions/runs/51779573292
- Commit: `d41a5a635787c24bca9745fff05b1359956be076`.
- Run và job: completed / success.
- Checkout code, Setup Java JDK 17, Build Jar, Verify generated JAR, Upload Artifact: **success** (API job/step output lưu trong thư mục logs).
- Runner: Ubuntu 26.04.1 LTS, image `ubuntu-26.04`, image version `20261214.36.1`, runner `2.338.2`.
- Java: Temurin `17.0.21+2`; Gradle Wrapper: `9.5.1`; `:bootJar`, `BUILD SUCCESSFUL in 39s`.

## Artifact metadata từ GitHub REST API

| Thuộc tính | Giá trị |
|---|---|
| Artifact name | `user-service-artifact` |
| Artifact ID | `17846203231` |
| Run ID | `51779573292` |
| ZIP archive size | **60,033,742 bytes** (UI hiển thị 57.3 MB) |
| Expired tại lúc kiểm tra | `false` |
| Created UTC | `2026-12-25T11:43:16Z` |
| Expires UTC | `2026-12-28T11:43:14Z` |
| Retention | `3` ngày, xấp xỉ 72 giờ (API timestamp tạo/finalize lệch vài giây) |
| Artifact ZIP digest | `sha256:af2937dca11d6ff5c7f99eac9a28a3a6430629ec10318145069c751fae6ad7be` |

URL: https://github.com/ng-trng-phcc/md05_ss07_bai_02/actions/runs/51779573292/artifacts/17846203231

Digest ở bảng trên là **ZIP artifact**, không phải hash của JAR bên trong.

## Download và integrity của JAR

Lệnh thực sự đã chạy, exit thành công:

```bash
gh run download 51779573292 --name user-service-artifact \
  --dir /tmp/opencode/ss07-bai02/implementation-artifact
find /tmp/opencode/ss07-bai02/implementation-artifact -type f -print
sha256sum /tmp/opencode/ss07-bai02/implementation-artifact/user-service.jar
```

Artifact đã giải nén chỉ chứa **`user-service.jar`**, 66,720,259 bytes, không có unrelated files. Path lúc CI tạo file: **`build/libs/user-service.jar`**.

```text
Remote CI JAR SHA-256:
d1b04668dfb864e410e90948aed029d07d9560f13b183cdb68b0e78a4812d386

Downloaded JAR SHA-256:
d1b04668dfb864e410e90948aed029d07d9560f13b183cdb68b0e78a4812d386

Comparison: MATCH
```

Remote hash được lấy từ output **Verify generated JAR** của chính run `51779573292`, không lấy từ local JAR. Downloaded JAR được hash độc lập sau `gh run download`.

## Kiểm tra executable archive

- `unzip -t`: **No errors detected**; Python `ZipFile.testzip()` cũng trả về `None`.
- `META-INF/MANIFEST.MF`: có.
- `Main-Class`: `org.springframework.boot.loader.launch.JarLauncher`.
- `Start-Class`: `com.quickbite.user_service.UserServiceApplication`.
- `Spring-Boot-Version`: `4.1.0`; `Build-Jdk-Spec`: `17`.
- `BOOT-INF/classes/`: có, 63 entries.
- `BOOT-INF/lib/`: có, 110 entries.
- Không khởi động ứng dụng hoặc PostgreSQL chỉ để kiểm tra packaging.

## Local build khác remote artifact

Local Java 17 build thành công, output cùng tên, 66,720,259 bytes và hash `d1b04668dfb864e410e90948aed029d07d9560f13b183cdb68b0e78a4812d386`. Trong lần kiểm tra này local và implementation remote hash trùng nhau, nhưng **không suy rộng thành cam kết reproducible build cho mọi môi trường**. Điều kiện bắt buộc là remote CI hash = downloaded artifact hash của cùng run; Release chỉ dùng JAR tải từ final HEAD run.

## Lifecycle / tải về sau này

- Actions artifact gắn với run và sẽ hết hạn theo `retention-days: 3`; không tăng retention để giữ bài nộp.
- Release asset là bản copy phân phối theo tag `ss07-bai-02`, không phụ thuộc retention của Actions. JAR Release phải có nguồn từ final successful run download.
- Final run/ID/expiry/hash được ghi trong Release notes: https://github.com/ng-trng-phcc/md05_ss07_bai_02/releases/tag/ss07-bai-02
- Trước khi artifact hết hạn, tải bằng `gh run download RUN_ID --name user-service-artifact --dir DIRECTORY` với RUN_ID thật từ Release notes.
- Sau expiry, dùng Release JAR và checksum kèm theo; không rebuild local để thay thế artifact.

## Tính xác thực của ảnh

Browser riêng trên workspace 10 chụp workflow, run summary và artifact row thật. GitHub yêu cầu sign-in để xem log trong phiên browser này; vì vậy ảnh 04/06 dùng Kitty hiển thị API results/logs thật đã lấy bằng GitHub CLI có xác thực, không dựng lại GitHub UI. Ảnh 02 hiển thị transcript local build thật. Ảnh 07/08 đọc chính downloaded JAR và so sánh hash với chính log remote run. Focused-window capture bằng `grim -T` không chứa agent window, token hoặc ứng dụng khác.

Logs gốc và API JSON: [`../homework/session_07/exercise_02/logs/`](../homework/session_07/exercise_02/logs/). Không có workflow failure remote nào trong implementation run; lỗi local duy nhất là thiếu JDK17 và được giải quyết bằng JDK tạm, không sửa source.
