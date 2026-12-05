"""
CRAWL DATA GOOGLE MAPS REVIEWS (30 REVIEWS / QUÁN) - ASYNC MULTI-TAB & LƯU PROFILE
Đặc tính nổi bật:
1. Lưu phiên đăng nhập Google vĩnh viễn vào thư mục `./chrome_user_data`.
2. Hỗ trợ cào song song nhiều tab trên cùng 1 Persistent Context để tăng tốc độ thu thập.
3. Nối tiếp liền mạch vào `fnb_reviews_30_per_place.csv` (không đụng chạm các dòng đã cào đạt chuẩn).
4. Phát hiện CAPTCHA hoặc hết phiên đăng nhập (<= 5 reviews liên tiếp) để dừng an toàn.
"""

import argparse
import asyncio
import csv
import json
import os
import random
import sys
import urllib.parse
from collections import Counter
from datetime import datetime
from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

# ==================== CẤU HÌNH ĐƯỜNG DẪN ====================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # thư mục 2.Crawl_data

CANDIDATE_INPUT_PATHS = [
    os.path.join(BASE_DIR, "..", "1.Crawl_link", "data", "fnb_hcm_hn_leads.csv"),
    os.path.join(BASE_DIR, "..", "1.Crawl_link", "data", "fnb_hcm_hn_1500_leads.csv"),
    os.path.join(BASE_DIR, "1.Crawl_link", "data", "fnb_hcm_hn_leads.csv"),
    os.path.join(BASE_DIR, "fnb_hcm_hn_leads.csv"),
]

INPUT_CSV = None
for path in CANDIDATE_INPUT_PATHS:
    if os.path.exists(path):
        INPUT_CSV = os.path.abspath(path)
        break

if not INPUT_CSV:
    INPUT_CSV = os.path.abspath(CANDIDATE_INPUT_PATHS[0])

OUTPUT_CSV = os.path.join(BASE_DIR, "data", "fnb_reviews_30_per_place.csv")
PROGRESS_JSON = os.path.join(BASE_DIR, "logs", "review_checkpoint.json")
USER_DATA_DIR = os.path.join(BASE_DIR, "chrome_user_data")
LOG_FILE = os.path.join(BASE_DIR, "logs", "crawl_log.txt")

TARGET_REVIEWS_PER_PLACE = 30
MIN_VALID_REVIEWS = 6


class CaptchaBlockedError(RuntimeError):
    """Raised when Google Maps presents a CAPTCHA or unusual traffic block."""


def log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def is_captcha_blocked(url: str, body_text: str) -> bool:
    u = (url or "").lower()
    b = (body_text or "").lower()
    return (
        "sorry/index" in u
        or "unusual traffic" in b
        or "lưu lượng truy cập bất thường" in b
        or "recaptcha" in b
    )


def save_checkpoint(completed_urls: set):
    """Lưu danh sách URL đã hoàn thành vào file JSON nguyên tử."""
    try:
        temp_file = PROGRESS_JSON + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump({"completed_urls": list(completed_urls)}, f, ensure_ascii=False, indent=2)
        os.replace(temp_file, PROGRESS_JSON)
    except Exception as e:
        log(f"[!] Lỗi lưu checkpoint: {e}")


