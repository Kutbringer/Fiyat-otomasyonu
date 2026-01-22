import pandas as pd
import re
import os

def extract_price_and_currency(price_str):
    """Fiyat metninden sayısal değeri ve para birimini ayıklar."""
    if pd.isna(price_str) or str(price_str).lower() == 'fiyat sorunuz':
        return 0.0, "Belirtilmedi"
    
    # Gereksiz boşlukları ve karakterleri temizle
    price_str = str(price_str).strip()
    
    # Para birimi tespiti
    currency = "TL" # Varsayılan
    if '€' in price_str or 'EUR' in price_str.upper(): currency = 'EUR'
    elif '$' in price_str or 'USD' in price_str.upper(): currency = 'USD'
    
    # Sadece sayıları al (Nokta ve virgül karmaşasını çöz)
    # Örn: "1.500 €" -> 1500.0
    clean_str = re.sub(r'[^\d.,]', '', price_str)
    
    try:
        if ',' in clean_str and '.' in clean_str:
            clean_str = clean_str.replace('.', '').replace(',', '.')
        elif ',' in clean_str:
            clean_str = clean_str.replace(',', '.')
            
        value = float(clean_str)
    except:
        value = 0.0
        
    return value, currency

def extract_kva(title):
    """Başlık içinden kVA değerini bulur."""
    # "100 kva", "100kva", "100 KVA" gibi desenleri arar
    match = re.search(r'(\d+)\s*(kVA|kva|KVA|Kw|kw)', str(title))
    if match:
        return int(match.group(1))
    return 0

def run_cleaning_process():
    input_file = 'raw_generator_data.csv'
    output_file = 'cleaned_generator_data.csv'

    if not os.path.exists(input_file):
        print(f"❌ Hata: {input_file} bulunamadı! Önce Scraper çalıştırın.")
        return

    print("🧹 Veri temizleme işlemi başlatılıyor...")
    df = pd.read_csv(input_file)
    
    print(f"   📂 Ham veri okundu: {len(df)} satır.")

    # Sütun kontrolü ve esnek eşleştirme
    price_col = 'price' if 'price' in df.columns else None
    title_col = 'title' if 'title' in df.columns else None
    
    if not price_col or not title_col:
        print(f"❌ Sütun hatası! Mevcut sütunlar: {df.columns.tolist()}")
        return

    # Temizleme mantığı
    df['kva_normalized'] = df[title_col].apply(extract_kva)
    
    # Fiyatları ayrıştır
    price_results = df[price_col].apply(extract_price_and_currency)
    df['price_value'] = [x[0] for x in price_results]
    df['currency'] = [x[1] for x in price_results]

    # Eksik sütunları tamamla
    if 'url' not in df.columns: df['url'] = ""
    if 'brand' not in df.columns: df['brand'] = "Belirtilmedi"
    if 'listing_type' not in df.columns: df['listing_type'] = "Satılık"

    # Sonucu kaydet
    df.to_csv(output_file, index=False)
    print(f"✅ Temizleme tamamlandı! {len(df)} satır '{output_file}' dosyasına hazırlandı.")

if __name__ == "__main__":
    run_cleaning_process()