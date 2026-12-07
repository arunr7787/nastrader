import risk


def test_position_size_is_fixed_dollars():
    assert risk.position_size(500) == 20
    assert risk.position_size(300) == 33


def test_position_size_bad_price():
    assert risk.position_size(0) == 0
    assert risk.position_size(-5) == 0


def test_position_size_too_expensive():
    assert risk.position_size(20_000) == 0


def test_stop_price_below_entry():
    assert risk.stop_price(500) == 490.0
    assert risk.stop_price(500, pct=0.05) == 475.0


def test_stop_hit():
    assert risk.stop_hit(489.9, 490.0)
    assert risk.stop_hit(490.0, 490.0)
    assert not risk.stop_hit(490.1, 490.0)


def test_daily_loss_limit():
    assert not risk.daily_limit_hit(-299.99)
    assert risk.daily_limit_hit(-300)
    assert risk.daily_limit_hit(-1000)
    assert not risk.daily_limit_hit(250)


def test_can_open_blocked_after_limit():
    assert risk.can_open(-100)
    assert not risk.can_open(-300)
