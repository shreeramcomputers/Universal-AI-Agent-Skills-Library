# Universal Android Extension Engineering Template

**Document type:** Vendor-neutral engineering baseline for Java-based Android extensions and reusable app-builder components  
**Version:** 1.0.0  
**Prepared:** 14 December 2026  
**Scope:** Niotron, Kodular, App Inventor, and other Android extension builders  
**Status:** Reusable engineering standard; not a guarantee that a particular builder/compiler supports every API

## 1. Mandatory language baseline

- Android extension source code must use **Java 11 language/source compatibility**.
- Before writing or changing source, verify the exact builder/extension processor, compiler, JDK, annotation processor, SDK stubs, and build pipeline support Java 11.
- If the actual toolchain cannot compile Java 11, stop and report the incompatibility. Do not silently downgrade to Java 8 or another level, and do not switch to Kotlin or another language without the owner's explicit approval.
- Use only APIs and syntax accepted by the verified toolchain. Java 11 source compatibility does not imply that every Android API is available at compile time or runtime.

## 2. Immutable package identity and class naming

### 2.1 Owner-defined package base prefix

- The package base prefix is a project identity setting supplied or explicitly approved by the owner.
- Once established, it is immutable. AI agents and developers must never change, replace, shorten, re-case, or infer a different prefix.
- Each owner/user must use their own independently supplied or approved prefix. Never reuse another owner's prefix or infer one from a sample, organization name, repository, or previous user.
- On an owner's first extension setup, ask for their base prefix once and save it only in that owner's explicitly authorized private memory. For later extensions, retrieve that saved prefix and ask only to confirm the new public class name; do not ask for the prefix again.
- `org.exampleowner.` below is a fictional documentation-only example, not a default. Never copy it into a real project. Replace it only with the current owner's own saved/approved prefix.
- Example base prefix: `org.exampleowner.`
- Store the exact prefix in project documentation/configuration and reuse it in source, annotations, metadata, build files, generated artifacts, and release documentation.
- A different project may have a different owner-defined prefix. The example is not a universal default.

### 2.2 Package suffix derived from public class name

Unless the owner explicitly specifies a different complete package mapping:

1. Take the declared public extension class name.
2. Convert the class name to lowercase using locale-independent ASCII rules.
3. Append it to the unchanged owner-defined base prefix.
4. Validate that the resulting suffix and all package segments are legal Java identifiers.
5. Verify that package declaration, extension metadata, builder registration, build configuration, and release manifest all agree.

Example:

| Field | Value |
|---|---|
| Public class name | `SampleExtension` |
| Owner-defined base prefix | `org.exampleowner.` |
| Derived package suffix | `sampleextension` |
| Complete package | `org.exampleowner.sampleextension` |

Changing the class name may change the derived suffix, but it must never change the base prefix. If a package identity already exists, preserve it; do not rename it merely to satisfy a new convention. Any package migration requires explicit owner approval, impact analysis, compatibility plan, and artifact/documentation updates.

## 3. Builder and compiler preflight

Before implementation, record:

- Builder and exact IDE/extension processor version.
- Java/JDK compiler version and configured source/target/release level.
- Annotation processor and available Android SDK stubs.
- compileSdk, minSdk, targetSdk and supported device API range, where applicable.
- Dependencies, build method, distribution route, and test devices.
- Whether each required annotation, Android symbol, and library type exists in the actual compile-time stubs.

Do not infer compiler support from an IDE sign-in page, marketing page, or a successful build of an unrelated project.

## 4. Architecture and API contracts

- Preserve existing public blocks, method names, parameter order/types, events, annotations, metadata, and behavior unless an approved change requires otherwise.
- Keep package/class identity consistent across Java source, extension metadata, build files, AIX/JAR artifacts, documentation, download routes, and checksums.
- Use bounded executors or the builder's supported asynchronous mechanism for network/background work. Do not create an unbounded thread per call.
- Deliver UI callbacks on the main thread through the builder-supported API.
- Handle timeouts, cancellation, duplicate requests, component destruction, and late callbacks.
- Close streams, cursors, response bodies, and other resources deterministically; use try-with-resources where supported.
- Keep secrets out of source, public repositories, artifacts, logs, and client-side constants.

## 5. Android compatibility, privacy and distribution

- Verify current official Android documentation for each API and behavior change.
- Review permissions, exported components, intent filters, package visibility, storage, notifications, background execution, WebView bridges, IPC, cryptography, and privacy as relevant.
- Separate compiler compatibility, Android runtime behavior, and Google Play/distribution policy. A successful compile does not prove runtime compatibility or store approval.
- Request only permissions needed for a clear user-facing purpose. Explain disclosure, consent, retention, deletion, and fallback behavior.
- Test the minimum supported API, representative intermediate APIs, and the newest supported API. Record device/API coverage and failures.
- Re-check current Google Play requirements before a release; do not rely on stale policy dates.

## 6. Required verification gates

Report each state separately:

1. Source inspected.
2. Package/class identity verified.
3. Builder metadata and annotation contract verified.
4. Java 11 compilation passed with the actual target toolchain.
5. Unit/regression tests passed.
6. Runtime tests passed on named devices/API levels.
7. Permission/privacy review completed.
8. Distribution-policy review completed.
9. Artifact identity, version, filename, checksum, and documentation cross-check passed.

Never claim a build, runtime test, or policy approval without direct evidence. If the real builder/compiler or device is unavailable, mark that gate NOT TESTED or BLOCKED.

## 7. Change control

- Inspect the complete existing source and project configuration before changing anything.
- Propose the smallest compatible diff and identify package/API compatibility impact.
- Obtain owner approval for package migrations, public API breaks, new permissions, destructive changes, or release publication.
- Update tests, metadata, documentation, release notes, and checksums wherever affected.
- Preserve a reproducible record of toolchain versions and test evidence.
