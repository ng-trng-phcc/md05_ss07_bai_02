# Research notes — SS07 Exercise 02

## Source checked

- Repository: https://github.com/ng-trng-phcc/md05_ss05_bai_04
- Original commit: `5734a76ee28cc9a4fd164294fc3ac2b0080b2b9a`
- Project directory: `user-service/` (standalone Gradle project)
- Java toolchain: 17; Spring Boot plugin: 4.1.0; Wrapper distribution: Gradle 9.5.1.
- The source build config explicitly sets `tasks.named('bootJar') { archiveFileName = 'user-service.jar' }`. No custom destination directory is set. Project name: `user_service`; version: `0.0.1-SNAPSHOT` (overridden filename has no version suffix).

## Completed workflow values and evidence basis

1. **Runner — `ubuntu-latest`.** GitHub's hosted runners reference lists this as a standard x64 Linux hosted runner. The `-latest` alias tracks GitHub's latest stable image; it is not a fixed Ubuntu release. The actual image/OS will be recorded from the successful run's `Set up job` log.
2. **Checkout — `actions/checkout@v7`.** The official checkout README and Marketplace list v7.0.1 as latest stable, and usage examples use the v7 major tag. It checks the triggering repository into `$GITHUB_WORKSPACE`, so later steps can access source and `gradlew`. Using `@v7` tracks compatible v7 updates.
3. **Artifact path — `build/libs/user-service.jar`.** `build.gradle` explicitly sets the `bootJar` archive file name, and Gradle archive tasks compose `destinationDirectory + archiveFileName`. The actual Java 17 local `clean bootJar` created this exact file, 66,720,259 bytes. Implementation CI independently confirmed that path and size.

`bootJar` is Spring Boot's executable JAR task and packages application classes/resources and runtime dependencies. The workflow verifies the file is non-empty, prints its SHA-256, and checks manifest/`BOOT-INF` entries before upload. The exact file path and `if-no-files-found: error` prevent a green upload step with a missing/wrong artifact.

## Action versions

- `actions/checkout@v7`: current official stable major observed in the official repo release page and Marketplace.
- `actions/setup-java@v6`: the official `actions/setup-java` README marks v1–v4 deprecated and demonstrates v6; Java 17 and Temurin remain supported inputs.
- `actions/upload-artifact@v4`: retained as assigned. Its official README documents name/path, `retention-days` and `if-no-files-found`; v4 is supported on GitHub.com (the README's v4+ GHES limitation is not applicable to this github.com repository).

## Artifact retention and lifecycle

`retention-days: 3` configures the Actions artifact lifetime, not GitHub Release asset lifetime. The uploaded artifact ZIP is associated with a workflow run; the JAR inside has its own size and SHA-256. The REST metadata's `size_in_bytes`/`digest` describe the artifact archive and must not be confused with the downloaded JAR checksum. A Release asset is a separate long-lived copy; this assignment will attach only the JAR downloaded from the final successful run.

## Kết quả kiểm chứng thực tế

- Latest checkout release verified via GitHub API: **v7.0.1**, published `2026-07-20T15:10:05Z`, https://github.com/actions/checkout/releases/tag/v7.0.1. `v7/action.yml` uses `node24`; hosted runner `2.338.2` in the successful run satisfies Node 24's runner minimum `2.327.1`.
- Actual hosted image: **Ubuntu 26.04.1 LTS**, `ubuntu-26.04`, image `20261214.36.1`, not inferred from the moving label. Logs contain the image release URL.
- Setup-java support exception: https://github.com/actions/setup-java#older-versions explicitly marks v1–v4 deprecated. This is the documented reason for the single mandated action-version exception: v4 → v6, latest v6 release v6.3.0. `upload-artifact@v4` is retained and its **v4 `action.yml`** was inspected to avoid using inputs exclusive to newer majors.
- Local system Java 21 alone failed with `Cannot find a Java installation ... languageVersion=17 ... Toolchain download repositories have not been configured`. No source change was required. A temporary Temurin **17.0.21.1+2** JDK from the official Adoptium API was checksum-verified and selected using process-local `JAVA_HOME`/`PATH`. Original system Java and global configuration were untouched.
- Local JDK archive SHA-256: `0b0ac5eab6db6abaec68c9913bcddb31321e5da411c45073d520d9c125e6f7b4`.
- `./gradlew clean bootJar` then succeeded in 25s; Gradle 9.5.1, launcher JVM 17.0.21.1; JAR has `Build-Jdk-Spec: 17`, `Spring-Boot-Version: 4.1.0`, `Main-Class: org.springframework.boot.loader.launch.JarLauncher`, `Start-Class: com.quickbite.user_service.UserServiceApplication`.
- Implementation remote run `51779573292` completed successfully on commit `d41a5a635787c24bca9745fff05b1359956be076`, with Java Temurin 17.0.21+2; all five mandatory steps succeeded. The artifact downloaded with `gh run download` contains only the expected executable JAR, and its hash matches that run's build log.
- `upload-artifact@v4` emitted a Node 20 deprecation notice; GitHub hosted runner automatically ran it on Node 24 and upload succeeded. No unsupported inputs or version substitution were necessary.
- Build uses `clean bootJar` to ensure the archive is generated in this invocation. `jar tf` is written to a temporary listing before `grep -q`; this avoids a producer SIGPIPE under Actions' `bash -eo pipefail` shell.

## Bảo toàn source và giới hạn

47 copied source/build/Wrapper files compared byte-for-byte with the approved source before publication. Only assignment workflow/docs and `.gitignore` safety rules are new; `gradlew` remains Git mode `100644` and workflow explicitly grants execute permission. Inherited development DB/JWT fallback values and demo accounts are not production secrets; no private `.env`, tokens or private keys were copied. Unit/integration tests and application runtime are not exercised by `bootJar`; no database, Docker, VM or deployment is started.

## Official references consulted

- GitHub-hosted runners: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
- Official checkout action: https://github.com/actions/checkout
- Checkout releases: https://github.com/actions/checkout/releases
- Checkout Marketplace: https://github.com/marketplace/actions/checkout
- Official Java setup action: https://github.com/actions/setup-java
- Official upload-artifact action and inputs: https://github.com/actions/upload-artifact
- Workflow artifact concepts: https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts
- Spring Boot Gradle executable archive packaging: https://docs.spring.io/spring-boot/gradle-plugin/packaging.html
- Gradle archive filename/destination properties: https://docs.gradle.org/current/dsl/org.gradle.api.tasks.bundling.AbstractArchiveTask.html
