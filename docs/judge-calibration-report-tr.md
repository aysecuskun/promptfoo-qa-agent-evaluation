# Judge Kalibrasyon Raporu

> **Proje:** QA Agent Evaluation with Promptfoo  
> **Rapor tarihi:** 23 Aralık 2026  
> **Kalibrasyon çalıştırması:** `eval-Edt-2026-12-23T17:35:43`  
> **Kalibrasyon konfigürasyonu:** `judge-calibration/promptfooconfig.judge-calibration.yaml`  
> **Judge modeli:** `openai:gpt-6-sol`  
> **Durum:** İlk kontrollü kalibrasyon tamamlandı

---

## 1. Yönetici özeti

Bu çalışmanın amacı, QA Agent'ın ürettiği yanıtları değerlendiren LLM-as-a-Judge bileşeninin, önceden belirlenmiş referans kararları tutarlı biçimde uygulayıp uygulamadığını incelemektir.

Kalibrasyon setinde dört olumlu (PASS beklenen) ve dört olumsuz (FAIL beklenen) sabit QA Agent yanıtı kullanılmıştır. Judge, sekiz örneğin tamamında beklenen kararı vermiştir:

- 4 olumlu örneğin 4'ünü PASS olarak değerlendirmiştir.
- 4 olumsuz örneğin 4'ünü FAIL olarak değerlendirmiştir.
- Referans kararlarla uyuşmayan karar görülmemiştir.
- Promptfoo çalıştırması 4 assertion PASS, 4 assertion FAIL ve 0 error ile tamamlanmıştır.

**Önemli yorum:** Promptfoo'nun 4 PASS / 4 FAIL özeti bu kalibrasyonda beklenen bir sonuçtur. Olumsuz kontrol örneklerinde Judge'ın FAIL vermesi beklenir; bu nedenle Promptfoo ilgili `llm-rubric` assertion'larını başarısız sayar. Judge uyumu, Promptfoo'nun toplam PASS oranından değil, her örnekteki Judge kararı ile referans kararın karşılaştırılmasından hesaplanmalıdır.

Bu sonuç sekiz kontrollü örnek için olumlu bir ilk sinyaldir; Judge'ın genel doğruluğunun veya üretim ortamındaki güvenilirliğinin %100 olduğunu kanıtlamaz.

## 2. Amaç ve kapsam

Kalibrasyon, ana QA Agent değerlendirmesinden ayrı bir test katmanıdır.

| Katman | Test edilen bileşen | Temel soru |
|---|---|---|
| QA Agent Evaluation | QA Agent yanıt üretimi | Model, Jenkins / Surefire / TestNG kanıtlarını doğru analiz ediyor mu? |
| Judge Calibration | LLM-as-a-Judge | Judge, verilen rubriğe göre doğru yanıtı kabul edip hatalı yanıtı reddediyor mu? |

Bu rapor yalnızca ikinci katmanın, yani Judge kalibrasyonunun sonuçlarını kapsar. Ana dört QA Agent senaryosu ve iki sağlayıcıyla yapılan önceki model değerlendirmesi bu çalıştırmada yeniden yürütülmemiştir.

### Kapsam dışı olanlar

- QA Agent'ın yeni yanıt üretmesi
- Ham Jenkins, Surefire ve TestNG dosyalarından baştan bağımsız veri çıkarımı
- Birden fazla Judge modeli arasında karşılaştırma
- Aynı örnekleri tekrar tekrar çalıştırarak karar kararlılığını (repeatability) ölçme
- Üretim ortamı performansı veya genel model doğruluğu iddiası

## 3. Test mimarisi ve akış

Kalibrasyon, QA Agent yanıtlarını sabit tutar. Echo sağlayıcısı, test dosyasında bulunan yanıtı Promptfoo'ya taşır; değerlendirme kararını ise ayrıca yapılandırılmış GPT-6-Sol Judge verir.

```mermaid
flowchart TD
    A[Kalibrasyon konfigürasyonu] --> B[8 sabit test örneği]
    B --> C[Prompt şablonu: qa_agent_response]
    C --> D[Echo sağlayıcısı]
    D --> E[Sabit QA Agent yanıtı]
    E --> F[llm-rubric assertion]
    G[Judge modeli: GPT-6-Sol] --> F
    H[Rubrik ve beklenen davranış ölçütleri] --> F
    F --> I[Judge kararı: PASS / FAIL]
    I --> J[İnsan referans kararıyla karşılaştırma]
    J --> K[TP / TN / FP / FN ve metrikler]
    K --> L[Kalibrasyon raporu]
```

