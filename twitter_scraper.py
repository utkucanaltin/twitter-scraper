#!/usr/bin/env python3
"""
Twitter Scraper using snscrape
Kullanıcı tweetlerini çeker ve JSON/CSV olarak kaydeder
"""

import json
import csv
import argparse
from datetime import datetime
from pathlib import Path
import snscrape.modules.twitter as sntwitter


class TwitterScraper:
    def __init__(self):
        self.tweets = []
    
    def get_user_tweets(self, username, limit=100, since=None, until=None):
        """
        Belirli bir kullanıcının tweetlerini çeker
        
        Args:
            username: Twitter kullanıcı adı (@ işareti olmadan)
            limit: Çekilecek maksimum tweet sayısı
            since: Başlangıç tarihi (YYYY-MM-DD formatında)
            until: Bitiş tarihi (YYYY-MM-DD formatında)
        """
        username = username.replace("@", "")
        
        # Arama sorgusu oluştur
        query = f"from:{username}"
        if since:
            query += f" since:{since}"
        if until:
            query += f" until:{until}"
        
        print(f"🔍 Sorgu: {query}")
        print(f"📊 Maksimum tweet: {limit}")
        print("⏳ Tweetler çekiliyor...\n")
        
        scraper = sntwitter.TwitterSearchScraper(query)
        
        count = 0
        for tweet in scraper.get_items():
            if count >= limit:
                break
            
            tweet_data = {
                "id": tweet.id,
                "url": tweet.url,
                "date": tweet.date.isoformat(),
                "content": tweet.rawContent,
                "username": tweet.user.username,
                "display_name": tweet.user.displayname,
                "reply_count": tweet.replyCount,
                "retweet_count": tweet.retweetCount,
                "like_count": tweet.likeCount,
                "quote_count": tweet.quoteCount,
                "lang": tweet.lang,
                "is_reply": tweet.inReplyToTweetId is not None,
                "is_retweet": tweet.retweetedTweet is not None,
                "media": self._extract_media(tweet)
            }
            
            self.tweets.append(tweet_data)
            count += 1
            
            if count % 10 == 0:
                print(f"  ✓ {count} tweet çekildi...")
        
        print(f"\n✅ Toplam {count} tweet başarıyla çekildi!")
        return self.tweets
    
    def _extract_media(self, tweet):
        """Tweet içindeki medya dosyalarını çıkarır"""
        media_list = []
        if tweet.media:
            for media in tweet.media:
                media_info = {
                    "type": type(media).__name__,
                    "url": None
                }
                if hasattr(media, 'fullUrl'):
                    media_info["url"] = media.fullUrl
                elif hasattr(media, 'url'):
                    media_info["url"] = media.url
                media_list.append(media_info)
        return media_list
    
    def search_tweets(self, query, limit=100, since=None, until=None):
        """
        Arama sorgusu ile tweet çeker
        
        Args:
            query: Arama sorgusu (örn: "#python", "elon musk", "bitcoin lang:tr")
            limit: Çekilecek maksimum tweet sayısı
            since: Başlangıç tarihi
            until: Bitiş tarihi
        """
        search_query = query
        if since:
            search_query += f" since:{since}"
        if until:
            search_query += f" until:{until}"
        
        print(f"🔍 Arama sorgusu: {search_query}")
        print(f"📊 Maksimum tweet: {limit}")
        print("⏳ Tweetler çekiliyor...\n")
        
        scraper = sntwitter.TwitterSearchScraper(search_query)
        
        count = 0
        for tweet in scraper.get_items():
            if count >= limit:
                break
            
            tweet_data = {
                "id": tweet.id,
                "url": tweet.url,
                "date": tweet.date.isoformat(),
                "content": tweet.rawContent,
                "username": tweet.user.username,
                "display_name": tweet.user.displayname,
                "reply_count": tweet.replyCount,
                "retweet_count": tweet.retweetCount,
                "like_count": tweet.likeCount,
                "quote_count": tweet.quoteCount,
                "lang": tweet.lang,
                "is_reply": tweet.inReplyToTweetId is not None,
                "is_retweet": tweet.retweetedTweet is not None,
                "media": self._extract_media(tweet)
            }
            
            self.tweets.append(tweet_data)
            count += 1
            
            if count % 10 == 0:
                print(f"  ✓ {count} tweet çekildi...")
        
        print(f"\n✅ Toplam {count} tweet başarıyla çekildi!")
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
            for tweet in self.tweets:
                # Medya listesini string'e çevir
                tweet_copy = tweet.copy()
                tweet_copy['media'] = json.dumps(tweet['media'])
                writer.writerow(tweet_copy)
        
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
        
        print("\n📋 Son 3 Tweet:")
        print("-"*60)
        for tweet in self.tweets[:3]:
            print(f"\n🐦 @{tweet['username']} - {tweet['date'][:10]}")
            content = tweet['content'][:100] + "..." if len(tweet['content']) > 100 else tweet['content']
            print(f"   {content}")
            print(f"   ❤️ {tweet['like_count']} | 🔄 {tweet['retweet_count']} | 💬 {tweet['reply_count']}")


def main():
    parser = argparse.ArgumentParser(description='Twitter Scraper - snscrape ile tweet çekme')
    parser.add_argument('--user', '-u', help='Kullanıcı adı (örn: elonmusk)')
    parser.add_argument('--search', '-s', help='Arama sorgusu (örn: "#python" veya "bitcoin")')
    parser.add_argument('--limit', '-l', type=int, default=100, help='Çekilecek tweet sayısı (varsayılan: 100)')
    parser.add_argument('--since', help='Başlangıç tarihi (YYYY-MM-DD)')
    parser.add_argument('--until', help='Bitiş tarihi (YYYY-MM-DD)')
    parser.add_argument('--json', '-j', help='JSON dosya adı')
    parser.add_argument('--csv', '-c', help='CSV dosya adı')
    
    args = parser.parse_args()
    
    scraper = TwitterScraper()
    
    if args.user:
        scraper.get_user_tweets(args.user, args.limit, args.since, args.until)
    elif args.search:
        scraper.search_tweets(args.search, args.limit, args.since, args.until)
    else:
        # Demo mod - interaktif
        print("🐦 Twitter Scraper'a hoş geldin!")
        print("\nSeçenekler:")
        print("1. Kullanıcı tweetleri çek")
        print("2. Arama yap")
        choice = input("\nSeçimin (1/2): ").strip()
        
        if choice == "1":
            username = input("Kullanıcı adı (@ olmadan): ").strip()
            limit = int(input("Kaç tweet çekilsin? (varsayılan: 50): ") or 50)
            scraper.get_user_tweets(username, limit)
        elif choice == "2":
            query = input("Arama sorgusu: ").strip()
            limit = int(input("Kaç tweet çekilsin? (varsayılan: 50): ") or 50)
            scraper.search_tweets(query, limit)
        else:
            print("❌ Geçersiz seçim!")
            return
    
    scraper.print_summary()
    
    # Kaydetme
    if args.json or not (args.json or args.csv):
        scraper.save_to_json(args.json)
    if args.csv:
        scraper.save_to_csv(args.csv)


if __name__ == "__main__":
    main()
