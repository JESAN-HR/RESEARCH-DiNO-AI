import pytest

from research_dino_a.model import DEFAULT, SPEC, Desklib, ModelError, validate, load_state


def test_pack_missing_or_corrupt(tmp_path):
    with pytest.raises(ModelError, match="Model unavailable"):
        Desklib(tmp_path / "missing")
    for name in SPEC["files"]:
        (tmp_path / name).write_bytes(b"x")
    with pytest.raises(ModelError):
        validate(tmp_path)
    assert SPEC["labels"][SPEC["positive"]] == "AI-generated"


def test_no_random_head():
    with pytest.raises(ModelError):
        load_state(None, {})


@pytest.mark.real
@pytest.mark.skipif(not DEFAULT.exists(), reason="No local academic pack")
def test_real_offline_cpu_and_order(disconnected):
    detector = Desklib()
    assert all(p.device.type == "cpu" for p in detector.network.parameters())
    a = detector.encode("This specimen grew quickly.")
    b = detector.encode("Water levels were measured twice per day during the first week.")
    pair = detector.score([a, b])
    assert detector.score([b, a]) == pytest.approx(pair[::-1], abs=1e-5)
    assert detector.score([a])[0] == pytest.approx(pair[0], abs=1e-5)
    with pytest.raises(ValueError):
        detector.score([[5] * 511])
    assert not disconnected
