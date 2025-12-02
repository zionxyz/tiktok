import random
import uuid
import time
import requests

CONFIG = {
    'BASE_URL': 'https://zefame-free.com/api_free.php',
    'SERVICES': {
        'LIKES': '232',
        'VIEWS': '229'
    },
    'COOLDOWN_MINUTES': 5,
    'RETRY_ATTEMPTS': 3,
    'RETRY_DELAY': 2,
    'REQUEST_TIMEOUT': 30
}

USER_AGENTS = [
    'Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36'
]

def generate_random_ip():
    """Generate a random IP address."""
    return f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"

def generate_headers():
    """Generate headers for the request, including a random User-Agent and IP."""
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'application/json, text/javascript, */*; q=0.01',
        'Accept-Encoding': 'gzip, deflate, br, zstd',
        'Accept-Language': 'en-US,en;q=0.9',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'X-Forwarded-For': generate_random_ip(),
        'Origin': 'https://zefame.com',
        'Referer': 'https://zefame.com/',
        'sec-ch-ua': '"Chromium";v="130", "Google Chrome";v="130", "Not_A Brand";v="99"',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '"Android"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'cross-site'
    }

def sleep(ms):
    """Sleep for the given time in milliseconds."""
    time.sleep(ms / 1000)

def format_number(num):
    """Format the number with commas or as 'K' or 'M'."""
    if num >= 1000000:
        return f"{num / 1000000:.1f}M"
    if num >= 1000:
        return f"{num / 1000:.1f}K"
    return f"{num:,}"

def check_video_id(link, attempt=1):
    """Check the video ID from the Zefame API."""
    try:
        response = requests.post(
            CONFIG['BASE_URL'],
            data={'action': 'checkVideoId', 'link': link},
            headers=generate_headers(),
            timeout=CONFIG['REQUEST_TIMEOUT']
        )
        if response.status_code == 200 and response.json().get('success'):
            return {'success': True, 'videoId': response.json()['data']['videoId']}
        raise Exception(response.json().get('message', 'Failed'))
    except Exception as e:
        if attempt < CONFIG['RETRY_ATTEMPTS']:
            sleep(CONFIG['RETRY_DELAY'] * 1000)
            return check_video_id(link, attempt + 1)
        return {'success': False, 'error': str(e)}

def check_service(service, video_id, attempt=1):
    """Check the availability of the service for a specific video."""
    try:
        response = requests.get(
            f"{CONFIG['BASE_URL']}?action=check&device={str(uuid.uuid4())}&service={service}&videoId={video_id}",
            headers=generate_headers(),
            timeout=CONFIG['REQUEST_TIMEOUT']
        )
        if response.status_code == 200 and response.json().get('success') and response.json()['data'].get('allowed'):
            return {'success': True}
        raise Exception(response.json().get('message', 'Not available'))
    except Exception as e:
        if attempt < CONFIG['RETRY_ATTEMPTS']:
            sleep(CONFIG['RETRY_DELAY'] * 1000)
            return check_service(service, video_id, attempt + 1)
        return {'success': False}

def place_order(service, link, video_id, attempt=1):
    """Place an order to boost the service (likes or views)."""
    try:
        response = requests.post(
            f"{CONFIG['BASE_URL']}?action=order",
            data={'service': service, 'link': link, 'uuid': str(uuid.uuid4()), 'videoId': video_id},
            headers=generate_headers(),
            timeout=CONFIG['REQUEST_TIMEOUT']
        )
        if response.status_code == 200 and response.json().get('success'):
            return {'success': True}
        raise Exception(response.json().get('message', 'Failed'))
    except Exception as e:
        if attempt < CONFIG['RETRY_ATTEMPTS']:
            sleep(CONFIG['RETRY_DELAY'] * 1000)
            return place_order(service, link, video_id, attempt + 1)
        return {'success': False}

def process_boost(link, video_id):
    """Process the boost for likes and views."""
    likes_check = check_service(CONFIG['SERVICES']['LIKES'], video_id)
    likes_result = {'success': False}
    if likes_check['success']:
        likes_result = place_order(CONFIG['SERVICES']['LIKES'], link, video_id)

    views_check = check_service(CONFIG['SERVICES']['VIEWS'], video_id)
    views_result = {'success': False}
    if views_check['success']:
        views_result = place_order(CONFIG['SERVICES']['VIEWS'], link, video_id)

    likes_status = 'SUCCESS' if likes_result['success'] else 'FAILED'
    views_status = 'SUCCESS' if views_result['success'] else 'FAILED'

    print(f"LIKES [{likes_status}]")
    print(f"VIEWS [{views_status}]\n")

def get_tiktok_link():
    """Get a valid TikTok video link from the user."""
    while True:
        link = input('Enter TikTok video link: ').strip()
        if not link or ('tiktok.com' not in link and 'vt.tiktok.com' not in link):
            print('Invalid link!')
            continue
        return link

def countdown(seconds):
    """Show countdown progress."""
    for i in range(seconds, -1, -1):
        mins = i // 60
        secs = i % 60
        print(f"\r\x1b[32mCD: {mins:02}:{secs:02}\x1b[0m", end="")
        time.sleep(1)
    print("\r\x1b[K", end="")

def main():
    """Main process loop."""
    while True:
        link = get_tiktok_link()

        # Check with Zefame API
        zefame_result = check_video_id(link)
        if zefame_result['success']:
            video_id = zefame_result['videoId']
        else:
            print('Failed to get video ID! Try again.\n')
            continue  # Re-enter the TikTok video link

        # Boost process (likes, views)
        while True:
            process_boost(link, video_id)
            countdown_time = CONFIG['COOLDOWN_MINUTES'] * 60
            print(f"Waiting for {CONFIG['COOLDOWN_MINUTES']} minutes before the next run...\n")
            countdown(countdown_time)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print('\nStopped. Thanks for using the tool!')
