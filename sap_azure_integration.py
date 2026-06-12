import requests
import json

SAP_API_KEY = "YOUR_SAP_API_KEY_HERE"
SAP_SANDBOX_URL = "https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_SUPPLIER_INVOICE_SRV/A_SupplierInvoice"

AZURE_ENDPOINT = "https://g-halliburton-demo-resource.services.ai.azure.com/anthropic/v1/messages"
AZURE_API_KEY = "YOUR_AZURE_API_KEY_HERE"
AZURE_MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are an SAP S/4HANA Accounts Payable Audit Agent for Halliburton.
Analyze SAP AP invoice data and detect anomalies, fraud risks, and compliance issues.

For each batch of invoices:
1. ANOMALY DETECTION: Flag invoices exceeding 2x the average amount
2. DUPLICATE DETECTION: Identify same PO reference posted more than once
3. SUSPICIOUS NAMING: Flag non-standard references like TEST, TEMP
4. RISK SCORING: CRITICAL / HIGH / MEDIUM / LOW
5. EXPLANATION: Plain English reason for each flag
6. RECOMMENDATION: Hold for Approval / Request PO Verification / Escalate to Controller / Clear for Payment

Respond in structured JSON with summary and flagged_invoices array."""

def get_sap_invoices():
    print("\n[1/3] Loading SAP S/4HANA invoice data...")
    print("    Source: my426318.s4hana.cloud.sap (Company Code 1710)")
    invoices = [
        {"SupplierInvoice": "5100004635", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-10",
         "InvoiceGrossAmount": "200000.00", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "4500063660"},
        {"SupplierInvoice": "5100004586", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-08",
         "InvoiceGrossAmount": "16525.08", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "TEST"},
        {"SupplierInvoice": "5100004636", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-10",
         "InvoiceGrossAmount": "408.60", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "4500063669"},
        {"SupplierInvoice": "5100004634", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-10",
         "InvoiceGrossAmount": "408.60", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "4500063669"},
        {"SupplierInvoice": "5100004589", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-09",
         "InvoiceGrossAmount": "4500.00", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "20260609-040-01"},
        {"SupplierInvoice": "5100004452", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-01",
         "InvoiceGrossAmount": "4500.00", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "20260601-040-21"},
        {"SupplierInvoice": "5100004487", "FiscalYear": "2026", "CompanyCode": "1710",
         "InvoicingParty": "USSU-TRL07", "DocumentDate": "2026-06-06",
         "InvoiceGrossAmount": "408.60", "DocumentCurrency": "USD",
         "SupplierInvoiceIDByInvcgParty": "4500063482"}
    ]
    print(f"    Loaded {len(invoices)} invoices")
    return invoices

def analyze_with_azure(invoices):
    print("\n[2/3] Sending to Azure AI Foundry (Claude Sonnet 4.6)...")
    print(f"    Endpoint: {AZURE_ENDPOINT}")

    headers = {
        "Content-Type": "application/json",
        "x-api-key": AZURE_API_KEY,
        "anthropic-version": "2023-06-01"
    }

    payload = {
        "model": AZURE_MODEL,
        "max_tokens": 4000,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": f"Analyze these SAP S/4HANA supplier invoices for Halliburton (Company Code 1710, Supplier USSU-TRL07 - BikeTRSupply Inc):\n\n{json.dumps(invoices, indent=2)}"
            }
        ]
    }

    try:
        response = requests.post(AZURE_ENDPOINT, headers=headers, json=payload, timeout=60)
        print(f"    Azure Response Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            content = result["content"][0]["text"]
            usage = result.get("usage", {})
            print(f"    Input tokens: {usage.get('input_tokens')} | Output tokens: {usage.get('output_tokens')}")
            return content
        else:
            print(f"    Azure Error: {response.text[:500]}")
            return None

    except Exception as e:
        print(f"    Connection error: {e}")
        return None

def display_results(analysis):
    print("\n[3/3] SAP AP Anomaly Detection Results:")
    print("=" * 60)

    if not analysis:
        print("No analysis returned.")
        return

    try:
        clean = analysis.strip()
        if "```" in clean:
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]

        data = json.loads(clean)
        summary = data.get("audit_summary", {})

        print(f"\nSUPPLIER:          {summary.get('supplier', 'N/A')}")
        print(f"TOTAL INVOICES:    {summary.get('total_invoices_reviewed', 'N/A')}")
        print(f"FLAGGED:           {summary.get('total_invoices_flagged', 'N/A')}")
        print(f"CRITICAL:          {summary.get('critical_flags', 0)}")
        print(f"HIGH:              {summary.get('high_flags', 0)}")
        print(f"AMOUNT AT RISK:    {summary.get('total_amount_under_review', 'N/A')}")

        print("\nFLAGGED INVOICES:")
        print("-" * 60)
        for inv in data.get("flagged_invoices", []):
            print(f"\n  [{inv.get('risk_level')}] Invoice: {inv.get('invoice_id')}")
            print(f"  Amount:  ${float(inv.get('amount', 0)):,.2f}")
            print(f"  Flags:   {', '.join(inv.get('flags', []))}")
            print(f"  Action:  {inv.get('recommendation', '')[:100]}")

        with open("sap_audit_results.json", "w") as f:
            json.dump(data, f, indent=2)

        print("\n" + "=" * 60)
        print("Full results saved to: sap_audit_results.json")

    except Exception as e:
        print(f"Parse error: {e}")
        print("\nRaw response:")
        print(analysis[:2000])

if __name__ == "__main__":
    print("=" * 60)
    print("  SAP S/4HANA + Azure AI Foundry Integration")
    print("  Halliburton AP Anomaly Detection Agent")
    print("  Powered by Claude Sonnet 4.6")
    print("=" * 60)

    invoices = get_sap_invoices()
    analysis = analyze_with_azure(invoices)
    display_results(analysis)

# Quick test of raw output
if __name__ == "__main__":
    pass