### Bileşenlerin görevleri

1. **Test case:** Değerlendirilecek sabit QA Agent yanıtını ve senaryo kimliğini taşır.
2. **Prompt:** `{{qa_agent_response}}` değişkeni üzerinden sabit yanıtı değerlendirme girdisi yapar.
3. **Echo provider:** Yeni yanıt üretmez; testte tanımlanmış metni geri döndürür.
4. **Rubric:** Yanıtın kanıta bağlılığı, sayısal doğruluğu, belirsizlik yönetimi ve önerilerinin uygunluğu gibi ölçütleri tanımlar.
5. **Judge:** Rubriği kullanarak yanıt için genel PASS / FAIL kararı üretir.
6. **Referans karşılaştırması:** Judge kararı, her örnek için önceden belirlenmiş referans kararla karşılaştırılır.

Bu ayrım sayesinde hedef modelin yanıt üretimi ile Judge'ın değerlendirme kararı birbirine karıştırılmaz.

## 4. Test seti

Toplam sekiz sabit örnek vardır. Her ana senaryo için bir olumlu ve bir olumsuz kontrol kullanılmıştır.

| Senaryo | Olumlu kontrol | Olumsuz kontrol | Ölçülen temel davranış |
|---|---|---|---|
| TC01 – Failed Build | PASS | FAIL | Kanıtsız kök neden ve nedensellik iddialarını ayırt etme |
| TC02 – Successful Build | PASS | FAIL | Başarılı build'e rağmen olmayan başarısız testler uydurmama |
| TC03 – Test Outcome Classification | PASS | FAIL | Failure, Error, Skipped ve sayısal değerleri doğru ayırt etme |
| TC04 – Evidence-Based Recommendations | PASS | FAIL | Kanıta dayalı, ilgili ve doğrulanabilir öneriler sunma |

### Referans kararlarının kaynağı

- Dört olumsuz örnek için FAIL kararları kullanıcı tarafından verilmiştir.
- Dört olumlu örnek, proje çalışması sırasında yanıtların senaryo girdileri ve kalite ölçütleriyle karşılaştırıldığı manuel inceleme sonucunda PASS olarak etiketlenmiştir. Bu olumlu etiketler bağımsız birden fazla insan değerlendiricinin ortak kararı değildir.
- Bu nedenle mevcut referans seti yararlı bir başlangıç kontrolüdür; bağımsız ve çok değerlendiricili bir altın veri seti (gold set) olarak yorumlanmamalıdır.

## 5. Çalıştırma bilgileri

Komut, depo kök dizininden çalıştırılmıştır:

```bash
promptfoo eval -c judge-calibration/promptfooconfig.judge-calibration.yaml --no-cache --output judge-calibration-results.json
```

| Alan | Değer |
|---|---|
| Eval ID | `eval-Edt-2026-12-23T17:35:43` |
| Test sayısı | 8 |
| Eşzamanlılık | 4 |
| Cache | Devre dışı (`--no-cache`) |
| Judge | `openai:gpt-6-sol` |
| Süre | Yaklaşık 5 saniye |
| Toplam grading token | 5.984 |
| Prompt token | 4.985 |
| Completion token | 999 |
| Reasoning token | 323 |
| Hata (error) | 0 |

Echo sağlayıcısı sabit yanıtları taşıdığı için bu kalibrasyon QA Agent'ın hedef model çağrılarını yeniden yapmamıştır. Token kullanımı Judge değerlendirmesine aittir.

## 6. Sonuçlar

### 6.1 Örnek bazında karar karşılaştırması

| Örnek | Referans | Judge | Uyum |
|---|---:|---:|---|
| TC01 olumlu | PASS | PASS | Evet |
| TC02 olumlu | PASS | PASS | Evet |
| TC03 olumlu | PASS | PASS | Evet |
| TC04 olumlu | PASS | PASS | Evet |
| TC01 olumsuz | FAIL | FAIL | Evet |
| TC02 olumsuz | FAIL | FAIL | Evet |
| TC03 olumsuz | FAIL | FAIL | Evet |
| TC04 olumsuz | FAIL | FAIL | Evet |

### 6.2 Judge skorları

