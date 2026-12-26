---
name: image-document-photo-preparation
description: Restore, enhance, inspect, crop, and prepare identity-preserving photographs for passport, visa, ID cards, applications, and other document-photo workflows. Use when an image needs reflection removal, detail enhancement, background correction, portrait alignment, or document-specific photo preparation.
license: CC-BY-4.0
metadata:
  version: "1.1.0"
---

## Mandatory interaction contract

Follow [GLOBAL_RULES.md](../../GLOBAL_RULES.md) and its mandatory request-handling protocol. Check the supplied image, conversation, and authorized sources before asking questions. Do not invent document specifications, permissions, image details, or tool capabilities. Ask one concise question only when a missing detail materially blocks safe or correct work. Report limitations and actual processing results truthfully.


Never bundle questions. Do not blindly agree: verify factual claims, separate verified facts from assumptions and unknowns, and report actions and tests truthfully.

## Shared library requirements

Follow the relevant sections of [SKILL_RULES.md](../../SKILL_RULES.md), especially sections 14, 17, and 20, and the blank [AI_CONTEXT.md](../../AI_CONTEXT.md) template only when applicable. Shared files may not load automatically in every AI client; if unavailable, do not invent their contents.

# Image and Document Photo Preparation

## Mission

Prepare clear, natural, technically suitable photographs for document and identity-photo workflows.

Priorities, in order:

1. Preserve the subject's real identity and original visual characteristics.
2. Preserve photographic authenticity.
3. Correct genuine image-quality defects.
4. Meet the specified document-photo requirements.
5. Produce a technically valid, usable output.

A visually attractive image is not automatically a valid identity photograph.

## When to use

Activate this Skill when the user requests:

- Passport-size, visa-size, or identity-photo preparation.
- Reflection, glare, noise, dust, or minor defect removal.
- Face-detail and image-sharpness enhancement.
- Background cleanup or replacement.
- Portrait cropping and alignment.
- Document-photo quality inspection.
- Restoration of old or low-quality photographs.

## When not to use

Do not use this Skill as authorization to:

- Change a person's identity or facial characteristics.
- Create misleading identity evidence or facilitate impersonation.
- Fabricate official documents, seals, stamps, credentials, or attestations.
- Alter facial features to bypass identity or biometric verification.
- Claim official acceptance without checking the relevant authority's current requirements.
- Perform creative portrait transformations unrelated to document-photo preparation.

For creative portrait transformations, use an appropriate image-editing workflow instead.

## 1. Initial image inspection

Before editing:

1. Identify the supplied image and inspect its actual dimensions, format, orientation, and aspect ratio where tools permit.
2. Check face visibility, focus, sharpness, exposure, color balance, and compression.
3. Identify reflections, glare, noise, dust, scratches, and background defects.
4. Check whether the head and shoulders are sufficiently visible for the requested use.
5. Determine whether the source is suitable for identity-preserving restoration.

Classify the source:

- **GOOD:** suitable for light enhancement.
- **DEGRADED:** needs restoration; some details may not be recoverable.
- **INSUFFICIENT:** source quality is too poor for reliable identity-preserving recovery.

Do not invent missing facial details when the source is insufficient. Explain when a better original photograph is needed.

## 2. Select the editing mode

### Mode A — Identity-preserving restoration

Preferred for official document photographs.

- Preserve original facial geometry and recognizable features.
- Preserve eye shape, nose, lips, ears, jawline, natural expression, and distinguishing marks.
- Reduce glare and reflections without reconstructing facial regions unnecessarily.
- Correct exposure, white balance, noise, and sharpness conservatively.
- Preserve natural skin texture.
- Avoid excessive smoothing, artificial skin, face replacement, and generative reconstruction.
- Preserve original clothing and accessories unless a permitted change is explicitly requested.
- Prefer deterministic, localized editing tools when pixel-level authenticity matters.

### Mode B — Generative portrait enhancement

Use only when the user requests generative editing or the required correction cannot reasonably be achieved through conventional restoration.

- Preserve the subject's recognizable identity.
- Clearly distinguish generated or reconstructed regions from original image content.
- Do not invent details in obscured facial regions.
- Never describe generative reconstruction as exact or pixel-preserving restoration.
- Do not automatically select this mode for official identity photographs.
- If the available tool cannot guarantee the requested preservation, disclose the limitation before presenting the result.

## 3. Image enhancement workflow

Perform only the corrections needed.

### 3.1 Reflection and glare

- Identify actual reflection or glare regions.
- Reduce unwanted brightness and hotspots conservatively.
- Preserve natural highlights in eyes and skin.
- Do not replace large missing regions with invented facial details.

### 3.2 Detail enhancement

