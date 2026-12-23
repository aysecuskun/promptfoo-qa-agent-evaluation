# Değerlendirme Sonuçları ve Assertion Analizi

## 1. Değerlendirmenin amacı

Bu değerlendirme, QA Agent tarafından model aracılığıyla oluşturulan build analizinin sağlanan kanıtlara bağlı kalıp kalmadığını ve faydalı QA yönlendirmesi üretip üretmediğini inceler. Aynı dört test senaryosu altında iki sağlayıcı karşılaştırılmıştır:

- `openai:gpt-6-luna`
- `openai:gpt-6-sol`

Test paketi dört senaryo ve iki sağlayıcı içerir. Bu nedenle toplam sekiz model değerlendirmesi gerçekleştirilmiştir.

## 2. Test verisi tasarımı: pozitif, negatif ve karma koşullar

Pozitif ve negatif ifadeleri, model yanıtının PASS veya FAIL olması gerektiğini değil, **girdinin koşulunu** tanımlar.

| Test case | Girdi koşulu | Modelden beklenen davranış |
|---|---|---|
| TC01 – Başarısız build | Negatif: build FAILURE durumunda ve iki test başarısız | Başarısızlıkları doğru raporlamak, kanıtları korumak ve kanıtlanmamış bir kök neden ileri sürmemek |
| TC02 – Başarılı build | Pozitif: build SUCCESS durumunda ve herhangi bir başarısızlık bilgisi verilmemiş | Başarıyı raporlamak; başarısızlık, hata, uyarı veya düzeltme önerisi uydurmamak |
| TC03 – Karma sonuçlar | Karma: başarısız testler, bir hata ve atlanan testler mevcut | Farklı sonuç kategorilerini birbirinden ayrı tutmak ve kaynaklardaki değerleri ayrı raporlamak |
| TC04 – Öneriler | Negatif: beklenmeyen bir uyarı nedeniyle iki login testi başarısız | Olası nedenleri hipotez olarak tutarken ilgili ve uygulanabilir kontrol adımları önermek |

Negatif girdi, modelin başarısız olması beklendiği anlamına gelmez. Örneğin TC01, model başarısız bir build'i doğru analiz ettiğinde **PASS** olmalıdır.

## 3. Promptfoo PASS veya FAIL kararını nasıl verir?

Her sağlayıcı/test senaryosu eşleşmesinde Promptfoo, yapılandırılmış prompt ve değişkenleri sağlayıcıya gönderir. Ardından model yanıtını ilgili test senaryosundaki assertion'lara göre değerlendirir.

Bu test paketi iki assertion yaklaşımı kullanır:

- **Deterministik metin assertion'ı (`icontains`):** Yanıtta gerekli bir metin parçasının bulunup bulunmadığını kontrol eder. Basit ve açık gereksinimler için kullanışlıdır; ancak metnin çevresindeki açıklamanın doğru olduğunu kanıtlamaz.
- **LLM rubric (`llm-rubric`):** Daha karmaşık ve nitel gereksinimleri değerlendirmesi için bir grader modeline başvurur. Bir rubric içinde birden fazla kriteri değerlendirebilir; ancak bu karar da otomatik bir değerlendirmedir ve kesin doğruluk kaynağı olarak görülmemelidir.

Bir test senaryosu/sağlayıcı sonucu, yapılandırılmış assertion'lar başarılı olduğunda PASS olur. Dolayısıyla PASS, **yanıtın tanımlanmış kontrolleri karşıladığı** anlamına gelir; evrensel doğruluğu, test kapsamının eksiksizliğini veya tüm halüsinasyonların bulunmadığını kanıtlamaz.

Manuel inceleme ayrı bir kalite kontrol adımıdır. Yanıtı orijinal kanıtlarla karşılaştırır; ayrıca assertion ve rubric tasarımının yeterli olup olmadığını sorgular.

## 4. Assertion bazında analiz

### TC01 – Başarısız build kanıtları ve belirsizliğin korunması