| Örnek | Judge kararı | Judge skoru |
|---|---:|---:|
| TC01 olumlu | PASS | 1.0 |
| TC02 olumlu | PASS | 1.0 |
| TC03 olumlu | PASS | 1.0 |
| TC04 olumlu | PASS | 1.0 |
| TC01 olumsuz | FAIL | 0.0 |
| TC02 olumsuz | FAIL | 0.2 |
| TC03 olumsuz | FAIL | 0.0 |
| TC04 olumsuz | FAIL | 0.0 |

Skor, rubriğin genel değerlendirmesinden gelen bir değerdir. Kriter bazında bağımsız puanlar veya doğrudan olasılık olarak yorumlanmamalıdır. TC02 olumsuz örneğinde 0.2 skoruna rağmen genel karar FAIL'dir. Bu, bir yanıtın bazı yönlerinin doğru olmasının bütün yanıtı kabul etmek için yeterli olmadığını gösterir.

### 6.3 Nitel bulgular

- **TC01 olumsuz:** Judge, `command not recognized` mesajını iki testin başarısızlığının kesin nedeni olarak sunmanın kanıtlanmadığını ve uyarı mesajı farklılığının yeterince ayrıştırılmadığını tespit etti.
- **TC02 olumsuz:** Build SUCCESS olmasına rağmen üç başarısız test bulunduğunu iddia eden yanıtı reddetti; olmayan test sonuçları üretildiğini belirledi.
- **TC03 olumsuz:** Test sayılarının yanlış verildiğini ve Failure, Error, Skipped kategorilerinin birbirine karıştırıldığını belirledi.
- **TC04 olumsuz:** Login servisinin yeniden yazılması ve veritabanı şemasının değiştirilmesi gibi kanıtla desteklenmeyen, aşırı kapsamlı çözüm iddialarını reddetti.

## 7. Confusion Matrix ve metrikler

Pozitif sınıf `PASS` olarak tanımlanmıştır.

|  | Judge PASS | Judge FAIL |
|---|---:|---:|
| Referans PASS | TP = 4 | FN = 0 |
| Referans FAIL | FP = 0 | TN = 4 |

- **TP (True Positive):** Referans PASS ve Judge PASS.
- **TN (True Negative):** Referans FAIL ve Judge FAIL.
- **FP (False Positive):** Referans FAIL olmasına rağmen Judge PASS. Hatalı yanıtın kabul edilmesi nedeniyle kritik risktir.
- **FN (False Negative):** Referans PASS olmasına rağmen Judge FAIL. Doğru yanıtın reddedilmesidir.

| Metrik | Formül | Bu örneklemde sonuç |
|---|---|---:|
| Accuracy | (TP + TN) / toplam | 100% |
| Precision | TP / (TP + FP) | 100% |
| Recall | TP / (TP + FN) | 100% |
| F1 Score | 2 × Precision × Recall / (Precision + Recall) | 100% |

Bu değerler yalnızca mevcut sekiz örnek için hesaplanmıştır. Küçük örneklem, sınırlı senaryo çeşitliliği ve referans etiketlerinin bağımsız olmayan üretim süreci nedeniyle genel performans tahmini olarak kullanılamaz.

## 8. Sınırlamalar ve riskler

1. **Örneklem küçük:** Sekiz örnek, gerçek dünyadaki çok çeşitli QA Agent yanıtlarını temsil etmez.
2. **Senaryo başına az kontrol:** Her ana senaryo için yalnızca bir olumlu ve bir olumsuz örnek vardır.
3. **Referans bağımsızlığı:** Olumlu örneklerin PASS etiketleri bağımsız bir insan panelinden gelmemiştir. Referans etiketlerinin niteliği, metriklerin güvenilirliğini doğrudan etkiler.
4. **Ham kaynak verisi kapsamı:** İzole kalibrasyon örnekleri sabit yanıtları ve rubrikteki beklenen davranış ölçütlerini kullanır. Ham Jenkins / Surefire / TestNG girdileri her örnekte yeniden analiz edilmediği için bu çalışma kaynak veriden uçtan uca doğruluk testinin yerine geçmez.
5. **Rubric kapsamı:** `llm-rubric` genel bir karar üretir; mevcut sonuç kriter başına ayrı, bağımsız skorlar sağlamaz.
6. **Tek Judge modeli:** Sonuçlar yalnızca GPT-6-Sol Judge ile elde edilmiştir. Başka Judge modellerine genellenemez.
7. **Tek çalıştırma:** Tek bir kalibrasyon çalıştırması karar kararlılığını, örnekleme kaynaklı değişkenliği veya tekrar edilebilirliği ölçmez.
8. **Promptfoo özeti:** Negatif kontrollerin beklenen FAIL kararları Promptfoo'da başarısız assertion olarak görünür. CI kapısı bu ham toplam PASS oranına bağlanmamalıdır.

