import requests

# Step 1: Start session
session = requests.Session()

# Step 2: Get login page to get cookies
login_url = "https://bajipartners.xyz/page/affiliate/login.jsp"
session.get(login_url, headers={
    "User-Agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
})

# Step 3: Login payload
payload = {
    "userId": "bjsportradar",
    "password": "5edb5e9ed01de3b6bf5d96f38650673412e0bef1",
    "fingerprint": "2041326329",
    "fingerprint2": "3554800d7495c22ae5f99817a04080fb",
    "fingerprintCanvas": "4184119935",
    "fingerprintActiveX": "2041326329",
    "fingerprintResolution": "671404805"
}

headers = {
    "accept": "*/*",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "en-US,en;q=0.9",
    "content-type": "application/x-www-form-urlencoded",
    "origin": "https://bajipartners.xyz",
    "referer": "https://bajipartners.xyz/page/affiliate/login.jsp",
    "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"',
    "sec-ch-ua-mobile": "?1",
    "sec-ch-ua-platform": '"Android"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36",
    "x-internal-request": "61405202",
    "x-requested-with": "XMLHttpRequest"
}

# Step 4: Send login
post_url = "https://bajipartners.xyz/affiliate/main/login"
login_resp = session.post(post_url, data=payload, headers=headers)
print("Login:", login_resp.status_code, login_resp.text)

# Step 5: Scrape registrations with SAME SESSION
registrations_url = "https://bajipartners.xyz/affiliate/rpt/findRegistrations"
registrations_payload = {
    "startTime": "2026-01-8",
    "endTime": "2026-01-8",
    "affiliateLinkSeq": "All",
    "currency": "8",
    "registrationsTable_length": "50",
    "pageNumber": "1",
    "pageSize": "50",
    "sortName": "",
    "sortOrder": "0"
}

reg_headers = headers.copy()
reg_headers.update({
    "accept": "application/json, text/javascript, */*; q=0.01",
    "referer": "https://jeetbuzzpartners.com/page/affiliate/index.jsp"
})

reg_resp = session.post(registrations_url, data=registrations_payload, headers=reg_headers)
print("Registrations:", reg_resp.status_code)
print(reg_resp.text)
