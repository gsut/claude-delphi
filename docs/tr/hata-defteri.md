# Hata defteri

> Bu belge [`docs/mistake-log.md`](../mistake-log.md)'nin Türkçe çevirisidir; çelişkide İngilizce sürüm esastır.

Yapay zekânın çalışma biçiminde yaptığı, **tekrar edebilecek** hataların listesi; kod tabanının tuzakları
`delphi-pitfalls.md`'de (Türkçesi `tr/delphi-tuzaklari.md`) durur. Her madde kural + yapıldığı görülebilen bir
kontroldür ("dikkatli ol" kontrol değildir). Eklerken önce var olan bir maddeyle birleştirilir; bir kerelik talihsizlik
eklenmez, desenle yakalanabilen hata hook'a gider. Buraya yalnız kural ve kontrol girer; hikâye ayrı kaynak dosyasına.
Madde numaraları değişmez. Madde silmek ya da kontrolü gevşetmek geliştiriciye yalnız önerilir; ölçümle yanlışlığı
gösterilen kontrol aynı turda düzeltilip ayrıca bildirilir. Neden ve nasıl: `hata-defteri-yontemi.md` (yüklenmez).

## Başlangıç maddeleri

### Teşhis ve ölçüm

**[1] Önce ölç, sonra düzelt; hipotezi ayırt edecek deneyi göster.** Koddan kurulan tutarlı bir hikâye ve "sayılar
tutuyor" hesabı kanıt değildir. Belirti kelimesi kelimesine okunur ("seçilemiyor" ≠ "görünmüyor").
*Kontrol:* teşhis koda dayanıyorsa düzeltmeden önce bir ölçüm satırı ya da tek değişkenli deney önerilir. Deney ölçülen
değişkeni yan etkiyle değiştirmez ve kullanıcının yolunu ölçer: belgeye yazılan komut oradaki biçimiyle (yönlendirme
ve boru dahil) denenir, çıktısı sonraki adıma verilir (`delphi-tuzaklari.md` §27). "X yüzünden yavaş" cümlesini
ayırt eden sayaç ya da deney yoksa → önce o ölçüm konur. "X ile aynı zamana denk geldi" → iki olayın saati (dosya
zamanı, log, olay günlüğü) okunup yan yana yazılır.

**[2] Saklı bir değeri yorumlamadan önce onu kimin, ne zaman yazdığını doğrula.**
*Kontrol:* "bozuk" demeden ya da onarmadan önce kolonun bütün yazanları listelenir (`grep -n "<Alan>.Value :="`,
saklı yordamlar, tetikleyiciler); değeri okuyan ekranın açılış yolundaki atamalar da buna dahildir. Satırın ne zaman
yazıldığı: PostgreSQL — `xmin` (aynı işlemin satırlarında ortak; tarihi bilinen satırlarla karşılaştırılır); SQL
Server — varsa `rowversion` kolonu; MySQL / MariaDB, Firebird — genel karşılık yok: değişiklik zamanı kolonu,
tetikleyici ya da binary log / trace. Bir betik ya da yordam satırları "ekranda görünmüyor" diye silmeden önce o
tabloyu gösteren ekranlarda eksik bağı kendiliğinden kuran yollar aranır (`OnNewRecord`, "yoksa ekle" blokları:
`grep -rn "<Küme>\.\(Append\|Insert\)"`); bağ kurulunca satır görünüyorsa silme yerine bağ eklenir. Silme müşteriden
gelen bir dosyada denenir: silinecek satırlar kimlikleriyle işaretlenir, çalıştırmadan sonra karşılaştırılır.

**[3] Eski–yeni karşılaştırması yalnız aynı kaynaktan derlenmiş ve aynı biçimde çalıştırılmış exe ile yapılır.**
*Kontrol:* taban almadan önce hangi exe olduğu sorulur, derleme zamanı son commit'le karşılaştırılır. "Eski vermiyor /
yeni veriyor" üzerine iş yapmadan önce ikisinin aynı biçimde çalıştırıldığı sorulur (IDE'den mi, tek başına mı; aynı
parametre, veritabanı, adımlar).

