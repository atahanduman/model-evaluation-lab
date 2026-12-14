# Türkçe Model Kıyasları · tekrar üretim paketi

13 Aralık 2026 AMD/Vulkan performans tekrarı ve 14 Aralık 2026 Türkçe hata analizi. **[Built with Bilge](https://bilge.gov.tr/license)** · [Resmî BİLGE kartı](https://huggingface.co/BILGEM-AI/Bilge-9B-base). Bağımsız laboratuvar ölçümü. Ham yanıtlar model tarafından üretilmiştir.

## Çevrimdışı doğrulama

ZIP'i çıkar ve şu komutu paket kökünde çalıştır. Python 3.11+ ve standart kütüphane yeterli. GPU, model ağırlığı ve internet gerekmez.

    python -X utf8 -B tools/verify.py

Doğrulayıcı dosya özetlerini, 48 benzersiz giriş token dizisini, 144 performans isteğini, 72 eşlemeyi ve 48 kalite yanıtının puanlarını kontrol eder. 2.048 hedefinde BİLGE / Qwen medyan TTFT, eş metinde **3,06 / 6,62 sn**, eş giriş tokenında **6,81 / 6,59 sn** olarak ham ölçümlerden hesaplanır. Her model, kol ve hedef için 12 istek vardır. Dört doküman üçer kere kullanıldı. Medyanlar model başına ayrı hesaplandı. Eşlenik farkın medyanı ayrı istatistiktir.

İki tokenizer ile kaynak korpustan yeniden kodlama için `tokenizers==0.21.1` ve [manifestte](manifest.json) özetleri verilen iki `tokenizer.json` gerekir. Yalnız kendi doğruladığın yerel dosya yollarını kullan. Bu komut indirme yapmaz.

    python -X utf8 -B tools/verify.py --bilge-tokenizer PATH_TO_BILGE_TOKENIZER --qwen-tokenizer PATH_TO_QWEN_TOKENIZER

Model tokenizer'ları manifestteki Hugging Face repo ve değişmez revizyonlardan gelir. `data/performance/inputs.jsonl` içinde `input_ids` sunucuya verilmiş tam dizidir. `source_text` eş metin kolundaki UTF-8 kesittir. `source_covered_prefix` eş token kolunda model tokenizer ofsetine kadar olan kaynak önektir. `decoded_text` gerçek token dizisinin açılımıdır ve arşivdeki motor yankısıyla karşılaştırılmıştır. Özel tokenlar veya kesim sınırları nedeniyle kaynak öneki ve açılım ayrı alanlardır. Dizi özeti, Python `json.dumps(input_ids)` varsayılan ayırıcılarının UTF-8 baytları üzerinden hesaplanır.

## Kalite girdileri ve puanlama

`data/quality/cases.json` 12 vaka, beklenen yanıt ve çeldiricileri içerir. `requests.jsonl` 48 HTTP gövdesini özgün rol biçimleyicisiyle yeniden kurar. Base için `/completion` metni, Instruct için `/v1/chat/completions` mesaj dizisi bulunur. Yanıtlar NFC, boşluk, büyük/küçük harf ve dış noktalama normalizasyonundan sonra tam eşleşmeyle puanlanır. Tarih bileşen sırası ve değer değişmez. Base ve Instruct puanları eğitim, şablon ve çıktı bütçesi farklarıyla birlikte yorumlanır.

**Arşiv sınırı.** Kalite isteği gövdesinin ölçüm anındaki SHA-256 değeri, wire capture ve sohbet şablonundan sonraki tam token dizisi kaydedilmemişti. Verilen gövde özeti yeniden oluşturulan baytlara aittir. Ölçümdeki istek parametreleri, donmuş vaka dosyası, giriş token sayıları ve Instruct şablon özetleri arşivden doğrulandı. Performans için 144 ayrı istek özeti ve model başına açılan metin doğrulandı. Bu pakette NVIDIA ölçümü yok.

## Yerel Vulkan tekrarı

GPU boşken ve yerel dosyalar hazırken çalıştır. Gerekenler Windows x64, RX 6700 XT ve Vulkan destekli llama.cpp `5303dd9c7bf2ce61248dff810d091d7b5a5b9f89`. Tam sunucu SHA-256, sürücü envanteri, çağrı ayarları, model/kuant ve değişmez revizyonlar [manifestte](manifest.json). 14 Aralık sürücü envanteri ayrıca etiketli. Ölçüm anına ait bağımsız sürücü dizesi saklanmamış. Model ağırlığı, tokenizer dosyası ve çalıştırılabilir dağıtım arşivde yer almaz.

Gerekirse aynı kaynaktan Vulkan sunucusu derle. Yerel Visual Studio 2022 C++ araçları, CMake ve Vulkan SDK gerekir. Önceden hazırlanmış kaynak checkout'unda çalıştır.

    git -C llama.cpp rev-parse HEAD
    cmake -S llama.cpp -B build-vulkan -G "Visual Studio 17 2022" -A x64 -DGGML_VULKAN=ON -DGGML_NATIVE=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_TOOLS=ON -DLLAMA_BUILD_SERVER=ON -DFETCHCONTENT_FULLY_DISCONNECTED=ON
    cmake --build build-vulkan --config Release --target llama-server --parallel 2

Tam SHA-256 eşleşen sunucu varsayılandır. Aynı commit'ten yeniden derlenen sunucu için bilinçli olarak `--allow-rebuilt-server` ekle. Sonuç dosyası ikili eşleşme durumunu ayrı kaydeder. Qwen Base ölçümünün kaynak GGUF'unda yalnızca EOS metadata alanı düzeltilmişti. Kaynak ve türev SHA-256 denetlenerek aynı değişiklik yeni dosyaya uygulanır.

    python -X utf8 -B tools/replay.py derive-qwen-eos PATH_TO_UPSTREAM_QWEN_GGUF PATH_TO_NEW_QWEN_EOS_GGUF
    python -X utf8 -B tools/replay.py run --dataset performance --model bilge --stage 512 --server PATH_TO_SERVER --gguf PATH_TO_BILGE_GGUF --out ../smoke-bilge --smoke

Tam koşu için aynı komutu `--smoke` olmadan çalıştır. İlk parça `--stage 512` için model sırası BİLGE, Qwen. İkinci parça `--stage long` için Qwen, BİLGE. Qwen için `--model qwen` ve EOS düzeltilmiş dosyayı ver. Kalite sırası `bilge`, `qwen`, `qwen35-4b`, `gemma4-e4b`. Örnek kalite komutu.

    python -X utf8 -B tools/replay.py run --dataset quality --model gemma4-e4b --server PATH_TO_SERVER --gguf PATH_TO_GEMMA_GGUF --out ../quality-gemma

Her çağrı için yeni sonuç dizini kullan. İki performans ısınması veya bir kalite ısınması ayrı dosyaya yazılır. Çıktı yolunda `stop.request` varsa sonraki isteğe geçilmez. Yeniden ölçülen süreler donanım, sürücü ve yükle değişebilir. `raw.csv` dosyaları arşiv kopyalarıdır. Performans `raw.jsonl`, önceki arşivdeki performans JSON'undan seçilen ölçüm ve model çıktısı alanlarını içerir. Yerel log ve kişisel yol alanları pakete alınmamıştır.

[Canlı smoke kaydı](smoke.json), aynı yerel AMD kartında paket içindeki komutla bir arşiv isteğinin çalıştığını gösterir. 512 giriş tokenı, 24 çıktı tokenı ve sıfır cache tokenı doğrulandı. Smoke isteği arşivdeki performans istatistiklerine eklenmedi. Tam GPU matrisi bu paket hazırlanırken yeniden koşulmadı.

[Kaynak ve hak notları](PROVENANCE.md) · [Space için önerilen dosya haritası](hf-space/FILE-MAP.md)