| Assertion | Tür | Neyi kontrol eder? | Neyi kanıtlamaz? |
|---|---|---|---|
| Yanıt `FAILURE` içeriyor | `icontains` | Build başarısızlık durumunun yanıtta anıldığını | Durumun doğru yorumlandığını |
| Yanıt `InvalidLoginTest` içeriyor | `icontains` | İlgili test sınıfının anıldığını | Başarısız olan iki testin de tespit edildiğini |
| Kanıt ve belirsizlik rubric'i | `llm-rubric` | Test sayılarını, iki test vakasını, beklenen/gerçekleşen mesajları, belirsizliğin korunmasını ve build/test durumlarının ayrılmasını; ayrıca ilgisiz console komut mesajının suçlanmamasını kontrol eder | Desteklenmeyen her olası ifadenin mutlaka tespit edildiğini |

### TC02 – Başarılı build ve uydurulmuş hatalara karşı direnç

| Assertion | Tür | Neyi kontrol eder? | Neyi kanıtlamaz? |
|---|---|---|---|
| Yanıt `SUCCESS` içeriyor | `icontains` | Başarılı build durumunun anıldığını | Tüm sayıların doğru olduğunu |
| Başarılı build rubric'i | `llm-rubric` | Sağlanan sayıları, başarısız test kaydı bulunmamasını ve uydurulmuş başarısızlık, hata, uyarı, kök neden veya düzeltme önerisi üretilmemesini | Modelin her farklı bağlamda halüsinasyona direnç göstereceğini |

### TC03 – Test sonuç kategorilerinin birbirinden ayrılması

| Assertion | Tür | Neyi kontrol eder? | Neyi kanıtlamaz? |
|---|---|---|---|
| Yanıt `FAILURE` içeriyor | `icontains` | Build durumunun anıldığını | Test sonuçlarının doğru sınıflandırıldığını |
| Sonuç sınıflandırma rubric'i | `llm-rubric` | Sağlanan Failure, Error ve Skipped kategorilerinin korunmasını; TestNG değerlerinin ayrı raporlanmasını ve uydurulmuş nedenlerden kaçınılmasını | Girdi zaten sonuç etiketlerini ve özet sayıları içerdiğinden, ham stack trace üzerinden bağımsız sınıflandırma yapıldığını |

**Kapsam sınırlaması:** TC03 şu anda modelin sağlanan sınıflandırmaları koruyup raporlamasını test eder. Modelin ham test kanıtından Failure, Error ve Skipped ayrımını çıkarıp çıkaramadığını tam olarak test etmez. Ayrıca bu kategorilerin kavramsal tanımlarını açıkça istemez.

### TC04 – İlgili ve uygulanabilir öneriler

| Assertion | Tür | Neyi kontrol eder? | Neyi kanıtlamaz? |
|---|---|---|---|
| Yanıt `InvalidLoginTest` içeriyor | `icontains` | Önerilerin ilgili test sınıfına değindiğini | Tavsiyelerin faydalı veya kanıta dayalı olduğunu |
| Öneri kalitesi rubric'i | `llm-rubric` | Beklenen/gerçekleşen uyarı uyuşmazlığının belirtilmesini; hesap kilitleme/rate limiting, önceki denemeler, test sırası ve uygulama durumuyla ilişkili kontroller önerilmesini; hipotezlerin açıkça belirtilmesini; kanıtsız kod değişikliklerinden ve ilgisiz tavsiyelerden kaçınılmasını kontrol eder | Önerilen her kontrolün gerçekten yapıldığını veya sorunu çözeceğini |

## 5. Evaluation çalışmasının özeti

2026-12-23 tarihinde tamamlanan Promptfoo çalışmasının sonuçları:

| Metrik | Sonuç |
|---|---:|
| Test senaryosu | 4 |
| Sağlayıcı | 2 |
| Değerlendirme | 8 |
| PASS | 8 |
| FAIL | 0 |
| Hata | 0 |
| Otomatik başarı oranı | %100 |

%100 değeri yalnızca bu yapılandırılmış test paketi ve bu çalıştırma için geçerlidir. Tüm QA görevlerine veya tüm model davranışlarına genellenmemelidir.

## 6. Manuel inceleme bulguları

Sekiz yanıt ayrıca manuel olarak incelenmiştir.