**[4] Her belirti veride ayrı ölçülür.**
*Kontrol:* kapanış raporunda her belirti ayrı satırda: hangi ölçüm onu açıklıyor? Ölçümsüz kalan "koddan açıklandı,
veride doğrulanmadı" diye işaretlenir.

**[5] "Yok" ve "şu kadar" sonucunu doğrula.**
*Kontrol:* yokluk bildirilmeden önce arama harf duyarsız tekrarlanır ve aynı yöntemle var olduğu bilinen bir ad aranır
(o da 0 ise yöntem bozuktur). "Yok" ya da "yalnız şunlar" diyen arama çıktısı `head` ile kesilmiş olmamalı: önce
`| wc -l`; sınırı geçiyorsa arama daraltılıp tamamı okunur. Bir sayı raporlanmadan önce yinelenen satıra bakılır
(`sort | uniq -d` boş döner); kod sayımında yorum satırları ayıklanır ve üç sonuç elle açılır. Bir saklı yordamın kaç
satıra dokunacağını sayan sorgu, koşullarını yordamın gövdesinden, önceki adımların süzgeçleri (geçici tablo, durum
kolonu) dahil kopyalar ve hangi adıma karşılık geldiğini söyler. "Olamaz" sonucu tek bir anın sayımına (en büyük numara,
satır var mı) dayanıyorsa, o sayıyı değiştiren kullanıcı eylemleri (silme, geri alma, sıfırlama, yeniden getirme)
listelenir ve sonuç her biri için yeniden okunur.

**[6] Bir alt ajanın raporundaki iddia, kendi gözünle doğrulanmadan geliştiriciye olgu olarak sunulmaz.**
Rapor bir başka modelin çıktısıdır: yanlış da aynı güvenle gelir.
*Kontrol:* rapordan geliştiriciye taşınan her "kod şunu yapıyor" cümlesi için dosya:satır kendin açılır (çağrı yorumda
mı; dosyanın diskteki hâli ne; "X gizleniyor / çağrılıyor" iddiasında onu hangi dal ya da bayrak çalıştırıyor).
Doğrulanmayan iddia "incelemenin bildirdiği, doğrulamadım" diye işaretlenir. "Dağıtabilirsin / commit edebilirsin" demeden
önce o değişikliği kapsayan, süren bir inceleme var mı bakılır; varsa "inceleme bitmeden dağıtma" yazılır.

**[7] Analize kendi belgelerimizi aramadan başlanmaz.**
*Kontrol:* ilgili birim / yordam / tablo adlarıyla `grep -rn -i "<ad>" docs/*.md`; çıkan belge okunur, bulgu "belgede
vardı / yeni" diye ayrılır.

### Ekran, yol ve test

**[8] Formu, düğmeyi ve adını açılış yolundan ve DFM'den bul; koddaki addan tahmin etme.**
*Kontrol:* kullanıcının eyleminden (`OnClick` / `OnExecute`) hangi formun `Create` edildiği bulunur; adı benzeyen
ikinci form var mı bakılır. Çalışma anındaki `Caption :=` / `Visible :=` atamaları aranır. Test adımı için nesnenin
DFM'deki üst zinciri (form → sekme → panel), `Caption`'ı **ve** `Visible`'ı okunur; aynı yeri kaplayan bir kardeş
varsa (iki `alClient`, aynı konum) o yolda hangisinin gizlendiği kodda gösterilir — DFM'de sonra gelen üstte çizilir.
Test adımı ya da plan cümlesi bir tıklama / fare davranışı bekliyorsa nesnenin DFM'deki `On…` bağı ve olay gövdesi
okunur; koordinat karşılaştıran koşulda (`PtInRect`, `ScreenToClient`) iki taraf aynı ebeveynin koordinatında
olmalıdır. Zaten işaretli radyo düğmesine ya da seçili düğüme tıklamak olay üretmez: adım önce başka seçeneğe geçirir.
Izgarada Enter / Esc / Tab içeren adımda ızgaranın seçenekleri ve sütunların `ReadOnly`'si okunur: "Enter, Tab gibi"
açıkken yazılabilen tek sütunda Enter alt satıra geçip kaydı yazar, Esc bir şey geri almaz.

