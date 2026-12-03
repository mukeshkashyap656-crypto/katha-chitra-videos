"""Aapki apni awaaz (Chatterbox, free, GitHub ke computer par): line ko vaakyon mein todo, banao, jodo -> mp3.
Reference awaaz: env OWN_VOICE_REF (wav). Shabd-samay lambai ke hisaab se baante jaate hain (make_voice ka _estimate_words)."""
import os, re, subprocess

_M = {}


def available():
    ref = os.environ.get("OWN_VOICE_REF", "")
    return bool(ref) and os.path.exists(ref)


def _chunks(text, limit=140):
    parts, cur = [], ""
    for s in re.split(r"(?<=[।?!.])\s+", " ".join(text.split())):
        if cur and len(cur) + len(s) + 1 > limit:
            parts.append(cur); cur = s
        else:
            cur = (cur + " " + s).strip()
    return parts + ([cur] if cur else [])


def gen_own(path_mp3, text):
    import torch, torchaudio
    if "m" not in _M:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _M["m"] = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    m, ref = _M["m"], os.environ["OWN_VOICE_REF"]
    gap = torch.zeros(1, int(m.sr * 0.2)); audio = []
    for c in _chunks(text):
        best = None
        for _ in range(2):                       # bahut lamba/chhota = shayad kate shabd: ek baar dobara
            w = m.generate(c, language_id="hi", audio_prompt_path=ref)
            sec, expect = w.shape[-1] / m.sr, len(c) / 13
            if best is None or abs(sec - expect) < abs(best.shape[-1] / m.sr - expect):
                best = w
            if expect * 0.5 <= sec <= expect * 1.8:
                break
        audio += [best, gap]
    wav = path_mp3[:-4] + "_own.wav"
    torchaudio.save(wav, torch.cat(audio, dim=1), m.sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", "24000", "-ac", "1", path_mp3], check=True)
    os.remove(wav)
    if os.path.getsize(path_mp3) < 2000:
        raise RuntimeError("apni awaaz nahi bani")
