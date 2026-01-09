import asyncio
from playwright.async_api import async_playwright, TimeoutError
import json, math

USERNAME = "vlpkjb"
PASSWORD = "welcome123"
MAX_RETRIES = 5
PAGE_SIZE = 50  # as requested
DATE_START = "2025-08-10"
DATE_END = "2025-08-10"
CURRENCY = "17"

async def try_goto(page, url, wait_until="networkidle", max_attempts=3, delay=3):
    attempts = 0
    while attempts < max_attempts:
        try:
            print(f"[DEBUG] Navigating to {url}, attempt {attempts+1}...", flush=True)
            await page.goto(url, wait_until=wait_until, timeout=60000)
            print("[INFO] Navigation successful.", flush=True)
            return True
        except TimeoutError:
            attempts += 1
            print(f"[WARN] Timeout navigating to {url} (attempt {attempts}/{max_attempts}), retrying after {delay}s...", flush=True)
            await asyncio.sleep(delay)
    print(f"[ERROR] Failed to navigate to {url} after {max_attempts} attempts.", flush=True)
    return False

async def is_logged_in(page):
    print("[DEBUG] Checking if logged in...", flush=True)
    try:
        await page.wait_for_url("**/page/affiliate/index.jsp", timeout=5000)
        print("[INFO] Detected logged-in dashboard URL.", flush=True)
        return True
    except TimeoutError:
        print("[WARN] Dashboard URL not detected - login may have failed.", flush=True)
        return False

def check_login_response(result):
    print("[DEBUG] Checking login response format...", flush=True)
    if not isinstance(result, dict):
        raise Exception("Unexpected login response format")
    if result.get("status") == "500" and "Account Info not found" in result.get("error", ""):
        print("[WARN] Wrong credentials detected.", flush=True)
        return False  # Wrong credentials
    if "error" in result and result["error"]:
        raise Exception(f"Error from server: {result['error']}")
    print("[INFO] Login response valid.", flush=True)
    return True

async def fetch_page(page, page_number):
    print(f"[DEBUG] Fetching registrations page {page_number} with page size {PAGE_SIZE}...", flush=True)
    result = await page.evaluate(f"""
        async () => {{
            const resp = await fetch("https://jeetbuzzpartners.com/affiliate/rpt/findRegistrations", {{
                method: "POST",
                headers: {{
                    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                    "Accept": "application/json, text/javascript, */*; q=0.01"
                }},
                body: new URLSearchParams({{
                    "startTime": "{DATE_START}",
                    "endTime": "{DATE_END}",
                    "affiliateLinkSeq": "All",
                    "currency": "{CURRENCY}",
                    "registrationsTable_length": "{PAGE_SIZE}",
                    "pageNumber": "{page_number}",
                    "pageSize": "{PAGE_SIZE}",
                    "sortName": "",
                    "sortOrder": "0"
                }})
            }});
            return await resp.json();
        }}
    """)
    print(f"[DEBUG] Received registration data page {page_number} (records: {len(result.get('aaData', []))})", flush=True)
    return result

async def fetch_game_txn_summary(page, page_number):
    print(f"[DEBUG] Fetching game txn summary page {page_number} with page size {PAGE_SIZE}...", flush=True)
    result = await page.evaluate(f"""
        async () => {{
            const resp = await fetch("https://jeetbuzzpartners.com/affiliate/rpt/findGameTxnSummary", {{
                method: "POST",
                headers: {{
                    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                    "Accept": "application/json, text/javascript, */*; q=0.01"
                }},
                body: new URLSearchParams({{
                    "playerFormUserId": "",
                    "startTime": "{DATE_START}",
                    "endTime": "{DATE_END}",
                    "currency": "{CURRENCY}",
                    "affiliateLinkSeq": "",
                    "performanceTable_length": "{PAGE_SIZE}",
                    "pageNumber": "{page_number}",
                    "pageSize": "{PAGE_SIZE}",
                    "sortName": "depositAmount",
                    "sortOrder": "1"
                }})
            }});
            return await resp.json();
        }}
    """)
    print(f"[DEBUG] Received game txn summary data page {page_number} (records: {len(result.get('aaData', [])) if result else 0})", flush=True)
    return result