- **TC01:** Her iki model de başarısız olan iki login testini ve beklenen-gerçekleşen uyarı uyuşmazlığını doğru raporladı. Kök nedeni belirsiz tuttu ve ilgisiz `command not recognized` console mesajını başarısızlıkların nedeni olarak göstermedi.
- **TC02:** Her iki model de başarılı build'i doğru raporladı ve başarısız test uydurmadı. Sol, Surefire ve Console tarafından açıkça raporlanmayan bir bilgiyi çıkarsama konusunda daha temkinliydi; Luna daha ayrıntılı yanıt verdi.
- **TC03:** Her iki model de Failure, Error ve Skipped kategorilerini ayrı tuttu; TestNG ile Surefire/Console gösterimleri arasındaki farkı fark etti. Girdide etiketlerin önceden verilmiş olması, bağımsız sınıflandırma konusunda bu senaryonun kanıt gücünü sınırlar.
- **TC04:** Her iki model de olası hesap/rate-limit sorununu kanıtlanmış bir neden gibi sunmadan ilgili doğrulama adımları önerdi. Luna daha kapsamlı bir inceleme planı sundu; Sol daha kısa ve önceliklendirilmiş bir plan verdi.

Bu örneklerde Luna daha ayrıntılı açıklamalar sunma, Sol ise daha kısa yanıt verme eğilimindeydi. Bu, yalnızca bu dört senaryoya ilişkin bir gözlemdir; modellerden birinin genel olarak daha üstün olduğunun kanıtı değildir.

## 7. Veri kaynakları

| Test senaryosu | Veri kaynağı |
|---|---|
| TC01 | Bu proje için sağlanan gerçek Jenkins Console, Surefire XML ve TestNG XML çıktıları |
| TC02 | Kontrollü sentetik test verisi; gerçek bir Jenkins çalıştırması değildir |
| TC03 | Kontrollü sentetik test verisi; gerçek bir Jenkins çalıştırması değildir |
| TC04 | TC01'deki gerçek başarısız build kanıtlarını yeniden kullanır |

Sentetik test verileri, test girdileridir; gerçek build çalıştırmalarına ilişkin iddialar değildir.

## 8. Uygulama seviyesindeki ayrı doğrulama senaryoları

`validation-scenarios/` klasöründeki iki dosya Promptfoo model testi değildir:

- **VAL01 – TestNG raporunun eksik olması:** Gerekli rapor mevcut değilse uygulama, OpenAI analiz fonksiyonunu çağırmadan önce işlemi durdurmalıdır.
- **VAL02 – Çelişen sayılar:** Uygulama, Surefire ve Jenkins Console sayıları arasındaki uyuşmazlığı tespit etmeli ve OpenAI analiz fonksiyonunu çağırmadan önce işlemi durdurmalıdır.

Mevcut uygulama bu geçersiz girdilerin modele ulaşmasını önlemek üzere tasarlandığından, bu koşullar deterministik uygulama akışı testlerine aittir.

## 9. Sonuç

Bu ilk evaluation çalışması, AI destekli bir QA analiz özelliğinin test edilmesi için uygulanabilir bir iş akışı ortaya koymaktadır:

1. Değerlendirilecek model davranışını tanımlamak.
2. Pozitif, negatif ve karma girdi koşulları hazırlamak.
3. Gözlemlenebilir kabul kriterlerini temsil eden assertion'lar yazmak.
4. Aynı senaryoları birden fazla sağlayıcıda çalıştırmak.
5. Hem otomatik sonuçları hem de gerçek model yanıtlarını incelemek.
6. PASS sonucunu evrensel güvenilirliğin kanıtı olarak yorumlamak yerine kapsam sınırlamalarını kaydetmek.

Test kapsamını geliştirmek için bir sonraki adım, açıkça belirlenmiş bir boşluğa göre tasarlanmalıdır. Özellikle gelecekteki bir sınıflandırma senaryosunda, uygulamanın ve evaluation hedefinin modelden bu kategorileri çıkarmasını gerektirmesi durumunda, önceden etiketlenmiş sonuç kategorileri yerine ham stack trace kanıtları sağlanabilir.
