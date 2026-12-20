from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

def load_data(path="data/quotes.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalise_unit_rate(item):
    rate = float(item["unit_rate"])
    basis = item.get("rate_basis", "")
    if "per metre" in basis:
        rate *= float(item.get("metres_per_assembly", 1))
    elif "per 10 pieces" in basis:
        rate /= float(item.get("pack_qty", 10))
    if "incl GST" in basis:
        rate /= 1.18
    return rate

def build_comparison(dataset):
    rfq = dataset["rfq"]
    rows, flags = [], []
    for supplier in dataset["suppliers"]:
        quoted = {x["item"]: x for x in supplier["items"]}
        for req in rfq["items"]:
            q = quoted.get(req["item"])
            if q is None:
                rows.append({
                    "item": req["item"], "description": req["description"],
                    "required_qty": req["qty"], "supplier": supplier["name"],
                    "quoted": False, "normalised_unit_ex_gst_inr": None,
                    "basic_total_inr": None, "gst_inr": None,
                    "freight_estimate_inr": None, "landed_total_inr": None,
                    "notes": "Not quoted"
                })
                flags.append({"supplier":supplier["name"],"item":req["item"],"severity":"HIGH","issue":"Item not quoted","evidence":"No rate supplied for this RFQ item."})
                continue

            unit = normalise_unit_rate(q)
            basic = unit * req["qty"]
            gst_included = "incl GST" in q.get("rate_basis","")
            gst = 0 if gst_included else basic * rfq["gst_rate"]
            # Kalinga's inclusive rate is converted to ex-GST above; calculate GST separately.
            if gst_included:
                gst = basic * rfq["gst_rate"]
            freight_text = supplier.get("freight","").lower()
            freight = 0.0
            freight_note = "Included / assumed included"
            if "extra approx 3%" in freight_text:
                freight = basic * 0.03
                freight_note = "Approx. 3% freight estimate"
            landed = basic + gst + freight
            notes = []
            if gst_included: notes.append("GST-inclusive source rate converted to ex-GST")
            if q.get("ocr_original"): notes.append("OCR rate interpreted as 3,990; verify original")
            if q.get("equivalent_claim"): notes.append("Supplier claims equivalent; not accepted as technical match")
            rows.append({
                "item":req["item"],"description":req["description"],"required_qty":req["qty"],
                "supplier":supplier["name"],"quoted":True,
                "normalised_unit_ex_gst_inr":round(unit,2),
                "basic_total_inr":round(basic,2),"gst_inr":round(gst,2),
                "freight_estimate_inr":round(freight,2),
                "landed_total_inr":round(landed,2),
                "freight_basis":freight_note,
                "notes":"; ".join(notes) if notes else ""
            })
            if q.get("ocr_original"):
                flags.append({"supplier":supplier["name"],"item":req["item"],"severity":"MEDIUM","issue":"OCR ambiguity","evidence":"OCR read '3,99O'; interpreted as ₹3,990. Verify source image."})
            if req["item"] == 2 and q.get("make"):
                approved = [x.lower() for x in req.get("approved_makes",[])]
                if q["make"].lower() not in approved or q.get("designation") != "22320 EK":
                    flags.append({"supplier":supplier["name"],"item":2,"severity":"HIGH","issue":"Bearing technical deviation","evidence":f"Quoted {q.get('make')} {q.get('designation')}; RFQ requires 22320 EK and approved makes {', '.join(req.get('approved_makes',[]))}."})
            if req["item"] == 3 and q.get("grade") and q["grade"].upper() != "NLGI 2":
                flags.append({"supplier":supplier["name"],"item":3,"severity":"HIGH","issue":"Grease grade deviation","evidence":f"Quoted {q['grade']}; RFQ requires NLGI grade 2."})

    for s in dataset["suppliers"]:
        if s.get("delivery_days", 999) > rfq["delivery_max_days"]:
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Delivery exceeds RFQ limit","evidence":f"{s['delivery_days']} days quoted; maximum is {rfq['delivery_max_days']} days."})
        if s.get("validity_days", 0) < rfq["validity_min_days"]:
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Quote validity too short","evidence":f"{s['validity_days']} days quoted; minimum is {rfq['validity_min_days']} days."})
        if "extra approx 3%" in s.get("freight","").lower():
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Freight excluded","evidence":"Freight is extra at approximately 3%; delivered-basis requirement is not met."})
        if "ex-works" in s.get("freight","").lower():
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Freight excluded","evidence":"Quote is ex-works; freight to mine stores is not included."})
        if s.get("price_firm") is False:
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Price is not firm","evidence":"Terms state prices are subject to revision on PO date."})
        if "100% advance" in s.get("payment","").lower():
            flags.append({"supplier":s["name"],"item":"ALL","severity":"HIGH","issue":"Payment term deviation","evidence":"100% advance conflicts with payment 30 days from receipt."})
        if "FOR destination" in s.get("freight",""):
            flags.append({"supplier":s["name"],"item":"ALL","severity":"LOW","issue":"Freight destination wording needs confirmation","evidence":"FOR destination is treated as freight included; confirm delivery to mine stores."})
    return pd.DataFrame(rows), pd.DataFrame(flags)

def build_rag_context(dataset):
    """Create compact RFQ/supplier evidence documents for embedding and retrieval."""
    docs = [
      "RFQ commercial requirements: delivery within 21 days of purchase order; quote validity at least 30 days; firm INR prices; freight included to mine stores; GST 18 percent shown separately; payment 30 days from receipt.",
      "RFQ item 1: hydraulic hose assembly, 1 inch bore, 2 metre length with end fittings; quantity 120.",
      "RFQ item 2: spherical roller bearing 22320 EK tapered bore; quantity 40; approved makes SKF, FAG, NSK, Timken.",
      "RFQ item 3: lithium complex EP grease, NLGI grade 2, 18 kg pail; quantity 60."
    ]
    for s in dataset["suppliers"]:
        docs.append(f"Supplier {s['name']}: " + json.dumps(s, ensure_ascii=False))
    return docs

def make_retriever(dataset):
    """LangChain + free Sentence Transformers embeddings + FAISS retriever."""
    from langchain_core.documents import Document
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS
    docs = [Document(page_content=t, metadata={"source":"assessment_transcription"}) for t in build_rag_context(dataset)]
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device":"cpu"}, encode_kwargs={"normalize_embeddings":True})
    store = FAISS.from_documents(docs, embeddings)
    return store.as_retriever(search_kwargs={"k":3})

def optional_llm_summary(question, retrieved_docs):
    """Optional local/free HF model; deterministic flags remain the source of truth."""
    from transformers import pipeline
    from langchain_huggingface import HuggingFacePipeline
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    generator = pipeline("text2text-generation", model="google/flan-t5-base", max_new_tokens=180)
    llm = HuggingFacePipeline(pipeline=generator)
    prompt = PromptTemplate.from_template(
        "Use only the evidence below. Give a concise procurement risk explanation. "
        "Do not invent facts.\nEvidence:\n{evidence}\nQuestion: {question}\nAnswer:"
    )
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"evidence":"\n".join(d.page_content for d in retrieved_docs),"question":question})

