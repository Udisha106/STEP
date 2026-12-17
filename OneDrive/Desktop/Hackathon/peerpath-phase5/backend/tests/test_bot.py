import bot
from app import engine


def test_voice_in_voice_out(monkeypatch, tmp_path):
    sent, asked = [], []
    monkeypatch.setattr(bot, "LOG", tmp_path / "log.csv")
    monkeypatch.setattr(bot, "call", lambda method, **data: sent.append(method))
    monkeypatch.setattr(bot, "download", lambda file_id: b"audio")
    monkeypatch.setattr(bot, "speech", lambda text, language: b"mp3")
    monkeypatch.setattr(engine, "explain", lambda language, level, **k: asked.append((language, level, k)) or
                        {"answer": "A.", "source_lines": ["L"]})

    bot.handle({"chat": {"id": 1}, "text": "/hi"})
    bot.handle({"chat": {"id": 1}, "voice": {"file_id": "f", "duration": 5}})
    bot.handle({"chat": {"id": 1}, "text": "simpler"})

    assert "sendVoice" in sent
    assert asked[0][:2] == ("hi", "normal") and asked[0][2]["image_type"] == "audio/ogg"
    assert asked[1][1] == "simpler"
