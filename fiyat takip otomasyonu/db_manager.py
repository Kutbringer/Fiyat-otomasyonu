import sqlite3
import pandas as pd
from datetime import datetime
import os

# Veritabanı Ayarları
DB_NAME = "generators.db"
INPUT_CSV = "cleaned_generator_data.csv"

def initialize_db():
    """Veritabanı ve tabloları oluşturur."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS generators (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        url TEXT UNIQUE,
        kva_normalized REAL,
        brand TEXT,
        listing_type TEXT,
        first_seen_date DATE DEFAULT (date('now'))
    );
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS price_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        generator_id INTEGER,
        price_value REAL,
        currency TEXT,
        check_date DATE DEFAULT (date('now')),
        FOREIGN KEY(generator_id) REFERENCES generators(id)
    );
    ''')
    conn.commit()
    conn.close()
    print(f"🗄️ Veritabanı ({DB_NAME}) hazır.")

def save_data_to_db():
    """Temizlenmiş CSV verisini okur ve veritabanına yazar."""
    if not os.path.exists(INPUT_CSV):
        print(f"❌ Hata: '{INPUT_CSV}' bulunamadı.")
        return

    df = pd.read_csv(INPUT_CSV)
    print(f"📂 CSV'den {len(df)} satır okundu.")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    new_gen = 0
    new_price = 0

    for _, row in df.iterrows():
        # --- DOĞRU SÜTUN İSİMLERİ ---
        url = row.get('url')
        title = row.get('title', 'İsimsiz Ürün')
        kva = row.get('kva_normalized', 0.0)
        price = row.get('price_value', 0.0)
        currency = row.get('currency', 'TL')
        listing_type = row.get('listing_type', 'Satılık')

        # URL boşsa (NaN) bu satırı atla
        if pd.isna(url) or str(url) == '':
            continue

        # Jeneratör var mı kontrol et
        cursor.execute("SELECT id FROM generators WHERE url = ?", (url,))
        res = cursor.fetchone()

        if res:
            gen_id = res[0]
        else:
            cursor.execute('''
                INSERT INTO generators (title, url, kva_normalized, listing_type)
                VALUES (?, ?, ?, ?)
            ''', (title, url, kva, listing_type))
            gen_id = cursor.lastrowid
            new_gen += 1

        # Fiyat kaydını ekle
        cursor.execute('''
            INSERT INTO price_history (generator_id, price_value, currency)
            VALUES (?, ?, ?)
        ''', (gen_id, price, currency))
        new_price += 1

    conn.commit()
    conn.close()
    print(f"\n✅ BAŞARILI:")
    print(f"   ➕ Yeni Eklenen Jeneratör: {new_gen}")
    print(f"   📈 Girilen Fiyat Kaydı: {new_price}")

if __name__ == "__main__":
    initialize_db()
    save_data_to_db()