# QA Agent için Promptfoo Tabanlı AI Değerlendirme

Bu proje, kanıta dayalı çalışan bir QA Agent'ın Jenkins build ve test raporlarını nasıl analiz ettiğini Promptfoo kullanarak değerlendirmek için hazırlanmıştır.

Amaç yalnızca modelin doğru kelimeleri kullanıp kullanmadığını kontrol etmek değildir. Yanıtların mevcut kanıtlara dayanması, sayı ve test sonuçlarını doğru yorumlaması, belirsizliği açıkça belirtmesi ve doğrulanabilir öneriler sunması hedeflenir.

Değerlendirme iki ayrı katmandan oluşur:

1. **QA Agent değerlendirmesi:** İki OpenAI modeli, aynı dört senaryo ve aynı değerlendirme ölçütleriyle karşılaştırılır.
2. **Judge kalibrasyonu:** Promptfoo'nun LLM-as-a-Judge değerlendirmesi, insan tarafından belirlenmiş referans kararlarla kontrol edilir.

## Proje kapsamı

- Promptfoo sürümü: **0.128.0**
- Model sağlayıcıları: **GPT-6-Luna** ve **GPT-6-Sol**
- QA Agent senaryoları: **4**
- Judge kalibrasyon örnekleri: **8** (4 olumlu, 4 hatalı yanıt)
- CI: **GitHub Actions**
- CD: Bu projenin kapsamında değildir.

## QA Agent test senaryoları

| Senaryo | Girdi | Ölçülen davranış |
|---|---|---|
| TC01 – Başarısız build | Gerçek Jenkins build verisi | Olgusal doğruluk, kanıta bağlılık, belirsizlik yönetimi |
| TC02 – Başarılı build | Kontrollü sentetik veri | Başarı durumunu doğru bildirme, olmayan hata üretmeme |
| TC03 – Test sonuçlarının sınıflandırılması | Kontrollü sentetik veri | Failure, error, skipped ve ignored ayrımını doğru yapma |
| TC04 – Kanıta dayalı öneriler | TC01 ile aynı gerçek build kanıtı | İlgililik, uygulanabilirlik ve doğrulanabilir öneriler |

Olumlu/olumsuz senaryo ifadeleri, girdinin koşulunu tanımlar; beklenen Promptfoo sonucunu değil. Örneğin başarısız bir build girdisinde QA Agent doğru analiz yaparsa testin beklenen sonucu yine **PASS** olur.

## Değerlendirme nasıl çalışır?

Genel akış:

1. Promptfoo, test senaryosunu ve ortak prompt'u seçer.
2. Senaryo girdisini yapılandırılmış sağlayıcılara gönderir.
3. QA Agent yanıtı üretilir.
4. Tanımlı assertion'lar yanıtı kontrol eder.
5. Sonuçlar model ve senaryo bazında raporlanır.

Projede iki temel assertion yaklaşımı kullanılır:

- **Deterministik kontroller (icontains vb.):** Belirli metin parçalarının bulunup bulunmadığını kontrol eder. Tek başına anlamsal doğruluğu garanti etmez.
- **LLM-as-a-Judge (llm-rubric):** Kanıta bağlılık, belirsizlik yönetimi ve öneri kalitesi gibi nitel ölçütleri değerlendirir. Otomatik Judge kararı da ayrıca doğrulanmalıdır.

Promptfoo'daki **PASS**, yalnızca yapılandırılmış kontrollerin geçtiğini ifade eder; evrensel doğruluk veya eksiksiz test kapsamı anlamına gelmez.

## Judge kalibrasyonu

Judge güvenilirliğini ayrıca ölçmek için ana QA Agent testlerinden bağımsız bir kalibrasyon paketi oluşturulmuştur.

- Her senaryo için bir insan referanslı **PASS** örneği ve bir insan referanslı **FAIL** örneği bulunur.
- Olumlu örnekler, yeterli kanıt içeren ve doğru analiz yapan yanıtları temsil eder.
- Olumsuz örnekler; kanıtsız neden-sonuç iddiaları, uydurulmuş veriler, yanlış sınıflandırmalar veya kanıta dayanmayan öneriler içerir.
- Kalibrasyon Judge modeli **GPT-6-Sol** olarak sabitlenmiştir.
- Özel doğrulayıcı, Judge'ın gradingResult.pass kararını her örneğin metadata.human_reference etiketiyle karşılaştırır.

### Kaydedilmiş kalibrasyon sonucu

23 Aralık 2026 tarihinde gerçekleştirilen kalibrasyon çalışmasında:

| Ölçüm | Sonuç |
|---|---:|
| Kalibrasyon örneği | 8 |
| İnsan referansıyla uyuşan Judge kararı | 8 |
| Uyuşmazlık | 0 |
| TP / TN / FP / FN | 4 / 4 / 0 / 0 |
| Örneklem doğruluğu (accuracy) | %100 |

Bu sonuç yalnızca sekiz kontrollü örnek ve tek bir çalıştırma için geçerlidir. Daha geniş ve çeşitli veri setlerinde tekrarlanabilirlik kanıtı değildir. Kalibrasyon yanıtları sabit örneklerdir; bu çalışma QA Agent'ı yeniden çalıştırmaz ve ham Jenkins/Surefire verilerinden bağımsız veri çıkarımını ölçmez.

