from mcp.server.fastmcp import FastMCP
from playwright.async_api import TimeoutError as PlaywrightTimeout
from playwright.async_api import async_playwright


mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"

browser_state = {
    "playwright": None,
    "browser": None,
    "page": None
}


@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """
    פותח דפדפן, מנווט לאתר מזג האוויר הישראלי, ומכין אותו לחיפוש עיר.
    """
    if browser_state["page"] is not None:
        return "הדפדפן כבר פתוח באתר מזג האוויר."

    try:
        playwright = await async_playwright().start()
        
        browser = await playwright.chromium.launch(headless=False)
        
        page = await browser.new_page()
        
        browser_state["playwright"] = playwright
        browser_state["browser"] = browser
        browser_state["page"] = page
        
        await page.goto(FORECAST_URL)
        
        await page.wait_for_load_state('networkidle')
        
        return "הדפדפן נפתח בהצלחה, ניווט לאתר מזג האוויר, והאתר מוכן לפעולה."
        
    except Exception as e:
        return f"שגיאה בפתיחת הדפדפן: {str(e)}"

@mcp.tool()
async def enter_weather_forecast_city_israel(city_name: str) -> str:
    """
    מקבלת שם עיר ומזינה אותו בשדה החיפוש באתר.
    הפונקציה מחכה שהדף יהיה פתוח לפני הפעולה.
    """
    page = browser_state["page"]
    
    if page is None:
        return "שגיאה: הדף לא פתוח. יש להריץ קודם את open_weather_forecast_israel."

    try:
        search_selector = "#city_search_forecast" 

        await page.wait_for_selector(search_selector, timeout=5000)

        await page.fill(search_selector, "") 
        await page.fill(search_selector, city_name) 

        return f"שם העיר '{city_name}' הוזן בהצלחה בשדה החיפוש."
        
    except Exception as e:
        return f"שגיאה בהזנת שם העיר: {str(e)}"

@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    """
    בוחרת את הפריט הראשון מתוך רשימת הערים שנפתחת לאחר ההקלדה,
    וממתינה לטעינת דף התחזית המלא של העיר.
    """
    page = browser_state["page"]
    
    if page is None:
        return "שגיאה: הדף לא פתוח."

    try:
        await page.wait_for_timeout(1000) 

        await page.keyboard.press("ArrowDown")
        await page.wait_for_timeout(500) 

        async with page.expect_navigation():
            await page.keyboard.press("Enter")

        await page.wait_for_load_state('networkidle')

        return "העיר נבחרה בהצלחה, ודף התחזית נטען ומוכן לקריאה."
        
    except Exception as e:
        return f"שגיאה בבחירת העיר: {str(e)}"
    
@mcp.tool()
async def extract_weather_forecast_data_israel() -> str:
    """
    מחלץ את נתוני מזג האוויר מדף התחזית הנוכחי הפתוח בדפדפן.
    יש להריץ כלי זה רק לאחר שניווטנו בהצלחה לדף העיר המבוקשת באמצעות הכלים הקודמים.
    """
    page = browser_state["page"]
    
    if page is None:
        return "שגיאה: הדף לא פתוח. לא ניתן לחלץ נתונים."

    try:
        forecast_locator = page.locator(".wrapper.clearfix .large").first
        
        await forecast_locator.wait_for(timeout=5000, state="visible")
        
        raw_text = await forecast_locator.inner_text()
        
        cleaned_lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
        cleaned_text = '\n'.join(cleaned_lines)
        
        final_text = cleaned_text[:3000]
        
        return f"נתוני התחזית שחולצו מהאתר:\n\n{final_text}\n\nאנא נסח למשתמש תשובה ברורה, מקצועית ומסודרת על סמך נתונים אלו."
        
    except Exception as e:
        return f"שגיאה בחילוץ הנתונים מהאתר. ייתכן שמבנה האתר השתנה או שהעיר לא נמצאה. פרטי שגיאה: {str(e)}"

def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
