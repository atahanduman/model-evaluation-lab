---
title: Türkçe Model Kıyasları
sdk: static
app_file: index.html
---

# Türkçe Model Kıyasları / Turkish Model Benchmarks

**TR** Bağımsız Türkçe model değerlendirmesi. Sayfa yerel ölçümleri, test girdilerini ve sınırlılıkları içerir.

**EN** Independent Turkish model evaluation with local measurements, exact performance input token IDs, reconstruction evidence and limitations.

**[Built with Bilge](https://bilge.gov.tr/license)** · [Model / model card](https://huggingface.co/BILGEM-AI/Bilge-9B-base)

[Yöntem / methodology](methodology.md) · [Toplu sonuçlar / aggregate results](summary.json)

## Tekrar üretim / Reproduction

[Deney paketi / benchmark ZIP](repro/turkce-model-kiyaslari-repro.zip) · [SHA-256](repro/ZIP-SHA256.txt)

Pakette 13 Aralık AMD/Vulkan performans ölçümü ve 14 Aralık Türkçe hata analizi bulunur. Eş metin ve eş token girdileri, 144 performans ve 48 kalite isteğinin ham sonuçları, cevap anahtarı, model/çalıştırıcı özetleri ve çevrimdışı doğrulayıcı birlikte gelir. Kalite gövdeleri donmuş vakalardan yeniden kurulmuştur. Ölçüm sırasında kaydedilmemiş gövde ve işlenmiş token kanıtları pakette açıklanır.

The ZIP contains the two local AMD studies, exact performance request inputs, reconstructed quality request bodies, raw outputs, scoring and offline verification. It contains zero NVIDIA measurements. The text responses are generated model output.
