"""Konuşma sesinin akustik profilini çıkarır (Praat/Parselmouth + numpy).

Kullanım:
  python voice_analyze.py clip.wav [clip2.wav ...] [--json out.json]
  python voice_analyze.py onizleme.mp3 --compare rakip_olcum.json
Yorum eşikleri: ../references/akustik-yorum.md
"""
import argparse, json, math, subprocess, shutil, sys, tempfile, os
from pathlib import Path

try:
    import numpy as np
    import parselmouth
    from parselmouth.praat import call
except ImportError:
    raise SystemExit("Eksik paket: python -m pip install praat-parselmouth numpy")


def load(path):
    p = Path(path)
    if p.suffix.lower() not in (".wav", ".aiff", ".flac"):
        ff = shutil.which("ffmpeg")
        if not ff:
            raise SystemExit("mp3/m4a için ffmpeg gerekli")
        tmp = Path(tempfile.gettempdir()) / f"_va_{os.getpid()}_{p.stem}.wav"
        subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-i", str(p), "-ac", "1",
                        "-ar", "24000", str(tmp)], check=True)
        p = tmp
    snd = parselmouth.Sound(str(p))
    if snd.n_channels > 1:
        snd = snd.convert_to_mono()
    return snd


def st(x, ref):
    return 12 * np.log2(x / ref)


def runs(mask):
    """True blokları (başlangıç, bitiş) indeksleri."""
    out, start = [], None
    for i, v in enumerate(mask):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i)); start = None
    if start is not None:
        out.append((start, len(mask)))
    return out


def fmt_t(s):
    return f"{int(s // 60):02d}:{int(s % 60):02d}"


def speaker_check(snd, win=2.0, target=90.0):
    """Çoklu konuşmacı şüphesi: 2 sn pencerelerin medyan perdesini iki kümeye ayırır.
    Kümeler >=5 yarım ton ayrık, birbirinden net kopuk ve küçük küme >=%15 ise şüphe var.
    Baskın konuşmacının aralıklarını (dosya zamanıyla) --segments biçiminde önerir.
    Sınır: perdeleri birbirine yakın iki konuşmacıyı (örn. iki bas erkek) ayıramaz."""
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=600)
    f = p.selected_array["frequency"]; t = p.xs()
    wins = []
    s = 0.0; dur = snd.get_total_duration()
    while s + win <= dur:
        sel = (t >= s) & (t < s + win) & (f > 0)
        if sel.sum() >= 40:
            wins.append((s, float(np.log2(np.median(f[sel])) * 12)))
        s += win
    res = {"suphe": False, "pencere": len(wins)}
    if len(wins) < 10:
        return res
    x = np.array([w[1] for w in wins])
    c1, c2 = np.percentile(x, 20), np.percentile(x, 80)
    for _ in range(30):
        lab = np.abs(x - c1) > np.abs(x - c2)
        if lab.all() or (~lab).all():
            return res
        n1, n2 = x[~lab].mean(), x[lab].mean()
        if abs(n1 - c1) < 1e-6 and abs(n2 - c2) < 1e-6:
            break
        c1, c2 = n1, n2
    gap = abs(c2 - c1)
    spread = x[~lab].std() + x[lab].std() + 1e-6
    minor = min(lab.mean(), 1 - lab.mean())
    dom = lab if lab.mean() >= 0.5 else ~lab
    hz = lambda st_: round(2 ** (st_ / 12))
    res.update({"kume_farki_st": round(float(gap), 1), "ayrisma": round(float(gap / spread), 2),
                "baskin_oran": round(float(dom.mean()), 2),
                "baskin_medyan_hz": hz(float(x[dom].mean())), "diger_medyan_hz": hz(float(x[~dom].mean()))})
    # diğer küme 85 Hz altındaysa bu genelde ikinci kişi değil, vocal fry veya müzikteki bas sesidir
    if gap >= 5 and gap / spread >= 1.6 and minor >= 0.15 and (~dom).sum() >= 4 and res["diger_medyan_hz"] >= 85:
        res["suphe"] = True
        runs, cur = [], None
        for (st0, _), d in zip(wins, dom):
            if d:
                cur = [st0, st0 + win] if cur is None or st0 > cur[1] + 0.01 else [cur[0], st0 + win]
            else:
                if cur: runs.append(cur)
                cur = None
        if cur: runs.append(cur)
        runs = sorted([r for r in runs if r[1] - r[0] >= 6], key=lambda r: r[0] - r[1])
        pick, tot = [], 0.0
        for r in runs:
            if tot >= target: break
            pick.append(r); tot += r[1] - r[0]
        pick.sort()
        res["baskin_araliklar"] = ",".join(f"{fmt_t(a)}-{fmt_t(b)}" for a, b in pick)
        res["baskin_sure_sn"] = round(tot)
    return res


