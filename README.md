# ProcureAI — Intelligent Supplier Quote Triage

A Google Colab-ready prototype for the HP FDE supplier-quote triage assessment.

## What it does

- Uses the five synthetic supplier replies in `data/quotes.json` (manually transcribed from the supplied assessment handout).
- Normalises quote units and GST treatment into comparable INR values.
- Estimates landed cost where freight is quoted as an approximate percentage.
- Flags technical deviations, commercial risks, missing items and OCR uncertainty.
- Uses LangChain, a free Hugging Face model (`google/flan-t5-base`), Sentence Transformers embeddings and FAISS for retrieval-assisted explanation.
- Produces CSV comparison, JSON flags and a Markdown approval note.

> **Control principle:** The LLM is an assistant, not the calculator or procurement decision-maker. Financial arithmetic and compliance checks are deterministic Python rules. Human review is required before any award.

## Run in Google Colab

1. Create a new public or private GitHub repository and upload this project (or upload the ZIP and extract it).
2. Open `notebooks/ProcureAI_Colab.ipynb` in Google Colab.
3. In the first code cell, replace `YOUR_GITHUB_USERNAME` in `REPO_URL` with your GitHub username/repository URL. (If you use a different repository name, update that URL accordingly.)
4. In Colab, select **Runtime → Change runtime type**. CPU is sufficient; a GPU can make model loading/inference faster.
5. Run all cells from top to bottom. The first code cell clones the repository; the next installs dependencies. The notebook then runs the pipeline, displays the comparison and flags, and writes outputs to `outputs/`.
6. Download the output ZIP from the final cell.

### Open from GitHub in Colab

After pushing the repository, replace `YOUR_GITHUB_USERNAME` below:

`https://colab.research.google.com/github/YOUR_GITHUB_USERNAME/procureai/blob/main/notebooks/ProcureAI_Colab.ipynb`

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

The first run downloads the Hugging Face embedding and text-generation models. Internet access is required for this first download.

## Repository layout

```text
procureai/
├── data/quotes.json
├── notebooks/ProcureAI_Colab.ipynb
├── procureai/
│   ├── __init__.py
│   └── pipeline.py
├── tests/test_pipeline.py
├── outputs/                 # generated at runtime
├── requirements.txt
└── run.py
```

## Assessment-specific assumptions

- Quote dates and the RFQ are as stated in the handout; all names and prices are synthetic.
- Supplier replies were manually transcribed from the handout to keep this prototype reproducible. Automatic OCR / spreadsheet ingestion is a future extension, not claimed as implemented.
- Bharat's hose is priced per metre; the required assembly is 2 metres, so the normalised unit price is ₹3,900.
- Bharat's bearing is ₹1,38,000 per 10 pieces, normalised to ₹13,800 each.
- Bharat's freight is an approximate 3% of basic value. The landed estimate is indicative and must be confirmed.
- Kalinga's bearing rate is GST-inclusive; it is divided by 1.18 to derive the pre-GST rate. GST is shown separately in the comparison.
- Kalinga's “FOR destination” is treated as freight included, but the buyer should confirm exact mine-store delivery.
- Sunrise OCR text contains `3,99O`; interpreted as ₹3,990, but flagged for source verification.
- Meridian's bearing make / designation and grease NLGI grade differ from the RFQ. Its price-revision clause conflicts with firm pricing, and its 100% advance term conflicts with 30-day payment.
- The RFQ requires delivery within 21 days, validity of at least 30 days, GST at 18% separately, freight included, and payment 30 days from receipt.

## What the prototype will not do

- It will not send emails, place purchase orders, approve suppliers, or make an autonomous award.
- It will not treat semantic similarity as proof of technical equivalence.
- It will not silently resolve ambiguous OCR, missing freight or unclear commercial terms.
- It does not yet parse arbitrary email inboxes, Excel files or scanned PDFs automatically.

## Expected checks

- Apex: all three items quoted; stated delivery, validity, freight and payment comply.
- Bharat: validity fails (7 days); freight is extra; unit conversions are applied.
- Kalinga: item 3 not quoted; item 2 GST-inclusive rate is normalised.
- Sunrise: delivery is 35 days and fails the 21-day requirement; OCR rate needs verification.
- Meridian: bearing and grease specification deviations, advance payment, and price-revision clause are flagged.

## Tests

Run:

```bash
pytest -q
```

## Responsible use

Treat outputs as decision support. Verify the original supplier document, tax treatment, freight, exact technical specifications, and all commercial clauses before procurement approval.
