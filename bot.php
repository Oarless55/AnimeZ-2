<?php
// Scriptin zaman aşımına uğramasını engelle (1000 bölüm uzun sürer)
set_time_limit(0);
// Hataları görelim
error_reporting(E_ALL);
ini_set('display_errors', 1);

// Dosya kaydı için hazırlık
$kayitDosyasi = "one_piece_arsiv.txt";
file_put_contents($kayitDosyasi, "Bölüm Adı | Sibnet Linki\n", FILE_APPEND);

// 1. ADIM: BÖLÜM LİSTESİNİ AL
// Senin bulduğun API adresi (One Piece ID'si 81 görünüyor)
$animeId = "81"; 
$listeUrl = "https://www.turkanime.tv/ajax/bolumler&animeId=" . $animeId;

echo "<h3>Bölüm Listesi Çekiliyor...</h3>";
$htmlListe = curlGet($listeUrl);

// Regex ile tüm bölüm linklerini ayıkla
preg_match_all('/href="\/\/(www\.turkanime\.tv\/video\/[^"]+)"/i', $htmlListe, $matches);
$bolumLinkleri = array_reverse($matches[1]); // Genelde son bölüm en üsttedir, ters çevirip 1. bölümden başlayalım.

echo "Toplam " . count($bolumLinkleri) . " bölüm bulundu. İşlem başlıyor...<br><hr>";

// 2. ADIM: DÖNGÜ (Her bölümü tek tek gez)
foreach ($bolumLinkleri as $index => $link) {
    $tamLink = "https://" . $link;
    $bolumAdi = str_replace("www.turkanime.tv/video/", "", $link);

    // Bölüm sayfasına git
    $sayfaKaynagi = curlGet($tamLink);

    // 3. ADIM: SIBNET LINKINI ARA
    // Sayfa içinde "sibnet.ru" geçen iframe veya video linklerini arıyoruz.
    // Desen: shell.php?videoid=123456 veya video/123456
    $bulunanLink = "BULUNAMADI";
    
    if (preg_match('/video\.sibnet\.ru\/(shell\.php\?videoid=\d+|video\d+-\w+)/', $sayfaKaynagi, $sibnetMatch)) {
        // Embed linkine çevirelim
        if (strpos($sibnetMatch[1], 'shell.php') !== false) {
            $bulunanLink = "https://video.sibnet.ru/" . $sibnetMatch[1];
        } else {
            // Eğer video3344... formatındaysa ID'yi alıp çevirelim
            preg_match('/video(\d+)/', $sibnetMatch[1], $idMatch);
            $bulunanLink = "https://video.sibnet.ru/shell.php?videoid=" . $idMatch[1];
        }
    }

    // 4. ADIM: KAYDET
    $satir = "$bolumAdi | $bulunanLink\n";
    file_put_contents($kayitDosyasi, $satir, FILE_APPEND);

    // Ekrana durum bas (Tarayıcıda görmek için buffer temizle)
    echo "($index) İşlendi: $bolumAdi -> <b style='color:green'>$bulunanLink</b><br>";
    flush();
    ob_flush();

    // 5. ADIM: BEKLE (Ban yememek için)
    sleep(1); // 1 saniye bekle
}

echo "<h1>İŞLEM TAMAMLANDI! one_piece_arsiv.txt dosyasını kontrol et.</h1>";


// YARDIMCI FONKSİYON: CURL (Sanki tarayıcıymış gibi davranır)
function curlGet($url) {
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_FOLLOWLOCATION, true);
    // User-Agent çok önemli, yoksa site bot olduğunu anlar engeller
    curl_setopt($ch, CURLOPT_USERAGENT, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36');
    curl_setopt($ch, CURLOPT_REFERER, 'https://www.google.com/');
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
    $data = curl_exec($ch);
    curl_close($ch);
    return $data;
}
?>