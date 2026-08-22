import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        print("Opening deployed app...")
        await page.goto("https://daily-variance-agent-398523315550.us-central1.run.app")
        await page.wait_for_timeout(5000)
        
        html = await page.content()
        print(f"Page HTML length: {len(html)}")
        print(f"Has file input: {'input type=\"file\"' in html}")
        print(f"Has stFileUploader: {'stFileUploader' in html}")
        
        print("Uploading daily_actuals.csv...")
        file_input = await page.query_selector('input[type="file"]')
        if not file_input:
            file_input = await page.locator('input[data-testid="stFileUploaderDropzoneInput"]').first
        if file_input:
            await file_input.set_input_files(r"C:\Users\User\Desktop\daily-variance-agent\data\timecards\daily_actuals.csv")
        else:
            print("File input not found")
            await browser.close()
            return
        
        await page.wait_for_timeout(2000)
        
        print("Clicking upload button...")
        upload_btn = await page.query_selector('button:has-text("Upload")')
        if upload_btn:
            await upload_btn.click()
            await page.wait_for_timeout(3000)
        
        print("Selecting Day 12...")
        day_select = await page.wait_for_selector('div[data-testid="stSelectbox"]', timeout=10000)
        if day_select:
            await day_select.click()
            await page.wait_for_timeout(1000)
            option = await page.query_selector('li:has-text("12")')
            if option:
                await option.click()
                await page.wait_for_timeout(1000)
        
        print("Generating report...")
        gen_btn = await page.wait_for_selector('button:has-text("Generate Variance Report")', timeout=10000)
        await gen_btn.click()
        
        print("Waiting for report...")
        await page.wait_for_timeout(15000)
        
        content = await page.content()
        
        if "SCENE_12_03" in content:
            print("SUCCESS: SCENE_12_03 found in report")
        else:
            print("FAIL: SCENE_12_03 not found")
            
        if "$8323.37" in content or "8323.37" in content:
            print("SUCCESS: $8323.37 found in report")
        else:
            print("FAIL: $8323.37 not found")
            
        await browser.close()

asyncio.run(main())