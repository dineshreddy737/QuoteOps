# QuoteOps

QuoteOps compares supplier quotes for a fixed request of 500 kg of rice within seven days. Python uses Decimal arithmetic; a buyer reviews and makes the decision. QuoteOps never places orders.

## Run tests

Python 3.9+; install `pip install -r requirements.txt reportlab`, then run `python -m unittest discover -s tests -v`. The command-line demo is `python compare_quotes.py`.

## PDF extraction

Upload text-based PDFs (maximum 3 MB and 20 pages each). The baseline recognizes lines such as `Supplier: A`, `Product: rice`, `Quantity: 10 bags`, `Bag weight: 50 kg`, `Price: INR 1150 per bag`, `Shipping: INR 1400`, `Delivery: 7 days`, `Currency: INR`, and `Tax: inclusive`. Original values, page numbers and snippets appear beside extracted fields. Scanned, unreadable, damaged, incomplete or unfamiliar documents require manual review. Never invent unknown values.

Optional AI extraction sends extracted text to OpenAI only when the buyer selects it. Set `OPENAI_API_KEY` as a server-side Vercel environment variable and redeploy; optionally set `OPENAI_MODEL` (default `gpt-4o-mini`). Calls may incur provider charges. No key is sent to the browser. AI suggestions are accepted only with an exact page snippet containing the value; buyers must still verify interpretation. Without a key or if the call fails, the app uses the rule parser and reports the limitation.

## Review and limits

Buyers can correct values and re-run comparison, remove quotes, approve a recommendation when all offers are comparable, or reject it. Review events and corrections are held in browser memory and can be exported as JSON; they disappear on refresh and buyer names are self-reported. This is not authenticated or persistent audit storage. Do not rely on it for real procurement approvals. A production release needs authentication, access control and persistent audit storage.

Only INR and tax-inclusive prices are compared. Shipping must be explicit. Exact requested quantity and the delivery deadline are enforced. Bag weight is mandatory for bag quantities or pricing. Costs are calculated in Python and incomplete or incompatible offers are excluded. When any offer needs review, recommendation is provisional and approval is blocked. No OCR, order placement, autonomous decisions, or real supplier communication is implemented.