def analyze(path):
    snd = load(path)
    dur = snd.get_total_duration()
    warn = []

    # --- Perde: iki geçiş (Hirst) ---
    p1 = snd.to_pitch_ac(time_step=0.01, pitch_floor=50, pitch_ceiling=700)
    f = p1.selected_array["frequency"]; f = f[f > 0]
    if len(f) < 50:
        raise SystemExit(f"{path}: yeterli sesli bölüm yok (konuşma var mı?)")
    q25, q75 = np.percentile(f, [25, 75])
    floor = max(40.0, 0.75 * q25); ceil = min(900.0, 1.5 * q75)
    pitch = snd.to_pitch_ac(time_step=0.01, pitch_floor=floor, pitch_ceiling=ceil)
    f0_all = pitch.selected_array["frequency"]; pt = pitch.xs()
    voiced = f0_all > 0; f0 = f0_all[voiced]
    med = float(np.median(f0))
    f0st = st(f0, med)
    p5, p95 = np.percentile(f0, [5, 95])
    fry = float(np.mean(f0 < med * 2 ** (-7 / 12)))  # medyanın 7 yarım ton altı

    # --- Yoğunluk, duraklamalar ---
    inten = snd.to_intensity(minimum_pitch=max(60.0, floor), time_step=0.01)
    iv = inten.values[0]; it = inten.xs()
    top = np.percentile(iv, 95)
    thr = top - 25.0
    speech = iv > thr
    noise_floor = float(np.percentile(iv, 3))
    sil_runs = [(a, b) for a, b in runs(~speech)]
    step = it[1] - it[0] if len(it) > 1 else 0.01
    pauses = []
    for a, b in sil_runs:
        d = (b - a) * step
        if a == 0 or b >= len(speech):  # baş/son sessizlik sayılmaz
            continue
        if d >= 0.25:
            pauses.append(d)
    phon_time = float(np.sum(speech) * step)
    i_speech = iv[speech]

    # --- Hece çekirdekleri (De Jong & Wempe benzeri) ---
    sm = np.convolve(iv, np.ones(5) / 5, mode="same")
    peak_thr = max(thr, np.median(i_speech) - 6) if len(i_speech) else thr
    peaks = [i for i in range(1, len(sm) - 1) if sm[i] > sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] > peak_thr]
    nuclei, last = [], None
    for i in peaks:
        if last is not None:
            dip = sm[last:i + 1].min()
            if min(sm[last], sm[i]) - dip < 2.0:
                if sm[i] > sm[last]:
                    nuclei[-1] = i; last = i
                continue
        v = pitch.get_value_at_time(it[i])
        if v and not math.isnan(v):
            nuclei.append(i); last = i
    syl = len(nuclei)

    # --- İfade sonu tonlaması ---
    utt_ends, rising = [], 0
    for a, b in runs(speech):
        t0, t1 = it[a], it[min(b, len(it) - 1)]
        if t1 - t0 < 0.8:
            continue
        m = (pt >= t0) & (pt <= t1) & voiced
        if m.sum() < 20:
            continue
        seg = st(f0_all[m], med)
        k = max(5, int(len(seg) * 0.25))
        d = float(np.median(seg[-k:]) - np.median(seg[:-k]))
        utt_ends.append(d)
        if d > 1.0:
            rising += 1

    # --- Pürüz / temizlik ---
    pp = call(snd, "To PointProcess (periodic, cc)", floor, ceil)
    jit = call(pp, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3) * 100
    shim = call([snd, pp], "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6) * 100
    harm = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=floor, silence_threshold=0.1, periods_per_window=1.0)
    hv = harm.values[0]; hnr = float(np.mean(hv[hv > -200])) if np.any(hv > -200) else float("nan")
    cpps = None
    try:
        # CPPS yavaş: en fazla 30 sn'lik parçada, hızlı (Straight + Least squares) uyumla
        part = snd.extract_part(0, min(dur, 30.0)) if dur > 30 else snd
        pc = call(part, "To PowerCepstrogram", 60, 0.002, 5000, 50)
        cpps = call(pc, "Get CPPS", "no", 0.02, 0.0005, 60, 330, 0.05, "Parabolic", 0.001, 0.05,
                    "Straight", "Least squares")
    except Exception:
        cpps = None

    # --- Formantlar ---
    maxf = 5000 if med < 165 else 5500
    fm = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=maxf,
                             window_length=0.025, pre_emphasis_from=50)
    vt = pt[voiced][::2]
    F = {k: [] for k in (1, 2, 3, 4)}
    for t in vt:
        for k in F:
            v = fm.get_value_at_time(k, t)
            if v and not math.isnan(v):
                F[k].append(v)
    Fm = {k: float(np.median(v)) if v else float("nan") for k, v in F.items()}
    disp = (Fm[4] - Fm[1]) / 3 if not math.isnan(Fm[4]) else float("nan")
    vtl = 35000 / (2 * disp) if disp and not math.isnan(disp) else float("nan")

    # --- Spektral ---
    x = snd.values[0]; sr = snd.sampling_frequency
    n = 2048; hop = 512
    win = np.hanning(n)
    frames = []
    for s in range(0, len(x) - n, hop):
        fr = x[s:s + n]
        if np.sqrt(np.mean(fr ** 2)) > 1e-4:
            frames.append(np.abs(np.fft.rfft(fr * win)) ** 2)
    S = np.array(frames)
    rms_fr = np.sqrt(S.sum(1))
    S = S[rms_fr > np.percentile(rms_fr, 40)]  # konuşma kareleri
    P = S.mean(0); fr_hz = np.fft.rfftfreq(n, 1 / sr)
    def band(a, b):
        m = (fr_hz >= a) & (fr_hz < b); return float(P[m].sum()) + 1e-20
    tot = band(50, sr / 2)
    centroid = float((P * fr_hz).sum() / P.sum())
    alpha = 10 * math.log10(band(1000, 5000) / band(50, 1000))
    def maxdb(a, b):
        m = (fr_hz >= a) & (fr_hz < b); return 10 * math.log10(P[m].max() + 1e-20)
    hamm = maxdb(0, 2000) - maxdb(2000, 5000)
    bands = {"low_50_500": band(50, 500) / tot, "mid_500_2k": band(500, 2000) / tot,
             "presence_2k_5k": band(2000, 5000) / tot, "air_5k_plus": band(5000, sr / 2) / tot}

    # --- Uyarılar ---
    if hnr < 8:
        warn.append("HNR çok düşük: arka plan müziği/gürültü olabilir. Doku yorumlarını zayıf kabul et.")
    if bands["low_50_500"] > 0.85 and hnr < 12:
        warn.append("Bas bandı baskın: müzik veya uğultu şüphesi.")
    phon_ratio = phon_time / dur
    pauses_pm = len(pauses) / (dur / 60)
    music = phon_ratio > 0.85 or (noise_floor > 25 and pauses_pm < 12)
    if music:
        warn.append("Arka plan müziği şüphesi: sessizlikler dolu (fonasyon %.2f, duraklama %.1f/dk). "
                    "Demucs ile ayrılmış sesi kullan." % (phon_ratio, pauses_pm))
    if dur < 30:
        warn.append("Parça 30 sn'den kısa: istatistikler oynak olabilir.")
    if fry > 0.25:
        warn.append("Fry oranı çok yüksek: perde takibi müzikten etkilenmiş olabilir.")

    pcv = float(np.std(pauses) / np.mean(pauses)) if len(pauses) > 2 else None
    m = {
        "dosya": str(path),
        "sure_sn": round(dur, 1),
        "f0_medyan_hz": round(med, 1),
        "f0_ort_hz": round(float(np.mean(f0)), 1),
        "f0_p5_hz": round(float(p5), 1), "f0_p95_hz": round(float(p95), 1),
        "f0_std_st": round(float(np.std(f0st)), 2),
        "f0_aralik_st": round(float(st(p95, p5)), 1),
        "fry_orani": round(fry, 3),
        "cumle_sonu_dusus_st": round(float(np.mean(utt_ends)), 2) if utt_ends else None,
        "yukselen_bitis_orani": round(rising / len(utt_ends), 2) if utt_ends else None,
        "ifade_sayisi": len(utt_ends),
        "jitter_local_yuzde": round(float(jit), 2),
        "shimmer_local_yuzde": round(float(shim), 2),
        "hnr_db": round(hnr, 1),
        "cpps_db": round(float(cpps), 1) if cpps is not None else None,
        "f1_medyan_hz": round(Fm[1]), "f2_medyan_hz": round(Fm[2]),
        "f3_medyan_hz": round(Fm[3]), "f4_medyan_hz": round(Fm[4]) if not math.isnan(Fm[4]) else None,
        "formant_dagilimi_hz": round(disp) if not math.isnan(disp) else None,
        "girtlak_uzunlugu_cm": round(vtl, 1) if not math.isnan(vtl) else None,
        "hece_sayisi": syl,
        "hece_sn": round(syl / dur, 2),
        "artikulasyon_hizi": round(syl / phon_time, 2) if phon_time else None,
        "fonasyon_orani": round(phon_time / dur, 2),
        "duraklama_dk": round(len(pauses) / (dur / 60), 1),
        "duraklama_ort_sn": round(float(np.mean(pauses)), 2) if pauses else None,
        "duraklama_cv": round(pcv, 2) if pcv is not None else None,
        "yogunluk_std_db": round(float(np.std(i_speech)), 1),
        "gurultu_tabani_db": round(noise_floor, 1),
        "spektral_merkez_hz": round(centroid),
        "alfa_orani_db": round(alpha, 1),
        "hammarberg_db": round(hamm, 1),
        "bant_payi": {k: round(v, 3) for k, v in bands.items()},
    }
    m["muzik_suphesi"] = bool(music)
    sk = speaker_check(snd)
    m["konusmaci_kontrolu"] = sk
    if sk["suphe"] and music:
        sk["not"] = "müzik varken güvenilmez; Demucs ile ayrılmış seste tekrar bak"
    elif sk["suphe"]:
        warn.append(f"ÇOKLU KONUŞMACI şüphesi: iki ayrı perde grubu (~{sk['baskin_medyan_hz']} Hz ve ~{sk['diger_medyan_hz']} Hz). "
                    "Ölçüm iki sesin karışımı olabilir. full.wav üzerinde --konusmaci ile baskın sesin aralıklarını bul, "
                    "fetch_audio --segments ile yeniden kes.")
    m["yorum"] = interpret(m)
    m["tts_sinyalleri"] = tts_signals(m)
    m["uyarilar"] = warn
    return m