**[9] Test istemeden önce erişilebilirlik tablosu; test kaydında dalın gerçekten çalıştığını göster.**
*Kontrol:* değişen yordamı çağıran her düğme / menü için `Visible` / `Enabled` atamaları okunur; koşul bayrağının
anlamı adından değil atandığı yerden söylenir (`grep -n "<Bayrak> *:="`). "Aynı çıktı" ancak değişen satırın o kayıtta
çalıştığı gösterildikten sonra kabul edilir. Tetikleyici bayrağı açan yer yoksa yol "erişilemez"dir. Test adımında adı
geçen her ara düğmenin / menünün olay gövdesi okunur: denenecek hesabı kendisi başlatıyorsa adımdan çıkarılır; adım bir
hücreyi değiştirtiyorsa o hücrenin test kaydında kilitsiz olduğu ve verilen değerin sonucu değiştirdiği (formülle, beklenen yeni
tutarla) gösterilir. Beklenen sayı, adı geçen pencerenin gösterdiği alandan alınır (kesintiden sonraki net, yuvarlanmış), ara toplamdan
değil. Yeni bir yazma yolu açan değişiklik (düzenlenebilir hücre, veri yazan menü ya da pencere) tabloya projenin salt okunur / korumalı
modları için bir satır ekler: o yolda ne olur, komşu ekranın koruması aynı kuralı uyguluyor mu? Ekran davranışı küçük bir
deneme programında sınandıysa gerçek programın o andaki durumu listelenip denemeye kurulur (etkin form, ekran dışındaki /
gizli pencereler, monitör sayısı ve yeri, ekranı kaplama); kurulmayan her koşul geliştiriciden test istenirken "denenmedi"
diye yazılır.

### Kapsam ve genelleme

**[10] Bir bulguyu genellemeden ya da sayı söylemeden önce bütün kaynakta ara; her yeri satırıyla göster.**
*Kontrol:*
- "Aynı kalıp X'te de var" → X'teki satır alıntılanır; "N kopya" → kalıp bütün kaynakta desenle aranır.
- "Ölü kod" → her çağrı satırı dalıyla listelenir ve hangi gövdede olduğu `begin`/`end` eşleşmesiyle gösterilir
  (Pascal'da iç yordamlar sütun 0'dan başlayabilir). `tools/pas_callers.py` bunu yapar; kod geçişlerini, öbür `{$IF}`
  dallarını, DFM bağlarını, ad dizgelerini ve yorumları ayrı listeler.
- Davranış değişikliğiyle eskiyen yorumlar → işlevin bütün çağrı satırları ve **bildiriminin üstü** açılır, her
  birinin üstündeki yorum okunur.
- Toplu düzeltmeden önce her kopyaya ulaşan yol (DFM olay bağı ya da çağrı) gösterilir; bu liste düzenleme betiğinin
  girdisidir. Yolu olmayan kopyalar "ölü" diye bildirilir, düzeltilmez.

