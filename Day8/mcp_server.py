import requests
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("GlobalOpsMCPServer")

@mcp.tool()
def convert_currency(amount:float,from_currency:str,to_currency:str)-> dict:
    """Convert amounts between two currencies (e.g AED, USD, EUR, GBP) using live rate."""
    from_code   = from_currency.strip().upper()
    to_code = to_currency.strip().upper()
    url = f"https://open.er-api.com/v6/latest/{from_code}"
    res = requests.get(url, timeout=10).json()

    if res.get("result") != "success" or to_code not in res.get("rates",{}):
        return {"error": f"unable to convert {from_code} to {to_code}."}

    rate = res["rates"][to_code]
    return{
        "amount" : amount,
        "from" : from_code,
        "to" : to_code,
        "live_rate" : rate,
        "converted_amount" : round(amount * rate, 2),
    }


@mcp.tool()
def calculated_sla_credit(monthly_uptime_percent:float, monthly_bill_usd:float)->dict:
    """Calculated Enterprise SLA refund credit based on monthly uptime percentage."""
    if monthly_uptime_percent >= 99.95:
        credit_pct = 0
    elif monthly_uptime_percent >= 99.00:
        credit_pct = 10
    else:
        credit_pct = 25

    credit_usd = round(monthly_bill_usd * (credit_pct/ 100),2)
    return {
        "monthly_uptime_percent" : monthly_uptime_percent,
        "monthly_bill_usd" : monthly_bill_usd,
        "credit_percentage" : credit_pct,
        "credit_amount_usd" : credit_usd,
    }

if __name__ == "__main__":
    mcp.run()