def interpret(m):
    y = {}
    med, vtl = m["f0_medyan_hz"], m["girtlak_uzunlugu_cm"] or 0
    if med < 150 and (vtl == 0 or vtl > 14.8):  # formantlar müzikte oynar; perde öncelikli
        g = "erkek"
    elif med > 175 and (vtl == 0 or vtl < 16.2):
        g = "kadın" if vtl == 0 or vtl > 12.8 or med < 260 else "kadın veya çocuk"
    else:
        g = "belirsiz (perde/rezonans arada)"
    y["cinsiyet_akustik"] = g
    if g.startswith("erkek"):
        bands = [(95, "çok kalın/bas"), (115, "kalın"), (135, "orta-kalın"), (155, "orta"), (1e9, "ince/genç")]
    else:
        bands = [(165, "alçak/kalın"), (190, "orta-kalın"), (215, "orta"), (240, "ince"), (1e9, "çok ince/genç")]
    y["perde_bandi"] = next(l for t, l in bands if med < t)
    s = m["f0_std_st"]
    y["tonlama"] = "monoton/düz" if s < 2 else "sakin, kontrollü" if s < 3.5 else "canlı, anlatıcı" if s < 5 else "çok hareketli/dramatik"
    j, sh, h = m["jitter_local_yuzde"], m["shimmer_local_yuzde"], m["hnr_db"]
    score = (j > 0.6) + (j > 1.0) + (sh > 3.5) + (sh > 6) + (h < 18) + (h < 12)
    y["doku"] = ["temiz, pürüzsüz", "temiz, hafif doku", "olgun, hafif pürüzlü", "belirgin pürüzlü/boğuk",
                 "yıpranmış, çatallı", "çok yıpranmış/pürüzlü", "çok yıpranmış/pürüzlü"][score]
    if m["bant_payi"]["air_5k_plus"] > 0.04 and h < 16:
        y["doku"] += " + nefesli"
    if m["fry_orani"] > 0.08:
        y["doku"] += " + belirgin vocal fry"
    a = m["alfa_orani_db"]
    y["renk"] = "koyu, sıcak, yuvarlak" if a < -16 else "dengeli" if a < -9 else "parlak, öne çıkan"
    if vtl:
        if g.startswith("erkek"):
            y["rezonans_beden"] = ("iri, göğüslü" if vtl > 17.5 else "yetişkin erkek ortalaması" if vtl > 16
                                   else "ince/genç yapılı erkek, daha çok ağız rezonansı")
        else:
            y["rezonans_beden"] = ("dolgun, göğüslü" if vtl > 16 else "yetişkin kadın ortalaması" if vtl > 14
                                   else "ince yapılı" if vtl > 12.8 else "küçük / çocuk")
    ar = m["artikulasyon_hizi"] or 0
    y["tempo_tr_olcegi"] = ("yavaş, ağır" if ar < 4 else "sakin, ölçülü" if ar < 5 else "normal sohbet"
                            if ar < 6 else "hızlı, enerjik" if ar < 7 else "çok hızlı")
    d = m["cumle_sonu_dusus_st"]
    if d is not None:
        y["cumle_sonu"] = ("güvenli, otoriter düşüş" if d <= -2 else "doğal düşüş" if d <= -0.5
                           else "askıda / merak / okuma havası")
    ds = m["yogunluk_std_db"]
    y["dinamik"] = "düz/sıkıştırılmış" if ds < 4 else "doğal" if ds < 7 else "çok dinamik/dramatik"
    return y