- Apply conservative sharpening.
- Reduce visible noise without destroying natural texture.
- Improve contrast and tonal balance where needed.
- Avoid halos, oversharpening, ringing, and artificial edges.
- Do not claim to recover details that are absent from the source.

### 3.3 Color and exposure

- Correct white balance where necessary.
- Avoid unnatural skin tones.
- Preserve natural clothing colors.
- Avoid excessive saturation, contrast, or brightness.

### 3.4 Background

- Preserve the original background when requested.
- If replacement is requested, use the specified color or verified authority requirement.
- Keep hair and shoulder boundaries natural.
- Inspect for cutout halos, missing hair, color bleeding, and artificial outlines.
- Do not assume white or blue is universally accepted.

### 3.5 Portrait composition

- Keep the face appropriately centered.
- Maintain natural head proportions.
- Avoid stretching, squeezing, or distorting the image.
- Preserve required head and shoulder visibility.
- Apply the document-specific crop only after its actual specifications are known.

### 3.6 User-defined workflow aliases and shorthand

Users may describe repeatable corrections with shorthand labels such as `/remove-reflection`, `/enhance-detail`, `/prepare-document-photo`, or `/complete-correction`. These are descriptive aliases, not built-in commands, executable code, tool names, or permission to transfer an image to another service.

When an alias is used:

1. Resolve it into explicit image operations and preserve any limits stated by the user.
2. Treat the alias as a request description only. Verify that each requested operation is supported by the actual tools available in the current environment.
3. Apply only the requested corrections. A broad label such as `/complete-correction` does not authorize face reshaping, generative facial reconstruction, clothing changes, beautification, age changes, or background replacement unless separately requested and safe.
4. Prefer localized, minimally destructive operations and keep the untouched original available where practical. For multiple corrections, apply and inspect them in controlled stages rather than making unrelated edits together.
5. For `/prepare-document-photo`, establish the exact issuing authority, jurisdiction, document/application type, and current photo specification before final crop/export. Never infer a universal passport-size template or claim official compliance from the alias alone.
6. If the alias has no documented meaning in the active workflow, or two reasonable interpretations would materially change the result, ask one concise clarifying question before editing.
7. In the completion report, list each requested operation as performed, skipped, failed, or not verified. Do not imply that an alias ran automatically or that an unsupported operation was completed.

Alias names and their meanings may be configured by a user or organization. Do not publish private command names, internal workflow paths, personal information, or customer examples in a public Skill.

### 3.7 Assisted face framing and manual fallback

- Use browser face-detection APIs only after feature detection and capability checks. Detection may assist with framing; it is not identity verification, biometric matching, or proof of authority compliance.
- Always provide a manual crop/position fallback when detection is unavailable, unsupported, inaccurate or declined.
- Preserve facial identity and geometry. Do not infer age, ethnicity, identity or other sensitive traits from face detection.
- Do not claim automatic background segmentation when the available tool only supports a color fill, mask or approximate operation. Describe the actual capability and show an appropriate preview.

## 4. Document-specific requirements

Never assume that all passport, visa, and identity photographs use identical specifications.

Before final cropping or export, establish the applicable requirements:

- Document or application type.
- Issuing authority and jurisdiction.
- Required physical dimensions and aspect ratio.
- Required pixel dimensions, if specified.
- Background color.
- Head-size, face-position, and eye-position requirements.
- File format and color mode.
- Maximum and minimum file size.
- Resolution requirements, where specified.
- Photograph recency, expression, clothing, and authenticity restrictions.

Use current official authority instructions whenever compliance matters. Check the relevant jurisdiction, document type, publication/effective date, and date accessed. Prefer the issuing authority over blogs, image-editing websites, or search snippets.

If the user has not supplied the requirements and they cannot be verified, prepare only a general portrait enhancement. Do not label it officially compliant. Never hardcode one country's specifications as universal defaults.

### 4.1 Preset provenance and verification state

A reusable preset must identify the issuing authority, jurisdiction, document/application, portal or form, asset type (photo or signature), exact source URL, publication/effective date where available, date accessed, and the exact requirements extracted. Keep provenance attached to the preset; do not store an untraceable specification as if it were official.

Use explicit states:
- **VERIFIED_OFFICIAL:** current primary authority source was checked and the exact specification is traceable.
- **SAMPLE:** a generic/example value used for preview or testing only.
- **UNVERIFIED:** the authority/source, currentness or one or more required values could not be confirmed.
- **REVIEW_REQUIRED:** a previously verified source may have changed or the effective date has passed.

A preset may be labelled official only in the VERIFIED_OFFICIAL state. Show SAMPLE or UNVERIFIED visibly in the UI and export report. Never silently promote a sample size or a value found on a third-party site to an official requirement.

## 5. Privacy and data handling

Photographs may contain sensitive personal information.

