# Yedek Kulak: Video Dinleme Sorusu

Sadece kullanıcı açıkça isterse: oturumda videoyu sesiyle izleyebilen bir araç varsa (örneğin bir YouTube video
izleme / "watch video and ask" MCP aracı), ona aşağıdaki soruyu sor. Uzun videolarda sadece analiz parçasının
zaman aralığını ver. Cevabı `gemini_listen.py` çıktısı gibi kullan.

```
Focus ONLY on the main speaking voice (ignore visuals and music). Describe it like a voice casting director:
1) perceived gender and age range (e.g. 38-46);
2) native language and regional accent/dialect, and how thick it is;
3) pitch (low / mid-low / medium / high) and how much it moves (monotone ... very expressive);
4) 4-6 concrete timbre words (warm, gravelly, husky, nasal, velvety, bright, dark, thin, resonant, breathy...);
5) texture: breathiness, rasp, vocal fry, smoothness; any lived-in or worn quality;
6) resonance: chest / mouth / nasal; perceived body size;
7) pace (slow / measured / conversational / fast), pause style, whether pace changes with emotion;
8) sentence endings (falling with confidence / suspended / rising);
9) energy and emotion (2-3 adjectives); delivery archetype (documentary narrator, friendly explainer, storyteller, news-like, ASMR...);
10) mic distance and room (close/dry vs distant/roomy), background music level;
11) does it sound like a human recording or a synthetic AI/TTS voice, and why;
12) the 3 qualities that most make this voice work for this kind of video;
13) the 2-3 signature traits that make it uniquely identifiable.
Answer as a compact numbered list.
```
