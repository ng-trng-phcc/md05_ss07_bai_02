# Session 07 — Exercise 02: CI Workflow & Artifact Management

[![User Service CI](https://github.com/ng-trng-phcc/md05_ss07_bai_02/actions/workflows/ci.yml/badge.svg)](https://github.com/ng-trng-phcc/md05_ss07_bai_02/actions/workflows/ci.yml)

## Mục tiêu

Hoàn thiện GitHub Actions CI cho QuickBite user-service, build executable Spring Boot JAR bằng Gradle Wrapper, upload file đúng với artifact name `user-service-artifact`, lưu 3 ngày, sau đó tải artifact từ chính final successful workflow run để kiểm tra cấu trúc và checksum.

## Source provenance

- Source repo: https://github.com/ng-trng-phcc/md05_ss05_bai_04
- Source commit: `5734a76ee28cc9a4fd164294fc3ac2b0080b2b9a`
- Source path: `user-service/`
- Java toolchain 17; Spring Boot 4.1.0; Gradle Wrapper 9.5.1.
- Source application/package/build files are retained; no business logic is renamed or rewritten.

## Ba giá trị đã hoàn thiện

1. `runs-on: ubuntu-latest` — hosted Linux runner tiêu chuẩn phù hợp Java/Gradle; đây là moving label, không phải Ubuntu release cố định. Implementation run thật dùng **Ubuntu 26.04.1 LTS** (`ubuntu-26.04`, image `20261214.36.1`).
2. `actions/checkout@v7` — official checkout lấy commit được push vào `$GITHUB_WORKSPACE`. [Official releases](https://github.com/actions/checkout/releases) và [Marketplace](https://github.com/marketplace/actions/checkout) xác nhận **v7.0.1** latest stable; v7 dùng Node 24 và hosted runner `2.338.2` đáp ứng yêu cầu.
3. `build/libs/user-service.jar` — `build.gradle` đặt `bootJar.archiveFileName = 'user-service.jar'`, không override destination directory. Local `clean bootJar` trên Java17 và remote CI xác nhận đúng file này, **66,720,259 bytes**.

Workflow dùng `setup-java@v6` vì [official setup-java docs](https://github.com/actions/setup-java#older-versions) đánh dấu v1–v4 deprecated và khuyến nghị v6; yêu cầu Java17/Temurin giữ nguyên. Đây là ngoại lệ version có căn cứ support, không nâng cấp mọi action. `upload-artifact@v4` giữ nguyên đề bài; log có Node20 deprecation warning nhưng upload thật thành công trên hosted runner. `if-no-files-found: error` chặn upload xanh giả khi path sai.

## Workflow đề bài còn thiếu

Reference nguyên bản được lưu ngoài active workflows tại [`docs/legacy/ci.yml`](docs/legacy/ci.yml), không được GitHub nhận diện là workflow chạy.

```yaml
name: User Service CI
on:
  push:
    branches:
      - main
jobs:
  build_job:
    runs-on: [___]
    steps:
      - name: Checkout code
        uses: [___]
      - name: Setup Java JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: '17'
          distribution: temurin
      - name: Build Jar
        run: |
          chmod +x ./gradlew
          ./gradlew bootJar
      - name: Upload Artifact
        uses: actions/upload-artifact@v4
        with:
          name: user-service-artifact
          path: [___]
          retention-days: 3
```

## CI workflow

```yaml
name: User Service CI

on:
  push:
    branches:
      - main

permissions:
  contents: read

jobs:
  build_job:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v7
      - name: Setup Java JDK 17
        uses: actions/setup-java@v6
        with:
          java-version: '17'
          distribution: temurin
      - name: Build Jar
        run: |
          chmod +x ./gradlew
          ./gradlew clean bootJar
      - name: Verify generated JAR
        run: |
          ls -lh build/libs/
          test -s build/libs/user-service.jar
          stat -c 'JAR size: %s bytes' build/libs/user-service.jar
          sha256sum build/libs/user-service.jar
          jar tf build/libs/user-service.jar > "$RUNNER_TEMP/jar-contents.txt"
          grep -q '^META-INF/MANIFEST.MF$' "$RUNNER_TEMP/jar-contents.txt"
          grep -q '^BOOT-INF/classes/' "$RUNNER_TEMP/jar-contents.txt"
          grep -q '^BOOT-INF/lib/' "$RUNNER_TEMP/jar-contents.txt"
      - name: Upload Artifact
        uses: actions/upload-artifact@v4
        with:
          name: user-service-artifact
          path: build/libs/user-service.jar
          retention-days: 3
          if-no-files-found: error
```

`bootJar` tạo executable archive Spring Boot với launcher, application classes/resources và dependency JARs trong `BOOT-INF`. Nó không khởi động ứng dụng và không cần PostgreSQL runtime. File `gradlew` giữ Git mode nguồn `100644`; CI cấp execute bit bằng `chmod +x` trước khi gọi Wrapper.

## Remote verification and artifact

Implementation run dùng cho ảnh và tài liệu: **[51779573292](https://github.com/ng-trng-phcc/md05_ss07_bai_02/actions/runs/51779573292)**, commit `d41a5a635787c24bca9745fff05b1359956be076`, completed/success. Checkout, Java17 setup, build, JAR verification và artifact upload đều success.

| Nội dung kiểm chứng | Kết quả thực tế |
|---|---|
| Artifact | `user-service-artifact`, ID `17846203231` |
| ZIP artifact size | 60,033,742 bytes |
| JAR bên trong | `user-service.jar`, 66,720,259 bytes |
| CI JAR hash = downloaded JAR hash | `d1b04668dfb864e410e90948aed029d07d9560f13b183cdb68b0e78a4812d386` |
| Created / expires (UTC) | `2026-12-25T11:43:16Z` / `2026-12-28T11:43:14Z` |
| Executable archive validation | ZIP CRC hợp lệ, manifest + launcher + BOOT-INF/classes + BOOT-INF/lib |

Final submission commit sẽ kích hoạt **run khác**. Final HEAD run URL, artifact ID/timestamps/hash và kết quả re-download cuối nằm trong **[Release notes ss07-bai-02](https://github.com/ng-trng-phcc/md05_ss07_bai_02/releases/tag/ss07-bai-02)** và báo cáo bàn giao; không ghi đè run ID ảnh cũ hay tạo vòng lặp evidence commit.

Tài liệu: [research notes](docs/research-notes.md), [artifact verification](docs/artifact-verification.md), [actual Linux commands](homework/session_07/exercise_02/linux_commands.txt), [logs/API results](homework/session_07/exercise_02/logs/).

## Artifact lifecycle

`upload-artifact` tải output của job lên storage gắn với run. `retention-days: 3` giữ Actions artifact khoảng 72 giờ, sau đó có thể hết hạn; ZIP digest khác JAR SHA-256. Giữ đúng 3 ngày, không tăng retention để giữ bài nộp.

Release asset là bản phân phối versioned theo tag, không bị `retention-days` chi phối. Release JAR là **file tải từ artifact của final successful run**, không dùng local rebuild thay thế. Checksum đi kèm cho phép kiểm chứng bản tải dài hạn.

## Evidence

Browser riêng và focused Kitty trên workspace 10; ảnh 04/06 hiển thị official API/logs vì public browser session yêu cầu login mới xem step logs. Không dựng lại UI, không có token/agent window.

![Completed workflow](homework/session_07/exercise_02/01_completed_ci_workflow.png)
![Local build](homework/session_07/exercise_02/02_local_gradle_build_success.png)
![Successful run](homework/session_07/exercise_02/03_github_actions_success.png)
![CI steps](homework/session_07/exercise_02/04_all_ci_steps_success.png)
![Artifacts section](homework/session_07/exercise_02/05_user_service_artifact.png)
![Upload logs](homework/session_07/exercise_02/06_artifact_upload_logs.png)
![Downloaded JAR verification](homework/session_07/exercise_02/07_downloaded_jar_verification.png)
![Integrity comparison](homework/session_07/exercise_02/08_artifact_integrity_verified.png)

## Reproduction

```bash
chmod +x ./gradlew
java -version # JDK 17
./gradlew --version
./gradlew clean bootJar
ls -lh build/libs/user-service.jar
sha256sum build/libs/user-service.jar
```

Host ban đầu chỉ có Java21 nên build báo thiếu toolchain17. Đã dùng JDK Temurin17 tạm thời kiểm chứng checksum, set `JAVA_HOME` cho process, không thay system Java hay build scripts. Xem research notes và local build log. Không chạy unit/integration tests hay deploy production; inherited development DB/JWT fallbacks và demo accounts không dành cho production.

## Download artifact

```bash
gh run download 51779573292 --repo ng-trng-phcc/md05_ss07_bai_02 \
  --name user-service-artifact --dir /tmp/quickbite-user-service-artifact
sha256sum /tmp/quickbite-user-service-artifact/user-service.jar
unzip -t /tmp/quickbite-user-service-artifact/user-service.jar
```

Lệnh trên dùng implementation run trước khi hết hạn; final run ID thật được ghi trong Release notes. Sau expiry, tải [Release JAR](https://github.com/ng-trng-phcc/md05_ss07_bai_02/releases/download/ss07-bai-02/user-service.jar) và [checksum](https://github.com/ng-trng-phcc/md05_ss07_bai_02/releases/download/ss07-bai-02/user-service.jar.sha256).

Official references: [hosted runners](https://docs.github.com/en/actions/reference/runners/github-hosted-runners), [checkout](https://github.com/actions/checkout), [setup-java](https://github.com/actions/setup-java), [upload-artifact](https://github.com/actions/upload-artifact), [artifact lifecycle](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts), [Spring Boot packaging](https://docs.spring.io/spring-boot/gradle-plugin/packaging.html).