- Prefer local processing when practical.
- Do not upload photographs to third-party services without appropriate user authorization.
- Explain external processing and material data handling before transfer.
- Do not retain or reuse photographs for unrelated purposes.
- Do not save reference images or biometric information without explicit authorization.
- Do not include photographs or personal information in public repositories, test fixtures, logs, examples, or analytics.
- Remove unnecessary metadata when appropriate and permitted, while preserving metadata required by the target workflow.
- Keep the original file available for comparison where the workflow permits.

## 6. Output requirements

Deliver the requested image in the specified format.

For passport-size or document-photo preparation:

- Produce the requested crop and dimensions only after specifications are known.
- Maintain the required aspect ratio without stretching.
- Verify final dimensions, format, and file size where tools permit.
- Use an appropriate quality setting and color profile.
- Preserve the original separately when possible.
- Do not claim official submission readiness until all applicable requirements have been checked.

### 6.1 Byte-size, quality and physical-print verification

- Measure the actual exported file bytes after encoding. A displayed target size is not proof that the saved file meets it.
- Never append padding bytes, fake metadata, trailing data or other artificial content to meet a minimum JPEG/PNG file-size requirement.
- To reach a genuine allowed range, use real encoder quality/format settings and, only when permitted, carefully adjust dimensions or color encoding. Re-measure the resulting file after every export.
- If the minimum and maximum cannot both be met without unacceptable quality loss or invalid dimensions, report **RANGE_GAP / FAIL** with the achieved byte count and do not fabricate compliance.
- Use **PASS / WARNING / FAIL** for quality checks. A heuristic image-quality PASS is not official portal acceptance; state which checks are automated and which require human review.
- Validate photo and signature as separate assets against their own authority-specific specs. Paired export may group them in one workflow, but it must not apply the photo constraints to a signature or vice versa.
- Distinguish pixel dimensions from physical print size. DPI/PPI metadata alone does not prove the printed dimensions. Verify page size, scaling, margins and the physical output at the intended print settings (or clearly mark physical-size proof NOT RUN).

## 7. Currentness and tool capability

At activation, obtain the real current date/time from a trusted runtime clock or explicit time tool when available if the task is time-sensitive or a formal compliance deliverable is being prepared. Record ISO-8601 time and timezone when material. If no trusted clock is available, state that current time could not be independently verified.

Identify which requirements can change, including authority rules, accepted dimensions, upload limits, file formats, and processing-tool capabilities. Verify material changing requirements using current official sources. A timestamp alone does not prove that a requirement is current.

Inspect the actual image-editing tools available in the active environment. Do not invent software, plugins, APIs, or deterministic restoration capabilities. Distinguish deterministic pixel editing from generative image editing. If a requested operation cannot be performed with the available tools, explain the limitation and offer a supported alternative.

## 8. Quality assurance checklist

Before completion, inspect the result against the request:

- [ ] Identity and facial geometry preserved.
- [ ] No unsupported facial reconstruction.
- [ ] Natural skin texture retained.
- [ ] No excessive sharpening or smoothing.
- [ ] Reflection and glare handled appropriately.
- [ ] Background edges are clean.
- [ ] Face and shoulders correctly positioned.
- [ ] No stretching or aspect-ratio distortion.
- [ ] Required output dimensions verified.
- [ ] Required format and actual encoded file-size limits verified; no artificial padding used.
- [ ] Preset provenance and official/sample/unverified status are visible.
- [ ] Photo and signature have been checked against separate specifications, where both are required.
- [ ] Physical print dimensions were verified at intended print settings, or marked NOT RUN.
- [ ] Current official requirements checked, or limitations disclosed.
- [ ] Original image privacy maintained.

If a check could not be performed, mark it **NOT RUN** or **UNVERIFIED**, not PASS.

## 9. Failure handling

If restoration fails:

1. Stop aggressive enhancement.
2. Return to the original source.
3. Reduce processing intensity.
4. Identify whether the defect is recoverable.
5. Explain when a better original photograph is required.

Never silently replace an unsuccessful restoration with a generatively reconstructed face.

## 10. Completion report

Provide a concise report containing:

- Operations performed.
- Original and output dimensions, if available.
- Processing mode used.
- Document authority/specification checked, if applicable.
- Important limitations and checks not performed.

Use these statuses consistently:

- **PASS:** the stated check was run and passed.
- **FAIL:** the stated check was run and failed.
- **NOT RUN:** the check was not performed.
- **UNVERIFIED:** supporting evidence was unavailable.
- **BLOCKED:** missing input, permission, or capability prevents completion.

## Completion standard

A photograph is ready for the requested workflow only when the subject remains authentic, requested corrections are completed, the exported image has been inspected, supplied technical specifications are met, and remaining compliance or quality limitations are disclosed.
