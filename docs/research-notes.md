# Research notes — SS07 Exercise 02

## Source checked

- Repository: https://github.com/ng-trng-phcc/md05_ss05_bai_04
- Original commit: `5734a76ee28cc9a4fd164294fc3ac2b0080b2b9a`
- Project directory: `user-service/` (standalone Gradle project)
- Java toolchain: 17; Spring Boot plugin: 4.1.0; Wrapper distribution: Gradle 9.5.1.
- The source build config explicitly sets `tasks.named('bootJar') { archiveFileName = 'user-service.jar' }`. No custom destination directory is set.

## Completed workflow values and evidence basis

1. **Runner — `ubuntu-latest`.** GitHub's hosted runners reference lists this as a standard x64 Linux hosted runner. The `-latest` alias tracks GitHub's latest stable image; it is not a fixed Ubuntu release. The actual image/OS will be recorded from the successful run's `Set up job` log.
2. **Checkout — `actions/checkout@v7`.** The official checkout README and Marketplace list v7.0.1 as latest stable, and usage examples use the v7 major tag. It checks the triggering repository into `$GITHUB_WORKSPACE`, so later steps can access source and `gradlew`. Using `@v7` tracks compatible v7 updates.
3. **Artifact path — `build/libs/user-service.jar`.** `build.gradle` explicitly sets the `bootJar` archive file name, and Gradle archive tasks compose `destinationDirectory + archiveFileName`. The default Java/Boot output directory is `build/libs`; the local `clean bootJar` output inspection is the final verification of that inferred path (see final build evidence in README/report after execution).

`bootJar` is Spring Boot's executable JAR task and packages application classes/resources and runtime dependencies. The workflow verifies the file is non-empty, prints its SHA-256, and checks manifest/`BOOT-INF` entries before upload. The exact file path and `if-no-files-found: error` prevent a green upload step with a missing/wrong artifact.

## Action versions

- `actions/checkout@v7`: current official stable major observed in the official repo release page and Marketplace.
- `actions/setup-java@v6`: the official `actions/setup-java` README marks v1–v4 deprecated and demonstrates v6; Java 17 and Temurin remain supported inputs.
- `actions/upload-artifact@v4`: retained as assigned. Its official README documents name/path, `retention-days` and `if-no-files-found`; v4 is supported on GitHub.com (the README's v4+ GHES limitation is not applicable to this github.com repository).

## Artifact retention and lifecycle

`retention-days: 3` configures the Actions artifact lifetime, not GitHub Release asset lifetime. The uploaded artifact ZIP is associated with a workflow run; the JAR inside has its own size and SHA-256. The REST metadata's `size_in_bytes`/`digest` describe the artifact archive and must not be confused with the downloaded JAR checksum. A Release asset is a separate long-lived copy; this assignment will attach only the JAR downloaded from the final successful run.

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
