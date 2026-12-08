# Research: Level 4 HR Policy Assistant

## 1. Problem and objective

The goal is to answer employee questions using only the Tarangini Softworks employee handbook, identify the policy section used, and abstain with **“Please ask HR”** when the handbook does not support an answer. A wrong answer is more harmful than an unanswered question, so retrieval and evidence checks are important.

## 2. Document chunking comparison

| Approach | Advantages | Limitations | Decision |
|---|---|---|---|
| Fixed-size chunks | Easy to implement; predictable chunk length | Can split a policy heading from its rule or separate related sentences | Not selected |
| Paragraph chunks | Keeps paragraph context together | A policy can span multiple paragraphs; section number may be lost | Not selected |
| Numbered-section chunks | Preserves each policy heading, its text and its section number | Depends on consistent numbered Markdown headings | Selected |

The implementation uses numbered headings such as `### 4.2 Earned leave` as chunk boundaries. It stops before Appendix A because that appendix contains superseded policies and should not be treated as current policy.

## 3. Retrieval comparison

| Approach | How it works | Strengths | Weaknesses |
|---|---|---|---|
| Keyword overlap (implemented) | Compares normalized question words with section titles and contents; gives extra weight to title matches | Fast, explainable, no extra package or model required | Misses paraphrases and can be distracted by words shared by unrelated sections |
| TF-IDF cosine baseline | Weights words by term frequency and rarity, then compares question and section vectors | Reduces the influence of common terms; reproducible without an external service | Still depends on word overlap and does not understand meaning |
| Vector retrieval (considered) | Compares embedding representations of question and policy chunks | Can retrieve semantically similar wording | Requires an embedding model and threshold calibration; may retrieve plausible but unsupported content |

**Choice:** keyword retrieval was retained for the submitted implementation because it is lightweight, transparent and has no external model dependency. TF-IDF is included as a comparison baseline in `scripts/benchmark_retrieval.py`. Vector retrieval remains a possible future improvement, not a feature claimed by this implementation.

## 4. Measured retrieval experiment

The following measurements were obtained using the generated handbook and sample questions included in this local starter pack. The TF-IDF baseline uses cosine similarity over term-frequency/inverse-document-frequency vectors. The current keyword method includes its implemented title weighting and targeted handling for leave-year and password-policy wording.

| Evaluation set | Questions with a known section | Keyword retrieval | TF-IDF cosine baseline |
|---|---:|---:|---:|
| Generated sample questions (supported questions only) | 33 | 33/33 (100.0%) | 25/33 (75.8%) |
| Additional manually written questions below | 20 | 16/20 (80.0%) | 12/20 (60.0%) |

**How to reproduce:** generate your own data first, then run:

```bash
python scripts/benchmark_retrieval.py
```

The first set is generated with the assignment data and is not independent. The second set is a small manually written check, not a statistically representative benchmark. Neither result predicts the hidden-test score. The errors on the manually written set show that keyword overlap still needs improvement for paraphrased questions and topics that share words.

## 5. Additional manually written question set

These questions were written separately from the supplied sample questions. The expected section was checked against the corresponding heading in the generated handbook. Retrieval results are shown to make the experiment transparent.

| # | Question | Expected section | Keyword result |
|---:|---|---:|---|
| 1 | How many days are in the standard working week? | 2.1 | Miss |
| 2 | How do I record attendance when working remotely? | 2.2 | Hit |
| 3 | What happens if I arrive late repeatedly? | 2.3 | Hit |
| 4 | How soon must I use compensatory off? | 2.4 | Hit |
| 5 | What allowance is paid for night shifts? | 2.5 | Hit |
| 6 | When does the leave year start and end? | 3.1 | Hit |
| 7 | How early should I apply for planned leave? | 3.2 | Hit |
| 8 | What is the annual casual leave entitlement? | 4.1 | Hit |
| 9 | How much earned leave can be carried forward? | 4.2 | Hit |
| 10 | How many sick leave days are available? | 4.3 | Hit |
| 11 | What is the work from home weekly limit? | 5.1 | Miss |
| 12 | Do employees receive a home internet allowance? | 5.3 | Hit |
| 13 | What are the domestic hotel travel limits? | 6.2 | Hit |
| 14 | How do I submit expense claims? | 7.1 | Hit |
| 15 | What is the notice period when resigning? | 8.1 | Miss |
| 16 | What laptop memory is provided? | 9.1 | Hit |
| 17 | How many public holidays are listed for 2026? | 10.1 | Hit |
| 18 | What health insurance coverage is provided? | 11.1 | Hit |
| 19 | How long is the probation period? | 13.1 | Miss |
| 20 | How do I raise a workplace grievance? | 16.1 | Hit |

## 6. Abstention and answer evidence

The assistant uses these safeguards:

- If no section meets the retrieval threshold, it returns the required HR fallback.
- It does not treat Appendix A superseded policies as current policies.
- It rejects direct requests to reveal confidential passwords, API keys or access tokens.
- It extracts sentences that share meaningful terms with the question.
- If no sentence in the selected section supports the question, it does not substitute the first unrelated sentence; it asks the employee to contact HR.

These checks reduce risk but do not prove that every extracted sentence fully answers every question. The manual retrieval misses above are known limitations and should be discussed honestly in the demonstration.

## 7. Testing

The local verification run after the changes in this project was:

| Test group | Result |
|---|---:|
| Supplied parametrized sample tests | 36 passed |
| Additional tests in `tests/test_custom.py` | 9 passed |
| Total | **45 passed, 0 failed** |

The additional tests cover blank and invalid input, unsupported questions, credential disclosure requests, password-policy handling, exclusion of superseded policies, sentence ordering, no-evidence fallback and word normalization. Run `python -m pytest -v` to reproduce the tests after generating the assignment data.

## 8. Limitations and next improvements

- Keyword retrieval can select the wrong section when terms overlap or a question uses a paraphrase.
- The manually written evaluation set is small; it should be expanded and reviewed by a human against the full handbook.
- Sentence overlap is an evidence heuristic, not full natural-language understanding.
- Complex tables and multi-part questions may need dedicated parsing and answer validation.
- A future version could use hybrid retrieval (keyword plus vector search), but it must still verify every answer against handbook evidence and abstain when evidence is insufficient.

## 9. Conclusion

The selected design is section-based chunking with explainable keyword retrieval and an HR fallback. It is simple to run and keeps the source section attached to each answer. The measured comparison shows that keyword retrieval performed better than the simple TF-IDF baseline on these two small evaluation sets, while the manual questions also expose retrieval errors that must not be hidden or overstated.
