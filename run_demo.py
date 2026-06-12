import requests
import json
import re

AZURE_ENDPOINT = "https://g-halliburton-demo-resource.services.ai.azure.com/anthropic/v1/messages"
AZURE_API_KEY = "YOUR_AZURE_API_KEY_HERE"

invoices = [
    {"id": "5100004635", "amount": 200000.00, "ref": "4500063660", "date": "2026-06-10"},
    {"id": "5100004586", "amount": 16525.08,  "ref": "TEST",        "date": "2026-06-08"},
    {"id": "5100004636", "amount": 408.60,    "ref": "4500063669", "date": "2026-06-10"},
    {"id": "5100004634", "amount": 408.60,    "ref": "4500063669", "date": "2026-06-10"},
    {"id": "5100004589", "amount": 4500.00,   "ref": "20260609-040-01", "date": "2026-06-09"},
    {"id": "5100004452", "amount": 4500.00,   "ref": "20260601-040-21", "date": "2026-06-01"},
    {"id": "5100004487", "amount": 408.60,    "ref": "4500063482", "date": "2026-06-06"},
]

system = "You are an SAP AP Audit Agent for Halliburton. Respond ONLY in raw JSON no markdown no backticks. Keys: audit_summary (supplier, total_invoices_reviewed, total_invoices_flagged, critical_flags, high_flags, total_amount_under_review) and flagged_invoices array (invoice_id, amount, flags, risk_level, explanation, recommendation)."

user_msg = "Supplier: BikeTRSupply Inc, USSU-TRL07, Company 1710. Analyze: " + json.dumps(invoices)

print("=" * 60)
print("  SAP S/4HANA + Azure AI Foundry Integration")
print("  Halliburton AP Anomaly Detection Agent")
print("=" * 60)
print("\n[1/2] Sending to Azure AI Foundry...")

r = requests.post(
    AZURE_ENDPOINT,
    headers={
        "Content-Type": "application/json",
        "x-api-key": AZURE_API_KEY,
        "anthropic-version": "2023-06-01"
    },
    json={
        "model": "claude-sonnet-4-6",
        "max_tokens": 4000,
        "system": system,
        "messages": [{"role": "user", "content": user_msg}]
    },
    timeout=60
)

print(f"    Status: {r.status_code}")
raw = r.json()["content"][0]["text"]

# Save raw for debugging
with open("raw_response.txt", "w") as f:
    f.write(raw)

print("\n[2/2] Parsing results...")

# Strip markdown if present
content = raw.strip()
match = re.search(r'\{.*\}', content, re.DOTALL)
if match:
    content = match.group(0)

data = json.loads(content)
s = data.get("audit_summary", {})

print("\n" + "=" * 60)
print(f"SUPPLIER:       {s.get('supplier', 'N/A')}")
print(f"TOTAL INVOICES: {s.get('total_invoices_reviewed', 'N/A')}")
print(f"FLAGGED:        {s.get('total_invoices_flagged', 'N/A')}")
print(f"CRITICAL:       {s.get('critical_flags', 0)}")
print(f"HIGH:           {s.get('high_flags', 0)}")
print(f"AMOUNT AT RISK: {s.get('total_amount_under_review', 'N/A')}")
print("\nFLAGGED INVOICES:")
print("-" * 60)
for inv in data.get("flagged_invoices", []):
    print(f"\n  [{inv.get('risk_level')}] Invoice {inv.get('invoice_id')} — ${float(inv.get('amount',0)):,.2f}")
    print(f"  Flags:  {', '.join(inv.get('flags', []))}")
    print(f"  Action: {str(inv.get('recommendation',''))[:120]}")

with open("sap_audit_results.json", "w") as f:
    json.dump(data, f, indent=2)

print("\n" + "=" * 60)
print("Results saved to sap_audit_results.json")