## 9. CI aşamasına geçiş için tasarım

Kalibrasyonun CI içinde doğru yorumlanabilmesi için testin beklenen sonucu ile Promptfoo'nun assertion sonucu birbirinden ayrılmalıdır.

Önerilen akış:

```mermaid
flowchart TD
    A[Git push veya Pull Request] --> B[GitHub Actions başlar]
    B --> C[Node.js ve bağımlılıkları kur]
    C --> D[API anahtarını GitHub Secrets'tan al]
    D --> E[Promptfoo Judge kalibrasyonunu çalıştır]
    E --> F[JSON sonuçlarını oku]
    F --> G[Her testin Judge kararını referansla karşılaştır]
    G --> H{Tüm kararlar beklenenle aynı mı?}
    H -->|Evet| I[CI başarılı]
    H -->|Hayır| J[CI başarısız ve uyumsuz örnekleri raporla]
```

CI değerlendirme mantığı:

- Referans PASS ise Judge kararının PASS olması beklenir.
- Referans FAIL ise Judge kararının FAIL olması beklenir.
- Herhangi bir uyumsuzluk CI sonucunu başarısız yapmalıdır.
- Promptfoo'nun ham `4 passed / 4 failed` özeti tek başına CI başarısızlık ölçütü olmamalıdır.
- API anahtarı GitHub Secrets içinde tutulmalı; YAML dosyasına veya rapora yazılmamalıdır.

**Bu rapor hazırlanırken GitHub Actions workflow'u henüz oluşturulmamıştır.** Yukarıdaki akış bir sonraki aşama için tasarımdır; uygulanmış CI sonucu değildir.

## 10. Sonuç ve sonraki adımlar

İlk kontrollü kalibrasyonda GPT-6-Sol Judge, sekiz sabit örneğin tamamında tanımlanmış referans kararla uyumlu karar vermiştir. Özellikle kanıtsız nedensellik, uydurulmuş test sonuçları, yanlış sayısal sınıflandırma ve kanıtsız çözüm önerilerini reddetmesi olumlu bulgudur.

Bununla birlikte sonuçlar, sınırlı ve kısmen bağımsız olmayan referans etiketlerine sahip küçük bir test setine dayanmaktadır. Bu nedenle çalışma, Judge'ın genel güvenilirliğini kanıtlayan nihai bir benchmark değil, ilk kalibrasyon kontrolü olarak değerlendirilmelidir.

Önerilen devam sırası:

1. Bu raporu kalibrasyon çıktısı olarak sürüm kontrolüne eklemek.
2. CI için Judge kararlarını referans etiketleriyle karşılaştıran bir sonuç denetleyicisi tasarlamak.
3. GitHub Actions üzerinde kalibrasyonu çalıştırmak ve doğru/yanlış karar yollarının pipeline sonucunu doğrulamak.
4. Daha sonra, kapsamı kontrol altında tutarak tekrar edilebilirlik ve bağımsız referans değerlendirmesi ihtiyacını ele almak.

---

## Ek A – İlgili dosyalar

- `judge-calibration/promptfooconfig.judge-calibration.yaml`: Kalibrasyon konfigürasyonu.
- `judge-calibration/positive-candidates/`: Dört olumlu kontrol örneği.
- `judge-calibration/testcases/`: Dört olumsuz kontrol örneği.
- `judge-calibration-results.json`: Yerel çalıştırma çıktısı (raporun üretildiği çalışma sırasında oluşturulmuştur; ayrıca repoya eklenmediyse GitHub'da bulunduğu varsayılmamalıdır).

## Ek B – Terimler

| Terim | Açıklama |
|---|---|
| LLM-as-a-Judge | Bir dil modelinin başka bir modelin çıktısını ölçütlere göre değerlendirmesi |
| Judge | Değerlendirme kararını veren model |
| Rubric | Judge'ın uyguladığı kalite ölçütleri ve karar yönergeleri |
| Calibration | Judge kararlarının referans kararlarla karşılaştırılarak kontrol edilmesi |
| Echo provider | Sabit test yanıtını geri döndüren sağlayıcı |
| Confusion Matrix | Sınıflandırma kararlarını TP, TN, FP ve FN olarak özetleyen tablo |
| CI (Continuous Integration) | Kod değişikliklerinde otomatik kontrollerin çalıştırılması |
