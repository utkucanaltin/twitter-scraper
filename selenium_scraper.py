#!/usr/bin/env python3
"""
Twitter Scraper using Selenium
X.com'dan (Twitter) tweet çekme aracı - Login destekli
"""

import json
import csv
import time
import argparse
import re
import os
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from getpass import getpass

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType
from selenium.common.exceptions import (
    TimeoutException, 
    NoSuchElementException,
    ElementNotInteractableException
)


class TwitterSeleniumScraper:
    def __init__(self, headless=True, wait_time=15):
        self.tweets = []
        self.wait_time = wait_time
        self.driver = None
        self.headless = headless
        self.is_logged_in = False
        
    def _init_driver(self):
        """Chrome driver başlatır"""
        options = Options()
        
        if self.headless:
            options.add_argument("--headless=new")
        
        # Docker/container ortamı için gerekli ayarlar
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # DevTools sorunlarını çözmek için
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-software-rasterizer")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-web-security")
        options.add_argument("--allow-running-insecure-content")
        
        # WebGL ve diğer özellikleri etkinleştir
        options.add_argument("--enable-webgl")
        options.add_argument("--enable-javascript")
        
        # Automation kontrolünü gizle
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Headless mode için ek ayarlar
        options.add_argument("--remote-debugging-port=9222")
        
        # Sistemdeki Chromium'u kullan
        options.binary_location = "/snap/bin/chromium"
        
        # Chromium için driver
        service = Service(ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
        # WebDriver özelliğini gizle
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("✅ Chrome driver başlatıldı")
    
    def login_manual(self):
        """
        Manuel login - Kullanıcı kendi giriş yapar
        Tarayıcı açılır, kullanıcı giriş yapar, Enter'a basınca devam eder
        """
        self._init_driver()
        
        print("\n" + "="*60)
        print("🔐 MANUEL GİRİŞ MODU")
        print("="*60)
        print("\n1. Tarayıcı açılacak")
        print("2. X.com login sayfasına yönlendirileceksin")
        print("3. Lütfen KENDİN giriş yap:")
        print("   - Kullanıcı adı/email gir")
        print("   - Şifre gir")
        print("   - CAPTCHA varsa çöz")
        print("   - Giriş yaptıktan sonra ANA SAYFA'ya gel")
        print("\n4. Giriş tamamlanınca buraya dön ve ENTER'a bas")
        print("="*60)
        
        # Login sayfasına git
        self.driver.get("https://x.com/login")
        
        input("\n⏳ Giriş yapıp ANA SAYFA'ya gelince ENTER'a bas...")
        
        # Giriş kontrolü
        current_url = self.driver.current_url
        print(f"\n🌐 Mevcut URL: {current_url}")
        
        if "home" in current_url or "x.com/home" in current_url:
            self.is_logged_in = True
            print("✅ Giriş başarılı tespit edildi!")
            
            # Kullanıcı adını tespit etmeye çalış
            try:
                # Profil menüsünden kullanıcı adını al
                avatar = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="SideNav_AccountSwitcher_Button"]')
                avatar.click()
                time.sleep(2)
                username_elem = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="AccountSwitcher_Logout_Button"]')
                # veya başka bir seçici
                username_text = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="UserCell"] a').get_attribute('href')
                username = username_text.split('/')[-1]
                print(f"   Kullanıcı: @{username}")
                self._save_cookies(username)
            except:
                self._save_cookies("manual_login")
            
            return True
        else:
            print("⚠️  Ana sayfada değiliz. Giriş başarılı mı?")
            response = input("Devam etmek istiyor musun? (e/h): ").strip().lower()
            if response == 'e':
                self.is_logged_in = True
                self._save_cookies("manual_login")
                return True
            return False
    
    def login(self, username=None, password=None, email=None):
        """
        X.com'a otomatik giriş yapar (manuel tercih edilir)
        """
        if not username:
            username = input("📝 X.com kullanıcı adı veya email: ").strip()
        if not password:
            password = getpass("🔑 Şifre: ")
        
        self._init_driver()
        
        print("\n🔐 X.com'a giriş yapılıyor...")
        print("⚠️  NOT: Otomatik login çoğu zaman başarısız olur.")
        print("   Manuel login önerilir: python script.py --manual-login")
        
        try:
            self.driver.get("https://x.com/login")
            time.sleep(4)
            
            # Kullanıcı adı/email gir
            print("  ⏳ Kullanıcı adı giriliyor...")
            try:
                username_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'text'))
                )
            except:
                username_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="text"]'))
                )
            
            username_input.clear()
            username_input.send_keys(username)
            time.sleep(2)
            
            # İleri butonuna tıkla
            try:
                next_button = self.driver.find_element(By.XPATH, "//span[contains(text(), 'Next')]//ancestor::button")
            except:
                next_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            
            next_button.click()
            time.sleep(4)
            
            # Şifre gir
            print("  ⏳ Şifre giriliyor...")
            try:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, 'password'))
                )
            except:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="password"]'))
                )
            
            password_input.clear()
            password_input.send_keys(password)
            time.sleep(2)
            
            # Login butonuna tıkla
            try:
                login_button = self.driver.find_element(By.XPATH, "//span[contains(text(), 'Log in')]//ancestor::button")
            except:
                login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            
            login_button.click()
            time.sleep(6)
            
            # Doğrulama kontrolü
            current_url = self.driver.current_url
            
            if "home" in current_url or "x.com/home" in current_url:
                self.is_logged_in = True
                print("✅ Giriş başarılı! (@{})".format(username))
                self._save_cookies(username)
                return True
            else:
                print("❌ Otomatik giriş başarısız!")
                print("💡 Manuel login deneyin: --manual-login")
                return False
                
        except Exception as e:
            print(f"❌ Login hatası: {e}")
            return False
    
    def _save_cookies(self, username):
        """Cookie'leri dosyaya kaydeder"""
        cookies = self.driver.get_cookies()
        cookie_file = f"cookies_{username}.json"
        with open(cookie_file, 'w') as f:
            json.dump(cookies, f)
        print(f"💾 Cookie'ler kaydedildi: {cookie_file}")
    
    def load_cookies(self, username):
        """Kaydedilmiş cookie'leri yükler"""
        cookie_file = f"cookies_{username}.json"
        if os.path.exists(cookie_file):
            self._init_driver()
            self.driver.get("https://x.com")
            time.sleep(2)
            
            with open(cookie_file, 'r') as f:
                cookies = json.load(f)
            
            for cookie in cookies:
                try:
                    self.driver.add_cookie(cookie)
                except:
                    pass
            
            self.driver.get("https://x.com/home")
            time.sleep(3)
            
            if "home" in self.driver.current_url:
                self.is_logged_in = True
                print(f"✅ Cookie ile giriş yapıldı (@{username})")
                return True
        
        return False
    
    def _parse_tweet_element(self, article):
        """Tweet elementinden veri çıkarır"""
        try:
            tweet_data = {
                "id": None,
                "url": None,
                "content": "",
                "date": None,
                "username": None,
                "display_name": None,
                "reply_count": 0,
                "retweet_count": 0,
                "like_count": 0,
                "view_count": 0,
                "is_reply": False,
                "is_retweet": False,
                "scraped_at": datetime.now().isoformat()
            }
            
            # Tweet ID ve URL
            try:
                link_element = article.find_element(By.CSS_SELECTOR, "a[href*='/status/']")
                href = link_element.get_attribute('href')
                tweet_data['url'] = href
                match = re.search(r'/status/(\d+)', href)
                if match:
                    tweet_data['id'] = match.group(1)
            except NoSuchElementException:
                pass
            
            # Username
            try:
                username_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="User-Name"] a')
                username_href = username_elem.get_attribute('href')
                tweet_data['username'] = username_href.split('/')[-1]
            except NoSuchElementException:
                pass
            
            # Display name
            try:
                display_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="User-Name"] span')
                tweet_data['display_name'] = display_elem.text
            except NoSuchElementException:
                pass
            
            # Tweet içeriği
            try:
                content_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
                tweet_data['content'] = content_elem.text
            except NoSuchElementException:
                tweet_data['is_reply'] = True
            
            # Tarih
            try:
                time_elem = article.find_element(By.TAG_NAME, 'time')
                datetime_str = time_elem.get_attribute('datetime')
                tweet_data['date'] = datetime_str
            except NoSuchElementException:
                pass
            
            # Etkileşim sayıları
            try:
                reply_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="reply"]')
                tweet_data['reply_count'] = self._parse_count(reply_elem.text)
            except NoSuchElementException:
                pass
            
            try:
                retweet_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="retweet"]')
                tweet_data['retweet_count'] = self._parse_count(retweet_elem.text)
            except NoSuchElementException:
                try:
                    retweet_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="unretweet"]')
                    tweet_data['retweet_count'] = self._parse_count(retweet_elem.text)
                except NoSuchElementException:
                    pass
            
            try:
                like_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="like"]')
                tweet_data['like_count'] = self._parse_count(like_elem.text)
            except NoSuchElementException:
                try:
                    like_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="unlike"]')
                    tweet_data['like_count'] = self._parse_count(like_elem.text)
                except NoSuchElementException:
                    pass
            
            try:
                view_elem = article.find_element(By.CSS_SELECTOR, '[data-testid="app-text-transition-container"]')
                tweet_data['view_count'] = self._parse_count(view_elem.text)
            except NoSuchElementException:
                pass
            
            # Retweet kontrolü
            try:
                social_context = article.find_element(By.CSS_SELECTOR, '[data-testid="socialContext"]')
                if "retweeted" in social_context.text.lower() or "reposted" in social_context.text.lower():
                    tweet_data['is_retweet'] = True
            except NoSuchElementException:
                pass
            
            # Reply kontrolü
            try:
                article.find_element(By.CSS_SELECTOR, '[data-testid="tweetText"]')
            except NoSuchElementException:
                tweet_data['is_reply'] = True
            
            return tweet_data
            
        except Exception as e:
            return None
    
    def _parse_count(self, text):
        """Sayı metnini parse eder"""
        if not text:
            return 0
        
        text = text.strip().replace(',', '').replace(' ', '')
        
        try:
            if 'K' in text.upper():
                num = float(text.upper().replace('K', ''))
                return int(num * 1000)
            elif 'M' in text.upper():
                num = float(text.upper().replace('M', ''))
                return int(num * 1000000)
            elif 'B' in text.upper():
                num = float(text.upper().replace('B', ''))
                return int(num * 1000000000)
            else:
                return int(float(text))
        except ValueError:
            return 0
    
    def get_user_tweets(self, username, limit=50, include_replies=False):
        """Belirli bir kullanıcının tweetlerini çeker"""
        if not self.driver:
            self._init_driver()
        
        username = username.replace("@", "").strip()
        
        url = f"https://x.com/{username}"
        if not include_replies:
            url += "/media"
        
        print(f"\n🔍 Kullanıcı: @{username}")
        print(f"🌐 URL: {url}")
        print(f"📊 Hedef: {limit} tweet")
        print("⏳ Sayfa yükleniyor...\n")
        
        try:
            self.driver.get(url)
            time.sleep(5)  # Login sonrası daha uzun bekle
            
            try:
                WebDriverWait(self.driver, self.wait_time).until(
                    EC.presence_of_element_located((By.TAG_NAME, "article"))
                )
            except TimeoutException:
                print("❌ Tweetler yüklenemedi.")
                # Private hesap veya erişim yok
                page_text = self.driver.find_element(By.TAG_NAME, "body").text
                if "private" in page_text.lower() or "kilitli" in page_text.lower():
                    print("🔒 Bu hesap gizli (private). Login gerekli!")
                return []
            
            print("⏳ Tweetler yavaşça çekiliyor (bot koruması için)...\n")
            
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            seen_tweets = set()
            retry_count = 0
            max_retries = 5
            
            while len(self.tweets) < limit and retry_count < max_retries:
                articles = self.driver.find_elements(By.TAG_NAME, "article")
                new_tweets_found = False
                
                for article in articles:
                    try:
                        tweet_data = self._parse_tweet_element(article)
                        
                        if tweet_data and tweet_data['id']:
                            if tweet_data['id'] not in seen_tweets:
                                seen_tweets.add(tweet_data['id'])
                                self.tweets.append(tweet_data)
                                new_tweets_found = True
                                
                                print(f"🐦 [{len(self.tweets)}/{limit}] @{tweet_data['username']}: {tweet_data['content'][:80]}...")
                                
                                if len(self.tweets) >= limit:
                                    break
                    except Exception:
                        continue
                
                if len(self.tweets) >= limit:
                    break
                
                # Scroll down - YAVAŞ
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(4)
                
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    retry_count += 1
                    print(f"  ⏳ Daha fazla tweet yükleniyor... ({retry_count}/{max_retries})")
                    time.sleep(5)
                else:
                    retry_count = 0
                    last_height = new_height
                    time.sleep(2)
            
            print(f"\n✅ Toplam {len(self.tweets)} tweet çekildi!")
            
        except Exception as e:
            print(f"❌ Hata: {e}")
        
        return self.tweets
    
    def save_to_json(self, filename=None):
        """Tweetleri JSON olarak kaydeder"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tweets_{timestamp}.json"
        
        output_path = Path(filename)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.tweets, f, ensure_ascii=False, indent=2)
        
        print(f"💾 JSON olarak kaydedildi: {output_path.absolute()}")
        return output_path
    
    def save_to_csv(self, filename=None):
        """Tweetleri CSV olarak kaydeder"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"tweets_{timestamp}.csv"
        
        if not self.tweets:
            print("❌ Kaydedilecek tweet yok!")
            return
        
        output_path = Path(filename)
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=self.tweets[0].keys())
            writer.writeheader()
            writer.writerows(self.tweets)
        
        print(f"💾 CSV olarak kaydedildi: {output_path.absolute()}")
        return output_path
    
    def print_summary(self):
        """Özet bilgileri yazdırır"""
        if not self.tweets:
            print("❌ Gösterilecek tweet yok!")
            return
        
        print("\n" + "="*60)
        print("📊 ÖZET")
        print("="*60)
        print(f"Toplam Tweet: {len(self.tweets)}")
        
        total_likes = sum(t['like_count'] for t in self.tweets)
        total_retweets = sum(t['retweet_count'] for t in self.tweets)
        total_replies = sum(t['reply_count'] for t in self.tweets)
        
        print(f"Toplam Beğeni: {total_likes:,}")
        print(f"Toplam Retweet: {total_retweets:,}")
        print(f"Toplam Yanıt: {total_replies:,}")
        
        unique_users = len(set(t['username'] for t in self.tweets if t['username']))
        print(f"Farklı Kullanıcı: {unique_users}")
        
    def close(self):
        """Driver'ı kapatır"""
        if self.driver:
            self.driver.quit()
            print("🔒 Chrome driver kapatıldı")


