# Aysun Bektaş – Reels Kurgu Kılavuzu (v1, Spotify Wrapped videosundan çıkarıldı)

> **Bu dokümanı yeni bir sohbete ver ve şunu yaz:**
> "Bu kılavuzdaki kurallarla videomu kurgula. Revize vermek zorunda kalmayayım. Ham videolar: [Drive klasör adı]. Metin akışı: [metin]."
> (Bu kılavuz + `G_KATALOGU.md` birlikte verilir.)
>
> Claude için: Bu doküman, Aysun'la 14 revizyon turunda netleşmiş kararların tamamıdır. Varsayılan olarak hepsini uygula; Aysun'a yalnızca gerçekten onun karar vermesi gereken şeyleri sor (format, görsel seçimi). Teknik ayarlar için soru sorma. Referans uygulama: `aysunbektas/aysunbektas.com` deposu, `claude/nice-bell-m1mj89` dalı, `.claude/skills/video-kurgu/` (SKILL.md + scripts/). Dal ana dala birleştirilmediyse önce o dalı çek.

---

## 0. Aysun'un istediği his (her kararın ölçütü)
- **Güvenilir, samimi, şeffaf, uzman.** Kameraya konuşan, sıcak, doğal.
- **Akıcı ve diri.** Gece çekimi ağırlığı, donukluk, duraksama olmamalı; ama cümleler doğal kalmalı.
- **"Edit kokmayan" ama durağan da olmayan.** Hareket; seyrek ama yerinde görsel, tık sesleri ve bölüm geçişleriyle gelir.
- **Süre: 1,5–2 dk'yı geçmez.** Metin uzunsa (Video 03: tam metin 3:10) seçenek sun; Aysun "~2:20, anlam örgüsü ve ilgi çekiciliği bozulmasın" dedi: başlığı tekrar eden/açıklayan geçiş cümleleri çıkar, sorular, espriler, veriler, örnekler ve bölüm sonu vurguları kalır. Spotify videosu 1:17'de bitti; hedef 1:10–1:30.

