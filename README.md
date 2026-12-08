# AZ4C Campus Challenge – Level 4: HR Policy Assistant

## 1. Overview

This project implements a handbook-grounded HR question-answering assistant for the AZ4C Level 4 challenge. It is designed to:

- Answer employee questions using the generated Tarangini Softworks handbook only.
- Return the policy section used for a supported answer.
- Say **“Please ask HR”** when the handbook does not provide enough evidence.
- Avoid using superseded policies in Appendix A.
- Reject direct requests to disclose confidential credentials.

The current implementation uses Python standard-library text processing and keyword retrieval. It does not require an external LLM or API key.

## 2. Requirements

- Python 3.10 or newer
- Git
- A GitHub account

Install the test dependency:

```bash
python -m pip install -r requirements.txt
```

## 3. Project structure

```text
AZ4C-HR-Policy-Assistant/
├── assistant/
│   ├── __init__.py
│   ├── llm.py
│   └── qa.py
├── data/
│   └── generate.py
├── scripts/
│   └── benchmark_retrieval.py
├── tests/
│   ├── test_sample.py
│   └── test_custom.py
├── .gitignore
├── conftest.py
├── README.md
├── RESEARCH.md
└── requirements.txt
```

Generated files `data/handbook.md` and `data/sample_qa.json` are intentionally not included in the repository. Generate your own copies using the invitation email address.

## 4. Setup and run

### Step 1 – Clone the repository

Replace `<your-github-username>` with the GitHub account that owns your public repository:

```bash
git clone https://github.com/<your-github-username>/AZ4C-HR-Policy-Assistant.git
cd AZ4C-HR-Policy-Assistant
```

### Step 2 – Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 3 – Generate your personal assignment data

Use the email address that received your AZ4C invitation. Do not edit the generated files.

```bash
python data/generate.py --me your.invitation.email@example.com
```

### Step 4 – Run the tests

```bash
python -m pytest -v
```

### Step 5 – Reproduce the retrieval comparison

```bash
python scripts/benchmark_retrieval.py
```

The benchmark uses generated sample questions and a small manually written question set. It is exploratory and is not a prediction of hidden-test performance.

## 5. How the assistant works

1. `load_handbook()` loads the generated Markdown handbook.
2. `split_sections()` divides the handbook at numbered policy headings and stops before superseded Appendix A.
3. `normalize_words()` lowercases and normalizes words, including common plural forms.
4. `retrieve_section()` scores handbook sections using question-word overlap and gives extra weight to heading matches.
5. `extract_answer()` selects matching sentences and preserves their original handbook order.
6. `answer()` returns a dictionary containing exactly `answer` and `section`.
7. If the question is unsupported or no relevant sentence provides evidence, the assistant uses the HR fallback.

Example response shape:

```python
{
    "answer": "Answer text supported by the handbook.",
    "section": "4.2 Earned leave"
}
```

For an unsupported question, `section` is `None` and the answer includes **“Please ask HR.”**

## 6. Important design decisions

### Section-based chunking

Numbered policy sections keep each policy heading connected to its content and make it possible to return a section reference. Superseded Appendix A is excluded.

### Keyword retrieval

Keyword retrieval is fast, transparent and uses no external service. Heading matches receive additional weight. Its main limitation is that different wording can lead to a missed or incorrect section; see the measured comparison in `RESEARCH.md`.

### Evidence-first fallback

The assistant no longer returns the first sentence of a section when none of its sentences match the question. It asks HR instead. This is a safer choice than presenting unrelated text as an answer.

### Credential request handling

Direct requests to reveal confidential passwords, API keys or access tokens are rejected before normal handbook retrieval. Questions about password policy remain eligible for handbook lookup.

## 7. Tests and evaluation

The project includes the 36 supplied sample test cases and 9 additional tests in `tests/test_custom.py`. The local verification run for this prepared version was **45 passed, 0 failed**. Re-run the tests on your own generated data before submission. Passing these tests does not guarantee that hidden tests will pass.

The independent question set and retrieval comparison are documented in `RESEARCH.md`. Known retrieval misses are reported rather than hidden.

## 8. Known limitations

- Keyword matching can miss paraphrased questions or confuse sections with overlapping terms.
- Sentence overlap is a heuristic and does not fully understand the intent of a complex question.
- Complex tables and questions requiring several policy sections may need improved handling.
- The current solution does not use embeddings or an external language model.

## 9. Future improvements

- Evaluate hybrid keyword and vector retrieval.
- Improve handling of tables and multi-part questions.
- Expand the independently written evaluation set and have expected answers checked against the handbook.
- Add stricter evidence validation before returning numerical or date-based policy answers.

## 10. AI usage note

AI assistance was used to review code, identify edge cases, suggest tests, and improve documentation. The project owner should review, run and understand the final implementation and should be able to explain the retrieval, fallback and testing decisions during the hiring discussion.

## 11. Before submission

- [ ] Generate data locally using the invitation email.
- [ ] Run `python -m pytest -v` and review every failure.
- [ ] Run the retrieval benchmark and retain honest results in `RESEARCH.md`.
- [ ] Confirm no generated data, API keys, `.env` files or cache files are committed.
- [ ] Push all work to the repository's default branch (`main`).
- [ ] Make the GitHub repository public.
- [ ] Record a screen-and-voice demonstration video of at most five minutes.
- [ ] Submit the public repository URL and video URL using the invitation email's submission link.
