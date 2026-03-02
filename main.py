import os
import json
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from rich import print
from rich.console import Console

# Inicializace
load_dotenv()
console = Console()
API_KEY = os.getenv("GEMINI_API_KEY")

def extract_text_from_pdf(pdf_path):
    """Vytáhne surový text z PDF"""
    reader = PdfReader(pdf_path)
    return "".join([page.extract_text() for page in reader.pages])

def parse_invoice_with_ai(invoice_text, client):
    """AI analýza s automatickou předkontací pro účetní"""
    
    invoice_schema = {
        "type": "object",
        "properties": {
            "supplier": {"type": "string"},
            "ico": {"type": "string"},
            "inv_number": {"type": "string"},
            "var_sym": {"type": "string"},
            "date": {"type": "string"},
            "total_inc_vat": {"type": "number"},
            "vat_amount": {"type": "number"},
            "currency": {"type": "string"},
            "account_debit": {"type": "string", "description": "Odhad účetní předkontace (např. 501, 518, 511)"},
            "category": {"type": "string", "description": "Slovní popis nákladu (např. Kancelářské potřeby)"}
        },
        "required": ["supplier", "inv_number", "total_inc_vat"]
    }

    prompt = f"Analyzuj tuto fakturu a připrav data pro export do účetnictví:\n\n{invoice_text}"
    
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            system_instruction="Jsi seniorní účetní expert. Tvým úkolem je vytěžit fakturu a odhadnout správné účetní zařazení (předkontaci).",
            response_mime_type="application/json",
            response_schema=invoice_schema,
            temperature=0.1
        )
    )
    return json.loads(response.text)

def generate_pohoda_xml(data):
    """Generuje XML, které Pohoda umí importovat"""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<dat:dataPack xmlns:dat="http://www.stormware.cz/schema/version_2/data.xsd" xmlns:inv="http://www.stormware.cz/schema/version_2/invoice.xsd" version="2.0">
    <dat:dataPackItem id="AI_EXTRACT" version="2.0">
        <inv:invoice version="2.0">
            <inv:invoiceHeader>
                <inv:invoiceType>receivedInvoice</inv:invoiceType>
                <inv:number><inv:numberRequested>{data['inv_number']}</inv:numberRequested></inv:number>
                <inv:varSymbol>{data.get('var_sym', data['inv_number'])}</inv:varSymbol>
                <inv:date>{data.get('date', '2025-01-01')}</inv:date>
                <inv:text>Import AI: {data['supplier']} ({data.get('category', 'Nespecifikováno')})</inv:text>
                <inv:partnerIdentity><inv:address><inv:ico>{data.get('ico', '')}</inv:ico></inv:address></inv:partnerIdentity>
                <inv:classificationVAT><inv:classificationVATType>inland</inv:classificationVATType></inv:classificationVAT>
            </inv:invoiceHeader>
            <inv:invoiceSummary>
                <inv:homeCurrency>
                    <inv:priceNone>{data['total_inc_vat'] - data.get('vat_amount', 0)}</inv:priceNone>
                    <inv:priceVAT>{data.get('vat_amount', 0)}</inv:priceVAT>
                </inv:homeCurrency>
            </inv:invoiceSummary>
        </inv:invoice>
    </dat:dataPackItem>
</dat:dataPack>"""

def main():
    print("[bold blue]╔════════════════════════════════════╗[/bold blue]")
    print("[bold blue]║      🤖 FAKTURANT AI: MVP 1.0      ║[/bold blue]")
    print("[bold blue]╚════════════════════════════════════╝[/bold blue]\n")

    if not API_KEY:
        print("[red]❌ Chybí API klíč v .env souboru![/red]")
        return

    client = genai.Client(api_key=API_KEY)
    
    # Najít PDF
    files = [f for f in os.listdir("data_input") if f.endswith(".pdf")]
    if not files:
        print("[yellow]ℹ️ Vlož PDF fakturu do složky 'data_input' a spusť znovu.[/yellow]")
        return

    pdf_path = os.path.join("data_input", files[0])
    
    # Proces
    text = extract_text_from_pdf(pdf_path)
    with console.status("[bold green]Těžím data z faktury...") as status:
        data = parse_invoice_with_ai(text, client)

    print("\n[bold green]📊 VÝSLEDEK ANALÝZY:[/bold green]")
    print(f"🏢 Dodavatel: {data['supplier']}")
    print(f"🔢 Číslo faktury: {data['inv_number']}")
    print(f"💰 Částka: {data['total_inc_vat']} {data.get('currency', 'CZK')}")
    print(f"📖 Předkontace: [bold yellow]{data.get('account_debit', '???')}[/bold yellow] ({data.get('category', 'nezařazeno')})")

    # Dotaz na export
    ans = input("\n❓ Chceš vygenerovat XML pro Pohodu? (a/n): ").lower()
    
    if ans == 'a':
        xml = generate_pohoda_xml(data)
        file_path = f"data_output/pohoda_{data['inv_number']}.xml"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(xml)
        print(f"\n[bold cyan]✨ Exportováno! Soubor najdeš v: {file_path}[/bold cyan]")

if __name__ == "__main__":
    main()