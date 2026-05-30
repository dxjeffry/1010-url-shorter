def parse_user_agent(user_agent: str | None) -> tuple[str, str, str]:
    ua = (user_agent or "").lower()
    device = "mobile" if any(token in ua for token in ("mobile", "android", "iphone")) else "desktop"
    if "firefox" in ua:
        browser = "Firefox"
    elif "chrome" in ua:
        browser = "Chrome"
    elif "safari" in ua:
        browser = "Safari"
    else:
        browser = "Other"
    if "windows" in ua:
        os = "Windows"
    elif "mac" in ua:
        os = "macOS"
    elif "linux" in ua:
        os = "Linux"
    elif "android" in ua:
        os = "Android"
    elif "iphone" in ua or "ios" in ua:
        os = "iOS"
    else:
        os = "Other"
    return device, browser, os