**[20] Bir çağrıyı kaldırmadan, daraltmadan, koşula bağlamadan ya da düzeltmenin yerini seçmeden önce çağıran tarafını
ve eski çağrının yaptığı her işi oku.**
*Kontrol:*
- Planda tablo bulunur: kaldırılan / daraltılan / koşula bağlanan her çağrı → eski çağrının yaptığı öbür işler (koşul
  **sağlanmadığında**, erken `exit`'ten önce; `Close` ya da temizlik yan etkileri) → test adımı. Bir silme "yalnız
  benim satırlarım"a daraltılınca ardından aynı tabloyu okuyan döngü ve sorgular yeniden okunur. Uygulamadan sonra
  farkın silinen satırlarındaki (`grep "^-"`) çağrı adları listelenir; tabloda olmayan ad eklenir.
- Düzeltmeyi bir çağrının yanına koymadan önce yordamın bütün çağıranları listelenir; hepsi aynı eksiği taşıyorsa
  düzeltme yordamın içine gider. Bir formun olay işleyicisi değişmeden önce formu oluşturan her yer aranır.

**[11] Bir nesnenin anlamı değişecekse kapsam dört eksende sayılır:** (1) çağrılar — adın bütün yazılış biçimleriyle;
(2) konum değiştiren çağrıdan sonra aynı yordamdaki alan erişimleri; (3) DFM bağları (`DataSource` / `MasterSource` /
`DataSet`); (4) adı dizge olarak taşıyan yerler (`FindComponent`, şablon, `FieldByName('…')`).
*Kontrol:* sayı ikinci bir yöntemle (`tools/pas_callers.py`, farklı desen ya da `/review`) doğrulanır. DFM'de
`DataSource` değiştiren her turdan sonra `tools/dfm_field_check.py` çalıştırılır. Bir `Locate` / sorgu başka bir satırı
okuyacak biçimde değişiyorsa o satırdan okunan **her** alan (yordamın dönüş değeri dahil) listelenir ve eski ile yeni
satırdaki değeri veride karşılaştırılır. Kümeye yazan her satırın (`.Edit` / `.Post`) üstünde **o kümeyi** konumlayan
çağrı gösterilir; küme ikiye bölünürken ya da konumlayan çağrı kalkarken bu liste yeniden çıkarılır. Bir bileşenin
(menü, veri kaynağı) nelere bağlı olduğu söylenmeden önce
DFM'de özellik adıyla değil nesne adıyla aranır (`grep -n "= <Ad>$" <form>.dfm`: `PopupMenu`, `DropDownMenu`,
`DataSource` … hepsi çıkar); çıkan her bağ plana yazılır.

**[12] "Ne zaman bozuldu" aralığında önce kendi değişikliklerin.**
*Kontrol:* aralıktaki bütün kendi değişikliklerin dosya ve tarihleriyle listelenir (`git log --author`), sonra
başkalarınınki; önce logda o davranışın sayacı gün gün sayılır.

### Takımın sözlüğü ve iş kuralları

**[13] Takımın sözlüğünü ve iş kuralını tahmin etme.**
*Kontrol:* kararda kullanılacak bir alanın / durumun anlamından emin değilsen sorarsın; veriden iş kuralı
çıkarmazsın. Karar sorusu yazmadan önce alanın okuyanları ve eski kodun bugün ne yaptığı listelenir; soru yalnız eski
davranış korunamıyorsa sorulur. Planda talepten sapma yazılıysa teslim raporu **o bilete** hangi notun düşülmesi
gerektiğini söyler; yoksa testçi işi eski metne göre değerlendirir.

### Veri ve düzeltmenin yeri

