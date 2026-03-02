Dokumentace projektu Fakturant AI: MVP 1.0
Tento projekt slouží k automatickému vytěžování dat z faktur ve formátu PDF a jejich následné konverzi do XML formátu pro účetní systém Stormware Pohoda. K analýze textu a odhadu účetních parametrů využívá model Google Gemini 2.0 Flash.

Popis fungování
Nástroj automatizuje proces zpracování přijatých faktur:

Extrakce textu: Program vyhledá PDF soubory a pomocí knihovny pypdf z nich získá surový text.

AI Analýza: Text je zpracován modelem gemini-2.0-flash, který funguje jako virtuální účetní.

Strukturovaný výstup: AI identifikuje dodavatele, IČO, variabilní symbol, částky a navrhne účetní předkontaci (např. účty 501, 518).

XML Export: Data jsou následně převedena do formátu dataPack standardu Pohoda pro import přijatých faktur.

Technické požadavky
Python 3.9 nebo novější.

Platný API klíč pro Google Gemini.

Základní Python knihovny: google-genai, pypdf, python-dotenv, rich.

Instalace a nastavení
Klonování repozitáře:

Bash
git clone https://github.com/lurek18/AI-Fakturant-Pohoda.git
cd AI-Fakturant-Pohoda
Vytvoření virtuálního prostředí:

Bash
python -m venv venv
source venv/bin/activate  # Pro Windows: venv\Scripts\activate
Instalace závislostí:

Bash
pip install google-genai pypdf python-dotenv rich
Konfigurace prostředí:
V hlavním adresáři vytvořte soubor .env a vložte do něj svůj API klíč:

Plaintext
GEMINI_API_KEY=vás_api_klíč
Použití
Vstupní data: Do složky data_input/ vložte PDF fakturu, kterou chcete zpracovat.

Spuštění: Spusťte hlavní skript příkazem:

Bash
python main.py
Kontrola: Program vypíše v terminálu analyzovaná data (dodavatel, částka, předkontace).

Export: Po potvrzení se v adresáři data_output/ vytvoří XML soubor připravený pro import do systému Pohoda.

Struktura projektu
main.py: Hlavní aplikační logika, komunikace s AI a generování XML.

data_input/: Adresář pro vstupní PDF soubory.

data_output/: Adresář pro vygenerované XML exporty.

.env: Soubor pro bezpečné uložení API klíče (ignorován Gitem).