async def main():
    print("[DEBUG] Starting browser and context...", flush=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage"
            ]
        )
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
            )
        )
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            window.chrome = { runtime: {} };
            Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3] });
        """)
        page = await context.new_page()
        retries = 0
        logged_in = False

        while retries < MAX_RETRIES:
            if not logged_in:
                print("[INFO] Logging in...", flush=True)
                success = await try_goto(page, "https://jeetbuzzpartners.com/page/affiliate/login.jsp")
                if not success:
                    retries += 1
                    print(f"[WARN] Navigation to login failed, retrying ({retries}/{MAX_RETRIES})...", flush=True)
                    await asyncio.sleep(2)
                    continue

                await page.fill('input[name="userId"]', USERNAME)
                await page.fill('input[name="password"]', PASSWORD)
                await page.click("#login")
                logged_in = await is_logged_in(page)
                if not logged_in:
                    print("[WARN] Login failed or page did not load properly.", flush=True)
                    retries += 1
                    await asyncio.sleep(2)
                    continue
            else:
                print("[INFO] Already logged in.", flush=True)

            print("[DEBUG] Fetching first page of registration data...", flush=True)
            first_page_result = await fetch_page(page, 1)
            try:
                success = check_login_response(first_page_result)
            except Exception as e:
                print(f"[ERROR] Bot detected or error: {e}. Retrying login...", flush=True)
                logged_in = False
                retries += 1
                await asyncio.sleep(3)
                continue

            if not success:
                print("[ERROR] Wrong credentials provided. Aborting.", flush=True)
                break
            
            total_records = first_page_result.get("iTotalRecords", 0)
            total_pages = math.ceil(total_records / PAGE_SIZE)
            print(f"[INFO] Total registration records: {total_records}, total pages: {total_pages}", flush=True)

            all_registration_data = first_page_result.get("aaData", [])
            print(f"[INFO] Fetched registrations page 1 with {len(all_registration_data)} records", flush=True)

            # Fetch remaining pages if any for registrations
            for page_num in range(2, total_pages + 1):
                page_result = await fetch_page(page, page_num)
                all_registration_data.extend(page_result.get("aaData", []))
                print(f"[INFO] Fetched registrations page {page_num} with {len(page_result.get('aaData', []))} records", flush=True)

            print(f"[INFO] All registration data fetched, total records: {len(all_registration_data)}", flush=True)

            # --- Now fetch game txn summary data similarly ---
            print("[DEBUG] Fetching first page of game txn summary data...", flush=True)
            txn_first_page = await fetch_game_txn_summary(page, 1)

            # You might want to check login response again or any errors here
            try:
                # If game txn summary returns similar error keys, reuse check_login_response, else handle separately
                # Just do a safe check for demo
                if "error" in txn_first_page and txn_first_page["error"]:
                    print(f"[WARN] Game txn summary error: {txn_first_page['error']}", flush=True)
            except Exception as e:
                print(f"[ERROR] Game txn summary error detected: {e}", flush=True)

            total_txn_records = txn_first_page.get("iTotalRecords", 0)
            total_txn_pages = math.ceil(total_txn_records / PAGE_SIZE)
            print(f"[INFO] Total game txn records: {total_txn_records}, total pages: {total_txn_pages}", flush=True)

            all_txn_data = txn_first_page.get("aaData", [])
            print(f"[INFO] Fetched game txn summary page 1 with {len(all_txn_data)} records", flush=True)

            # Fetch remaining pages if any for game txn summary
            for page_num in range(2, total_txn_pages + 1):
                txn_page = await fetch_game_txn_summary(page, page_num)
                all_txn_data.extend(txn_page.get("aaData", []))
                print(f"[INFO] Fetched game txn summary page {page_num} with {len(txn_page.get('aaData', []))} records", flush=True)

            print(f"[INFO] All game txn summary data fetched, total records: {len(all_txn_data)}", flush=True)
            print("[INFO] Registration data sample:")
            print(json.dumps(all_registration_data, indent=2), flush=True)
            print("[INFO] Game txn summary data sample:")
            print(json.dumps(all_txn_data, indent=2), flush=True)

            break

        await browser.close()
        print("[DEBUG] Browser closed.", flush=True)

asyncio.run(main())
