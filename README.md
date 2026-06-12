# Halliburton SAP AP Anomaly Detection Agent

## Architecture
SAP S/4HANA Cloud → Azure AI Foundry → Claude Sonnet 4.6 → Agentic AP Audit

## Demo
python3 run_demo.py

## Tools
- get_invoice: SAP OData invoice lookup
- get_vendor: SAP vendor master validation
- get_po: Purchase Order verification
- create_incident: ServiceNow ticket creation

## Architecture Diagram

![SAP Generative AI Hub Architecture](docs/architecture-diagram.png)