def main():
    parser = argparse.ArgumentParser(description='Twitter Scraper - Selenium ile tweet çekme')
    parser.add_argument('--user', '-u', help='Kullanıcı adı (örn: elonmusk)')
    parser.add_argument('--login', '-l', action='store_true', help='Otomatik login')
    parser.add_argument('--manual-login', '-m', action='store_true', help='Manuel login (önerilen)')
    parser.add_argument('--username', help='X.com kullanıcı adı (env: TWITTER_USER)')
    parser.add_argument('--password', help='X.com şifre (env: TWITTER_PASS)')
    parser.add_argument('--limit', '-L', type=int, default=50, help='Çekilecek tweet sayısı (varsayılan: 50)')
    parser.add_argument('--json', '-j', help='JSON dosya adı')
    parser.add_argument('--csv', '-c', help='CSV dosya adı')
    parser.add_argument('--no-headless', action='store_true', help='Tarayıcıyı göster')
    parser.add_argument('--replies', action='store_true', help='Yanıtları dahil et')
    
    args = parser.parse_args()
    
    headless = not args.no_headless
    scraper = TwitterSeleniumScraper(headless=headless)
    
    try:
        if args.manual_login:
            # Manuel login modu
            success = scraper.login_manual()
            if not success:
                return
        elif args.login:
            # Otomatik login modu
            username = args.username or os.environ.get('TWITTER_USER')
            password = args.password or os.environ.get('TWITTER_PASS')
            success = scraper.login(username, password)
            if not success:
                return
            
            # Login sonrası kullanıcı belirtilmediyse sor
            if not args.user:
                args.user = input("\nHangi kullanıcının tweetlerini çekelim? (@kullaniciadi): ").strip()
        
        if args.user:
            scraper.get_user_tweets(args.user, args.limit, include_replies=args.replies)
        else:
            print("🐦 Twitter Selenium Scraper")
            print("\nSeçenekler:")
            print("1. Manuel Login (önerilen) - Tarayıcıda kendin giriş yap")
            print("2. Otomatik Login - Bilgileri gir (çoğu zaman başarısız)")
            print("3. Login olmadan tweet çek (sadece public hesaplar)")
            choice = input("\nSeçimin (1/2/3): ").strip()
            
            if choice == "1":
                success = scraper.login_manual()
                if success:
                    username = input("\nHangi kullanıcının tweetlerini çekelim? (@kullaniciadi): ").strip()
                    limit = int(input("Kaç tweet çekilsin? (varsayılan: 50): ") or 50)
                    include_replies = input("Yanıtları dahil et? (e/h): ").strip().lower() == 'e'
                    scraper.get_user_tweets(username, limit, include_replies)
            elif choice == "2":
                success = scraper.login()
                if success:
                    username = input("\nHangi kullanıcının tweetlerini çekelim? (@kullaniciadi): ").strip()
                    limit = int(input("Kaç tweet çekilsin? (varsayılan: 50): ") or 50)
                    include_replies = input("Yanıtları dahil et? (e/h): ").strip().lower() == 'e'
                    scraper.get_user_tweets(username, limit, include_replies)
            elif choice == "3":
                username = input("Kullanıcı adı (@ olmadan): ").strip()
                limit = int(input("Kaç tweet çekilsin? (varsayılan: 50): ") or 50)
                include_replies = input("Yanıtları dahil et? (e/h): ").strip().lower() == 'e'
                scraper.get_user_tweets(username, limit, include_replies)
            else:
                print("❌ Geçersiz seçim!")
                return
        
        scraper.print_summary()
        
        # Kaydetme
        if args.json or args.csv:
            if args.json:
                scraper.save_to_json(args.json)
            if args.csv:
                scraper.save_to_csv(args.csv)
        else:
            save_choice = input("\nTweetleri kaydetmek ister misin? (json/csv/both/hayir): ").strip().lower()
            if save_choice in ['json', 'both']:
                scraper.save_to_json()
            if save_choice in ['csv', 'both']:
                scraper.save_to_csv()
                
    finally:
        scraper.close()


if __name__ == "__main__":
    main()