## 0.1 Tarz sabit, anlatım değişir
- **Aysun'un video tarzı her videoda aynıdır** (bu kılavuzdaki altyazı, giriş, ses, renk, kesme, G efektleri, SFX). Görsel yoğunluğunu format değil **eldeki malzeme** belirler: araştırma/ekran kaydı/rakam varsa konur.
- Eski F1/F2/F3 ayrımı yerine yalnızca **anlatım iskeleti** seçilir (brief'te yazılmazsa metinden çıkarılır):
  - **Açıklama:** soru → arka plan → asıl mesele → kanıt → tek cümle özet (Spotify videosu).
  - **Liste:** kanca → 1, 2, 3… madde → özet.
  - **Görüş / hikâye:** kişisel an ya da iddia → neden → kanıt → ders.
- **Referans videodan teknik alma:** Aysun bir video + saniye verirse ("şu saniyedeki görsel geliş şeklini benim dünyama oturt") → kareleri incele, **tekniği** (geliş, konum, hareket, zamanlama, ses eşliği) çıkar, Aysun'un marka kitine (turuncu, Inter Display, tasarım kokmayan sadelik) uyarla, kısa bir demo göster, onaylanınca `G_KATALOGU.md`'ye yeni numarayla (G16, G17…) ekle. Başkasının görselleri, logosu, yazı tasarımı ya da özgün grafikleri birebir kopyalanmaz; yalnızca teknik uyarlanır.

## 1. Malzeme ve hazırlık
- Ham çekimler Drive'da (`Claude video/<konu>` klasörü, bağlantıyla paylaşımı açık). Büyük dosya indirme: `curl -sL -o DOSYA "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`.
- Çekim ayarı önerisi (Aysun'a): **4K 30 fps** çek, Mac'te Finder → sağ tık → "Seçili video dosyalarını kodla" → **HEVC 1080p** ile küçültüp yükle (yükleme 6–7 kat hızlanır, kalite kaybı Instagram'da görünmez).
- Her dosya önce **1080x1920 30 fps** ara kopyaya çevrilir (`libx264 crf17`, ses pcm 48k) ve sesi 16 kHz mono wav olarak çıkarılır. İşlemler arka planda, dosya dosya.
- Ekran kayıtları / araştırma görselleri: Aysun gönderir. **İnternetten görsel bulunmaz, yapay zekâ ile görsel üretilmez.** Logo gerekiyorsa gerçek dosyayı Aysun verir (beyaz zemin şeffaflaştırılır).

## 2. Yazıya döküm ve take seçimi
- faster-whisper large-v3-turbo, Türkçe, kelime zaman damgalı (`scripts/tr_one.py`). Sessizlikteki "Altyazı M.K.", "İzlediğiniz için teşekkürler" gibi halüsinasyonları yok say.
- Metin akışı **sırayla** korunur; her cümle için tüm tekrarlar bulunur.
- **Take seçme ölçütleri (sırayla):**
  1. Kameraya samimiyet, doğal bakış, enerji (perde oynaklığı f0 std ve seviye ölçülür; canlı olan seçilir).
  2. Netlik: whisper kelime olasılığı yüksek, takılma/yutma yok.
  3. Ses temizliği: konuşma p90 ile gürültü p10 farkı ≥ ~28 dB; arka plan gürültülü / mikrofonu zayıf take'ler elenir.
  4. Akıcılık: hece/sn yüksek, iç duraksama az.
- **Doğaçlamalar korunur** (samimiyet katar). Akışı bozan / anlaşılmayan doğaçlama çıkarılır (ör. kısık "al sana reklam").
- Aynı cümleyi iki kez söylediği tekrarlar ASLA ikisi birden konmaz. Art arda aynı dolgu kelime ("mesela… mesela") çıkarılır.
- Yanlış telaffuz edilen isim olursa: Aysun'dan doğru telaffuzlu ses kaydı istenir, o an kişinin görseli ağız/boyun hizasına konur. (Spotify'da "Matt Luhks" → "Matt Laks" doğru söylenmişti, gerekmedi.)

- **Bakış kontrolü (ZORUNLU):** Aysun'un bilgisayara/notlara baktığı, aşağı baktığı ya da okuduğu anlar **asla** kullanılmaz. Aday take'lerde 4 kare/sn mediapipe FaceLandmarker (`eyeLookDown` blendshape) taraması yap: değer > 0,72 olan karelerin 5+ ardışık (≥1,25 sn) olduğu take elenir. 0,55–0,72 aralığı çoğu zaman Aysun'un doğal göz kapağı ifadesidir, tek kare > 0,72 göz kırpmadır; bunlar sorun değildir. Şüpheli take'i 4 kare/sn yüz şeridiyle gözle kontrol et.
- **Take başı kırıntısı:** Enerjiyle ince kesim bir önceki denemenin son hecesini ("-mış") yakalayabilir. Her parçanın ilk 1 sn'sinde "ses – ≥0,15 sn sessizlik – konuşma" deseni varsa başlangıcı sessizliğin sonuna taşı. Render sonrası her parçanın baş/son sessizliğini ölç (baş ≤ 0,15, son ≤ 0,2 sn).

## 3. Kesme ve tempo (EN ÖNEMLİ BÖLÜM)
Aysun'un en beğendiği stil: **son bölümdeki gibi sıkı, akıcı, hızlı ama doğal.** Varsayılan bu; ara ara daha nefes alan kısımlar serpiştirilir.
- **Kesme noktaları ses dalgasından bulunur** (sessizlik algılama + 20 ms enerji haritası), kelime zaman damgalarına körü körüne güvenilmez.
- Cümle içi duraksamalar: **≥0,22–0,4 sn olanlar ~0,15–0,25 sn'ye indirilir.** Cümle aralarında da uzun es bırakılmaz.
- Parça başı/sonu: konuşma başlangıcından 0,1 sn önce, bitişinden 0,15 sn sonra. **Kelime sonları asla kırpılmaz** (Spotify'da "-ken", "mı" kırpılmıştı; spektrumdan hece bitişi doğrulanır).
- Önceki/sonraki kelimenin kuyruğu parçaya taşmamalı ("…yıla" + "Mesela", "veriyor" + "benimkisi" hataları yaşandı) → parça başında başka kelimenin bitişi varsa kırp.
- **Kelime içi mikro-kesim ("hole")**: istenmeyen sesler (ör. "story'nizden"deki fazla "n", "Wrapped"teki "w", "İn…stagram"daki uzama) 50–120 ms'lik kesimlerle alınabilir. **Ünsüz kapanmalarını (p/t/d/k sessizliği) kesme** — kelimeyi bozar. Her mikro-kesimden sonra whisper ile o cümleyi test et; kelime olasılığı düşüyorsa geri al.
- **Hız:** Ağır/donuk parçalar fark edilmeden hızlandırılır (atempo + setpts, perde korunur). Hece/sn < ~6 ise hızlandır.
  - Genel: %5–15. Açılış sorusu: **%4–5 (fazlası "fazla hızlı" bulundu).** İsim/kişi tanıtan cümle (ör. "Pazarlama direktörü Matt Luhks…"): **%3–4.**
- **Ses-görüntü senkronu:** Her parçanın video ve ses süresi birebir eşit olmalı (1/30 sn'ye yuvarla; ses `apad,atrim=duration=d`, video `trim=duration=d`). Yoksa 40+ parçada kayma birikir.
- Parçalar arası geçiş: 0,1 sn video çapraz geçiş + 0,1 sn ses çapraz geçiş (`xfade` + `acrossfade`), görünmez olmalı. Take'ler arası kafa/beden konumu çok farklıysa oraya görsel ya da yakınlaşma denk getirilir.
- **Hafif yakınlaşma (punch-in):** bazı cümle başlarında %8–10, kesmeleri gizler ve tempo verir.
- **Açılış:** Konuşma, Aysun'un doğal giriş hareketiyle (saçını düzeltme / kameraya eğilip geri çekilme) birlikte başlar; hareket kesilmez ama konuşmadan önce 1 sn'den uzun bekleme olmaz. Açılış sorusu **tek nefeste, merakla** sorulmalı; kelimeler arası duraksama kabul edilmez. En akıcı ve görüntüsü en güzel take seçilir; gerekirse 2–3 alternatif sadece giriş için hazırlanıp Aysun'a sorulur.
- **Kapanış: video Aysun'un konuştuğu yerde biter** (son kelimeden sonra ~0,35 sn, ses yumuşak kapanır). Son kare dondurma, turuncu şerit, slogan, yorum çağrısı YOK (Video 03 revize 3: "çirkin, ben değilim"). Kameraya en içten bakan, tek kesintisiz take seçilir.

## 4. Ses
- Seviye: her parça konuşma p90 ≈ −22 dB'ye eşitlenir (+9/−6 dB sınır), sonra `loudnorm I=-14 TP=-1.5 LRA=8`.
- **Ses tonu: "podcast 3" (Aysun onayı).** Zincir:
  `highpass=f=80, afftdn=nr=6:nf=-55, equalizer=f=115:g=6:w=1.2, equalizer=f=400:g=-4:w=1.2, equalizer=f=3000:g=2.5:w=1.5, acrossover=split=160 → düşük bant acompressor(threshold=-32dB, ratio=12, attack=0.3, release=40) [p/f/b patlamaları] + yüksek bant → amix, acompressor(threshold=-24dB, ratio=4, attack=5, release=100, makeup=2.5), deesser=i=0.5, asoftclip=tanh:0.9`
  - Kaçınılacaklar: fazla tok = "boğuk"; fazla tiz = "kulak tırmalıyor"; eşitlemesiz = "çıplak".
- Açılış sorusuna ek netlik: `highpass 110, 250 Hz −3, 3,2 kHz +4, 6 kHz +2, hafif kompresör`.
- Tüm ses efektleri (S1–S8) ve görsel efektler (G1–G15): ayrı doküman `G_KATALOGU.md`.
- **Radyo efekti (S1):** yalnızca iç ses / alıntı kelimelerinde, videoda 1–2 kez. Spotify'da: "niye paylaşayım" (sonra 0,08 sn es, radyo yumuşak söner) ve "ben bu şarkıyı ne ara 150 kere dinledim" (radyo, "oluyorsunuz" normal sese yumuşak geçiş). Radyo zinciri SKILL.md'de.
- Eko/yankı yok. Hayal efekti (S2) yalnızca istenirse, "net" versiyon.

- **Mikrofon uzaklığı (Video 03'te mikrofon Spotify'a göre uzaktı):** Ses incelir (60–160 Hz ≈ 5–6 dB eksik, 700–1200 Hz ≈ 3,5 dB fazla "kutu" sesi, 2,5–4,5 kHz ≈ 3 dB eksik). Bitmiş Spotify videosunun bant spektrumunu referans al, zinciri ölçerek eşle. Aysun "daha da tok" istediği için basta referansın +1–2 dB üstü hedeflenir. Video 03 zinciri: `highpass 65, afftdn nr7, eq 85 Hz +7, 130 Hz +9, 210 Hz +1,5, 420 Hz −2,5, 900 Hz −3, 3,3 kHz +9,5 (w1.2), highshelf 7 kHz +6, acrossover 180 → düşük bant kompresör (−30 dB, 8:1, makeup 2) + yüksek bant, ardından podcast 3'teki kompresör/deesser/softclip`. Kulak onayı Aysun'dan beklenir.
- **Take'ler arası mikrofon farkı (Spotify'da yayından önce fark edildi, ZORUNLU kontrol):** Bir çekim farklı bir mikrofonla (ör. telefon görüşmesi modundaki Bluetooth mikrofon) kaydedilmiş olabilir. Sonuç "ahize sesi, net değil, uzaktan geliyor" diye duyulur. Spotify'da 7187'de 4–8 kHz yaklaşık 17 dB eksikti, 200–500 Hz yaklaşık 5 dB fazlaydı, sol ve sağ kanal farklıydı (korelasyon 0.91) ve sinyal-gürültü oranı düşüktü. **Bu bir yankı sorunu değildi; yankı giderme işe yaramadı.**
  - **Tespit:** Take seçmeden önce her ham dosyanın konuşma karelerinden bant spektrumunu (80–200, 200–500, 500–1k, 1–2k, 2–4k, 4–8k, 8–14k, 500–1k'ya göre) ve L/R korelasyonunu çıkar. 4–8 kHz'te 6 dB'den büyük fark ya da korelasyon < 0.99 varsa o take sorunludur. Mümkünse aynı cümlenin iyi mikrofonlu take'ini seç.
  - **Sonradan düzeltme İŞE YARAMADI:** Spotify'da gürültü azaltma, spektrum eşitleme ve exciter denendi. Ölçümler iyi göründü ama Aysun'un kulağına daha cızırtılı ve uzaktan geldi, reddedildi. Sonradan kurtarılamıyor. Tek çözüm, o take'i en baştan **kullanmamak**: aynı cümlenin iyi mikrofonlu take'ini seç ya da cümleyi yeniden çektir. Bunu Aysun'a kurgu başlamadan söyle.
  - **Dürüstlük kuralı:** Sesi kulakla dinleyemiyorum. Ölçümle "düzeldi" deme; "ölçüm şunu gösteriyor, kulağına nasıl geldiğini sen söyle" de. Belirsiz bir ses düzeltmesini tam render yerine önce 5–10 sn'lik kısa örnekle göster.
- **Uzayan ünsüz (ör. "Ssspotify"):** Yüksek frekans zarfıyla süresini ölç (normal /s/ ≈ 80–110 ms). Uzunsa ortasından 50–70 ms at ve senkron bozulmasın diye bu süreyi sonraki kelime sınırına kadarki bölgeye `rubberband` (formant korumalı, tempo ≈ 0.95) ile yay. Görüntüye dokunulmaz.
- **CapCut sonrası kontrol:** CapCut'ta efekt eklenip dışa aktarılan videoda seste 10–15 ms'lik dijital sessizlik oluşabiliyor (Spotify'da 0:10.33; bizim teslim ettiğimiz dosyada yoktu, sebebi kesin bilinmiyor). Aysun'un CapCut çıktısında sıfır örnek aralıklarını tara ve bizim sesimizle yamala. Aysun CapCut'ta sesi yükseltirse (Spotify'da +4.7 dB) kırpılma oluşur; ses seviyesini değiştirmemesini hatırlat.

- **"Podcast karizması" (revize 4: ses "çocuksu, tok değil" bulundu):** zincir sonuna `rubberband=pitch=0.971:formant=preserved` (≈ −0,5 yarım ton, tını korunur), 190 Hz +3 dB, 3,2 kHz −1,5 dB, hafif kompresör (−22 dB, 2.5:1), tanh softclip; çok hızlı parçalar ≤1.09x. Kulak onayı Aysun'dan.
- **Göz işaretleri/bakış kaçırma:** cümle sonundaki göz kırpma-yana kayma da kesilir; aynı cümlenin gözü kamerada olan take parçalarıyla birleştir.

- **Bakış kaçırma / aşağı bakma / yutkunma-kafa sallama (revize 5, Aysun'un en çok tekrarladığı düzeltme):** başka take yoksa **ses aynen kalır, yalnızca görüntü kapatılır**. Görüntüyü 1 sn kesmek sesi de keser (kelime kaybolur), o yüzden kesme. Kapatma yolları: (a) o cümle boyunca **bulanık + koyulaştırılmış arka plan (gblur 42, parlaklık −0,13) ve ortada büyük, kelime kelime gelen yazı** (anahtar kelime turuncu, girişte whoosh); (b) konuyla ilgili tam ekran b-roll (ör. Apple Music videosu). Her render sonrası tüm video `gkaba.py` ile taranır, işaretli anlar kare kare kontrol edilir. Aysun'un söylediği saniyeyi tam o kelimede değil, **cümle bazında** kapat (Bir düşünsenize… koyar mıydınız? bütün olarak).
- **Giriş (revize 5–6):** ilk cümle + ana soru ("Peki bu markalar…") radyo efektiyle denendi; **final: girişte ses efekti YOK** (radyo da kaldırıldı), yalnızca soruda whoosh. Hayal/yankı alternatifleri (ikisi hayal, sadece soru hayal, sadece son kelimede yankı) denendi, BEĞENİLMEDİ.
- **Kayıttan kelime ekleme (ör. "yani"):** başka cümleden alınan kelime enerji zarfıyla sessizlikten sessizliğe kesilir, b-roll altında eklenir. Ek noktasının çevresindeki ağız şıklaması/çıtırtıyı yüksek frekans tepe analiziyle bul ve o sessiz aralığı tamamen kıs (Video 03'te "yani" öncesi çıtırtı duyuldu).
- **Tam ekran b-roll üstünde alt altyazı gösterilmez** (videonun kendi yazısıyla çakışıyor).

- **Ses "tok" olmalı (Aysun, Part 2 v7):** zincir (`chain.txt` 3,3 kHz +9,5 / 7 kHz rafı +6) sesi ince-parlak bırakıyordu. Finalde tüm ses (kartlar dahil) `scripts/tok.txt` EQ'sundan geçer: 150 Hz +2,5, 280 Hz +1,5, 3,3 kHz −3, 7 kHz rafı −2, hafif kompresör; ardından iki geçişli loudnorm −14. (Ölçüm: 80–160 Hz bandı +3 dB, 2,5–5 kHz −1 dB.)
  - **DÜZELTME (Part 2 v14, Aysun: "boğuk olmuş yine ses"):** 3,3 kHz −3 ve 7 kHz rafı −2 netlik bandını (2,5–5 kHz) ham sese göre ≈2,6 dB düşürüp sesi boğuklaştırdı. Tokluk tizi kısarak DEĞİL, gövdeyi verip çamuru alarak sağlanır. Geçerli EQ `scripts/tok2.txt`: highpass 70, 140 Hz +2, 380 Hz −2,5, 3 kHz +2, 6,5 kHz −2 (s/ş), 10 kHz rafı +0,5, hafif kompresör. Kural: final EQ 2,5–5 kHz bandını ham sesin altına indiremez (`bands.py` ile ölç); giriş kartının HF tabanı ≤ −70 dB kalmalı.

- **Hızlandırılan / telefonla kaydedilen ses (köprü kartları):** hızlandırma + tok EQ hışırtıyı ve s/ş keskinliğini öne çıkarır (Aysun, Part 2 girişi: "girişte hışırtı var"). Bu seslere `afftdn=nr=14:nf=-48:tn=1, deesser=i=0.45, highshelf 8k −3, lowpass 12k` uygulanır; kelime araları HF tabanı ölçülür (hedef ≤ −70 dB). Hızlandırma kesmesiz `atempo` ile; açılış cümlesi (hook) en fazla ×1,03, gerisi ×1,15'e kadar.
- **Seslendirme kartlarında p/b patlaması (Aysun, Part 2 v14: "kapanışta seslendirmeyle okuduğum yerlerde ses patlamaları var"):** ayrı kaydedilen seslendirmeler (giriş/kapanış kartı) tok EQ'dan önce de-plosive zincirinden geçer: `highpass 80, acrossover 160 → alçak bant acompressor (−38 dB, 10:1, attack 1 ms, release 60), amix, adeclick`, ardından kaybedilen seviye LUFS ölçülerek geri verilir. Videonun son ~1 sn'sindeki mikrofon darbesine 160 Hz highpass. Teslimden önce `scripts/pops.py` ile giriş ve kapanış taranır: "LF-patlama" satırı 0 olmalı. Kırpılma kontrolü mono değil stereo `astats` ile yapılır (mono indirgeme yanıltıcı tepe gösterir).
- **Seslendirmeden kameraya geçiş (Aysun, Part 2 v15: "önemli olacak orada sırıtmasın", "boğuk"):** seslendirme cümlesi kamerada biten bir kelimeyle tamamlanıyorsa kamera parçası seslendirmenin tınısına eşlenir (`scripts/match.py` ile bant farkı ölç; Video 03: `v03_face_match.txt` — 170 Hz −7, 1,8 kHz +2,5, 3,5 kHz +4, 6,5 kHz +2,5, seviye eşit). Görüntü 0,2 sn `xfade` ile geçer (kesme değil), ses arası ≤ 0,15 sn; kamera parçasının ilk kareleri aşağı/yana bakıyorsa geçiş onları örter.
- **Kapanış hızı:** kapanış seslendirmesi gövdeden biraz yavaş olabilir (sakin bitiş), ama fark %10–15'i geçmemeli. Hece/sn ölç (gövde Video 03'te ≈ 6,6). Video 03 kapanışı 5,2 hece/sn idi (%21 yavaş) → `atempo 1.08` (≈ 5,7), kapanış grafiği zamanları aynı oranla ölçeklenir.

## 5. Görüntü
- Renk ("gün ışığı", Aysun onayı): `colorchannelmixer=rr=0.955:gg=0.995:bb=1.055, curves=all='0/0 0.2/0.23 0.5/0.57 0.8/0.86 1/1', eq=saturation=1.06, unsharp=5:5:0.45`. Pus, glow, siyah kaldırma YOK. Her yeni çekimde beyaz yüzeylerden sarı kaymayı ölç, yarı yarıya nötrle.
- Hafif ten rötuşu (`scripts/retouch.py`): yalnızca ten maskesinde bilateral yumuşatma %45 + parlama azaltma. Saç, göz, gözlük keskin kalır.
- Renk ve rötuş yalnızca Aysun'un görüntüsüne; ekran kaydı/görsel katmanlarına uygulanmaz.

- **Arka plan derinliği (duvara yakın çekimlerde):** Kişiyi kesip arkayı bulanıklaştırma (`scripts/bokeh.py`) Aysun'un saçında YAPAY duruyor – **kullanma** (çok hafif seviyede bile saç kenarında iz kalıyor). Yalnızca **kesimsiz derinlik** kullanılabilir: kişinin bulunduğu geniş elips tamamen net, kadraj kenarlarına doğru yavaşça artan hafif yumuşama (sigma ≤5) + %12 kenar karartma; saç kenarına hiç dokunmaz. Gerçek derinlik için çekim önerisi: kamerayı biraz uzağa koyup 2x lens, arka plan ışığı açık.

## 6. Yazılar
- **GÜVENLİ ALAN — EN ÜST KURAL (Aysun, Video 03 yayında yakaladı: "Bir daha bunu yapma"):** Instagram Reels telefonda videoyu **yanlardan kırparak** gösterir ve üstüne arayüz bindirir. Part 1'de numaralı başlık profil satırının altında kaldı; ana soru ("peki bu / markalar / … / ayrışacak?") sağ kenardan taştı ve beğeni/yorum butonlarının altında kaldı. **Hiçbir yazı, rakam, kaynak, logo ya da kart metni bu dikdörtgenin dışına çıkamaz (1080×1920 koordinatları):**
  - Ölçü kaynağı: (a) Aysun'un yayındaki Part 1 ekran görüntüleri (iPhone), (b) Aysun'un gönderdiği "Safe Zone vs No Zone" şablon videosu (yeşil güvenli kutu 1080×1920'de x 114–964, y 264–1651; sağ buton sütunu y ≈ 850'den itibaren x ≥ 888; alt kırmızı bant y ≈ 1680'den itibaren). **İkisinden hangisi darsa o geçerli:**
  - **Üst: y ≥ 270** (saat, geri oku, profil adı, "Orijinal ses" satırı).
  - **Alt: y ≤ 1520** (kullanıcı adı, açıklama, "İstatistikleri gör", "Yorum ekle"; şablon 1651 diyor ama Aysun'un ekranında kullanıcı adı ≈1600'de).
  - **Sol: x ≥ 114.**
  - **Sağ: x ≤ 964; y ≥ 850 ise x ≤ 880** (beğeni/yorum/paylaş/kaydet sütunu).
  - Şablonun önerdiği düzen: altyazı güvenli kutunun alt kısmında (y ≈ 1300–1500), yüz/gözler üst-orta, "hook" yazısı başın üstünde ama y ≥ 270.
  - Bu sınırlar aşağıdaki tüm eski konum kurallarının **önüne geçer**: numaralı başlıklar y=270'ten başlar; sağ üst "üst yazı" bölgesi sağ kenar **964**, üst **270** (başlık ekrandayken ≈ 570); sağ duvardaki klipler/galeri **x ≤ 880**; kaynak satırı en alta (1872) DEĞİL, güvenli alanın içine, kartın/klibin hemen altına yazılır; altyazı kümesi 1520'yi geçmez; Part/kapanış kartlarındaki seri imzası ve etiketler y ≥ 270.
  - Görsel (fotoğraf, video kareleri, arka plan) taşabilir; **okunması gereken her şey** güvenli alanda kalır. Tam ekran kartlarda da aynı kural.
  - **Kapak:** Reels'te açılan karede de profil satırı biner → başlığın üst kenarı y ≥ 260; ızgarada 3:4 kırpım (y 240–1680) içinde kalır; sağ alttaki soru da x ≤ 880, sol yazılar x ≥ 114.
  - **YÜZE YAZI GELMEZ (Aysun, Part 2 v7):** güvenli alana çekilen numaralı başlıklar başın/alnın üstüne düştü. Hiçbir yazı yüz kutusuna (alın − 90 px … çene, yüzün sol–sağ kenarı; `facepos.json`) girmez. Bu yüzden **numaralı başlıklar en üstte DEĞİL, çenenin altında göbek hizasında** (üst = çene + 130, alt ≤ 1460, x 114–880; numara 340, başlık 88 / satır 76), başlık ekrandayken altyazı gizlenir. Grafik kartı çeneye binerse grafik küçültülür (eğim grafiği h 520). Kontrol: `scripts/faceqa.py final.ass t0 t1` — yalnız bulanık kapatma (BLUR) anları listede kalabilir.
  - **Kontrol zorunlu:** her render sonrası `scripts/safeqa.py FINAL.mp4 HAM.mov` (final ile bindirmesiz ham kare farkından yazı maskesi çıkarır, güvenli alan dışına taşan saniyeleri listeler). Liste boş değilse Aysun'a gönderilmez. Ayrıca kontak sayfasına güvenli alan çerçevesi çizilip bakılır.
- **Göbeği kapatma yalnızca Aysun söylerse yapılır** ("bu sefer göbeği kapat"). Kendiliğinden yapma, varsayılan altyazı yeri ve güvenli alan geçerli.
- **Renk adı kendi renginde (Aysun, Part 2 v8):** altyazıda/üst yazıda bir renk adı vurgulanıyorsa o kelime turuncu değil **kendi renginde** yazılır ("sarı" → sarı #FFC800).
- **ALTYAZI ZEMİNİ (Aysun, Part 2 v8):** dolgu YALNIZCA yazının kendisinde: her satırın arkasında satır genişliği kadar sıkı, yuvarlak koyu şerit (#101014, ~%75 opak, yan pay 22 px). Büyük kare/kutu alan YAPILMAZ (Aysun reddetti). Altyazı yeri varsayılan: güvenli alan içinde, alt ≤ 1520, x 114–880. Kutu çeneye binmez (kontrol: kutu üstü ≥ çene + 20). Kelime kademesi (offs) kullanılmaz, satırlar ortalı.
- **Altyazı (her zaman açık):** kelime kelime gelen "kelime kümesi" stili, Inter Display; dolgu kelimeler küçük (68), gövde orta (94), güçlü kelime büyük (122), ana kelime kocaman (164, turuncu #E85D2A ExtraBold). **Konum: göbeğin üstü — göğüste DEĞİL.** Her parçada yüz tespitiyle çene bulunur (`face_pos.py`); küme üstü y = çene + 470 (1300–1420 arası; kümenin alt kenarı ≤ 1520 — GÜVENLİ ALAN). Yumuşak gölge, kontur yok. Altyazı metni, birleştirilmiş kurgunun **kendi** whisper dökümünden üretilir. **Marka adları büyük harfle** (Brandwatch, Prada, Marks & Spencer, Kathryn Turner, TikTok, Dove, Reddit, GEO, SEO, Vaselin, Wendy's, Apple Music) — altyazının geri kalanı küçük harf. Whisper düzeltmeleri: "Vendis"→Wendy's, "Catherine"→Kathryn, "Vazil/Vazel"→**Vaselin** (Türkçe yazım, "Vaselin'in"), "Dov"→Dove, "Gio"→GEO. Altyazı konuşulan kelimeyi yazar.
- **Dikey yerleşim (1080×1920, çene parçaya göre y≈870–1210):** numaralı başlıklar **güvenli alanın en üstünde (y ≥ 270)** · **kartlar/ekran görüntüleri/grafikler göğüs altı–göbek: üst kenar = çene + 110, genişlik ≤ 900 px, alt sınır 1520 (GÜVENLİ ALAN); ağız ve yüz ASLA kapanmaz** (Dove kartı ağza binmişti) · kart/grafik varken altyazı gizlenir · **küçük klipler (influencer, marka videosu), kişi sticker'ı ve görsel galerisi sağdaki boş duvarda** (x≈700–880, sessiz, kaynak etiketli; altyazı devam eder) · kaynak satırı kartın/klibin hemen altında, güvenli alan içinde (Inter Display ExtraLight 38). Her kart, klip, grafik için kaynak yazılır. Ekranda aynı anda tek göbek öğesi.
- **Numaralı başlıklar (liste formatı):** ekranın **en üstünde**: solda dev turuncu numara (başında sıfır yok; ExtraBold 340, 5 px beyaz kontur + gölge), yanında beyaz ExtraBold 96, satır aralığı 82. **Giriş efekti (revize 3): "bir anda beliriverir" — numara yukarıdan düşer, satırlar aşağıdan kayar (0,17 sn, satırlar arası 30 ms), aynı anda tık sesi (videoya gömülü).** Çıkışta 0,17 sn kaybolur; 2,6 sn kalır. Başlıklar sesli okunmaz.
- **İKİ YAZI BÖLGESİ (revize 4, sabit):** (1) **Alt bölge = normal anlatım altyazısı** (yukarıdaki konum, değişmez). (2) **Sağ üst boş alan = "üst yazı"**: her maddenin ÖZ cümlesi, ana soru, örnek cümleleri (Dove, Vaselin), sayımlar ("haberler / uzman görüşleri / tüketici yorumları"), kapanışın çoğu. Bölge: x0 = max(yüzün sağ kenarı + 40, 560) → **964**, üst **270** (başlık ekrandayken ≈ 570), alt = çene + 60. Üst yazıya giden kelimeler altyazıda tekrar edilmez. Sağ üst boş kalmamalı.
- **SATIR ARALIĞI (Aysun defalarca söyledi — İHLAL ETME):** alt alta gelen satırlar arasında derin boşluk YOK. Satırlar harflerin gerçek mürekkep kutusuna (bbox) göre dizilir, satır arası **14 px**; harfler birbirine değmez ama çok yakındır. Font boyuna göre sabit satır yüksekliği kullanma (büyük/küçük satır karışınca boşluk açılır). Her satır kutu genişliğine sığacak kadar büyür (blok tipografi, `scripts/rz.py`).
- **Üst yazı efekti:** her satır konuşulduğu anda sağdan 70 px kayarak + bulanıklıktan netleşerek gelir (0,2 sn), arkasında yumuşak gölge katmanı; blokta bir anahtar satır turuncu, beyaz kontur, %118 pop. Blok cümle sonunda ya da 1,2 sn'den uzun duraksamada değişir.
- **Veri grafikleri (rakamlar):** tam genişlik turuncu şerit YASAK (Aysun sevmedi). Rakam anında göbek hizasında **krem, köşeleri yuvarlak, sade bir rapor kartı**: üstte küçük gri kaynak başlığı, solda turuncu büyük rakam (ExtraBold 108), altında özet (Bold 40), altında **istatistiksel olarak dürüst** grafik (Aysun ekonomi okudu, istatistik bilir; süslü değil, doğru olsun): artış → **önceki 12 ay / son 12 ay eğim grafiği, y ekseni 0'dan**, mümkünse mutlak değerle (≈1 mn → ≈3 mn); iki seri karşılaştırma (konuşma +%56 vs olumsuz +%150) aynı endeks grafiğinde; anket oranı → **100'lük çubuk + %50 referans çizgisi** ve n; büyüme oranları → aynı ölçekte yatay çubuklar (0'dan). Çizgiler/çubuklar soldan çizilerek gelir. Rakam altyazıda tekrar edilmez (grafik varken altyazı gizli). Büyük sayılar (106 milyon) **raporun kendi sayfasından vurgulu ekran görüntüsüyle** gösterilir. Arka plan karartılmaz. ChatGPT kartları kullanılmaz. **Revize 4: beyaz/krem zemin beğenilmedi → yarı saydam koyu cam zemin (koyu, ~%65 opak), beyaz yazı, turuncular aynı.** Tam saydam yalnızca altı koyuysa; beyaz defter/duvar üstünde okunmaz.
- **Kapanış:** son cümle tek, kesintisiz take'ten; konuşma bitince video biter (bkz. §3). **Revize 4: görsel olarak çarpıcı olmalı** — yavaş kamera yaklaşması (push-in %10), kapanış cümlesinin çoğu sağ üstte büyük üst yazı (anahtar kelime turuncu + vuruş sesi), bir kısmı altta.
- **Ana soru — REVİZE 4 GEÇERLİ:** sağ üst bölgede, sıkı satır aralıklı blok tipografi ("peki bu / markalar / birbirinden / nasıl / ayrışacak?"), her kelime konuşulduğu anda kayarak + netleşerek gelir, "ayrışacak?" turuncu; **çan/vuruş sesi YOK** (v8: Aysun gerek yok dedi), yalnızca girişte whoosh. Aşağıdaki eski göbek versiyonu (geniş aralıklı) BEĞENİLMEDİ.
- ~~Eski~~ **Ana soru ("Peki bu markalar birbirinden nasıl ayrışacak?"):** sıradan altyazı değil; **kelime kelime büyüyerek gelip ekranda kalan büyük tipografi**, göbek hizasında (çene+150'den başlar), 4 satır: "peki bu markalar" 92 / "birbirinden" 148 / "nasıl" 148 / "ayrışacak?" 212 turuncu, her kelime konuşulduğu anda %135→100 pop; "ayrışacak?"ta daha güçlü pop. Girişte whoosh, "ayrışacak?"ta pop sesi (gömülü). Bir sonraki cümleyle kalkar.
- Kelime kelime vurgu yazıları ("çok / ilginç / değil mi?"): beyaz, turuncu, beyaz; **göbek hizasında** (çene+190/380/570), ağzı kapatmaz. Ekran karartılmaz.

- **Hitap: "siz".** Aysun'a önerilen seslendirme/köprü cümleleri "sen" değil "siz" diliyle yazılır ("takipte kalın"). Kaydedilen sesten yazı üretilirken **söylenen cümle esas alınır**; önerilen taslak metin ekrana yazılmaz (Video 03: "kaydet" denmedi, ekrana da konmadı).
- **Seri formatı (Video 03'ten itibaren):** uzun içerik "Pazarlama Kulisi · 2027 Pazarlama Trendleri · Part n" serisi olarak bölünür. Part ekranı: bulanık arka plan (G8), "PAZARLAMA KULİSİ" harf aralığı daralarak netleşir; diğer tüm yazılar **klavye (daktilo) efektiyle harf harf** yazılır. **Klavye sesini Aysun CapCut'ta kendisi ekler** (stok sesler beğenilmedi) → her teslimde yazılma zamanları listesi verilir. Köprü sesleri (Part sonu / Part başı) aynı mikrofonla olmasa da EQ ile video mikrofonuna eşlenir.

## 7. Görseller ve efektler (G-kataloğu, numaralar sabit)
- Varsayılan kullanım: **G3 önümde** (göğüs hizası, 470 px kart, köşe 18 px), **G10 kesik obje** (kişi sticker'ı/logo), **G7 tam ekran** (duygusal ya da ana kanıt anı; Aysun'un yüz ifadesini gizlemek gerektiğinde de), **G8 tam ekran + büyük rakam**, kelime kelime yüz kapatan yazı.
- **Geliş: fare tıklaması** (imleç sağ alttan kayar, tıklar, görsel %90→100 açılır). Ekran kayıtlarında **geçiş animasyonu anı değil, oturmuş sabit an** kullanılır; Aysun video verdiyse (ör. sayan rakam) kart içinde **video olarak** oynar.
- **Araştırmanın kendisini göster:** raporun tanıtım/indirme sayfası ("Book a demo" vb. tıklama öncesi hali) DEĞİL; raporun içindeki ilgili paragraf, rakam vurgulanmış hâliyle (ekran görüntüsü + üstte "Brandwatch · Digital Marketing Trends 2027 · Rapor" şeridi). Dar görünümde (≈430 px, 3x) çekilir ki metin okunur olsun.
- **Rapor tek seferde, kaydırarak (revize 4):** aynı rapor ekranı art arda iki kez gelmez; haber/özet sayfası rapor diye gösterilmez. Raporun kendisi (kapak → ilgili vurgulu paragraf → içindekiler) tek kart içinde kaydırma videosu olarak oynar.
- **Influencer/uzmanın kendi videosu varsa (ör. Kathryn Turner TikTok'u) MUTLAKA indirilip konur** (yt-dlp TikTok'ta çalışır): sağ boş alanda büyük (≈380 px), sessiz, kaynak etiketli.
- **Örnek ürün görselleri** (ör. Vaselin yeni ürünleri) ürün adının söylenmesinden ~0,7 sn ÖNCE gelir.
- **Aysun kamera arkası videosunu kendisi verirse (Prada):** marka adının söylendiği andan o anlatım bitene kadar göbek hizasında, sessiz, tıklamasız oynar. Videonun kendi altyazıları kırpılır; 2–3 sahneden montaj yapılır (süreç → ara aşama → sonuç). Kampanya görselleri aynı anda sağda tek tek gelir (küçültülerek, videoya binmeden).
- **Kampanya görselleri (ör. Prada):** tek kart yerine Aysun'un yanındaki boş alanda alt alta dizilen 2–3 görsel, her biri ilgili kelimede gelir ve kalır. Kamera arkası/üretim süreci videosu varsa o kullanılır (YouTube indirmeye izin vermezse bağlantısı Aysun'a verilir, CapCut'ta ekler).
- Görseli anlatılanla birebir eşleştir; ironik eşleşmelerden kaçın (ör. "dinleme yaşım" derken yaşlı sanatçı görünmesin).
- Logo: daha büyük (≈860 px), gölgeli, eli/imleci kapatmayacak yükseklikte, ~3 sn.
- Kişi (ör. direktör): siyah-beyaz sticker, pop sesiyle; isim cümlesi bitene + 2 sn kalır.

## 8. Ses efektleri (Aysun CapCut'ta kendisi ekler — videoya GÖMÜLMEZ)
- **Başlık sesi (revize 5):** derin vuruş Aysun'un sesine karıştı, beğenilmedi → **sesinin frekansından ayrışan, tiz, vurgulu ama kibar** bir ses; 6 alternatif demo videoyla gönderildi; **Aysun 2'yi seçti: daktilo zili** (metalik çan + küçük mekanik tık, `sfx/opt/2_daktilo_zili_lv.wav`, loudnorm sonrası karıştırılır). Eski (revize 4): kısa yükselen hava (swoosh) + yumuşak derin vuruş (0,6 sn, vuruş 0,21 sn'de, başlık girişiyle senkron) — dikkat çekici ama cool.
- Video 03 revize 2–3: rüzgâr/whoosh, kart tıkları, pop'lar vb. **Aysun CapCut'ta kendisi koyar**; ama revize 3'te istendiği için **başlık tık sesi ve ana soru whoosh/pop'u videoya gömülür.**
- **Ses efektleri (monotonluğu kırmak için 3–4 yerde, abartısız):** telefon ahizesi (bant geçiren 480–3200 Hz + hafif doygunluk) — varsayımsal müşteri/ikinci kişi sorusu ("Müşterinizin olumsuz yorumunu kendi reklamınıza koyar mıydınız?"); hayal (yankı/reverb kuyruğu) — hayal ettiren cümle ("Belki de … yan masanızda oturuyordur"); radyo (280–4800 Hz, hafif bit-crush) — kendine sorulan retorik soru ("Peki ürün geliştirme süreçlerimizde?"). Zamanla açılan filtrelerle (`enable=between(t,…)`) render zincirinde uygulanır; kulak onayı Aysun'dan.
- Benden istenen: **kalan efektler için yerleşim listesi** (saniye + ses türü + neden): kart/klip girişleri (tık), grafik rakamı (pop/ding), "çok ilginç değil mi?", sonuç cümlesine giriş.
- Eski not: benim ürettiğim klavye sesleri beğenilmedi.
- Müzik gömülmez.

## 9. Kalite kontrol (her render sonrası ZORUNLU, Aysun'a göndermeden önce)
1. Finali whisper ile yazıya dök: **tekrar eden cümle, olasılığı < 0,6 kelime (takılma/yutma/bozuk kesim), anlamsız kelime** listesini çıkar ve düzelt.
2. Sessizlik taraması: 0,4 sn'den uzun boşluk varsa (bilinçli giriş hareketi ve G8 durağı hariç) kes.
3. Parça başlarında önceki kelimenin kuyruğu, sonlarında kırpık hece var mı kontrol et (enerji/spektrum).
4. Kritik karelerden kontak sayfası: görsel yüzü kapatıyor mu, logo okunuyor mu, altyazı çakışıyor mu.
5. Süre: anlam önce gelir; Reels sınırı (3 dk) aşılmaz.
6. **Tekrar avı (whisper tekrarları yutar!):** her parçayı ses enerjisine göre "patlamalara" böl ve her patlamayı ayrı yazıya dök (`burst.py`). Kelime zamanlarında cümle ortasında 0,8 sn+ boşluk = gizli tekrar ("Apple Music … Apple Music bile", "Slow… slow content", "300 bin… üç yüz bin… 300 binden"). Parça içi tekrarları başlangıcı ileri alarak/delik açarak sil. Bir parçanın son kelimesi ile sonrakinin ilk kelimesi aynı mı, onu da kontrol et ("eski | eski sarı").
7. **Uzatılmış ses:** "şu anda"daki gibi uzatılmış ünsüz (n, m) spektrumda ≥ 0,15 sn sabit düşük merkezli bölge olarak görünür; ortasından ~0,09 sn kes.
8. **Bakış (aşağı + YANA):** finalin tamamını 10 fps tara (`gscan2.py`/`gq.py`): aşağı (down > 0,72, göz kırpma hariç) **ve yana kayma** (göz yatay > 0,4 ya da baş yaw sıçraması). Cümle sonunda başını eğip notlara bakma (Aysun 0:50'de yakaladı) → son 0,25 sn'yi son temiz karede dondur (`vhold`). Cümle başında göz kayması (1:04) → aynı cümlenin başka take'inden kelime sınırında birleştir.
9. **Oturuş sürekliliği:** aynı cümlenin parçaları arasında geriye yaslanma/çerçevede küçülme olmasın; aday take'leri kontak sayfasında yan yana karşılaştır, önceki parçayla aynı oturuşta olanı seç.
10. **Delik/birleştirme sonrası her değişen parçayı tek başına yazıya dök:** delik kelime sonunu yutmuş mu ("hesabında" → "hesabım" çıktı; delik "-da"dan sonra başlamalı).
11. **Anlam bütünlüğü (revize 3: "kesmeler sonrası ne anlattığımı ben bile anlamadım"):** her madde = başlık → bağlam/kurulum cümlesi → örnek/veri → **sonuç/köprü cümlesi**. Kısaltmak için açıklama ve köprü cümleleri ("Bu ne demek?", "Yani…", "Peki ürün geliştirmede?", "Ancak son bir yılda…") ATILMAZ; süre gerekirse hızla ve sessizlik kesimiyle kazanılır. Finalin dökümünü madde madde oku: bir önceki cümleyi bilmeyen biri bağlantıyı kurabiliyor mu?
12. **Göz devirme:** 10 fps taramada yukarı bakış (eyeLookUp > 0,45, göz kırpma hariç) ara; varsa kes ya da başka take kullan.
13. **Diksiyon:** açık/kapalı e gibi şüpheli kelimede tüm take'lerin F1 formantını ölç (praat/parselmouth; düşük F1 = kapalı e) ve vurgu için perde aralığını karşılaştır; en temizini seç.
14b. **Güvenli alan:** `safeqa.py` çıktısı boş olmalı (bkz. §6 GÜVENLİ ALAN). Yayından sonra fark edilen taşma geri alınamaz.
14. `pieces.py` yalnızca EKSİK parça dosyalarını render eder: plan değişince (take, delik, hız, yakınlaşma) ilgili `u_*.mov` dosyalarını sil, yoksa eski parça kurguda kalır.
Aysun'a yalnızca bu kontrolden geçmiş versiyon gönderilir; şüpheli noktalar (ör. whisper'ın emin olamadığı bir kelime) mesajda saniyesiyle belirtilir.

## 10. Teslim
- **ZORUNLU son kontrol: ses akışı video kadar uzun mu ve son kelime duyuluyor mu?** (`ffprobe` ile audio/video süresi + son 5 sn enerji zarfı ham ses ile karşılaştırılır). Video 03'te loudnorm sonrası amix, loudnorm'un 3 sn'lik tamponunu kesti; son cümle ("başka markaların…") kayboldu ve Aysun fark etti. Çözüm: loudnorm'dan önce `apad=pad_dur=4`, sonra `atrim` ile video süresine kes.
- Son teslim ("yüksek hali"): CRF 12, 1080×1920, 30 fps, AAC 192k, −14 LUFS (Video 03: ≈650 MB, 2:59).
- Önizleme: 1080x1920, crf 24 (~50 MB) → onay → **final: 1080x1920, 30 fps, H.264 crf 18, AAC 192k, faststart.**
- İstenirse efektsiz kopya (yalnız ses) + efekt saniye listesi (CapCut için).
- Render uzun sürer: arka planda çalıştır, Aysun beklerken yazışmaya devam et; toplu revize isterse render'ı durdur, ayarları işle, tek seferde çıkar.

## 11. Kapak (Spotify videosunda 4 turda netleşti)
- **Kare:** Videodaki karelerden değil, **tüm ham çekimlerden** seçilir. `scripts/kapak_kare_tara.py` (YuNet yüz algılama) ile yüzü kameraya dönük, ağzı düz (yamuk değil), net (bulanık/geçiş karesi değil) anlar elenir. Yaslanmış, enerjik, "cool" duran anlar tercih edilir. Aysun'a 5–7 aday kare sunulur ve seçimi ona bırakılır. Kreskendo/geçiş (crossfade) anına denk gelen kare kullanılmaz; ±0,2 sn içindeki net kare alınır. **Ağız "düzgün" olmalı (Aysun, Part 2 kapak):** konuşma ortasında yakalanmış, dudakları aralık, kelime söylerken şekil almış kareler sunulmaz; dudaklar kapalı/sakin ya da hafif gülümseme. Gözler açık. `scripts/kapak_kare_tara_mp.py` (mediapipe yüz + el: dudak aralığı, jawOpen, göz kırpma, el yüksekliği) ile tara, sonra yüz kırpımlarını büyük boyutta göz ile kontrol et.
- **Yazı:** Inter Display Bold, **küçük harf** (BÜYÜK HARF İSTEMİYOR), sıkı harf aralığı (−0.045) ve sıkı satır aralığı (0.92). Grace Andrews kapakları referans. Serif, el yazısı, Montserrat ve italik **reddedildi**.
- **Renk:** Yazı beyaz. Turuncu (#E85D2A) yalnızca tek kelime grubunda (ör. "Bir reklamı"). Turuncu çizgi ya da süs eklenmez.
- **Başlık:** Aysun verir. Kısa, merak uyandıran, rakam varsa rakamlı (ör. "Bir reklamı / 630 milyon kişi, / gönüllü paylaştı.").
- **Logo:** Gerçek logo dosyası **beyaz tek renk**, küçük (≈250 px), yazının hemen üstünde etiket gibi.
- **Yerleşim:** Yazı yüze binmez. Yaslanmış karelerde çenenin altına, yakın çekimlerde başın üstüne yerleşir. Profil ızgarasındaki 3:4 kırpımda (y 240–1680) kesilmez. Her kare için ortalı ve sola yaslı versiyon verilir; Claude'un önerisi sola yaslı.
- **Yüz rötuşu (Aysun, Part 2 kapak: "yüzümü hafif düzelt"):** kapak karesine `scripts/kapak_yuz_rotus.py` uygulanır — yalnız yüz (göz, kaş, dudak hariç), doku korunarak yumuşatma (%55, gözenek %45 geri), göz altı +%7 aydınlatma, parlama azaltma. Önce/sonra yakın çekimi kontrol edilir; plastik görünüm yok.
- **Görüntü:** Pozlama hafif kısılır (×0.9). Yalnızca yazının arkası yumuşakça karartılır. Videodaki renk ayarı ve rötuş uygulanmış kare kullanılır.
- **Teslim:** 1080x1920 JPG (kalite 95). Ayrıca karşılaştırma önizlemesi ve 3:4 ızgara önizlemesi. Kod: `scripts/kapak.py`.

## 12. Pipeline (referans scriptler, `.claude/skills/video-kurgu/scripts/`)
`tr_one.py` (yazıya döküm) → parça listesi `pieces.json` [dosya, başlangıç, bitiş, etiket(hook/radioA/radioQ/end/o1), kazanç dB, hız, mikro-kesimler] → `pieces_spot.py` (parça render: renk, ses, hız, yakınlaşma, senkron, birleştirme) → `retouch.py` → `build_spot.py` (altyazı ASS, daktilo, olay zamanları, SFX listesi) → `render_spot.py` (G efektleri, tık imleci, SFX karışımı, ses zinciri, loudnorm) → QA.