Ayrıntılı yöntem, akış diyagramı, örnek bazında sonuçlar ve sınırlamalar için: [Judge Kalibrasyon Raporu](docs/judge-calibration-report-tr.md).

## Model değerlendirmesinden ayrı deterministik senaryolar

Aşağıdaki durumlar Promptfoo LLM testlerinden ayrı tutulur; mevcut uygulama tasarımında model çağrısından önce ele alınmaları gerekir:

1. **TestNG raporunun bulunamaması:** Zorunlu rapor okunamazsa uygulama akışı durmalıdır; OpenAI analiz fonksiyonu çağrılmamalıdır.
2. **Surefire ve Jenkins Console sayılarının çelişmesi:** validate_build_data() uyuşmazlıkta başarısız dönmeli ve OpenAI analizini başlatmamalıdır.

Bu durumlar uygulama/entegrasyon testleri veya mock OpenAI istemcisiyle doğrulanmalıdır. Bunları doğrudan modele göndermek, uygulamanın model çağrısından önce engellemek üzere tasarlandığı bir davranışı test eder.

## GitHub Actions CI

.github/workflows/promptfoo-evaluation.yml iş akışı:

- master dalına yapılan push işlemlerinde,
- master hedefli pull request'lerde,
- Manuel tetikleme ile

çalışır.

CI iki ayrı değerlendirme gerçekleştirir:

1. Dört QA Agent senaryosunu iki sağlayıcıyla çalıştırır.
2. Sekiz sabit Judge kalibrasyon örneğini çalıştırır ve tüm Judge kararlarını insan referanslarıyla karşılaştırır.

Her iki Promptfoo çalıştırması da önbelleği devre dışı bırakan --no-cache seçeneğini kullanır. Kalibrasyon paketindeki dört olumsuz kontrolün Judge tarafından **FAIL** olarak işaretlenmesi beklenir. Bu nedenle Promptfoo'nun toplam assertion sayısı tek başına CI kararı değildir; özel doğrulayıcı sekiz kararın da insan referanslarıyla eşleşmesini şart koşar.

Her çalıştırmada results.json ve judge-calibration-results.json dosyaları GitHub Actions artifact'ı olarak yüklenir.

### Gerekli GitHub Secret

Repository ayarlarında **Settings → Secrets and variables → Actions** altında OPENAI_API_KEY isimli bir repository secret tanımlanmalıdır. Workflow anahtarı secrets.OPENAI_API_KEY üzerinden okur; API anahtarı kaynak koda yazılmaz.

### CI doğrulaması

GitHub Actions CI, 23 Aralık 2026 tarihinde başarıyla çalıştırılmıştır. QA Agent değerlendirmesi, Judge kalibrasyonu, insan referanslarına göre doğrulama ve rapor artifact'larının yüklenmesi adımlarının tamamı başarılıdır.

## Yerel çalıştırma

Node.js ve npm kurulu bir ortamda Promptfoo'nun proje için kullanılan sürümünü yükleyin:

    npm install --global promptfoo@0.128.0

OpenAI API anahtarını ortam değişkeni olarak tanımladıktan sonra ana değerlendirmeyi çalıştırın:

    promptfoo eval -c promptfooconfig.yaml --no-cache --output results.json

Judge kalibrasyonunu ayrı çalıştırmak için:

    promptfoo eval -c judge-calibration/promptfooconfig.judge-calibration.yaml --no-cache --output judge-calibration-results.json

Kalibrasyon kararlarını insan referanslarıyla doğrulamak için:

    python scripts/validate_judge_calibration.py judge-calibration-results.json

Sonuçları Promptfoo arayüzünde incelemek için:

    promptfoo view

## Önemli dosyalar

- promptfooconfig.yaml: Ana QA Agent değerlendirme yapılandırması.
- prompts/qa_agent_prompt.txt: Değerlendirilen ortak prompt.
- testcases/: Dört ana QA Agent senaryosu.
- judge-calibration/: İnsan referanslı olumlu ve olumsuz Judge örnekleri ile kalibrasyon yapılandırması.
- scripts/validate_judge_calibration.py: Judge kararlarını insan referanslarıyla karşılaştıran doğrulayıcı.
- docs/judge-calibration-report-tr.md: Judge kalibrasyonunun ayrıntılı Türkçe raporu.
- docs/evaluation-results-and-assertion-analysis.md: Ana değerlendirme sonuçları, assertion analizi ve kapsam sınırlamaları.
- .github/workflows/promptfoo-evaluation.yml: GitHub Actions CI iş akışı.

---

**Proje durumu:** Dört senaryolu QA Agent değerlendirmesi, ayrı Judge kalibrasyonu ve GitHub Actions CI akışı tamamlanmış; CI başarıyla doğrulanmıştır. Bu depo, Promptfoo ve AI Evaluation pratiklerini belgeleyen tamamlanmış bir çalışma/portföy projesi olarak konumlandırılmıştır.
