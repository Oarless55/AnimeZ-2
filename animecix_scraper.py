import requests
from bs4 import BeautifulSoup
import json
import re
import time

class AnimeCixScraper:
    def __init__(self):
        self.session = requests. Session()
        self.session. headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537. 36',
            'Referer': 'https://animecix.tv/',
        })
        print('✅ AnimeCix Scraper hazır')
    
    def get_anime_main_page(self, episode_url):
        """Bölüm URL'sinden anime ana sayfasını bul"""
        # https://animecix.tv/titles/9383/spy×family/season/1/episode/1
        # -> https://animecix.tv/titles/9383/spy×family
        
        parts = episode_url.split('/')
        if 'titles' in parts:
            idx = parts.index('titles')
            # titles/ID/NAME kısmını al
            anime_url = '/'.join(parts[:idx+3])
            print(f'📍 Anime ana sayfa: {anime_url}')
            return anime_url
        return episode_url
    
    def get_all_episodes_from_page(self, anime_url):
        """Anime sayfasından tüm bölüm linklerini çek"""
        try:
            print(f'📡 Ana sayfa çekiliyor: {anime_url}')
            response = self.session.get(anime_url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            episodes = []
            
            # Method 1: Sezon/bölüm dropdown veya liste
            episode_links = soup.select('a[href*="/episode/"]')
            
            if not episode_links:
                # Method 2: data-episode attribute
                episode_links = soup. select('[data-episode]')
            
            for link in episode_links:
                href = link.get('href', '')
                if href and 'episode' in href:
                    # Relative URL'i absolute yap
                    if href.startswith('/'):
                        href = 'https://animecix.tv' + href
                    
                    # Bölüm numarasını çıkar
                    ep_match = re.search(r'episode/(\d+)', href)
                    ep_num = int(ep_match.group(1)) if ep_match else len(episodes) + 1
                    
                    episodes.append({
                        'number': ep_num,
                        'url': href,
                        'title': link.text.strip() or f'Bölüm {ep_num}'
                    })
            
            # Numaraya göre sırala
            episodes.sort(key=lambda x: x['number'])
            
            print(f'✅ {len(episodes)} bölüm bulundu')
            return episodes
            
        except Exception as e:
            print(f'❌ Hata: {e}')
            return []
    
    def get_tau_link_from_episode(self, episode_url):
        """Bir bölümden tau player linkini çek"""
        try:
            print(f'  📡 Sayfa: {episode_url}')
            response = self.session.get(episode_url, timeout=10)
            html = response.text
            soup = BeautifulSoup(html, 'html.parser')
            
            tau_links = []
            
            # Method 1: iframe src
            iframes = soup.find_all('iframe')
            for iframe in iframes:
                src = iframe. get('src', '') or iframe.get('data-src', '')
                if src and 'tau' in src. lower():
                    tau_links.append(src)
                    print(f'  ✅ Tau (iframe): {src}')
                    return src
            
            # Method 2: Video player button/link
            player_buttons = soup.find_all(['a', 'button', 'div'], attrs={
                'data-player': True,
                'data-src': True,
                'data-url': True,
                'data-embed': True
            })
            
            for btn in player_buttons:
                for attr in ['data-player', 'data-src', 'data-url', 'data-embed']:
                    val = btn.get(attr, '')
                    if val and 'tau' in val.lower():
                        tau_links.append(val)
                        print(f'  ✅ Tau ({attr}): {val}')
                        return val
            
            # Method 3: JavaScript içinden
            scripts = soup.find_all('script')
            for script in scripts:
                text = script.string or ''
                # tau player pattern'leri
                patterns = [
                    r'["\']?(https?://[^"\']*tau[^"\']*)["\']?',
                    r'player["\']?\s*:\s*["\']([^"\']*tau[^"\']*)',
                    r'src["\']?\s*:\s*["\']([^"\']*tau[^"\']*)',
                ]
                
                for pattern in patterns:
                    matches = re. findall(pattern, text, re.IGNORECASE)
                    for match in matches:
                        clean = match.strip('"\',;)}')
                        if clean and 'tau' in clean.lower():
                            tau_links. append(clean)
                            print(f'  ✅ Tau (script): {clean}')
                            return clean
            
            # Method 4: HTML yorumlarında (bazen gizli)
            comments = soup.find_all(string=lambda text: isinstance(text, str) and 'tau' in text.lower())
            for comment in comments:
                match = re.search(r'https?://[^\s"\']*tau[^\s"\']*', str(comment), re.IGNORECASE)
                if match:
                    print(f'  ✅ Tau (comment): {match. group()}')
                    return match.group()
            
            print(f'  ⚠️ Tau link bulunamadı')
            return None
            
        except Exception as e:
            print(f'  ❌ Hata: {e}')
            return None
    
    def scrape_anime(self, url):
        """Ana fonksiyon: Tüm bölümleri çek"""
        # URL bölüm linkiyse ana sayfayı bul
        anime_url = self.get_anime_main_page(url)
        
        # Tüm bölümleri al
        episodes = self.get_all_episodes_from_page(anime_url)
        
        if not episodes:
            print('⚠️ Bölüm bulunamadı.  Manuel linkler deneniyor.. .')
            # Eğer bulamazsa, sezon 1 bölüm 1-12 için URL oluştur
            base_url = anime_url
            episodes = []
            for i in range(1, 13):  # İlk 12 bölüm
                episodes.append({
                    'number': i,
                    'url': f'{base_url}/season/1/episode/{i}',
                    'title': f'Bölüm {i}'
                })
        
        print(f'\n🎬 {len(episodes)} bölüm işlenecek\n')
        
        results = []
        
        for ep in episodes:
            print(f'\n📺 Bölüm {ep["number"]}: {ep["title"]}')
            
            tau_link = self.get_tau_link_from_episode(ep['url'])
            
            if tau_link:
                results.append({
                    'episode_number': ep['number'],
                    'episode_title': ep['title'],
                    'episode_url': ep['url'],
                    'tau_player_url': tau_link
                })
                print(f'  ✅ Kaydedildi')
            
            time.sleep(1)  # Rate limiting
        
        return results
    
    def save_to_json(self, data, filename='animecix_tau_links.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f'\n💾 {filename} kaydedildi')
    
    def save_to_sql(self, data, season_id=1, fansub_id=1, filename='animecix_tau. sql'):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f'-- AnimeCix Tau Links (Season ID: {season_id})\n\n')
            for ep in data:
                f.write(f"-- Bölüm {ep['episode_number']}\n")
                f.write(f"INSERT INTO video_sources (episode_id, fansub_id, source_name, video_url, quality)\n")
                f.write(f"SELECT id, {fansub_id}, 'tau', '{ep['tau_player_url']}', '1080p'\n")
                f.write(f"FROM episodes WHERE season_id = {season_id} AND episode_number = {ep['episode_number']};\n\n")
        print(f'💾 {filename} kaydedildi')


# ===== KULLANIM =====
if __name__ == '__main__':
    scraper = AnimeCixScraper()
    
    print('AnimeCix Tau Player Scraper')
    print('=' * 50)
    
    # URL al
    url = input('\nAnime veya Bölüm URL\'si girin: ').strip()
    
    if not url:
        print('❌ URL girmediniz!')
        exit()
    
    # Scrape et
    print('\n🚀 Başlıyor...\n')
    results = scraper.scrape_anime(url)
    
    # Kaydet
    if results:
        scraper.save_to_json(results)
        scraper.save_to_sql(results)
        
        print(f'\n📊 ÖZET:')
        print(f'✅ Toplam: {len(results)} bölüm')
        print(f'\n📋 İLK 3 BÖLÜM:')
        for ep in results[:3]:
            print(f"  {ep['episode_number']}. {ep['tau_player_url']}")
    else:
        print('\n❌ Hiç tau link bulunamadı!')
        print('\n💡 İPUCU: Anime ana sayfası URL\'sini deneyin')
        print('   Örnek: https://animecix. tv/titles/9383/spy×family')