import pdfplumber
import pandas as pd
import re
import requests
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime, timedelta

class TrinorthMacParser:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.attributes("-topmost", True)

    def get_closing_ptax(self, date_str):
        print("\n[INFO] Acessando Servidor SGS do Banco Central...")
        try:
            # Pega o último dia do mês passado
            hoje = datetime.now()
            ultimo_dia_mes_passado = hoje.replace(day=1) - timedelta(days=1)
            
            # URL Série 10813 (PTAX Venda)
            url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.10813/dados/ultimos/20?formato=json"
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                dados = response.json()
                for registro in reversed(dados):
                    data_ptax = datetime.strptime(registro['data'], '%d/%m/%Y')
                    if data_ptax <= ultimo_dia_mes_passado:
                        valor = float(registro['valor'])
                        print(f"✅ PTAX SGS CONFIRMADO: R$ {valor}")
                        return valor
            
            # Se a API responder mas não houver dado útil
            return 1.0
            
        except Exception as e:
            # Se houver queda de conexão ou erro técnico
            print(f"❌ Falha técnica na captura da PTAX: {e}")
            return 1.0

    def clean_num(self, val):
        if not val: return 0.0
        clean = str(val).replace("$", "").replace(",", "").replace("(", "-").replace(")", "").strip()
        try:
            return float(clean)
        except ValueError:
            return 0.0

    def extract_valuation_summary(self, text):
        summary = {}
        keys = ["Beginning Account Value", "Deposits", "Dividend & Interest", "Withdrawals", 
                "Other Activity", "Net Change in Portfolio Value", "Ending Account Value"]
        for key in keys:
            pattern = re.compile(rf"{key}\s+[\$\-\s]*([\d,.\(\)]+)")
            match = pattern.search(text)
            summary[key] = self.clean_num(match.group(1)) if match else 0.0
        return summary

    def parse_statement(self, pdf_path):
        extracted_assets = []
        valuation_data = {}
        statement_date = None
        current_section = None

        ASSET_SECTIONS = ["EQUITY", "MUTUAL FUND", "FIXED INCOME", "OPTIONS", "BONDS", "STOCKS"]
        MONEY_MARKET_KEYWORDS = ["FRANKLIN U.S. DOLLAR", "BLACKROCK CASH", "JPMORGAN CASH", 
                                 "TREASURY TRUST", "SWEEP", "JPM LIQUIDITY USD"]

        date_pattern = re.compile(r"([A-Za-z]+ \d{1,2}, \d{4})")
        # Mantendo a lógica original, incluindo ticker de 1 caractere
        asset_pattern = re.compile(
            r"([A-Z0-9]{1,12})\s+([\d,.]+)\s+([\d,.]+)\s+([\d,.]+)\s+([\d,.]+)\s+([\d,.]+)"
        )

        with pdfplumber.open(pdf_path) as pdf:
            first_page_text = pdf.pages[0].extract_text() or ""
            dates = date_pattern.findall(first_page_text)
            if dates: statement_date = dates[-1]
            valuation_data = self.extract_valuation_summary(first_page_text)

            for page in pdf.pages:
                text = page.extract_text()
                if not text: continue
                for line in text.split("\n"):
                    line_up = line.upper()
                    if any(sec in line_up for sec in ASSET_SECTIONS):
                        current_section = "ACTIVE_ASSETS"
                    elif "TOTAL HOLDINGS" in line_up or "TOTAL ASSETS" in line_up:
                        current_section = None

                    if current_section == "ACTIVE_ASSETS":
                        match = asset_pattern.search(line)
                        if match:
                            symbol = str(match.group(1)).strip()
                            qty = self.clean_num(match.group(2))
                            curr_price = self.clean_num(match.group(5))
                            total_val = self.clean_num(match.group(6))

                            if abs((qty * curr_price) - total_val) > 1.0: continue
                            if any(x in symbol for x in ["DWBD", "DWBS"]): continue
                            if any(kw in line_up for kw in MONEY_MARKET_KEYWORDS): symbol = "MoneyMarket"

                            extracted_assets.append({
                                "Código": symbol,
                                "Qtde.": qty,
                                "Preço Médio US$": self.clean_num(match.group(3)),
                                "Preço Atual US$": curr_price,
                                "Total Atual US$": total_val,
                            })

        # PEGA A PTAX E VALIDA
        ptax_val = self.get_closing_ptax(statement_date)
        
        # EXIBE AVISO SE FOR 1.0
        if ptax_val == 1.0:
            messagebox.showwarning("⚠️ AVISO DE COMPLIANCE", 
                                   "Não foi possível obter a PTAX oficial do Banco Central.\n\n"
                                   "O relatório será gerado com PTAX = 1.00.\n"
                                   "AJUSTE O CÂMBIO MANUALMENTE NO EXCEL.")

        df = pd.DataFrame(
            extracted_assets,
            columns=["Código", "Qtde.", "Preço Médio US$", "Preço Atual US$", "Total Atual US$"],
        )
        if not df.empty:
            df["sort_priority"] = df["Código"].apply(lambda x: 0 if x == "MoneyMarket" else 1)
            df = df.sort_values(by=["sort_priority", "Código"]).drop(columns=["sort_priority"])

        final_rows = []
        if df.empty:
            line_data = {
                "Código": "",
                "Qtde.": 0.0,
                "Preço Atual US$": 0.0,
                "Total Atual US$": 0.0,
                "Preço Médio US$": 0.0,
                "Total em BRL": 0.0,
                "PTAX": ptax_val,
            }
            line_data.update(valuation_data)
            final_rows.append(line_data)
        else:
            for i, row in enumerate(df.to_dict("records"), start=2):
                line_data = {
                    "Código": row["Código"],
                    "Qtde.": row["Qtde."],
                    "Preço Atual US$": row["Preço Atual US$"],
                    "Total Atual US$": row["Total Atual US$"],
                    "Preço Médio US$": row["Preço Médio US$"],
                    "Total em BRL": row["Total Atual US$"] * ptax_val,
                    "PTAX": ptax_val,
                }
                if i == 2: line_data.update(valuation_data)
                final_rows.append(line_data)

        return pd.DataFrame(final_rows)

    def run(self):
        file_path = filedialog.askopenfilename(title="Trinorth | Selecionar Extrato BTG",
                                             filetypes=[("PDF files", "*.pdf")])
        if not file_path: return
        try:
            df_final = self.parse_statement(file_path)
            output_name = file_path.replace(".pdf", "_CONSOLIDADO.xlsx")
            df_final.to_excel(output_name, index=False, engine="xlsxwriter")
            messagebox.showinfo("Sucesso", "Relatório gerado na pasta do cliente!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha técnica: {str(e)}")

if __name__ == "__main__":
    TrinorthMacParser().run()