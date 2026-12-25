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

1. `runs-on: ubuntu-latest` — standard GitHub-hosted Linux runner suitable for Java/Gradle. This is a moving latest-stable image label, not a pinned Ubuntu release.
2. `actions/checkout@v7` — official checkout major, verified against the official releases page and Marketplace (v7.0.1 latest stable at research time).
3. `build/libs/user-service.jar` — `build.gradle` sets `bootJar.archiveFileName` to `user-service.jar`; the clean local build confirms the concrete output path.

The workflow uses `setup-java@v6` because current official setup-java docs mark v4 deprecated and recommend v6. It retains `upload-artifact@v4` as specified. Artifact path misses fail through `if-no-files-found: error`.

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
          sha256sum build/libs/user-service.jar
          jar tf build/libs/user-service.jar | grep -q '^META-INF/MANIFEST.MF$'
          jar tf build/libs/user-service.jar | grep -q '^BOOT-INF/classes/'
          jar tf build/libs/user-service.jar | grep -q '^BOOT-INF/lib/'
      - name: Upload Artifact
        uses: actions/upload-artifact@v4
        with:
          name: user-service-artifact
          path: build/libs/user-service.jar
          retention-days: 3
          if-no-files-found: error
```

`bootJar` creates a Spring Boot executable archive; it does not start the application or require a live PostgreSQL instance. Actions artifacts are run-scoped outputs with the requested three-day retention. A Release asset is separate and is not governed by `retention-days`.

## Remote verification and artifact

Fill these values from actual GitHub Actions/API output after submission:

- Final successful run: pending
- Final HEAD: pending
- Artifact ID/name/archive size: pending
- Extracted JAR size and SHA-256: pending
- Artifact creation/expiration: pending

See [`docs/artifact-verification.md`](docs/artifact-verification.md), [`docs/research-notes.md`](docs/research-notes.md), and [`homework/session_07/exercise_02/linux_commands.txt`](homework/session_07/exercise_02/linux_commands.txt).

## Reproduction

```bash
chmod +x ./gradlew
./gradlew clean bootJar
ls -lh build/libs/user-service.jar
sha256sum build/libs/user-service.jar
```

Workflow artifacts can be retrieved with `gh run download RUN_ID --name user-service-artifact --dir /tmp/quickbite-user-service-artifact`. The verified JAR in the Release must come from that download, not a separate local build.