def sync_and_clean_csv() -> set:
    """
    Kiểm tra file OUTPUT_CSV hiện tại:
    - Không bao giờ ghi đè CSV nếu mọi quán hiện có đều đã đạt >= 6 reviews.
    - Trả về tập URL đã hoàn thành.
    """
    if not os.path.exists(OUTPUT_CSV) or os.path.getsize(OUTPUT_CSV) == 0:
        save_checkpoint(set())
        return set()

    rows = []
    url_counts = Counter()
    fieldnames = None
    try:
        with open(OUTPUT_CSV, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                url = row.get("google_maps_url", "").strip()
                if url:
                    rows.append(row)
                    url_counts[url] += 1

        valid_urls = {url for url, count in url_counts.items() if count >= MIN_VALID_REVIEWS}
        if len(valid_urls) < len(url_counts) and fieldnames:
            cleaned_rows = [r for r in rows if r.get("google_maps_url", "").strip() in valid_urls]
            with open(OUTPUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(cleaned_rows)
            log(f"[*] Đã dọn dẹp các quán < {MIN_VALID_REVIEWS} reviews trước đó để cào lại.")

        save_checkpoint(valid_urls)
        return valid_urls
    except Exception as e:
        log(f"[!] Lỗi đồng bộ CSV: {e}")
        return set()


def init_output_csv():
    """Tạo file CSV đầu ra với header chuẩn nếu chưa có."""
    if not os.path.exists(OUTPUT_CSV) or os.path.getsize(OUTPUT_CSV) == 0:
        with open(OUTPUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "stt_quan",
                "ten_quan",
                "thanh_pho",
                "quan_huyen",
                "phan_loai",
                "google_maps_url",
                "stt_review",
                "ten_reviewer",
                "so_sao",
                "thoi_gian",
                "noi_dung_review",
                "so_luot_thich",
            ])


def append_reviews_to_csv(reviews_data: list[dict]):
    """Ghi nối tiếp danh sách review của quán vào CSV."""
    if not reviews_data:
        return
    with open(OUTPUT_CSV, "a", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        for r in reviews_data:
            writer.writerow([
                r.get("stt_quan", ""),
                r.get("ten_quan", ""),
                r.get("thanh_pho", ""),
                r.get("quan_huyen", ""),
                r.get("phan_loai", ""),
                r.get("google_maps_url", ""),
                r.get("stt_review", ""),
                r.get("ten_reviewer", ""),
                r.get("so_sao", ""),
                r.get("thoi_gian", ""),
                r.get("noi_dung_review", ""),
                r.get("so_luot_thich", "0"),
            ])


async def has_visible_sign_in(page) -> bool:
    sign_in_btn = page.locator(
        'a[aria-label*="Đăng nhập"], a[href*="accounts.google.com/ServiceLogin"], '
        'button:has-text("Đăng nhập"), a:has-text("Sign in")'
    )
    cnt = await sign_in_btn.count()
    for i in range(cnt):
        try:
            if await sign_in_btn.nth(i).is_visible():
                return True
        except Exception:
            pass
    return False


async def ensure_google_logged_in(page, non_interactive: bool = True) -> str:
    """Kiểm tra trạng thái đăng nhập Google và CAPTCHA."""
    log("[*] Đang kiểm tra trạng thái đăng nhập Google trên trình duyệt...")
    await page.goto("https://www.google.com/maps?hl=vi", timeout=40000, wait_until="domcontentloaded")
    await page.wait_for_timeout(3000)

    body_head = await page.evaluate("() => document.body ? document.body.innerText.slice(0, 1500) : ''")
    if is_captcha_blocked(page.url, body_head):
        log(f"❌ STATUS=CAPTCHA_BLOCKED (url={page.url})")
        return "CAPTCHA_BLOCKED"

    if await has_visible_sign_in(page):
        if non_interactive:
            log("❌ STATUS=LOGIN_REQUIRED (Cần đăng nhập Google trong chrome_user_data)")
            return "LOGIN_REQUIRED"
        log("[!] Trình duyệt chưa đăng nhập -> mở trang đăng nhập...")
        try:
            await page.locator(
                'a[aria-label*="Đăng nhập"], a[href*="accounts.google.com/ServiceLogin"], '
                'button:has-text("Đăng nhập"), a:has-text("Sign in")'
            ).first.click(timeout=3000)
        except Exception:
            await page.goto("https://accounts.google.com/ServiceLogin?hl=vi&continue=https://www.google.com/maps", timeout=40000)
        input("\n>>> Sau khi đăng nhập Google xong trên trình duyệt, nhấn [ENTER] để tiếp tục... ")
        await page.goto("https://www.google.com/maps?hl=vi", timeout=40000, wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)

    log("[✓] Trình duyệt ĐÃ ĐĂNG NHẬP sẵn tài khoản Google! Chế độ Full Reviews đã kích hoạt.")
    return "OK"


async def open_place_detail_and_reviews_tab(page, place_info: dict):
    """Mở trang chi tiết của quán và bấm vào tab Bài đánh giá."""
    ten_quan = place_info.get("ten_quan", "")
    quan_huyen = place_info.get("quan_huyen", "")
    thanh_pho = place_info.get("thanh_pho", "")
    dia_chi = (
        place_info.get("dia_chi", "")
        .split("Đang mở")[0]
        .split("Đã đóng")[0]
        .split("Mở cả")[0]
        .split("Sắp mở")[0]
        .split("Tạm đóng")[0]
        .strip()
    )

    search_query = f"{ten_quan} {dia_chi} {quan_huyen} {thanh_pho}".strip()
    search_url = f"https://www.google.com/maps/search/{urllib.parse.quote(search_query)}?hl=vi"

    await page.goto(search_url, timeout=45000, wait_until="domcontentloaded")
    try:
        await page.wait_for_selector('button[role="tab"], a.hfpxzc', timeout=8000)
    except Exception:
        pass
    await page.wait_for_timeout(1200)

    body_head = await page.evaluate("() => document.body ? document.body.innerText.slice(0, 1500) : ''")
    if is_captcha_blocked(page.url, body_head):
        raise CaptchaBlockedError(f"CAPTCHA detected on place '{ten_quan}' ({page.url})")

    tabs = page.locator('button[role="tab"]')
    if await tabs.count() < 2:
        first_card = page.locator('a.hfpxzc').first
        if await first_card.count() > 0:
            try:
                await first_card.click(timeout=5000)
                try:
                    await page.wait_for_selector('button[role="tab"]', timeout=6000)
                except Exception:
                    pass
                await page.wait_for_timeout(1200)
            except Exception:
                pass

    tabs = page.locator('button[role="tab"]')
    clicked_tab = False
    tab_count = await tabs.count()
    for i in range(tab_count):
        tab = tabs.nth(i)
        try:
            label = ((await tab.inner_text()) or "") + " " + ((await tab.get_attribute("aria-label")) or "")
        except Exception:
            label = ""
        if any(k in label.lower() for k in ["đánh giá", "reviews", "review"]):
            try:
                await tab.click(timeout=5000)
                clicked_tab = True
                try:
                    await page.wait_for_selector('div[data-review-id].jftiEf, div.jftiEf', timeout=6000)
                except Exception:
                    pass
                await page.wait_for_timeout(1200)
                break
            except Exception:
                pass

    if not clicked_tab:
        more_rev_btn = page.locator(
            'button[jsaction*="pane.rating.moreReviews"], '
            'button[aria-label*="bài đánh giá"], '
            'button:has-text("Thêm bài đánh giá"), '
            'button:has-text("More reviews")'
        ).first
        if await more_rev_btn.count() > 0:
            try:
                await more_rev_btn.click(timeout=4000)
                try:
                    await page.wait_for_selector('div[data-review-id].jftiEf, div.jftiEf', timeout=6000)
                except Exception:
                    pass
                await page.wait_for_timeout(1200)
            except Exception:
                pass


async def scroll_reviews_container(page):
    """Cuộn danh sách đánh giá tối đa 10 lần cho đến khi đủ 30 bài hoặc ngừng tăng."""
    last_count = -1
    stagnant_rounds = 0

    for _ in range(10):
        cards = page.locator('div[data-review-id].jftiEf, div.jftiEf')
        cur_count = await cards.count()
        if cur_count >= TARGET_REVIEWS_PER_PLACE:
            break

        if cur_count == last_count:
            stagnant_rounds += 1
            if stagnant_rounds >= 2:
                break
        else:
            stagnant_rounds = 0
            last_count = cur_count

        scrolled = await page.evaluate("""() => {
            const card = document.querySelector('div[data-review-id]') || document.querySelector('div.jftiEf');
            if (card) {
                let el = card.parentElement;
                while (el && el !== document.body) {
                    const style = window.getComputedStyle(el);
                    if ((style.overflowY === 'auto' || style.overflowY === 'scroll') && el.scrollHeight > el.clientHeight) {
                        el.scrollBy(0, 3500);
                        return true;
                    }
                    el = el.parentElement;
                }
            }
            const containers = document.querySelectorAll('div.m6QErb.DxyBCb, div[role="feed"]');
            for (const c of containers) {
                if (c.scrollHeight > c.clientHeight) {
                    c.scrollBy(0, 3500);
                    return true;
                }
            }
            return false;
        }""")

        if not scrolled:
            await page.mouse.wheel(0, 3500)

        await page.wait_for_timeout(random.randint(1000, 1500))


async def expand_truncated_reviews(page):
    """Bấm mở rộng nút 'Thêm' / 'Xem thêm' trong tối đa 2 lượt để hạn chế bị cắt cụt."""
    for _ in range(2):
        clicked = await page.evaluate("""() => {
            const btns = document.querySelectorAll(
                'div.jftiEf button.w8nwRe, div.jftiEf button.kyuRq, ' +
                'div.jftiEf button[aria-label*="Xem thêm"], div.jftiEf button[aria-label*="More"]'
            );
            let n = 0;
            btns.forEach(b => {
                const txt = (b.innerText || '').trim().toLowerCase();
                if (txt === 'thu gọn' || txt === 'less') return;
                const expanded = b.getAttribute('aria-expanded');
                if (expanded === 'true') return;
                try {
                    b.scrollIntoView({ block: 'center' });
                    b.click();
                    n++;
                } catch (e) {}
            });
            return n;
        }""")
        if not clicked:
            break
        await page.wait_for_timeout(500)


async def parse_reviews_from_dom(page, place_info: dict) -> list[dict]:
    """Trích xuất tối đa 30 bài đánh giá từ DOM."""
    raw_reviews = await page.evaluate("""(maxLimit) => {
        const cards = Array.from(document.querySelectorAll('div[data-review-id].jftiEf, div.jftiEf'));
        const seenIds = new Set();
        const extracted = [];

        for (const card of cards) {
            const revId = card.getAttribute('data-review-id') || card.innerText.slice(0, 60);
            if (seenIds.has(revId)) continue;
            seenIds.add(revId);

            const authorEl = card.querySelector('.d4r55, .WNxFfd');
            const author = authorEl ? authorEl.innerText.trim() : 'Ẩn danh';

            let rating = '';
            const starEl = card.querySelector('span.kvMYJc, span[role="img"][aria-label*="sao"], span[role="img"][aria-label*="star"]');
            if (starEl) {
                const label = starEl.getAttribute('aria-label') || '';
                const m = label.match(/(\\d+([\\.,]\\d+)?)/);
                if (m) rating = m[1].replace(',', '.');
            }

            const timeEl = card.querySelector('.rsqaWe');
            const timeText = timeEl ? timeEl.innerText.trim() : '';

            const textEl = card.querySelector('.wiI7pd');
            const reviewText = textEl ? textEl.innerText.replace(/\\s+/g, ' ').trim() : '';

            let likes = '0';
            const likeEl = card.querySelector('span.pkWtMe');
            if (likeEl && likeEl.innerText.trim()) {
                likes = likeEl.innerText.trim();
            }

            extracted.push({ author, rating, timeText, reviewText, likes });
            if (extracted.length >= maxLimit) break;
        }
        return extracted;
    }""", TARGET_REVIEWS_PER_PLACE)

    results = []
    for idx, item in enumerate(raw_reviews, start=1):
        results.append({
            "stt_quan": place_info.get("stt", ""),
            "ten_quan": place_info.get("ten_quan", ""),
            "thanh_pho": place_info.get("thanh_pho", ""),
            "quan_huyen": place_info.get("quan_huyen", ""),
            "phan_loai": place_info.get("phan_loai", ""),
            "google_maps_url": place_info.get("google_maps_url", ""),
            "stt_review": idx,
            "ten_reviewer": item.get("author", "Ẩn danh"),
            "so_sao": item.get("rating", ""),
            "thoi_gian": item.get("timeText", ""),
            "noi_dung_review": item.get("reviewText", ""),
            "so_luot_thich": item.get("likes", "0"),
        })
    return results


async def extract_reviews_for_place(page, place_info: dict) -> list[dict]:
    """Thực hiện cào review cho 1 quán."""
    await open_place_detail_and_reviews_tab(page, place_info)
    await scroll_reviews_container(page)
    await expand_truncated_reviews(page)
    return await parse_reviews_from_dom(page, place_info)


async def create_worker_page(context):
    page = await context.new_page()
    await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return page


async def main():
    parser = argparse.ArgumentParser(description="Google Maps F&B Reviews Scraper (Async Multi-tab)")
    parser.add_argument("--concurrency", type=int, default=3, help="Số tab chạy song song")
    parser.add_argument("--min-stt", type=int, default=1501, help="Bắt đầu cào từ stt quán >= min-stt")
    parser.add_argument("--max-stt", type=int, default=None, help="Giới hạn đến stt quán <= max-stt")
    parser.add_argument("--interactive", action="store_true", help="Cho phép dừng chờ nhập tay nếu chưa login")
    args = parser.parse_args()

    concurrency = max(1, args.concurrency)
    non_interactive = not args.interactive

    log("=" * 70)
    log(f"CÀO 30 REVIEWS GOOGLE MAPS (MULTI-TAB x{concurrency} | stt >= {args.min_stt})")
    log(f"Input CSV : {INPUT_CSV}")
    log(f"Output CSV: {OUTPUT_CSV}")
    log("=" * 70)

    if not os.path.exists(INPUT_CSV):
        log(f"[!] Không tìm thấy file đầu vào: {INPUT_CSV}")
        sys.exit(1)

    init_output_csv()
    completed_urls = sync_and_clean_csv()
    log(f"[*] Checkpoint hợp lệ (>= {MIN_VALID_REVIEWS} reviews/quán): Đã xong {len(completed_urls)} quán.")

    places = []
    with open(INPUT_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            places.append(row)

    remaining_places = [
        p for p in places
        if int(float(p.get("stt", 0))) >= args.min_stt
        and (args.max_stt is None or int(float(p.get("stt", 0))) <= args.max_stt)
        and p.get("google_maps_url", "").strip() not in completed_urls
    ]
    log(f"[*] Tổng số quán file leads: {len(places)} | Cần cào tiếp (stt >= {args.min_stt}): {len(remaining_places)}")

    if not remaining_places:
        log("[✓] Đã cào đầy đủ toàn bộ danh sách mục tiêu!")
        return

    queue = asyncio.Queue()
    for p in remaining_places:
        queue.put_nowait(p)

    io_lock = asyncio.Lock()
    stop_event = asyncio.Event()
    stats = {
        "places_ok": 0,
        "reviews_added": 0,
        "raw_3star_added": 0,
        "consecutive_low": 0,
        "stop_reason": None,
    }

    async with async_playwright() as p:
        launch_kwargs = dict(
            user_data_dir=USER_DATA_DIR,
            headless=False,
            args=["--disable-blink-features=AutomationControlled", "--start-maximized"],
            ignore_default_args=["--enable-automation"],
            locale="vi-VN",
            viewport={"width": 1366, "height": 850},
        )
        try:
            context = await p.chromium.launch_persistent_context(channel="chrome", **launch_kwargs)
        except Exception:
            context = await p.chromium.launch_persistent_context(**launch_kwargs)

        first_page = context.pages[0] if context.pages else await context.new_page()
        await first_page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        login_status = await ensure_google_logged_in(first_page, non_interactive=non_interactive)
        if login_status != "OK":
            await context.close()
            sys.exit(2)

        worker_pages = [first_page]
        for _ in range(concurrency - 1):
            worker_pages.append(await create_worker_page(context))

        async def worker(worker_id: int, page):
            while not stop_event.is_set():
                try:
                    place = queue.get_nowait()
                except asyncio.QueueEmpty:
                    return

                url = place.get("google_maps_url", "").strip()
                stt = place.get("stt", "")
                ten_quan = place.get("ten_quan", "Quán")
                if not url:
                    queue.task_done()
                    continue

                try:
                    reviews = await extract_reviews_for_place(page, place)
                except CaptchaBlockedError as ce:
                    log(f"❌ [W{worker_id}] STATUS=CAPTCHA_BLOCKED: {ce}")
                    async with io_lock:
                        stats["stop_reason"] = "CAPTCHA_BLOCKED"
                        stop_event.set()
                    queue.task_done()
                    return
                except Exception as err:
                    log(f"[X] [W{worker_id} | #{stt}] Lỗi xử lý '{ten_quan}': {err}")
                    queue.task_done()
                    await asyncio.sleep(random.uniform(1.2, 2.2))
                    continue

                async with io_lock:
                    if len(reviews) >= MIN_VALID_REVIEWS:
                        stats["consecutive_low"] = 0
                        append_reviews_to_csv(reviews)
                        completed_urls.add(url)
                        save_checkpoint(completed_urls)

                        n_rev = len(reviews)
                        n_3star = sum(1 for r in reviews if str(r.get("so_sao", "")).strip() in ("3", "3.0"))
                        stats["places_ok"] += 1
                        stats["reviews_added"] += n_rev
                        stats["raw_3star_added"] += n_3star

                        log(
                            f"[✓] [W{worker_id} | #{stt}] {ten_quan}: +{n_rev} reviews (3★: {n_3star}) "
                            f"| Batch: {stats['places_ok']}/{len(remaining_places)} quán, {stats['reviews_added']} reviews"
                        )
                        if stats["places_ok"] % 25 == 0:
                            log(
                                f"📊 [MILESTONE {stats['places_ok']} QUÁN] "
                                f"Tổng batch mới: {stats['reviews_added']} reviews | "
                                f"Raw 3★ mới: {stats['raw_3star_added']} "
                                f"({stats['raw_3star_added']/max(1, stats['reviews_added'])*100:.2f}%)"
                            )
                    else:
                        stats["consecutive_low"] += 1
                        log(
                            f"[!] [W{worker_id} | #{stt}] {ten_quan}: chỉ lấy được {len(reviews)} reviews "
                            f"(liên tiếp thấp: {stats['consecutive_low']}/5)"
                        )
                        if stats["consecutive_low"] >= 5:
                            if await has_visible_sign_in(page):
                                stats["stop_reason"] = "LOGIN_REQUIRED"
                                log("❌ STATUS=LOGIN_REQUIRED (5 quán liên tiếp <= 5 reviews và thấy nút Đăng nhập)")
                            else:
                                stats["stop_reason"] = "LOW_REVIEW_LIMIT"
                                log("❌ STATUS=LOW_REVIEW_LIMIT (5 quán liên tiếp <= 5 reviews)")
                            stop_event.set()

                queue.task_done()
                await asyncio.sleep(random.uniform(1.2, 2.2))

        try:
            await asyncio.gather(*(worker(i + 1, wp) for i, wp in enumerate(worker_pages)))
        finally:
            await context.close()

    log("=" * 70)
    log(
        f"[✓] Kết thúc B2: +{stats['places_ok']} quán | +{stats['reviews_added']} reviews | "
        f"Raw 3★ mới: {stats['raw_3star_added']}"
    )
    log(f"[✓] Dữ liệu đã lưu tại: {OUTPUT_CSV}")
    log("=" * 70)

    if stats["stop_reason"]:
        sys.exit(2)


if __name__ == "__main__":
    asyncio.run(main())
