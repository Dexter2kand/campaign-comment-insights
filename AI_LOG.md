# AI Development Log

## 1. AI Tools Used

| Tool | Purpose |
|---|---|
| ChatGPT | Architecture design, coding assistance, debugging, prompt engineering and documentation |
| Ollama | Local LLM execution |
| Qwen 2.5 3B | Comment classification and sentiment analysis |

AI-generated suggestions were reviewed through manual testing, inspection of classification results and pipeline execution.

## 2. Observed AI Errors and Corrections

### Issue 1: Missed Possible Side Effect

**Problem:**

The model classified vague discomfort as `other` and failed to flag the comment for human review.

**Detection:**

Manual testing with German comments revealed that ambiguous symptoms were not consistently recognised.

**Correction:**

- Improved the classification prompt.
- Explicitly included vague symptoms and unexplained discomfort.
- Added independent keyword-based safety screening.

**Lesson learned:**

Prompt engineering alone is insufficient for reliable safety-oriented classification.

### Issue 2: Incorrect Spam Classification

**Problem:**

The model classified follower-selling advertising as `price_availability`.

**Detection:**

The generated classification was compared with the expected result during manual testing.

**Correction:**

- Added explicit spam definitions.
- Improved the distinction between product-related pricing questions and unrelated advertising.
- Added classification examples to the prompt.

**Lesson learned:**

Clear category boundaries and representative examples improve classification consistency.

### Issue 3: Inconsistent Classification

**Problem:**

The model recognised dizziness in its explanation but returned `side_effect_flag = false`.

**Detection:**

Manual inspection of the JSON output revealed a contradiction between the explanation and the safety flag.

**Correction:**

- Implemented an independent Python safety layer.
- Added symptom-based screening.
- Enforced consistent side-effect classification when safety keywords were detected.

**Lesson learned:**

Structured LLM output must be validated before it is stored or used in downstream processes.

## 3. Additional Observation

The initial model sometimes returned empty classification reasons.

The revised prompt explicitly requires a short, non-empty explanation.

Output validation was introduced to improve the reliability of structured classification results.

## 4. Preliminary Evaluation

| Classification Approach | Correct Results | Agreement |
|---|---:|---:|
| Basic prompt | 5/7 | 71.4% |
| Improved prompt | 6/7 | 85.7% |
| Hybrid classification | 7/7 | 100% |

These results measure agreement with expected topics and side-effect flags on seven development examples.

The same examples were used during development and refinement. Therefore, these results do not represent independent model accuracy or performance on unseen data.

## 5. AI Safety Strategy

The final prototype combines:

- Local LLM-based classification
- Structured JSON output validation
- Independent keyword-based safety screening
- Rule-based reaction extraction
- Human review of potentially relevant safety comments

The system prioritises identifying possible adverse reactions over reducing false positives.

## 6. Known Limitations

- Keyword screening may generate false positives.
- Negation and complex linguistic context may not be interpreted correctly.
- Unseen symptoms may not be detected.
- Classification results may vary depending on the LLM.
- FDA reaction matching is limited to the retrieved reaction records.
- The system cannot guarantee detection of every potential adverse reaction.

Human expert review remains essential.

## 7. Further Evaluation

The following activities remain pending:

- Evaluation using the original assessment dataset
- Independent testing using labelled comments
- Precision and recall measurement
- False-negative analysis
- Comparison of alternative LLM models
- Expanded multilingual testing

Particular attention will be given to side-effect recall because missed potential adverse reactions represent the most important classification risk.

## Conclusion

AI accelerated the development process, but manual verification, deterministic safety rules and structured output validation were necessary to improve reliability.

The current implementation is a functional prototype and not a validated pharmacovigilance system.