def tts_signals(m):
    s = []
    if m["duraklama_cv"] is not None and m["duraklama_cv"] < 0.35:
        s.append("duraklamalar çok düzenli")
    if m["jitter_local_yuzde"] < 0.35 and m["hnr_db"] > 20:
        s.append("aşırı pürüzsüz titreşim (çok düşük jitter + yüksek HNR)")
    if m["gurultu_tabani_db"] < 5:
        s.append("dijital sessizlik (gürültü tabanı yok)")
    if m["yogunluk_std_db"] < 3.5:
        s.append("çok dar dinamik")
    return {"sinyaller": s, "karar": "muhtemelen AI/TTS" if len(s) >= 3 else "belirsiz" if len(s) == 2 else "muhtemelen insan kaydı"}


def aggregate(ms):
    keys = [k for k, v in ms[0].items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    agg = {}
    for k in keys:
        vals = [m[k] for m in ms if isinstance(m.get(k), (int, float))]
        if vals:
            agg[k] = round(float(np.mean(vals)), 2)
            if len(vals) > 1:
                agg[k + "__videolar_arasi_std"] = round(float(np.std(vals)), 2)
    agg["bant_payi"] = {b: round(float(np.mean([m["bant_payi"][b] for m in ms])), 3) for b in ms[0]["bant_payi"]}
    agg["f0_medyan_hz"] = agg.get("f0_medyan_hz")
    agg.setdefault("girtlak_uzunlugu_cm", None)
    for k in ("artikulasyon_hizi", "cumle_sonu_dusus_st", "duraklama_cv"):
        agg.setdefault(k, None)
    agg["yorum"] = interpret(agg)
    agg["tts_sinyalleri"] = tts_signals(agg)
    agg["uyarilar"] = sorted({w for m in ms for w in m["uyarilar"]})
    return agg


# Dillerin ortalama konuşma hece hızı (yaklaşık, hece/sn). Diller arası tempo karşılaştırması için.
LANG_SYL = {"tr": 6.6, "en": 6.2, "es": 7.8, "pt": 7.3, "de": 6.0, "fr": 7.2, "it": 7.0, "ar": 6.5, "ru": 6.5,
            "hi": 6.8, "id": 6.9, "pl": 6.3, "ja": 7.8, "ko": 7.0, "zh": 5.2, "nl": 6.3}


def compare(m, ref, lang_ratio=1.0):
    rows = []
    def add(name, delta, unit, close, far):
        if delta is None:
            return
        ad = abs(delta)
        v = "çok yakın" if ad < close[0] else "aynı aile" if ad <= far else "fazla uzak"
        rows.append((name, delta, unit, v, far))
    add("Perde (F0 medyan)", round(float(st(m["f0_medyan_hz"], ref["f0_medyan_hz"])), 2), "yarım ton", (0.5,), 3.0)
    if m.get("artikulasyon_hizi") and ref.get("artikulasyon_hizi"):
        hedef_hiz = ref["artikulasyon_hizi"] * lang_ratio  # rakibin temposunun hedef dildeki karşılığı
        add("Artikülasyon hızı", round((m["artikulasyon_hizi"] / hedef_hiz - 1) * 100, 1), "%", (3,), 15)
    add("Tonlama hareketi", round(m["f0_std_st"] - ref["f0_std_st"], 2), "st", (0.3,), 1.5)
    add("HNR (temizlik)", round(m["hnr_db"] - ref["hnr_db"], 1), "dB", (1.0,), 5)
    add("Renk (alfa)", round(m["alfa_orani_db"] - ref["alfa_orani_db"], 1), "dB", (1.0,), 6)
    if m.get("cumle_sonu_dusus_st") is not None and ref.get("cumle_sonu_dusus_st") is not None:
        add("Cümle sonu", round(m["cumle_sonu_dusus_st"] - ref["cumle_sonu_dusus_st"], 2), "st", (0.3,), 2)
    add("Dinamik", round(m["yogunluk_std_db"] - ref["yogunluk_std_db"], 1), "dB", (0.5,), 3)
    koru = {"Artikülasyon hızı", "Cümle sonu", "Dinamik", "Tonlama hareketi"}   # başarı eksenleri: yakın kalmalı
    degistir = {"Perde (F0 medyan)", "Renk (alfa)", "HNR (temizlik)"}          # kimlik eksenleri: fark olmalı
    kacan = [r[0] for r in rows if r[0] in koru and r[3] == "fazla uzak"]
    kimlik = [r for r in rows if r[0] in degistir]
    if kacan:
        verdict = "başarı ekseni kaçtı (" + ", ".join(kacan) + "): promptta tempo/enerji/tonlama tarifini düzelt"
    elif kimlik and all(r[3] == "çok yakın" for r in kimlik):
        verdict = "çok yakın: özgünlük için DEĞİŞTİR eksenlerini aç (perde, tını, doku)"
    elif sum(r[3] == "fazla uzak" for r in kimlik) >= 2:
        verdict = "kimlik çok uzaklaştı: aynı aileden çıkmış olabilir, kulakla kontrol et"
    else:
        verdict = "aynı aile, özgün (hedef)"
    pdelta = next((r[1] for r in rows if r[0].startswith("Perde")), 0)
    if abs(pdelta) > 4:
        verdict += " | UYARI: perde %+.1f yarım ton farklı, ses farklı bir cinsiyet/yaş bandında duyulabilir" % pdelta
    # puan: düşük = daha iyi. Başarı eksenlerinde sapma cezalı, kimlik eksenlerinde ya hiç fark yoksa ya da çok uzaksa ceza
    score = sum(min(abs(r[1]) / r[4], 2.0) for r in rows if r[0] in koru) + 2.0 * len(kacan)
    score += sum(0.5 if r[3] == "çok yakın" else 0.7 if r[3] == "fazla uzak" else 0 for r in kimlik)
    score += 1.5 if abs(pdelta) > 4 else 0
    return {"satirlar": [{"ozellik": a, "fark": b, "birim": c, "durum": d} for a, b, c, d, _ in rows],
            "karar": verdict, "puan": round(score, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--compare", help="rakip ölçüm JSON'u")
    ap.add_argument("--konusmaci", action="store_true",
                    help="sadece çoklu konuşmacı kontrolü (uzun dosyada da hızlı); baskın sesin aralıklarını verir")
    ap.add_argument("--diller", help="kaynak:hedef dil kodu, örn. tr:es. Tempoyu dillerin doğal hızına göre düzeltir")
    a = ap.parse_args()
    if a.konusmaci:
        for f in a.files:
            r = speaker_check(load(f))
            print(json.dumps({"dosya": f, **r}, ensure_ascii=False, indent=2))
        return
    ms = [analyze(f) for f in a.files]
    if a.compare:
        ref = json.loads(Path(a.compare).read_text(encoding="utf-8"))
        ref = ref.get("ortak", ref)
        ratio = 1.0
        if a.diller:
            src, tgt = (x.strip().lower()[:2] for x in a.diller.split(":"))
            ratio = LANG_SYL.get(tgt, 6.5) / LANG_SYL.get(src, 6.5)
            print(f"Dil düzeltmesi {src}→{tgt}: rakibin temposu hedef dilde x{ratio:.2f} olarak beklenir")
        res = []
        for m in ms:
            c = compare(m, ref, ratio)
            res.append({"dosya": m["dosya"], **c})
            print(f"\n== {m['dosya']} ==")
            for r in c["satirlar"]:
                print(f"  {r['ozellik']:<20} {r['fark']:>+7} {r['birim']:<10} {r['durum']}")
            print(f"  KARAR: {c['karar']}  (puan {c['puan']}, düşük = iyi)")
        if len(res) > 1:
            rank = sorted(res, key=lambda r: (not r["karar"].startswith("aynı aile"), r["puan"]))
            print("\n== SIRALAMA ==")
            for i, r in enumerate(rank, 1):
                print(f"  {i}. {Path(r['dosya']).name}  puan {r['puan']}  | {r['karar']}")
            print(f"  EN İYİ ADAY: {Path(rank[0]['dosya']).name}")
        out = {"karsilastirma": res, "olcumler": ms}
    else:
        out = ms[0] if len(ms) == 1 else {"ortak": aggregate(ms), "videolar": ms}
        print(json.dumps(out, ensure_ascii=False, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nKaydedildi: {a.json}", file=sys.stderr)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