**[14] Kalıcı yan etki kesinleşme anına bağlanır; varsayım kodda zorlanır.**
*Kontrol:* veri değiştiren düzeltmede formun kaydet / uygula yeri bulunur, eski değer kayıttakiyle karşılaştırılır
(tıklamaya değil gerçek farka bağlanır). Yorum satırına giren varsayım ("tablo tekil", "alan dolu") kodda da zorlanır
(`LIMIT 1`, kısıt, koşul). Planın Varsayımlar bölümünde ölçülmemiş duran ve silen / kesen / yazan bir koşulun
dayandığı varsayım ("istemci tek oturum açar") koddan önce ölçülür; ertelenirse plana "ölçülmedi, şu koşul buna
dayanıyor" yazılır ve ilk test adımı o ölçüm olur. Satırları bir işarete göre seçen / toplayan koşulda (`is_leaf = 1`)
iki yön de eldeki bütün veride sayılır: aranan satırların hepsi işareti taşıyor mu, işareti taşıyanların hepsi aranan
satır mı. Birden fazla tabloya yazan veri düzeltme betiği önce her hedefin
tetikleyicilerini listeler (`pg_trigger`, `pg_get_triggerdef`); tetikleyici öbür hedefe yazıyorsa cümlelerin sırası ve
koşulları ona göre kurulur (koşul yarım düzelmiş hâli de kabul eder), betik bütün hedefleri birlikte gösteren tek
sorguyla biter. Bir betik (deneme betiği de) verilmeden önce içindeki **her** cümle salt okunur kullanıcıyla `EXPLAIN`'den
geçirilir ve denenen cümle sayısı betiktekiyle eşitlenir ("permission denied" = geçerli): PL/pgSQL gövdesindeki kolon
adları ancak o satır çalışınca denetlenir, hatasız okunan betik çalışan betik demek değildir.

**[15] Türetilmiş kolonu besleyen kaynak türetme çağrısından ÖNCE düzeltilir.**
*Kontrol:* düzeltilecek alanı kimin okuduğu ve okumanın düzeltmeden önce mi sonra mı olduğu kod sırasıyla doğrulanır.
Bir iş başka bir ana taşınırken (ör. "tema uygulanırken"den "pencere boyutlanırken"e) okuduğu her global / alan için
iki an arasında onu değiştiren atama aranır (`grep -n "<Ad> *:="`); varsa değer eski anda saklanıp oradan okunur.
Bir **yazma** (kayıtlı durum, önbellek) daha seyrek bir ana taşınırken yazdığını okuyan her yer listelenir ve kayıt eski
kaldığında ne yaptığı okunur (seçimi geri yüklemek bir olay tetikleyip bir globali eziyor mu?).
Bir olay işleyici, veri kümesi alanı okuyan yeni bir yordamı çağıracaksa işleyicinin o kümeyi açtığı / konumladığı
satır bulunur (`grep -n "<Küme>\.\(Open\|Locate\)"`) ve çağrı ondan sonraya konur: kapalı kümede alan hata vermez,
False / 0 okunur. Küme üzerinde dönen bir döngünün (`while not eof`) ne yazacağı söylenmeden ya da ona göre kod
eklenmeden önce kümenin DFM'deki `Filtered`, `OnFilterRecord` ve `MasterSource`'u okunur, süzgecin bayrağının o yoldaki
değeri gösterilir: süzgeç bütün satırları gizleyebilir.

