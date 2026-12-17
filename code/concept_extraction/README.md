# Few-shot examples for clinical concept extraction

These eight synthetic passages illustrate the extraction task. We wrote them after the study for teaching and reuse. They are not excerpts from publications, records of the original prompts, or an independent validation set. Each source ID and locator below belongs only to the demonstration.

[Original extraction protocol](../outputs/source_extraction_v07/Extraction_protocol.md) · [Machine-readable examples](examples.jsonl) · [Separate HPO crosswalk](crosswalk.md)

## Prompt

Extract schizophrenia symptom terms and related clinical observations from one source at a time. Copy each term or descriptive phrase exactly, together with the source ID and location. Copy an explicit definition when available. If absent, use null and retain any relevant description separately. Distinguish examples and assessment instructions from definitions. Do not infer a diagnosis, normalize labels, merge sources or assign HPO codes. Return a JSON array with one object per finding.

## Examples

Use the inputs and expected outputs as demonstrations. Keep the teaching notes and crosswalk outside the prompt. For a new document, supply its actual title, edition, page or item, and passage.

### 1. Auditory hallucinations

**Input · DEMO-01 · Paragraph 1**

> Auditory hallucinations involve hearing sounds when no corresponding external sound is present. Ask whether the person heard words, music or other sounds.

**Expected output**

```json
[
  {
    "source_id": "DEMO-01",
    "location": "Paragraph 1",
    "source_text": "Auditory hallucinations",
    "form": "named term",
    "definition": "Auditory hallucinations involve hearing sounds when no corresponding external sound is present.",
    "description": null
  }
]
```

Keep the sensory modality. The interview question does not establish a separate voice subtype.

### 2. Delusional perception

**Input · DEMO-02 · Paragraph 1**

> In delusional perception, a real event takes on an immediate and personally significant delusional meaning. The person may, for example, see an ordinary traffic light and take it as a message meant solely for them.

**Expected output**

```json
[
  {
    "source_id": "DEMO-02",
    "location": "Paragraph 1",
    "source_text": "delusional perception",
    "form": "named term",
    "definition": "In delusional perception, a real event takes on an immediate and personally significant delusional meaning.",
    "description": null
  }
]
```

The perception itself is real. Keep the interpretation separate from the illustrative traffic light.

### 3. Delusions of jealousy

**Input · DEMO-03 · Paragraph 1**

> Delusions of jealousy involve a fixed, unfounded belief that a partner is unfaithful despite evidence to the contrary.

**Expected output**

```json
[
  {
    "source_id": "DEMO-03",
    "location": "Paragraph 1",
    "source_text": "Delusions of jealousy",
    "form": "named term",
    "definition": "Delusions of jealousy involve a fixed, unfounded belief that a partner is unfaithful despite evidence to the contrary.",
    "description": null
  }
]
```

Retain the delusional quality and the relationship theme. Jealousy alone would lose both.

### 4. Gustatory hallucinations

**Input · DEMO-04 · Paragraph 1**

> The assessment lists gustatory hallucinations under perceptual symptoms. Record frequency during the previous month.

**Expected output**

```json
[
  {
    "source_id": "DEMO-04",
    "location": "Paragraph 1",
    "source_text": "gustatory hallucinations",
    "form": "named term",
    "definition": null,
    "description": null
  }
]
```

The passage names a symptom but gives no definition. The time window belongs to the assessment.

### 5. Perceiving an odor without an external source

**Input · DEMO-05 · Paragraph 1**

> The person describes perceiving an odor without an external source. The odor may be pleasant or unpleasant.

**Expected output**

```json
[
  {
    "source_id": "DEMO-05",
    "location": "Paragraph 1",
    "source_text": "perceiving an odor without an external source",
    "form": "descriptive phrase",
    "definition": null,
    "description": "The person describes perceiving an odor without an external source. The odor may be pleasant or unpleasant."
  }
]
```

Preserve the descriptive phrase. The passage gives no formal term or explicit definition. Do not invent one.

### 6. Visual hallucinations

**Input · DEMO-06 · Paragraph 1**

> Visual hallucinations occur when a person sees something without a corresponding visual stimulus. Examples include figures and scenes.

**Expected output**

```json
[
  {
    "source_id": "DEMO-06",
    "location": "Paragraph 1",
    "source_text": "Visual hallucinations",
    "form": "named term",
    "definition": "Visual hallucinations occur when a person sees something without a corresponding visual stimulus.",
    "description": null
  }
]
```

The examples illustrate the concept. Do not require a complex scene.

### 7. Paucity of expressive gestures

**Input · DEMO-07 · Paragraph 1**

> Paucity of expressive gestures refers to infrequent gestures that usually accompany speech. Rate this item during the interview.

**Expected output**

```json
[
  {
    "source_id": "DEMO-07",
    "location": "Paragraph 1",
    "source_text": "Paucity of expressive gestures",
    "form": "named term",
    "definition": "Paucity of expressive gestures refers to infrequent gestures that usually accompany speech.",
    "description": null
  }
]
```

Preserve the observed behavior. Do not infer diminished motivation or a general movement disorder.

### 8. Poor eye contact

**Input · DEMO-08 · Paragraph 1**

> Poor eye contact. During conversation, the person looks toward the interviewer only briefly. Record the observation separately from reported interest in social contact.

**Expected output**

```json
[
  {
    "source_id": "DEMO-08",
    "location": "Paragraph 1",
    "source_text": "Poor eye contact",
    "form": "named term",
    "definition": null,
    "description": "During conversation, the person looks toward the interviewer only briefly."
  }
]
```

Keep the observation as a description. It does not establish reduced social interest.
