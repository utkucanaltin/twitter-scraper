# 🐦 Twitter Scraper

Selenium kullanarak X.com'dan (Twitter) tweet çekme aracı.

## 🚀 Kurulum

```bash
# Sanal ortam oluştur
python3 -m venv venv

# Aktif et
source venv/bin/activate

# Bağımlılıkları kur
pip install selenium webdriver-manager
```

## 📖 Kullanım

### 1️⃣ Kullanıcı Tweetleri Çekme

```bash
# Temel kullanım (son 50 tweet)
python selenium_scraper.py -u elonmusk

# Belirli sayıda tweet
python selenium_scraper.py -u elonmusk -l 100

# Yanıtları dahil et
python selenium_scraper.py -u elonmusk -l 100 --replies

# Tarayıcıyı göster (debug için)
python selenium_scraper.py -u elonmusk -l 50 --no-headless

# JSON ve CSV olarak kaydet
python selenium_scraper.py -u elonmusk -l 100 -j elon.json -c elon.csv
```

### 2️⃣ Arama ile Tweet Çekme

```bash
# Hashtag araması
python selenium_scraper.py -s "#python" -l 50

# Anahtar kelime araması
python selenium_scraper.py -s "bitcoin" -l 100

# Türkçe tweetler (x.com search filtreleri)
python selenium_scraper.py -s "bitcoin lang:tr" -l 50
```

### 3️⃣ İnteraktif Mod

```bash
python selenium_scraper.py
```

## 📝 Arama Sorgu Örnekleri

| Sorgu | Açıklama |
|-------|----------|
| `from:elonmusk` | Belirli kullanıcı |
| `#python` | Hashtag |
| `python lang:tr` | Türkçe tweetler |
| `bitcoin min_faves:100` | En az 100 beğeni |
| `elonmusk since:2024-01-01` | Tarih aralığı |
| `filter:images` | Sadece görselli |
| `filter:videos` | Sadece videolu |

## 📁 Çıktı Formatı

### JSON
```json
{
  "id": "1234567890",
  "url": "https://x.com/user/status/123...",
  "date": "2024-01-15T10:30:00+00:00",
  "content": "Tweet içeriği...",
  "username": "elonmusk",
  "display_name": "Elon Musk",
  "reply_count": 1000,
  "retweet_count": 5000,
  "like_count": 20000,
  "view_count": 50000,
  "is_reply": false,
  "is_retweet": false,
  "scraped_at": "2024-01-15T12:00:00"
}
```

### CSV
Excel ile açılabilir, tablo formatında veri.

## ⚠️ Önemli Notlar

- X.com bot koruması agresif - çok fazla istek atma
- Giriş yapılmış hesap gerekebilir (bazı kullanıcılar için)
- Headless mod'da bazen sorun olabilir (gösterilebilir)
- Rate limiting: Yavaş ve az sayıda çek

## 🔧 Python Modülü Olarak Kullanım

```python
from selenium_scraper import TwitterSeleniumScraper

scraper = TwitterSeleniumScraper(headless=True)

# Kullanıcı tweetleri
tweets = scraper.get_user_tweets("elonmusk", limit=50)

# Arama
tweets = scraper.search_tweets("#python", limit=50)

# Kaydet
scraper.save_to_json("tweets.json")
scraper.save_to_csv("tweets.csv")

# Kapat
scraper.close()
```

## 🛠️ Hata Ayıklama

```bash
# Tarayıcıyı göstererek çalıştır
python selenium_scraper.py -u elonmusk --no-headless

# Debug logları
cd /root/twitterscapper
source venv/bin/activate
python -u selenium_scraper.py -u elonmusk
```
