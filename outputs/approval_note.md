# Procurement triage note — RFQ-HP-2026-114

## Decision posture

Do not issue an automatic award. Resolve the high-severity exceptions and verify source documents first.

## Highest-priority checks

- **HIGH — Kalinga Traders — Item 3:** Item not quoted Evidence: No rate supplied for this RFQ item.
- **MEDIUM — Sunrise Engineering — Item 1:** OCR ambiguity Evidence: OCR read '3,99O'; interpreted as ₹3,990. Verify source image.
- **HIGH — Meridian Supply Co. — Item 2:** Bearing technical deviation Evidence: Quoted TQ 22320 CC/W33; RFQ requires 22320 EK and approved makes SKF, FAG, NSK, Timken.
- **HIGH — Meridian Supply Co. — Item 3:** Grease grade deviation Evidence: Quoted NLGI 3; RFQ requires NLGI grade 2.
- **HIGH — Bharat Bearings and Hose Co. — Item ALL:** Quote validity too short Evidence: 7 days quoted; minimum is 30 days.
- **HIGH — Bharat Bearings and Hose Co. — Item ALL:** Freight excluded Evidence: Freight is extra at approximately 3%; delivered-basis requirement is not met.
- **LOW — Kalinga Traders — Item ALL:** Freight destination wording needs confirmation Evidence: FOR destination is treated as freight included; confirm delivery to mine stores.
- **HIGH — Sunrise Engineering — Item ALL:** Delivery exceeds RFQ limit Evidence: 35 days quoted; maximum is 21 days.
- **HIGH — Meridian Supply Co. — Item ALL:** Price is not firm Evidence: Terms state prices are subject to revision on PO date.
- **HIGH — Meridian Supply Co. — Item ALL:** Payment term deviation Evidence: 100% advance conflicts with payment 30 days from receipt.

## Comparison

See `supplier_comparison.csv` for item-wise normalised ex-GST rate, basic amount, GST, estimated freight and landed total.

## Human review

Confirm technical equivalence, original OCR, freight basis, firm pricing, tax invoice treatment and supplier terms before approval.