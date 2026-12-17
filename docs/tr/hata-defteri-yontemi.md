# Hata defteri — yöntem

> Bu belge [`docs/mistake-log-method.md`](../mistake-log-method.md)'nin Türkçe çevirisidir; çelişkide İngilizce sürüm
> esastır.

Hata defterinin (`mistake-log.md`) nasıl tutulduğu. Bu belge oturuma yüklenmez; her oturum yüklenen metin kısa kalsın
diye defterin kendisi bu kuralların yalnız kısa bir özetini taşır.

## Neden ayrı bir defter

`CLAUDE.md`'ye her yanlıştan sonra bir cümle eklemek kısa sürede işe yaramaz hâle gelir: dosya şişer, kurallar
birbirini tekrar eder, "dikkatli ol" türü cümleler hiçbir şeyi değiştirmez. Defter bunu dört kuralla önler:

1. **Her madde kural + kontroldür.** Kontrol, yapılıp yapılmadığı görülebilen somut bir adımdır ("`grep` ile göster",
   "şu sorguyu çalıştır", "şunu sor"). "Dikkatli ol" kontrol değildir.
2. **Kısa tutulur.** Defter her oturumun başında yüklenir (`CLAUDE.md`'den `@docs/mistake-log.md`). Maddelerin
   hikâyesi — tarih, iş, ne oldu, kim buldu — ayrı bir kaynak dosyasında durur; o dosya oturum başında okunmaz.
3. **Yeni madde açmadan önce birleştirilir.** Tekrar edebilecek yeni bir hata önce var olan maddelerle karşılaştırılır:
   birine giriyorsa o maddenin kontrolü güçlendirilir; girmiyorsa tek kural + tek kontrol olarak eklenir. Bir kerelik
   talihsizlik eklenmez.
4. **Desenle yakalanabilen hata deftere değil hook'a girer;** adımları belli iş skill'e. Defter yalnız muhakeme
   gerektiren hatalar içindir.

Ayda bir geliştiriciyle gözden geçirilir; işe yaramadığı görülen madde silinir. Madde numaraları değişmez (başka
belgeler numarayla atıf yapar), birleştirilen maddeler köşeli parantezde eski numaralarını taşır. Yapay zekâ bir
maddeyi silmeyi ya da kontrolünü gevşetmeyi yalnız **önerir**; karar aylık gözden geçirmede geliştiricinindir. Ölçümle
yanlışlığı gösterilen bir kontrol aynı turda düzeltilir ve geliştiriciye ayrıca bildirilir.

## Madde şablonu

```
**[n] <Kural: tek cümle, emir kipi.>** <Gerekirse bir-iki cümle gerekçe.>
*Kontrol:* <yapılıp yapılmadığı görülebilen adım(lar)>.
```

## Başlangıç maddeleri

`mistake-log.md`'deki maddeler eski bir Delphi + veritabanı projesinde aylar içinde biriken defterin projeye özgü
olmayan kısmıdır. Kendi defterinize alırken projenizin adlarıyla somutlaştırın.

17 numara kullanılmıyor: iki tuzağını (iç içe `{ }` yorumu, anonim metotta E2555) derleme denetimi yakalar; ikisi
`delphi-tuzaklari.md` §26'da anlatılıyor.
