import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# --- HEDEF SİTELER LİSTESİ ---
TARGETS = [
    {
        "name": "Machineryline",
        "url": "https://machineryline.com.tr/-/jeneratorler--c265",
        "base_url": "https://machineryline.com.tr",
        "selector": "div" # Akıllı arama yapacağı için genelliyoruz
    },
    {
        "name": "Makinecim",
        "url": "https://makinecim.com/jenerator",
        "base_url": "https://makinecim.com",
        "selector": "li" # Genelde liste elemanı olarak tutarlar
    },
    {
        "name": "Makina Turkiye",
        "url": "https://www.makinaturkiye.com/kategori/jenerator",
        "base_url": "https://www.makinaturkiye.com",
        "selector": "div"
    },
    {
        "name": "Sanayiden",
        "url": "https://www.sanayiden.com/jenerator",
        "base_url": "https://www.sanayiden.com",
        "selector": "div"
    },
    {
        "name": "Makinalsat",
        "url": "https://makinalsat.com/ikinci-el-jenerator-ilanlari",
        "base_url": "https://makinalsat.com",
        "selector": "div"
    }
]

def get_headers():
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
    ]
    return {
        "User-Agent": random.choice(user_agents),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Referer": "https://www.google.com/"
    }

def scrape_target(target):
    print(f"\n📡 Bağlanılıyor: {target['name']} ({target['url']})")
    
    try:
        # Siteye çok hızlı istek atıp engellenmemek için rastgele bekleme
        time.sleep(random.uniform(2, 5))
        
        response = requests.get(target['url'], headers=get_headers(), timeout=25)
        if response.status_code != 200:
            print(f"   ❌ {target['name']} erişimi reddetti. (Kod: {response.status_code})")
            return []

        soup = BeautifulSoup(response.content, "html.parser")
        
        # Sayfadaki potansiyel ürün kartlarını bul (Geniş Arama)
        # 'class' içinde item, product, ilan, card, listing geçen her şeyi topla
        items = soup.find_all(target['selector'], class_=lambda x: x and any(y in x for y in ['item', 'product', 'ilan', 'card', 'listing', 'offer']))
        
        print(f"   🔎 {len(items)} adet yapı inceleniyor...")
        
        site_products = []
        keywords = ["jeneratör", "generator", "genset", "kva", "kw", "elektrik"]
        
        for item in items:
            try:
                # 1. LINK BULMA
                link_tag = item.find("a", href=True)
                if not link_tag: continue
                
                url = link_tag['href']
                if not url.startswith("http"):
                    url = target['base_url'].rstrip('/') + "/" + url.lstrip('/')

                # 2. BAŞLIK VE FİLTRELEME
                title = link_tag.get('title') or link_tag.text.strip()
                if not title:
                    # Alternatif başlık yerlerine bak (h3, h2, span)
                    title_tag = item.find(["h3", "h2", "h4", "span"], class_=lambda x: x and "title" in x)
                    if title_tag: title = title_tag.text.strip()
                
                if not title or len(title) < 4: continue

                # FİLTRE: Başlıkta jeneratör geçiyor mu? (Testereleri elemek için)
                if not any(k in title.lower() for k in keywords):
                    continue

                # 3. FİYAT BULMA
                # Fiyat genelde class'ında 'price', 'fiyat', 'money' geçen yerdedir
                price = "Fiyat Sorunuz"
                price_tag = item.find(["div", "span", "p", "strong"], class_=lambda x: x and any(p in x for p in ['price', 'fiyat', 'money', 'value']))
                if price_tag:
                    price = price_tag.text.strip()

                site_products.append({
                    "title": title,
                    "price": price,
                    "url": url,
                    "source": target['name']
                })

            except Exception as e:
                continue
        
        # Link tekrarını önle
        unique_products = {v['url']: v for v in site_products}.values()
        print(f"   ✅ {len(unique_products)} ilan alındı.")
        return list(unique_products)

    except Exception as e:
        print(f"   ⚠️ Hata: {e}")
        return []

def run_all_scrapers():
    all_data = []
    
    for target in TARGETS:
        data = scrape_target(target)
        all_data.extend(data)

    if all_data:
        df = pd.DataFrame(all_data)
        # Global tekrar kontrolü (Farklı siteler aynı ilanı paylaşmış olabilir)
        df = df.drop_duplicates(subset=['url'])
        df.to_csv("raw_generator_data.csv", index=False)
        print(f"\n🎉 TOPLAM SONUÇ: {len(df)} jeneratör ilanı kaydedildi!")
        print(f"💾 Veriler 'raw_generator_data.csv' dosyasına yazıldı.")
    else:
        print("\n❌ Hiçbir siteden veri çekilemedi. Siteler bot korumasını artırmış olabilir.")

if __name__ == "__main__":
    run_all_scrapers()