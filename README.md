# QuoteOps

QuoteOps is a supplier quote review project. This first milestone compares fictional rice quotes with deterministic Python arithmetic. It does not place orders. A buyer makes the final decision.

## Run

Requires Python 3.9 or newer; no packages or API keys are needed.

```bash
python compare_quotes.py
python -m unittest discover -s tests -v
```

The sample request is for 500 kg of rice within seven days. Supplier A totals ₹12,800 and B totals ₹12,900. C has no bag weight and requires review. The recommendation is provisional when any quote needs review: a buyer must resolve missing information before making a final decision.

## Comparison rules

- Quotes must match the requested product and exact quantity; v1 does not assume excess stock can be discarded or prices prorated.
- Only INR and tax-inclusive prices are supported. Shipping must be explicit, including zero when free.
- Quantity and price can use kg or whole bags; bag weight is mandatory wherever bags are used.
- Delivery time is measured in whole days from the same starting point as the request. Late offers are flagged for review and excluded.
- Money uses `Decimal`; ties share the recommendation. Missing, invalid, or incompatible fields are excluded and flagged for review.

## Next milestones

Add text-based PDF extraction with field-level evidence and a rule parser; add optional structured LLM extraction with server-side secrets; add buyer correction and audit history; then build and deploy a single-screen interface. OCR, automatic purchasing, and paid API calls are outside this milestone. Synthetic evaluation and published results remain future work.

## Web demo

The Vercel deployment presents the fictional sample through a small static page and calls `api/compare.py`, a Python serverless endpoint. The endpoint uses the same comparison function and performs no AI calls or purchasing. PDF uploads and buyer approvals are not yet implemented.
