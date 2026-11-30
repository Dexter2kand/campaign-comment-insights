
# AI Development Log

## AI Tools Used

- ChatGPT: architecture, coding assistance,
  prompt engineering and debugging.
- Ollama: local LLM execution.
- Qwen 2.5 3B: comment classification.

## Issue 1: Missed Possible Side Effect

The model classified vague discomfort as "other"
and failed to flag it for human review.

Detection:
Manual testing with German comments.

Correction:
Improved the prompt to include vague symptoms
and added independent keyword-based screening.

## Issue 2: Incorrect Spam Classification

The model classified follower-selling advertising
as price_availability.

Detection:
Comparison with expected test results.

Correction:
Added explicit spam definitions and examples
to the classification prompt.

## Issue 3: Inconsistent Classification

The model recognized dizziness in its reason
but returned side_effect_flag = false.

Detection:
Manual inspection of the JSON output.

Correction:
Implemented an independent Python safety layer
to enforce side-effect classification.

## Additional Observation

The initial model sometimes returned empty reasons.
The revised prompt explicitly requires a non-empty
reason. Further validation is planned.

## Preliminary Results

- Basic prompt: 5/7 correct.
- Improved prompt: 6/7 correct.
- Hybrid classification: 7/7 correct.

These results measure topic and side-effect flag
agreement on seven development examples.

They do not represent independent model accuracy.
Further evaluation on unseen and labelled data
is required.

## Limitations

Keyword screening may produce false positives
and cannot guarantee detection of every possible
adverse reaction.

Human expert review remains essential.