def write_outputs(dataset, out_dir="outputs", use_ai=True):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    comparison, flags = build_comparison(dataset)
    comparison.to_csv(out/"supplier_comparison.csv", index=False)
    flags.to_csv(out/"risk_flags.csv", index=False)
    flags.to_json(out/"risk_flags.json", orient="records", indent=2)
    note = [
      f"# Procurement triage note — {dataset['rfq']['id']}", "",
      "## Decision posture", "",
      "Do not issue an automatic award. Resolve the high-severity exceptions and verify source documents first.", "",
      "## Highest-priority checks", ""
    ]
    for _, f in flags.iterrows():
        note.append(f"- **{f['severity']} — {f['supplier']} — Item {f['item']}:** {f['issue']} Evidence: {f['evidence']}")
    note += ["", "## Comparison", "", "See `supplier_comparison.csv` for item-wise normalised ex-GST rate, basic amount, GST, estimated freight and landed total.", "",
             "## Human review", "", "Confirm technical equivalence, original OCR, freight basis, firm pricing, tax invoice treatment and supplier terms before approval."]
    (out/"approval_note.md").write_text("\n".join(note), encoding="utf-8")
    if use_ai:
        try:
            retriever = make_retriever(dataset)
            docs = retriever.invoke("Which suppliers have commercial or technical deviations from the RFQ?")
            (out/"retrieved_evidence.txt").write_text("\n\n---\n\n".join(d.page_content for d in docs), encoding="utf-8")
            try:
                summary = optional_llm_summary("Summarise the main procurement risks.", docs)
                (out/"ai_risk_summary.txt").write_text(summary, encoding="utf-8")
            except Exception as e:
                (out/"ai_risk_summary.txt").write_text(f"LLM summary unavailable: {e}\nDeterministic flags are still available.", encoding="utf-8")
        except Exception as e:
            (out/"retrieved_evidence.txt").write_text(f"Embedding retrieval unavailable: {e}", encoding="utf-8")
            (out/"ai_risk_summary.txt").write_text("AI retrieval unavailable; deterministic comparison and flags were generated.", encoding="utf-8")
    return comparison, flags