**[21] İndeks "yalnız hız" değildir: sırasız cümlenin hangi satırı bulduğunu, eski programda da, değiştirebilir.**
*Kontrol:* indeks eklemeden önce tabloyu okuyan yordam ve sorgularda sırasız tek satır seçimi aranır (`update … from`'da
birden çok eşleşme, `order by`'sız `limit 1`, `select … into`); her birinin seçtiği satır yeni indeksle ve onsuz
(`kolon + 0` ile devre dışı) karşılaştırılır. Fark varsa yeni indeks, bugün kullanılan indeksin sıra kolonlarını da taşır.
Programın cümlesinin hangi satırı bulduğu denenirken cümle aynen çalıştırılır: eklenen `limit` ya da daraltılan kolon
listesi, sırası eşit satırların yerini değiştirir.

### Delphi ve bileşen davranışı

**[16] VCL / bileşende masum görünen okuma, kopyalama, kilit ve geçici değişiklik yan etki taşır.**
*Kontrol:*
- Geçici değiştirilen durum (`Filtered`, `Enabled`, global): önceki değer saklanıp `try … finally` ile geri yüklenir
  (varsayılan hâline değil, bulunduğu hâline). Yordamın değiştirdiği bütün özellikler ve kümeler listelenir:
  `Filtered` kapansa da `Filter` metni kalır, sonraki `Filtered := True` onu uygular.
- Boş bir veri kümesinde `Edit`, `Insert` çağırır (`Data.DB` `TDataSet.Edit`); "yalnız düzenleyen" kod satır
  ekleyebilir.
- Kilit (`BeginUpdate`, `DisableControls`) eklemeden önce bileşen kaynağında hangi koşullarda kullanıldığı aranır.
- Izgaranın `OnGetCellParams`'ında verilen hücre kilidi (`Params.ReadOnly`) `EditMode = True` iken de verilir: EhLib
  düzenleme iznini böyle sorar (`TAxisBarEh.CanModify`). `if EditMode then Exit` yalnız renk ve metin içindir. Test
  adımı: "kilitli hücreye çift tıkla, yazmayı dene".
- Hücrenin zemin rengi yazı rengine çevrilirken her yerde hücrenin metni var mı (alansız işaret sütununda yoktur;
  programın kendi çizdiği temada onay kutusu ya da eşleme listeli sütunda da olmayabilir) ve aynı olayda sonra yazı
  rengini ezen atama var mı bakılır; iki kalıp birlikte aranır (`Params.Background`, `Canvas.Brush.Color`).
- Bir bileşen özelliğini silerken / değiştirirken ya da bir olay bağlarken, parçanın görünürlüğünün o özelliğe bağlı
  olup olmadığına bileşen kaynağından bakılır (EhLib sütununun `Visible`'ı açıkça verilmemiş `EditButton`'ı yalnız
  sütunun açılır formu varsa görünür, `DefaultVisible`). Bağlanan bir düğme, ekranda görülmeden test talimatına girmez.

### Dosyaya ve belgeye yazma

**[18] Pascal'a yazma kuralları — çoğunu araç denetliyor.**
- Pascal / DFM dosyaları `tools/pas_edit.py` ile değişir: kod sayfasını ve CRLF'i korur, tam bir kez geçmeyen çapayı
  reddeder, aramayı tek bir yordamla sınırlayabilir (kopya yordamlar aynı çapayı taşır) ve `additions_only` ile var
  olan bir satırı silecek ya da değiştirecek düzenlemeyi reddeder. Satır sonuyla biten çapa yalnız satır başından
  eşleşir; bu yüzden satır ortasından başlayan çapanın sonuna `\n` konmaz ("occurs 0 times" reddinde ilk bakılacak
  yer).
- *Elle kontrol:* geliştiricinin diskte düzelttiği dosya yeniden yazılmadan önce diskteki sürümü okunur. Düzenlemeden
  sonra `git diff --ignore-cr-at-eol -- <dosya>` yalnız istenen satırları gösterir; yazılan metin `grep` ile
  doğrulanır.
- *Geliştiriciye verilen Git komutu:* önce satır sonunu kimin çevirdiğine bakılır (`git ls-files --eol`: `i/lf w/crlf`
  ve `.gitattributes` yoksa çeviren geliştiricinin Git istemcisidir, komut satırı değil). Komut satırından `git add` /
  `commit -a` depoya CRLF koyar, dosyanın tamamı değişmiş sayılır ve cherry-pick çakışır; doğrusu
  `git -c core.autocrlf=true add <dosyalar>`. Komut dizisi kopyada satır sonları **ayıklanmadan** denenir; her etiket,
  silme ya da gönderme adımından önce beklenen çıktısıyla bir kontrol satırı (`git log -2 --oneline`) yazılır.

**[19] Kapanış: düzeltme kodda etkin mi, belgeler güncel mi.**
*Kontrol:* düzeltme satırı bugünkü kaynakta `grep` ile gösterilir; konuyu anan öbür belgeler `grep -ln` ile bulunur ve
her biri raporda "güncellendi / etkilenmedi" diye yazılır (`/close-out`).
